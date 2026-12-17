"""Independently reconstruct E138 donor weighting, acquisition, and regret."""

import argparse
import importlib.util
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.distance import cdist, pdist


ARMS = ("recipe_ei", "property_transfer", "structure_transfer", "rotated_transfer")
ENDS = ("early", "final")


def load_earlier(path):
    """Reuse the independently checked E137 dense GP and nominal parsing."""
    path = path.resolve()
    sys.path.append(str(path.parent))
    spec = importlib.util.spec_from_file_location("reviewed_e137_audit", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def public_role_geometry(x, f, columns):
    _, first = np.unique(f, return_index=True)
    chosen = x[:, columns]
    roles = chosen[first]
    if not np.array_equal(chosen, roles[f]):
        raise ValueError("metal-role coordinates vary within a family")
    pair_distances = pdist(roles)
    return cdist(roles, roles), float(np.median(pair_distances[pair_distances > 1e-8]))


def donor_pairs(model, tape, paid_reward, scale, radius_step):
    groups = model.family[tape]
    items = []
    for family in np.unique(groups):
        records = np.flatnonzero(groups == family)
        al = records[model.anchor[tape[records]]]
        alternatives = records[~model.anchor[tape[records]]]
        if not len(al) or not len(alternatives):
            continue
        positions = [al[0], alternatives[0]]
        anchor, other = tape[positions]
        direction = model.radius_direction[other] / radius_step
        if direction == 0:
            continue
        outside = groups != family
        mu, _, w, center, sd, _ = model.predict(tape[outside], paid_reward[outside], tape[positions])
        baseline = center + sd * (w @ mu)
        deviation = np.diff(paid_reward[positions] - baseline)[0] / scale
        items.append((int(family), int(anchor), int(other), float(direction), float(deviation)))
    return items


def reliability_map(model, donors, tape, paid_bonds, spec):
    paid_log = {site: np.log(value / (model.ideal_al[site] + model.radius_direction[site]))
                for site, value in zip(tape, paid_bonds)}
    reliability = {}
    for family, anchor, sibling, direction, _ in donors:
        distance = abs(paid_log[sibling] - paid_log[anchor])
        scale = spec["bond_log_scale"] * max(abs(direction), spec["step_floor"])
        fraction = (1.0 + (distance / scale)**2)**-1
        reliability[family] = float(spec["reliability_floor"] + (1 - spec["reliability_floor"]) * fraction)
    return reliability


def rotated_reliability(model, tape, donors, reliability):
    anchors = {row[1] for row in donors}
    pairs = [(int(tape[i]), int(tape[i + 2])) for i in (0, 4, 8)]
    allowed = [(np.round(model.distance[a, b], 12), a, b) for a, b in combinations(sorted(anchors), 2)
               if a not in tape[:12] and b not in tape[:12] and any(model.role_overlap(a, b))]
    used = set()
    for _, a, b in sorted(allowed):
        if a not in used and b not in used:
            used.update((a, b))
            pairs.append((a, b))
    permuted = dict(reliability)
    report = []
    for a, b in pairs:
        f_a, f_b = model.family[a], model.family[b]
        if f_a not in reliability or f_b not in reliability:
            continue
        permuted[f_a], permuted[f_b] = reliability[f_b], reliability[f_a]
        first, second = model.role_overlap(a, b)
        report.append({"sites": [a, b], "shares_m1": first, "shares_m2": second,
                       "modifier_change": abs(reliability[f_a] - reliability[f_b])})
    return permuted, report


def transfer_tilt(model, role_distance, role_scale, query, donors, reliability, spec):
    if not donors:
        return np.zeros(len(query)), np.zeros(len(query), dtype=bool)
    f_query = model.family[query]
    f_donor, _, _, steps, residuals = np.asarray(donors).T
    f_donor = f_donor.astype(int)
    direction = model.radius_direction[query] / spec["radius_scale_angstrom"]
    role = role_distance[np.ix_(f_query, f_donor)] / (role_scale * spec["metal_length_multiplier"])
    a_delta = (direction[:, None] - steps) / spec["step_length"]
    other = f_query[:, None] != f_donor
    nominal_weights = np.exp(-0.5 * role**2) * np.exp(-0.5 * a_delta**2) * other
    adjusted = nominal_weights * np.asarray([reliability[i] for i in f_donor])
    nominal = nominal_weights.sum(axis=1)
    mass = adjusted.sum(axis=1)
    weights = adjusted * np.divide(nominal, mass, out=np.zeros_like(mass), where=mass > 0)[:, None]
    if not np.allclose(weights.sum(axis=1), nominal, atol=1e-13, rtol=0):
        raise ValueError("independent transfer weights fail mass conservation")
    eligible = (direction != 0) & (other.sum(axis=1) >= spec["min_donors"]) & (mass > 0)
    proposed = direction * (weights @ (steps * residuals)) / (spec["ridge_penalty"] + weights @ steps**2)
    return np.where(eligible, np.clip(proposed, -spec["shift_clip"], spec["shift_clip"]), 0.0), eligible


def choice(previous, model, metal, arm, tape, observed, paid_bonds, settings, diagnose):
    queries = np.setdiff1d(np.arange(len(model.family)), tape)
    base = model.predict(tape, observed, queries)
    ei = previous.expected_improvement
    unmodified = ei(base)
    if arm == ARMS[0]:
        return queries, unmodified, None
    spec = settings["contrast"]
    donors = donor_pairs(model, tape, observed, base[4], spec["radius_scale_angstrom"])
    neutral = {row[0]: 1.0 for row in donors}
    if arm == ARMS[1]:
        offset, _ = transfer_tilt(model, *metal, queries, donors, neutral, spec)
        return queries, ei(base, offset), None
    intact = reliability_map(model, donors, tape, paid_bonds, spec)
    rotated, swaps = rotated_reliability(model, tape, donors, intact)
    ratings = intact if arm == ARMS[2] else rotated
    offset, eligible = transfer_tilt(model, *metal, queries, donors, ratings, spec)
    scores = ei(base, offset)
    if arm != ARMS[2] or not diagnose:
        return queries, scores, None
    wrong, _ = transfer_tilt(model, *metal, queries, donors, rotated, spec)
    property_only, _ = transfer_tilt(model, *metal, queries, donors, neutral, spec)
    top_eight = np.lexsort((queries, -unmodified))[:8]
    anchor = tape[model.anchor[tape]]
    no_paid_anchor = ~np.isin(model.family[queries], model.family[anchor])
    best = int(np.argmax(scores))
    by_direction = {}
    for label, sign in (("smaller", -1), ("larger", 1)):
        distribution = [intact[group] for group, _, _, delta, _ in donors if np.sign(delta) == sign]
        by_direction[label] = {"donors": len(distribution), "mean": float(np.mean(distribution)) if distribution else None}
    detail = {"count": len(tape), "paid": tape.tolist(), "paid_al_anchors": len(anchor), "donor_pairs": len(donors),
              "eligible_candidates": int(eligible.sum()), "donor_reliability_span": float(np.ptp(list(intact.values()))),
              "reliability_by_direction": by_direction, "eligible_in_recipe_top_eight": int(eligible[top_eight].sum()),
              "eligible_selected": bool(eligible[best]), "eligible_without_paid_al": int((eligible & no_paid_anchor).sum()),
              "selected_without_paid_al": bool(no_paid_anchor[best]), "intact_site": int(queries[best]),
              "rotated_site": int(queries[np.argmax(ei(base, wrong))]), "recipe_site": int(queries[np.argmax(unmodified)]),
              "property_site": int(queries[np.argmax(ei(base, property_only))]), "swaps": swaps,
              "mean_absolute_offset_change": float(np.abs(offset[top_eight] - wrong[top_eight]).mean()),
              "mean_absolute_offset_change_all_eligible": float(np.abs(offset[eligible] - wrong[eligible]).mean())
              if eligible.any() else 0.0}
    return queries, scores, detail


def reconstruct(previous, model, metal, mode, trials, y, bond, initial_paths, settings, bindings):
    check, require = previous.check, previous.require
    require(all(trials[key] == value for key, value in bindings.items()), f"{mode} raw frozen binding changed")
    require(trials["mode"] == mode and trials["development_rows"] == len(y) and trials["optimum"] == y.max(),
            f"{mode} evaluator differs")
    records = trials["trials"]
    check(initial_paths, [row["paid"] for row in records], "initial schedule membership")
    arms = ARMS[:2] if mode == "headroom" else ARMS
    first, last = settings["counts"]["start"], settings["counts"]["total"]
    curves, same_history, near_ties = {arm: [] for arm in arms}, [], []
    for serial, record in enumerate(records, 1):
        require(set(record["arms"]) == set(arms), f"{mode} exact policy set")
        if mode == "headroom":
            require(bond is None and "pairing" not in record, "bond field leaked into headroom")
        for arm, observed in record["arms"].items():
            sites = observed["sites"]
            name = f"{mode} start {serial} policy {arm}"
            require(sites[:first] == record["paid"] and len(sites) == len(set(sites)) == last
                    and all(type(s) is int and 0 <= s < len(y) for s in sites), f"invalid paid tape {name}")
            actual = y[sites]
            regret = y.max() - np.maximum.accumulate(actual)
            require(np.array_equal(actual, observed["assays"]) and np.array_equal(regret, observed["regret"]),
                    f"assay rows or regret differ in {name}")
            curves[arm].append(regret)
            comparator = iter(record["pairing"]) if arm == ARMS[2] else iter(())
            for count in range(first, last):
                before = np.asarray(sites[:count])
                markers = bond[before] if arm in ARMS[2:] else None
                query, scores, trace = choice(previous, model, metal, arm, before, y[before], markers, settings, True)
                reconstructed = int(query[np.argmax(scores)])
                chosen = sites[count]
                if reconstructed != chosen:
                    left, right = np.searchsorted(query, [reconstructed, chosen])
                    gap = float(scores[left] - scores[right])
                    require(abs(gap) <= 5e-13,
                            f"{name} count {count + 1} chose {reconstructed} != {chosen}; EI gap {gap}")
                    near_ties.append({"start": serial, "arm": arm, "count": count + 1, "gap": gap})
                if trace is not None:
                    check(trace, next(comparator), f"{name} decision {count + 1}")
                    same_history.append({"start": serial, **trace})
            require(next(comparator, None) is None, f"extra same-history records in {name}")
    return {arm: np.asarray(data) for arm, data in curves.items()}, same_history, near_ties


def pairing_summary(rows, settings):
    spec = settings["pairing_adequacy"]
    qualifying = []
    for record in rows:
        enough_swaps = sum(s["modifier_change"] >= spec["min_modifier_change"] for s in record["swaps"])
        if enough_swaps >= spec["min_swaps"] and (record["mean_absolute_offset_change"]
                >= spec["min_mean_absolute_offset_change"] or record["intact_site"] != record["rotated_site"]):
            qualifying.append((record["start"], record["count"]))
    membership = set(qualifying)
    per_start = [sum(start == index for start, _ in qualifying) for index in range(1, settings["starts"] + 1)]
    good = sum(steps >= spec["min_active_steps_per_start"] for steps in per_start)
    lo, hi = settings["counts"]["early"]
    early = [row for row in rows if lo <= row["count"] + 1 <= hi]

    def count(window):
        directions = {}
        for name in ("smaller", "larger"):
            values = [r["reliability_by_direction"][name] for r in window if r["reliability_by_direction"][name]["donors"]]
            total = sum(r["donors"] for r in values)
            reliability = sum(r["donors"] * r["mean"] for r in values) / total if total else None
            directions[name] = {"donor_observations": total, "mean_reliability": reliability}
        return {"opportunities": len(window),
                "qualifying_opportunities": sum((r["start"], r["count"]) in membership for r in window),
                "mean_eligible_candidates": float(np.mean([r["eligible_candidates"] for r in window])),
                "mean_eligible_in_recipe_top_eight": float(np.mean([r["eligible_in_recipe_top_eight"] for r in window])),
                "choices_eligible": sum(r["eligible_selected"] for r in window),
                "mean_eligible_without_paid_al": float(np.mean([r["eligible_without_paid_al"] for r in window])),
                "choices_without_paid_al": sum(r["selected_without_paid_al"] for r in window),
                "eligible_choices_without_paid_al": sum(r["eligible_selected"] and r["selected_without_paid_al"] for r in window),
                "mean_donor_reliability_span": float(np.mean([r["donor_reliability_span"] for r in window])),
                "reliability_by_direction": directions,
                "mean_top_eight_offset_change": float(np.mean([r["mean_absolute_offset_change"] for r in window])),
                "mean_all_eligible_offset_change": float(np.mean([r["mean_absolute_offset_change_all_eligible"] for r in window])),
                "changes_vs_recipe": sum(r["intact_site"] != r["recipe_site"] for r in window),
                "changes_vs_property": sum(r["intact_site"] != r["property_site"] for r in window),
                "changes_vs_rotation": sum(r["intact_site"] != r["rotated_site"] for r in window)}

    return {"all": count(rows), "early": count(early), "qualifying_steps_per_start": per_start,
            "qualifying_starts": good, "adequate": good >= spec["min_active_starts"]}


def paired_stats(values, settings):
    spec = settings["inference"]
    n = len(values[ARMS[2]])
    draws = np.random.default_rng(spec["bootstrap_seed"]).integers(n, size=(spec["bootstrap_draws"], n))
    tail = spec["familywise_alpha"] / 12
    output = {}
    for arm in (ARMS[0], ARMS[1], ARMS[3]):
        gain = values[arm] - values[ARMS[2]]
        lower, upper = np.quantile(gain[draws].mean(axis=1), (tail, 1 - tail), axis=0)
        output[arm] = {tag: {"mean_gain": float(gain[:, i].mean()), "lower": float(lower[i]), "upper": float(upper[i]),
                             "wins": int((gain[:, i] > 0).sum()), "ties": int((gain[:, i] == 0).sum()),
                             "losses": int((gain[:, i] < 0).sum())}
                       for i, tag in enumerate(ENDS)}
    return output


def efficacy_decisions(contrasts, adequate, settings):
    spec = settings["inference"]
    outcomes = {}
    for endpoint, partner in zip(ENDS, ENDS[::-1]):
        condition = {"registered_practical_gain_endpoint": endpoint in settings["headroom_endpoints"],
                     "practical_gain_against_both_recipe_arms": min(contrasts[a][endpoint]["mean_gain"] for a in ARMS[:2])
                     >= spec["practical_gain_mev_atom"],
                     "positive_adjusted_bounds_against_all_comparators": min(contrasts[a][endpoint]["lower"] for a in contrasts) > 0,
                     "companion_noninferiority_against_both_recipe_arms": min(contrasts[a][partner]["lower"] for a in ARMS[:2])
                     > -spec["companion_harm_margin_mev_atom"], "rotation_adequate": adequate}
        outcomes[endpoint] = {**condition, "supports_practical_gain": all(condition.values())}
    return outcomes


def source_bond_check(previous, payload, keys, ids, bond):
    published = previous.target_rows(payload, set(ids), "r_MA")
    previous.require(len(published) == len(ids) and np.array_equal(bond, [published[key] for key in ids])
                     and np.isfinite(bond).all() and (bond > 0).all(), "published r_MA rows or units differ")
    from qualify import object_fields, value_end, value_start

    structure = next(lo for name, lo, _ in object_fields(payload, value_start(payload, 0)) if name == "structure")
    expected = {row_id: (key[0], key[2]) for row_id, key in zip(ids, keys)}
    checked = set()
    for row_id, lo, _ in object_fields(payload, structure):
        if row_id not in expected:
            continue
        sites = next(start for field, start, _ in object_fields(payload, lo) if field == "sites")
        cursor, species = value_start(payload, sites + 1), []
        for i in range(7):
            end = value_end(payload, cursor)
            if i in (3, 6):
                left, right = next((a, b) for label, a, b in object_fields(payload, cursor) if label == "species")
                site = json.loads(payload[left:right])
                previous.require(len(site) == 1 and site[0]["occu"] == 1, "bond site occupancy")
                species.append(site[0]["element"])
            cursor = value_start(payload, value_start(payload, end) + 1)
        previous.require(tuple(species) == expected[row_id] and row_id not in checked, "source bond roles differ")
        checked.add(row_id)
    previous.require(checked == set(ids), "incomplete exact source role validation")


def campaign_audit(previous, model, metal, base, inputs, known, spec, starts, ids, keys, reward, raw_source,
                   baseline, passes):
    require, read, pin, check = previous.require, previous.read, previous.hash_file, previous.check
    require(bool(passes), "early gate failed; reserved bond array stays unopened")
    raw_path = base / "campaign.json"
    raw = read(raw_path)
    require(raw["headroom_gate_sha256"] == baseline["headroom_gate_sha256"]
            and raw["headroom_sha256"] == baseline["headroom_sha256"], "reserved path references a stale gate")
    with np.load(inputs, allow_pickle=False) as bank:
        bonds = bank["bond_ma"]
    source_bond_check(previous, raw_source, keys, ids, bonds)
    curves, history, ties = reconstruct(previous, model, metal, "campaign", raw, reward, bonds, starts, spec, known)
    vals = previous.endpoints(curves, spec)
    regret, gains, pairing = previous.mean_regret(vals), paired_stats(vals, spec), pairing_summary(history, spec)
    decisions = efficacy_decisions(gains, pairing["adequate"], spec)
    official = read(base / "summary.json")
    check(regret, official["campaign_endpoint_regret"], "all four reserved endpoint means")
    check(gains, official["adjusted_paired_gains"], "six simultaneous intervals")
    check(pairing, official["rotation"], "paired structural attribution summary")
    check(decisions, official["decision"], "practical-early efficacy criteria and terminal guardrail")
    low, high = spec["counts"]["early"]
    early = [r for r in history if low <= r["count"] + 1 <= high]

    def realization(rows):
        direction = {}
        for sign in ("smaller", "larger"):
            combine = [r["reliability_by_direction"][sign] for r in rows if r["reliability_by_direction"][sign]["donors"]]
            direction[sign] = float(np.average([item["mean"] for item in combine], weights=[item["donors"] for item in combine]))
        return {"mean_top_eight_offset_difference": float(np.mean([r["mean_absolute_offset_change"] for r in rows])),
                "means_of_reliabilities_by_direction": direction,
                    "donor_count_range": [min(r["donor_pairs"] for r in rows), max(r["donor_pairs"] for r in rows)],
                "choices_changed_vs_neutral_without_paid_Al_at_chosen_family":
                sum(r["selected_without_paid_al"] and r["intact_site"] != r["property_site"] for r in rows)}

    return {"campaign_sha256": pin(raw_path), "campaign_paths": len(starts)*len(ARMS), "campaign_numerical_ties": ties,
            "same_history_checks": len(history), "endpoint_regret": regret, "adjusted_paired_gains": gains,
            "rotation": pairing, "decision": decisions, "realized_response": {"early": realization(early), "all": realization(history)}}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("base", type=Path)
    cli.add_argument("mode", choices=("headroom", "campaign"))
    cli.add_argument("--source", type=Path, required=True)
    cli.add_argument("--prior-audit", type=Path, required=True)
    args = cli.parse_args()
    previous = load_earlier(args.prior_audit)
    base = args.base
    read, pin, require, check = previous.read, previous.hash_file, previous.require, previous.check
    reg_path, inputs = base / "registration.json", base / "development.npz"
    spec = read(reg_path)
    known = {"experiment": 138, "registration_sha256": pin(reg_path),
             "dataset_sha256": pin(inputs), "worker_sha256": pin(base / "worker.py")}
    require(known["worker_sha256"] == spec["frozen_worker_sha256"] and spec["experiment"] == 138,
            "exact E138 worker binding differs")
    locked = {"nominal_metadata_sha256": "source_nominal_receipt.json", "nominal_roster_file_sha256": "nominal_roster.json",
              "nominal_inputs_sha256": "nominal.npz", "nominal_input_receipt_sha256": "nominal_input_receipt.json",
              "nominal_support_receipt_sha256": "nominal_support_receipt.json",
              "e137_nominal_support_receipt_sha256": "e137_nominal_support_receipt.json",
              "geometry_preflight_sha256": "geometry_preflight.json", "preflight_sha256": "preflight.json"}
    for tag, name in locked.items():
        require(pin(base / name) == spec[tag], f"registered public hash changed {name}")
    require(pin(args.source) == spec["source_sha256"], "immutable publisher source changed")
    receipt = read(base / "input_receipt.json")
    require(receipt["registration_sha256"] == known["registration_sha256"]
            and receipt["development_sha256"] == known["dataset_sha256"] and receipt["source_sha256"] == spec["source_sha256"]
            and receipt["plan_review_sha256"] == pin(base / "PLAN_REVIEW.md"), "prepared receipt binding differs")
    keys, x, radii, al_radius, provenance = previous.nominal_inputs(base)
    model = previous.IndependentFit(keys, x, radii, al_radius, provenance)
    metal = public_role_geometry(x, model.family, spec["contrast"]["metal_feature_columns"])
    n = spec["starts"]
    starts, _, _ = previous.geometry_schedule(keys, model.distance, radii, al_radius, spec["seed"], n)
    support = read(base / "e137_nominal_support_receipt.json")
    check(starts, support["initial_schedule"], "independently reconstructed inherited starts")
    require(support["geometry_schedule_sha256"] == spec["panels_sha256"], "inherited start schedule hash")
    ids = [row["id"] for row in read(base / "nominal_roster.json")]
    with np.load(inputs, allow_pickle=False) as bank:
        reward = bank["y"]
        require(np.array_equal(bank["x"], x) and np.array_equal(bank["source_ids"], ids)
                and np.array_equal(bank["family"], model.family), "prepared composition arrays changed")
    raw_source = args.source.read_bytes()
    original = previous.target_rows(raw_source, set(ids), "formation_energy_per_atom")
    require(len(original) == len(ids) and np.array_equal(reward, [-1000.0 * original[i] for i in ids]),
            "formation energy source join or units differ")
    head_path, gate_path = base / "headroom.json", base / "headroom_gate.json"
    head = read(head_path)
    endpoints, mean_regret = previous.endpoints, previous.mean_regret
    curves, _, head_ties = reconstruct(previous, model, metal, "headroom", head, reward, None, starts[:n], spec, known)
    baseline = mean_regret(endpoints(curves, spec))
    check(baseline, head["baseline_regret"], "exact baseline endpoints")
    passes = [e for e in spec["headroom_endpoints"] if min(a[e] for a in baseline.values()) >= spec["headroom_margin"]]
    gate = {**known, "headroom_sha256": pin(head_path), "continues": bool(passes),
            "qualifying_endpoints": passes, "baseline_regret": baseline}
    check(gate, read(gate_path), "independent baseline gate")
    audit = {**gate, "headroom_gate_sha256": pin(gate_path), "headroom_paths": n*len(ARMS[:2]),
             "headroom_numerical_ties": head_ties, "median_nominal_metal_distance": metal[1]}
    if args.mode == "campaign":
        audit.update(campaign_audit(previous, model, metal, base, inputs, known, spec, starts[n:],
                                    ids, keys, reward, raw_source, audit, passes))
    output = base / f"independent_{args.mode}_audit.json"
    output.write_text(json.dumps(audit, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(output.name)


if __name__ == "__main__":
    main()
