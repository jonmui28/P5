"""Audit the E134 control release and analyze paired finite-bank regret."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

from worker import ARMS, Geometry, decide, panels


ENDPOINTS = ("early", "final")
INTACT = "structure_local"
COMPARATORS = ("global_ei", "recipe_local", "rotated_local")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def audit_paths(raw, mode, expected, mode_arms, settings, binding, geometry, y, structure):
    require(raw["mode"] == mode and all(raw.get(key) == value for key, value in binding.items()),
            f"{mode} archive is not bound to frozen inputs and worker")
    require(raw["development_rows"] == len(y) and raw["optimum"] == y.max(), "archive evaluator mismatch")
    trials = raw["trials"]
    require([trial["paid"] for trial in trials] == expected, f"{mode} start memberships differ")
    first = settings["counts"]["start"]
    total = settings["counts"]["total"]
    curves = {arm: [] for arm in mode_arms}
    for trial in trials:
        require(set(trial["arms"]) == set(mode_arms), f"wrong policy set in {mode}")
        if mode == "headroom":
            require("pairing" not in trial, "headroom disclosed structural diagnostics")
        for arm, path in trial["arms"].items():
            sites = path["sites"]
            require(len(sites) == len(set(sites)) == total and sites[:first] == trial["paid"]
                    and all(type(site) is int and 0 <= site < len(y) for site in sites),
                    f"invalid paid path: {arm}")
            actual = y[sites]
            regret = y.max() - np.maximum.accumulate(actual)
            require(np.array_equal(path["assays"], actual) and np.array_equal(path["regret"], regret),
                    f"paid source assays or confirmed regret violated: {arm}")
            curves[arm].append(regret)
            recorded_pairing = iter(trial["pairing"]) if arm == INTACT else iter(())
            for step in range(first, total):
                paid = sites[:step]
                labels = structure[paid] if arm in (INTACT, "rotated_local") else None
                expected_site, expected_info = decide(arm, geometry, paid, y[paid], labels, settings, audit=True)
                require(expected_site == sites[step], f"policy selected a different recipe: {arm} at {step + 1}")
                if expected_info is None:
                    continue
                recorded_info = next(recorded_pairing, None)
                require(recorded_info is not None and recorded_info.keys() == expected_info.keys(),
                        "missing same-history allocation diagnostic")
                for key, value in expected_info.items():
                    recorded = recorded_info[key]
                    if key in ("label_moved_fraction", "mean_probability_shift"):
                        require(np.isclose(recorded, value, atol=2e-12, rtol=0), f"rotation differs: {key}")
                    else:
                        require(recorded == value, f"same-history allocation differs: {key}")
            require(next(recorded_pairing, None) is None, "extra same-history allocation diagnostic")
    return {arm: np.asarray(values) for arm, values in curves.items()}


def get_endpoints(curves, settings):
    low, high = settings["counts"]["early"]
    return {arm: np.column_stack((regret[:, low - 1:high].mean(axis=1), regret[:, -1]))
            for arm, regret in curves.items()}


def means(endpoint_values):
    return {arm: dict(zip(ENDPOINTS, values.mean(axis=0).tolist())) for arm, values in endpoint_values.items()}


def check_means(claim, actual):
    require(isinstance(claim, dict) and set(claim) == set(actual), "incomplete baseline endpoint means")
    for arm, by_endpoint in actual.items():
        require(set(claim[arm]) == set(by_endpoint) and all(
            np.isclose(claim[arm][endpoint], value, atol=2e-12, rtol=0)
            for endpoint, value in by_endpoint.items()), "baseline endpoint means differ")


def assess_headroom(raw, curves, settings):
    values = means(get_endpoints(curves, settings))
    check_means(raw["baseline_regret"], values)
    margin = settings["headroom_margin"]
    eligible = [endpoint for endpoint in ENDPOINTS if all(row[endpoint] >= margin for row in values.values())]
    return {"continues": bool(eligible), "qualifying_endpoints": eligible, "baseline_regret": values}


def as_paired_gains(endpoint_values, settings):
    spec = settings["inference"]
    n = len(endpoint_values[INTACT])
    draws = np.random.default_rng(spec["bootstrap_seed"]).integers(n, size=(spec["bootstrap_draws"], n))
    tail = spec["familywise_alpha"] / (2 * len(COMPARATORS) * len(ENDPOINTS))
    contrasts = {}
    for arm in COMPARATORS:
        differences = endpoint_values[arm] - endpoint_values[INTACT]
        interval = np.quantile(differences[draws].mean(axis=1), [tail, 1 - tail], axis=0)
        contrasts[arm] = {}
        for i, endpoint in enumerate(ENDPOINTS):
            paired = differences[:, i]
            contrasts[arm][endpoint] = {
                "mean_gain": float(paired.mean()),
                "lower": float(interval[0, i]),
                "upper": float(interval[1, i]),
                "wins": int(np.count_nonzero(paired > 0)),
                "ties": int(np.count_nonzero(paired == 0)),
                "losses": int(np.count_nonzero(paired < 0)),
            }
    return contrasts


def pairing_summary(trials, settings):
    adequate = settings["pairing_adequacy"]
    qualifies = [sum(
        row["label_moved_fraction"] >= adequate["min_label_moved_fraction"]
        and row["mean_probability_shift"] >= adequate["min_probability_shift"]
        for row in trial["pairing"]
    ) for trial in trials]
    records = [row for trial in trials for row in trial["pairing"]]
    supported = sum(n >= adequate["min_active_steps_per_start"] for n in qualifies)
    return {
        "local_slots": len(records),
        "qualifying_slots": sum(qualifies),
        "qualifying_starts": supported,
        "adequate": supported >= adequate["min_active_starts"],
        "qualifying_slots_per_start": qualifies,
        "intact_active_slots": sum(row["active"]["intact"] for row in records),
        "rotated_active_slots": sum(row["active"]["rotated"] for row in records),
        "intact_changes_vs_recipe": sum(row["choice"]["intact"] != row["choice"]["recipe"] for row in records),
        "intact_changes_vs_rotation": sum(row["choice_changed"] for row in records),
        "intact_pair_choices_changed_vs_recipe": sum(
            i != r for row in records for i, r in zip(row["shortlists"]["intact"], row["shortlists"]["recipe"])
        ),
    }


def campaign_decisions(contrasts, rotation, settings):
    spec = settings["inference"]
    result = {}
    for endpoint, companion in zip(ENDPOINTS, reversed(ENDPOINTS)):
        conditions = {
            "practical_gain_against_both_recipe_arms": all(
                contrasts[arm][endpoint]["mean_gain"] >= spec["practical_gain_mev_atom"] for arm in COMPARATORS[:2]
            ),
            "positive_adjusted_bounds_against_all_comparators": all(
                contrasts[arm][endpoint]["lower"] > 0 for arm in COMPARATORS
            ),
            "companion_noninferiority_against_both_recipe_arms": all(
                contrasts[arm][companion]["lower"] > -spec["companion_harm_margin_mev_atom"] for arm in COMPARATORS[:2]
            ),
            "rotation_adequate": rotation["adequate"],
        }
        result[endpoint] = {**conditions, "supports_practical_gain": all(conditions.values())}
    return result


def export_curves(path, curves):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("start", "arm", "assay_count", "regret_mev_atom"))
        for arm, arm_curves in curves.items():
            for start, series in enumerate(arm_curves, 1):
                writer.writerows((start, arm, count, value) for count, value in enumerate(series, 1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("mode", choices=("headroom", "campaign"))
    args = parser.parse_args()
    base, mode = args.base, args.mode
    registration = base / "registration.json"
    settings = read(registration)
    dataset = base / "development.npz"
    receipt = read(base / "input_receipt.json")
    binding = {
        "experiment": settings["experiment"],
        "dataset_sha256": digest(dataset),
        "registration_sha256": digest(registration),
        "worker_sha256": digest(base / "worker.py"),
    }
    require(settings["experiment"] == 134 and tuple(settings["arms"]) == ARMS,
            "unexpected experiment registration or arm layout")
    require(receipt["source_sha256"] == settings["source_sha256"]
            and receipt["development_sha256"] == binding["dataset_sha256"]
            and receipt["nominal_metadata_sha256"] == settings["nominal_metadata_sha256"],
            "prepared dataset is not bound to both source projections")
    with np.load(dataset, allow_pickle=False) as bank:
        geometry = Geometry(bank["x"])
        y = bank["y"]
        structure = bank["structure"] if mode == "campaign" else None
    require(y.shape == (settings["nominal_recipe_count"],) and len(y) == len(geometry.x) and np.isfinite(y).all(),
            "incomplete recipe and target support")
    if mode == "campaign":
        require(structure.shape == y.shape and np.isin(structure, (0, 1)).all(), "invalid source structure states")
    headroom_starts, campaign_starts = panels(geometry, settings["seed"], settings["starts"], settings["counts"]["start"])
    memberships = {tuple(sorted(start)) for start in headroom_starts + campaign_starts}
    require(len(memberships) == 2 * settings["starts"], "headroom and campaign memberships must be disjoint")
    head_path = base / "headroom.json"
    gate_path = base / "headroom_gate.json"
    raw = read(head_path)
    head_curves = audit_paths(raw, "headroom", headroom_starts, ARMS[:2], settings, binding, geometry, y, None)
    gate = {**binding, "headroom_sha256": digest(head_path), **assess_headroom(raw, head_curves, settings)}
    summary = {**gate, "mode": mode, "development_rows": len(y), "headroom_trajectories": 2 * len(headroom_starts)}
    if mode == "headroom":
        write(gate_path, gate)
        export_curves(base / "headroom_curves.csv", head_curves)
    else:
        observed_gate = read(gate_path)
        require(gate["continues"] and observed_gate == gate, "campaign requires the exact passing paired-control gate")
        path = base / "campaign.json"
        outcome = read(path)
        require(outcome["headroom_sha256"] == gate["headroom_sha256"]
                and outcome["headroom_gate_sha256"] == digest(gate_path), "campaign carries the wrong gate receipt")
        curves = audit_paths(outcome, "campaign", campaign_starts, ARMS, settings, binding, geometry, y, structure)
        endpoint_values = get_endpoints(curves, settings)
        contrasts = as_paired_gains(endpoint_values, settings)
        rotation = pairing_summary(outcome["trials"], settings)
        summary.update({
            "campaign_sha256": digest(path),
            "campaign_trajectories": len(campaign_starts) * len(ARMS),
            "campaign_endpoint_regret": means(endpoint_values),
            "adjusted_paired_gains": contrasts,
            "rotation": rotation,
            "decision": campaign_decisions(contrasts, rotation, settings),
        })
        export_curves(base / "regret_curves.csv", curves)
    write(base / "summary.json", summary)
    print(json.dumps(summary, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
