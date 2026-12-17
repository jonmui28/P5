"""Validate E143 Locust paths and evaluate the locked independent replication."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from attribution_analysis import pairing_summary, require, verify_trace
from worker import ARMS, HEADROOM_ARMS, Geometry, NOMINAL, frozen, panels, registration_binding


STRUCTURE = "measured_phase"
MASKED = "masked_vec"
COMPARISONS = tuple((arm, comparator) for arm in (STRUCTURE, MASKED) for comparator in HEADROOM_ARMS) + (
    (STRUCTURE, MASKED), (STRUCTURE, "active_swap_phase"),
)


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def audit_paths(raw, starts, reward, allowed, settings, binding, mode):
    require(raw["mode"] == mode and all(raw[key] == value for key, value in binding.items())
            and raw["development_rows"] == len(reward) and raw["optimum"] == reward.max()
            and [trial["paid"] for trial in raw["trials"]] == starts, "wrong signed mode, reward bank or panel")
    curves = {arm: [] for arm in allowed}
    for trial in raw["trials"]:
        require(set(trial["arms"]) == set(allowed), "unexpected arm")
        if mode == "headroom":
            require("pairing" not in trial, "baselines received phase diagnostics")
        for name, path in trial["arms"].items():
            sites = path["sites"]
            require(len(sites) == len(set(sites)) == settings["counts"]["total"]
                    and sites[:settings["counts"]["start"]] == trial["paid"]
                    and all(type(site) is int and 0 <= site < len(reward) for site in sites), "invalid paid path")
            values = reward[sites]
            regret = reward.max() - np.maximum.accumulate(values)
            require(np.array_equal(path["assays"], values) and np.array_equal(path["regret"], regret),
                    "paid replay contains wrong results")
            curves[name].append(regret)
    return {arm: np.asarray(regrets) for arm, regrets in curves.items()}


def endpoints(curves, settings):
    first, last = settings["counts"]["early"]
    return {name: {"early": panel[:, first - 1:last].mean(axis=1), "final": panel[:, -1]}
            for name, panel in curves.items()}


def assessment(curves, pairing, settings, qualified):
    chances = endpoints(curves, settings)
    inference = settings["inference"]
    draws = np.random.default_rng(inference["bootstrap_seed"]).integers(
        settings["starts"], size=(inference["bootstrap_draws"], settings["starts"]))
    tail = inference["familywise_alpha"] / (4 * len(COMPARISONS))
    all_gains = {}
    for arm, control in COMPARISONS:
        effects = {}
        for period in ("early", "final"):
            gain = chances[control][period] - chances[arm][period]
            bounds = np.quantile(gain[draws].mean(axis=1), [tail, 1 - tail])
            effects[period] = {"mean": float(gain.mean()), "adjusted_interval": bounds.tolist()}
        all_gains[f"{arm}_vs_{control}"] = effects
    values = {}
    for arm, rec in chances.items():
        final = rec["final"]
        values[arm] = {"early": float(rec["early"].mean()), "final": float(final.mean()),
                       "final_exact": int(np.count_nonzero(final == 0)),
                       "final_within20": int(np.count_nonzero(final <= 20)),
                       "final_worst": float(final.max())}
    decisions = {}
    for period, companion in (("final", "early"), ("early", "final")):
        verdict = {}
        for arm in (STRUCTURE, MASKED):
            effects = [all_gains[f"{arm}_vs_{other}"] for other in HEADROOM_ARMS]
            verdict[arm] = (
                period in qualified and all(r[period]["mean"] >= inference["practical_gain_mev_atom"]
                    and r[period]["adjusted_interval"][0] > 0
                    and r[companion]["adjusted_interval"][0] >= -inference["companion_harm_margin_mev_atom"]
                    for r in effects))
        verdict["specific_phase_identity"] = verdict[STRUCTURE] and pairing["active"]["adequate"] and all(
            all_gains[f"{STRUCTURE}_vs_{other}"][period]["adjusted_interval"][0] > 0
            for other in (MASKED, "active_swap_phase"))
        decisions[period] = verdict
    return {"regret": values, "paired_gains": all_gains, "adequacy": pairing, "decision": decisions}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("mode", choices=("headroom", "campaign"))
    args = parser.parse_args()
    base = args.base
    registration = base / "registration.json"
    settings = frozen.read_json(registration)
    nominal = base / "nominal.npz"
    nominal_receipt = frozen.read_json(base / "nominal_input_receipt.json")
    with np.load(nominal, allow_pickle=False) as bank:
        geometry = Geometry(*(bank[key] for key in NOMINAL))
    binding, libraries = registration_binding(base, settings, registration, nominal_receipt, frozen.digest(nominal), geometry)
    with np.load(base / "development.npz", allow_pickle=False) as bank:
        reward = bank["y"]
        labels = bank["structure"] if args.mode == "campaign" else None
    baseline_starts, reserved_starts = panels(geometry, settings)
    head = base / "headroom.json"
    headroom = frozen.read_json(head)
    baselines = audit_paths(headroom, baseline_starts, reward, HEADROOM_ARMS, settings, {**binding, **libraries}, "headroom")
    values = endpoints(baselines, settings)
    means = {arm: {name: float(v.mean()) for name, v in stats.items()} for arm, stats in values.items()}
    for arm, stats in means.items():
        require(all(np.isclose(value, headroom["baseline_regret"][arm][key], rtol=0, atol=1e-12)
                    for key, value in stats.items()), "recorded paid baseline means differ")
    common = [endpoint for endpoint in settings["headroom_endpoints"] if all(
        result[endpoint] >= settings["headroom_margin"] for result in means.values())]
    gate = {**binding, "headroom_sha256": frozen.digest(head), "baseline_regret": means,
            "qualifying_endpoints": common, "continues": bool(common)}
    if args.mode == "headroom":
        write(base / "headroom_gate.json", gate)
        print(json.dumps(gate))
        return
    verified_gate = frozen.verify_gate(base, settings, binding)
    raw_file = base / "campaign.json"
    raw = frozen.read_json(raw_file)
    require(gate == frozen.read_json(base / "headroom_gate.json"), "qualification differs from the audited paths")
    curves = audit_paths(raw, reserved_starts, reward, ARMS, settings, {**binding, **libraries, **verified_gate}, "campaign")
    traces = []
    for trial in raw["trials"]:
        sites = trial["arms"][STRUCTURE]["sites"]
        rows = trial["pairing"]
        require([row["count"] for row in rows] == list(range(settings["counts"]["start"], settings["counts"]["total"])),
                "paid trace misses assay opportunities")
        for row in rows:
            verify_trace(row, sites[row["count"]], sites, geometry, labels)
        traces.append(rows)
    pairing = pairing_summary(traces, settings["pairing"], geometry.swap_cap)
    summary = {**gate, "campaign_sha256": frozen.digest(raw_file), **assessment(curves, pairing, settings, common)}
    write(base / "assessment.json", summary)
    with (base / "curves.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("arm", "start", "assay", "confirmed_simple_regret_mev_atom"))
        for arm, paths in curves.items():
            for trial, trajectory in enumerate(paths, 1):
                for assay, value in enumerate(trajectory, 1):
                    if assay >= settings["counts"]["start"]:
                        writer.writerow((arm, trial, assay, value))
    print(json.dumps({"regret": summary["regret"], "decision": summary["decision"], "active": pairing["active"]}))


if __name__ == "__main__":
    main()
