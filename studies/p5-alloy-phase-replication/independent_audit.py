"""Independently reconstruct E144 from its sealed nominal and approved archived tapes."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

from frozen_attribution_audit import masked_nominal, minimum_reassignment, scores
from frozen_independent_audit import Public, check, decide, need, rank, read, sha


ARMS = ("recipe_ei", "nominal_phase", "masked_vec", "measured_phase", "active_swap_phase")
MASKED, INTACT, REASSIGNED = ARMS[2:]
ENDS = ("early", "final")
COMPARISONS = [(arm, other) for arm in (INTACT, MASKED) for other in ARMS[:2]]
COMPARISONS.extend([(INTACT, MASKED), (INTACT, REASSIGNED)])


def published_energies(source, roster):
    """Read only the selected scalar values after review; do not deserialize structures."""
    selected = {entry[phase]["source_index"]: (row, column, phase)
                for row, entry in enumerate(roster) for column, phase in enumerate(("bcc", "fcc"))}
    values = np.full((len(roster), 2), np.nan)
    matched = set()
    csv.field_size_limit(5_000_000)
    with source.open(newline="", encoding="utf-8-sig") as stream:
        for index, data in enumerate(csv.DictReader(stream)):
            if index not in selected:
                continue
            site, col, phase = selected[index]
            entry = roster[site]
            original = entry[phase]
            need(index not in matched and data["fid"] == original["fid"]
                 and data["reduced_formula"] == original["formula"] and data["lattice"].strip().lower() == phase
                 and data["NIONS"] == "27" and data["kpt"].split() == ["4"] * 3
                 and data["nelements"] == "3"
                 and set(data["chemical_system"].split("-")) == {atom for atom, _ in entry["counts"]},
                 "archived energy does not join exact pre-registered recipe and parent")
            values[site, col] = float(data["Ef_per_atom"])
            matched.add(index)
    need(len(matched) == len(selected) and np.isfinite(values).all(), "missing or invalid primary publisher Ef_per_atom")
    return values


def expected_choice(model, arm, paid, values, labels, config):
    if arm in ARMS[:2]:
        return decide(model, paid, values, None, arm, config)[0]
    marker = labels
    if arm == MASKED:
        marker = masked_nominal(model, paid, labels)
    elif arm == REASSIGNED:
        marker, _, _ = minimum_reassignment(model, paid, labels)
    query, _, fit = scores(model, paid, values, labels, config)
    return int(query[rank(query, fit(marker)[1])[0]])


def same_history(model, paid, rewards, labels, row, config):
    moved, pairs, quotient = minimum_reassignment(model, paid, labels)
    nominal = masked_nominal(model, paid, labels)
    need(row["paid"] == paid.tolist() and row["paid_labels"] == labels.tolist()
         and row["masked_vec_labels"] == nominal.tolist() and row["swapped_labels"] == moved.tolist(),
         "declared structural availability or reassignment is inconsistent with paid labels")
    need([tuple(s["sites"]) for s in row["swaps"]] == pairs, "paid minimum transport is not optimal")
    recognized = int(sum(labels >= 0))
    need(row["effective_label_movement_count"] == quotient and row["label_movement_count"] == 2 * len(pairs)
         and row["recognized_count"] == recognized, "phase inversion quotient or phase counts differ")
    check(row["effective_label_movement_fraction"], quotient / recognized if recognized else 0., "label distance")
    for pair, (a, b) in zip(row["swaps"], pairs):
        check(pair, {"sites": [a,b], "shared_elements": int(model.shared[a,b]),
                     "same_chemistry": model.support[a] == model.support[b], "nominal_distance": model.distance[a,b],
                     "label_change": 1}, "same-history transport")
    query, top, fit = scores(model, paid, rewards, labels, config)
    intact, active, masked = [fit(variant) for variant in (labels, moved, nominal)]
    old_intact, old = decide(model, paid, rewards, labels, INTACT, config)
    for key in ("count", "recipe_site", "nominal_site", "phase_weight", "bcc_count", "fcc_count"):
        check(row[key], old[key], f"frozen E141 history {key}")
    check(old_intact, row["intact_site"], "unaltered baseline decision in attribution trace")
    check(old["rotated_site"], row["prior_swap_site"], "prior chemistry-local reassignment")
    check(old["swaps"], row["prior_swaps"], "prior chemistry-local swapping inventory")
    check(old["mean_absolute_mean_shift"], row["prior_mean_absolute_mean_shift"], "prior mean perturbation")
    check(old["mean_absolute_ei_shift"], row["prior_mean_absolute_ei_shift"], "prior EI perturbation")

    required = {"intact_site": int(query[rank(query, intact[1])[0]]),
                "rotated_site": int(query[rank(query, active[1])[0]]),
                "masked_vec_site": int(query[rank(query, masked[1])[0]]),
                "mean_absolute_mean_shift": float(np.abs(intact[0][top]-active[0][top]).mean()),
                "mean_absolute_ei_shift": float(np.abs(intact[1][top]-active[1][top]).mean()),
                "masked_vec_mean_absolute_mean_shift": float(np.abs(intact[0][top]-masked[0][top]).mean()),
                "masked_vec_mean_absolute_ei_shift": float(np.abs(intact[1][top]-masked[1][top]).mean())}
    check(required, {key: row[key] for key in required}, "same-history policy predictions and proposed choices")


def verify_paths(model, raw, mode, binding, starts, y, labels, config):
    need(all(raw[key] == val for key, val in binding.items()) and raw["mode"] == mode
         and raw["optimum"] == y.max() and raw["development_rows"] == len(y),
         f"{mode} exact run binding differs")
    need([trial["paid"] for trial in raw["trials"]] == starts, f"wrong {mode} initial tapes")
    first, last = config["counts"]["start"], config["counts"]["total"]
    arms = ARMS if mode == "campaign" else ARMS[:2]
    result, traces = {arm: [] for arm in arms}, []
    for i, trial in enumerate(raw["trials"], 1):
        need(set(trial["arms"]) == set(arms), "additional model selected paid outcomes")
        if labels is None:
            need("pairing" not in trial, "headroom should see neither labels nor availability")
        else:
            need([row["count"] for row in trial["pairing"]] == list(range(first,last)), "incomplete paid trace")
        for arm in arms:
            path = trial["arms"][arm]
            ids = np.array(path["sites"], dtype=int)
            need(len(ids) == len(set(ids)) == last and ids[:first].tolist() == trial["paid"]
                 and ids.min() >= 0 and ids.max() < len(y), "invalid unique assay path")
            observed = y[ids]
            regrets = y.max() - np.maximum.accumulate(observed)
            need(np.array_equal(observed, path["assays"]) and np.array_equal(regrets, path["regret"]),
                 "recorded values or regret differ from the paid input")
            result[arm].append(regrets)
            for count in range(first,last):
                paid = ids[:count]
                known = labels[paid] if arm in ARMS[2:] else None
                proposal = expected_choice(model, arm, paid, observed[:count], known, config)
                need(proposal == ids[count], f"{mode}, start {i}, {arm}, assay {count+1} independent candidate differs")
                if arm == INTACT:
                    same_history(model, paid, observed[:count], known, trial["pairing"][count-first], config)
        if labels is not None:
            traces.append(trial["pairing"])
    return {arm: np.array(values) for arm, values in result.items()}, traces


def endpoints(curves, config):
    first, last = config["counts"]["early"]
    return {arm: {"early": arm_curves[:, first-1:last].mean(axis=1), "final": arm_curves[:, -1]}
            for arm, arm_curves in curves.items()}


def independently_assess(curves, traces, config, qualified, feature_cap):
    policy = config["inference"]
    random = np.random.default_rng(policy["bootstrap_seed"])
    n = len(curves[MASKED])
    draws = random.integers(0, n, size=(policy["bootstrap_draws"], n))
    tail = policy["familywise_alpha"] / (2*len(COMPARISONS)*len(ENDS))
    values = endpoints(curves, config)
    compare = {}
    for arm, comparator in COMPARISONS:
        compare[f"{arm}_vs_{comparator}"] = {}
        for name in ENDS:
            advantage = values[comparator][name] - values[arm][name]
            interval = np.quantile(advantage[draws].mean(axis=1), [tail,1-tail])
            compare[f"{arm}_vs_{comparator}"][name] = {"mean": float(advantage.mean()), "adjusted_interval": interval.tolist()}

    endpoints_report = {}
    for arm, values_by_end in values.items():
        final = values_by_end["final"]
        endpoints_report[arm] = {"early": float(values_by_end["early"].mean()), "final": float(final.mean()),
                                 "final_exact": int(sum(final == 0)), "final_within20": int(sum(final <= 20)),
                                 "final_worst": float(final.max())}

    rule = config["pairing"]

    def active(row):
        return (len(row["swaps"]) >= rule["min_swaps"] and row["effective_label_movement_count"] >= rule["min_effective_labels"]
                and row["effective_label_movement_fraction"] >= rule["min_effective_fraction"]
                and (row["mean_absolute_ei_shift"] >= rule["min_mean_ei_shift"] or row["rotated_site"] != row["intact_site"]))

    def legacy(row, prior):
        if prior:
            return len(row["prior_swaps"]) >= 2 and (row["prior_mean_absolute_mean_shift"] >= .01
                                                      or row["prior_swap_site"] != row["intact_site"])
        return len(row["swaps"]) >= 2 and (row["mean_absolute_mean_shift"] >= .01 or row["rotated_site"] != row["intact_site"])

    def control(predicate):
        steps = [sum(predicate(row) for row in trial) for trial in traces]
        return {"per_start": steps, "adequate_steps": sum(steps),
                "adequate_starts": sum(x >= rule["min_active_steps"] for x in steps)}

    active_status = control(active)
    active_status["adequate"] = active_status["adequate_starts"] >= rule["min_active_starts"]
    every = [row for trace in traces for row in trace]
    pairs = [pair for row in every for pair in row["swaps"]]
    pairing = {"active": active_status, "active_under_legacy_criterion": control(lambda row: legacy(row, False)),
               "prior_under_legacy_criterion": control(lambda row: legacy(row, True)),
               "active_choice_changes": sum(row["rotated_site"] != row["intact_site"] for row in every),
               "masked_choice_changes": sum(row["masked_vec_site"] != row["intact_site"] for row in every),
               "active_edges": len(pairs), "active_edges_outside_prior_locality": sum(
                   not pair["same_chemistry"] and (pair["shared_elements"] < 2 or pair["nominal_distance"] > feature_cap)
                   for pair in pairs),
               "mean_active_edge_distance": float(np.mean([pair["nominal_distance"] for pair in pairs])) if pairs else 0.}
    conclusion = {}
    for name, alternative in zip(ENDS, ENDS[::-1]):
        masks = {}
        for arm in (INTACT, MASKED):
            contrasts = [compare[f"{arm}_vs_{other}"] for other in ARMS[:2]]
            masks[arm] = (name in qualified and min(item[name]["mean"] for item in contrasts) >= policy["practical_gain_mev_atom"]
                          and min(item[name]["adjusted_interval"][0] for item in contrasts) > 0
                          and min(item[alternative]["adjusted_interval"][0] for item in contrasts) >= -policy["companion_harm_margin_mev_atom"])
        masks["specific_phase_identity"] = (masks[INTACT] and active_status["adequate"]
            and min(compare[f"{INTACT}_vs_{other}"][name]["adjusted_interval"][0] for other in (MASKED, REASSIGNED)) > 0)
        conclusion[name] = masks
    return {"regret": endpoints_report, "paired_gains": compare, "adequacy": pairing, "decision": conclusion}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("base", type=Path)
    cli.add_argument("mode", choices=("headroom", "campaign"))
    cli.add_argument("--source", type=Path, required=True)
    args = cli.parse_args()
    base = args.base
    reg = base / "registration.json"
    settings = read(reg)
    source = base / "development.npz"
    ready = read(base / "input_receipt.json")
    binding = {"experiment": 144, "registration_sha256": sha(reg), "dataset_sha256": sha(source), "worker_sha256": sha(base / "worker.py")}
    libraries = {"frozen_worker_sha256": sha(base / "frozen_worker.py"),
                 "attribution_worker_sha256": sha(base / "attribution_worker.py")}
    pins = {"nominal_inputs_sha256": "nominal.npz", "nominal_roster_file_sha256": "nominal_roster.json",
            "source_pair_qualification_sha256": "source_pair_qualification.json", "phase_geometry_sha256": "phase_geometry.py",
            "prepare_sha256": "prepare.py", "nominal_input_receipt_sha256": "nominal_input_receipt.json"}
    for key, filename in pins.items():
        need(settings[key] == sha(base / filename), f"unregistered {filename}")
    need(all(settings[key] == value for key, value in libraries.items())
         and settings["worker_sha256"] == binding["worker_sha256"], "frozen inherited numerical policy differs")
    need(ready["development_sha256"] == binding["dataset_sha256"], "evaluator tape differs from approved input")
    need(ready["plan_review_sha256"] == sha(base / "PLAN_REVIEW.md")
         and ready["geometry_classification_receipt_sha256"] == sha(base / "geometry_classification_receipt.json")
         and ready["registration_sha256"] == sha(reg), "source verification or review receipt differs")
    clear = read(base / "geometry_clearance.json")
    geom_receipt = read(base / "geometry_classification_receipt.json")
    input_geometry = base / "geometry_phase_labels.evaluator.npz"
    expected_clearance = {"experiment": 144, "registration_sha256": sha(reg),
                          "plan_review_sha256": sha(base / "PLAN_REVIEW.md"),
                          "geometry_stage_review_sha256": sha(base / "GEOMETRY_STAGE_REVIEW.md"),
                          "geometry_classification_receipt_sha256": sha(base / "geometry_classification_receipt.json"),
                          "geometry_tape_sha256": sha(input_geometry), "energy_assembly_approved": True}
    need(clear == expected_clearance and geom_receipt["geometry_tape_sha256"] == clear["geometry_tape_sha256"]
         and geom_receipt["formation_energy_values_accessed"] is False,
         "independent geometry-stage clearance differs")
    need(settings["source_sha256"] == sha(args.source), "immutable publisher release differs")
    roster = read(base / "nominal_roster.json")
    source_energy = published_energies(args.source, roster)
    fields = ("x", "composition", "vec")
    with np.load(base / "nominal.npz", allow_pickle=False) as public, np.load(source, allow_pickle=False) as tape:
        need(set(tape.files) == {*fields,"y","structure"} and all(np.array_equal(public[key], tape[key]) for key in fields),
             "scheduled replay contains additional archive columns or changes to nominal geometry")
        need(public["source_ids"].tolist() == [[row[phase]["fid"] for phase in ("bcc", "fcc")] for row in roster],
             "nominal IDs differ from exact archived nominal recipe roster")
        y = tape["y"]
        model = Public(*(public[key] for key in fields))
    need(np.array_equal(y, -1000 * source_energy.min(axis=1)), "independent signed published meV/atom conversion differs")
    all_starts = model.starts(settings)
    need(hashlib.sha256(json.dumps(all_starts, separators=(",", ":")).encode()).hexdigest() == settings["panels_sha256"],
         "independent nominal analysis did not reproduce the source-free scheduled starts")
    n = settings["starts"]
    head_path, gate_path = base / "headroom.json", base / "headroom_gate.json"
    raw_head = read(head_path)
    baseline, _ = verify_paths(model, raw_head, "headroom", {**binding, **libraries}, all_starts[:n], y, None, settings)
    means = {arm: {key: float(scores.mean()) for key, scores in result.items()}
             for arm, result in endpoints(baseline, settings).items()}
    check(means, raw_head["baseline_regret"], "exact baseline mean")
    same = [key for key in settings["headroom_endpoints"] if min(value[key] for value in means.values()) >= settings["headroom_margin"]]
    gate = {**binding, "headroom_sha256": sha(head_path), "baseline_regret": means, "qualifying_endpoints": same, "continues": bool(same)}
    check(gate, read(gate_path), "independently verified baseline headroom gate")
    audit = {**gate, "headroom_gate_sha256": sha(gate_path),
             "geometry_clearance_sha256": sha(base / "geometry_clearance.json"), "verified_headroom_paths": n*2}
    if args.mode == "campaign":
        need(bool(same), "failed baseline gate, phase labels stay unopened")
        with np.load(input_geometry, allow_pickle=False) as stage, np.load(source, allow_pickle=False) as tape:
            geom, labels = stage["relaxed"], tape["structure"]
        resolved = (geom.min(axis=1) == 0) & (geom.max(axis=1) == 1)
        observed = geom[np.arange(len(geom)), np.argmin(source_energy, axis=1)]
        oracle = np.where(resolved & (source_energy[:,0] != source_energy[:,1]), observed, -1)
        need(np.array_equal(oracle, labels), "paid label is not the exact winner’s certified relaxed geometry")
        path = base / "campaign.json"
        raw = read(path)
        full_binding = {**binding, **libraries, "headroom_sha256": sha(head_path), "headroom_gate_sha256": sha(gate_path)}
        result, traces = verify_paths(model, raw, "campaign", full_binding, all_starts[n:], y, labels, settings)
        checked = independently_assess(result, traces, settings, same, model.cap)
        official = read(base / "assessment.json")
        check(checked, {key: official[key] for key in checked}, "independent replication outcomes")
        audit.update(campaign_sha256=sha(path), verified_campaign_paths=n*5, same_history_checks=sum(map(len,traces)), **checked)
    output = base / f"independent_{args.mode}_audit.json"
    output.write_text(json.dumps(audit, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(output.name)


if __name__ == "__main__":
    main()
