"""Reconstruct E136 paid-history decisions and confirm the returned estimands."""

import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from scipy.spatial.distance import cdist, pdist
from scipy.special import ndtr


ARMS = ("global_ei", "recipe_local", "structure_local", "rotated_local")
INTACT = "structure_local"
ENDPOINTS = ("early", "final")


def require(ok, text):
    if not ok:
        raise ValueError(text)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def nominal_geometry(base, settings):
    path = base / "nominal_roster.json"
    require(digest(path) == settings["nominal_roster_file_sha256"], "nominal roster checksum")
    rows = read(path)
    keys, scaled_inputs = [], []
    for row in rows:
        rec = row["data"]
        a = sorted(rec["elements"][f"A{i}"] for i in (1, 2))
        b = sorted(rec["elements"][f"B{i}"] for i in (1, 2))
        se_site = next(site for site in ("B1", "B2") if rec["elements"][site] == "Se")
        require(len(set(a + b)) == 4 and rec["oxidation"][se_site]["value"] == 4, "mixed-site cohort definition")
        keys.append((a + b, row["id"]))
        scaled_inputs.append([rec["tolerance"][name]["value"] for name in ("t", "tau")])
    key_text = json.dumps(keys, separators=(",", ":")).encode()
    require(hashlib.sha256(key_text).hexdigest() == settings["nominal_roster_sha256"], "canonical recipe-ID hash")
    a_names = sorted({element for key, _ in keys for element in key[:2]})
    b_names = sorted({element for key, _ in keys for element in key[2:]})
    nominal = np.zeros((len(rows), len(a_names) + len(b_names)))
    for index, (key, _) in enumerate(keys):
        for element in key[:2]:
            nominal[index, a_names.index(element)] = 0.5
        for element in key[2:]:
            nominal[index, len(a_names) + b_names.index(element)] = 0.5
    continuous = np.asarray(scaled_inputs, dtype=float)
    continuous = 0.5 * (continuous - continuous.mean(axis=0)) / continuous.std(axis=0)
    return np.column_stack((nominal, continuous)), [key[1] for key in keys]


def start_sets(distance, settings):
    rng = np.random.default_rng(settings["seed"])
    paths, sets = [], set()
    initial, total = settings["counts"]["start"], settings["counts"]["total"]
    for _ in range(10_000):
        start = rng.choice(len(distance), size=2, replace=False).tolist()
        while len(start) < total:
            worst_case_gap = np.min(distance[start], axis=0)
            worst_case_gap[start] = -np.inf
            start.append(int(worst_case_gap.round(12).argmax()))
        frozen = frozenset(start[:initial])
        if frozen in sets:
            continue
        sets.add(frozen)
        paths.append(start)
        if len(paths) == 2 * settings["starts"]:
            raw = json.dumps(paths, separators=(",", ":")).encode()
            require(hashlib.sha256(raw).hexdigest() == settings["geometry_schedule_sha256"],
                    "geometry-only schedule hash")
            return [row[:initial] for row in paths]
    raise ValueError("Could not reproduce adequate distinct geometry-only starting sets")


def expected_gain(distance, scale, paid, assays, candidate_ids):
    vals = (assays - assays.mean()) / max(assays.std(), 1e-9)
    kernel_distance = distance[np.ix_(paid, paid)]
    candidate_distance = distance[np.ix_(paid, candidate_ids)]
    improvements, log_evidence = [], []
    for multiplier in (0.5, 1.5):
        length = multiplier * scale / np.sqrt(5.0)
        train = kernel_distance / length
        query = candidate_distance / length
        covariance = (1 + train + train * train / 3) * np.exp(-train)
        covariance.flat[::len(paid) + 1] += 0.1
        cross = (1 + query + query * query / 3) * np.exp(-query)
        solved = np.linalg.solve(covariance, np.column_stack((vals, cross)))
        gain = cross.T @ solved[:, 0] - np.max(vals)
        sd = np.sqrt(np.maximum(1.0 - np.einsum("nk,nk->k", cross, solved[:, 1:]), 1e-12))
        ratio = gain / sd
        improvements.append(gain * ndtr(ratio) + sd * np.exp(-0.5 * ratio**2) / np.sqrt(2.0 * np.pi))
        sign, log_determinant = np.linalg.slogdet(covariance)
        require(sign > 0, "invalid independent GP covariance determinant")
        log_evidence.append(-0.5 * (log_determinant + vals @ solved[:, 0]))
    evidence = np.asarray(log_evidence)
    mass = np.exp(evidence - evidence.max())
    return (mass / mass.sum()) @ np.asarray(improvements)


def shortlist_with_labels(distance, scale, paid, picks, states, incumbent, config):
    is_incumbent_state = states == states[paid.tolist().index(incumbent)]
    others = is_incumbent_state[paid != incumbent]
    if min(others.sum(), (~others).sum()) < config["min_count"]:
        return picks[:, 0], np.full(picks.shape, is_incumbent_state.mean()), False
    h = config["bandwidth_multiplier"] * scale
    scores = []
    for recipe in picks.ravel():
        rounded = np.round(distance[recipe, paid], 12)
        nearest = sorted(range(len(paid)), key=lambda i: (rounded[i], paid[i]))
        nearest = np.asarray(nearest[:config["neighbors"]])
        w = np.exp(-distance[recipe, paid[nearest]]**2 / (2 * h**2))
        eta = config["prevalence_pseudocount"]
        scores.append(((w * is_incumbent_state[nearest]).sum() + eta * is_incumbent_state.mean()) / (w.sum() + eta))
    p = np.asarray(scores).reshape(picks.shape)
    active = bool(np.ptp(p) >= config["min_probability_spread"])
    shortlist = picks[np.arange(len(picks)), (active & (p[:, 1] > p[:, 0])).astype(int)]
    return shortlist, p, active


def local_geometry(distance, anchor, candidates, offset, settings):
    window = 2 * settings["allocation"]["pairs_per_stratum"]
    stratum = (offset // 2 - 1) % settings["allocation"]["strata"]
    order = np.lexsort((candidates, np.round(distance[anchor, candidates], 12)))
    pairs = candidates[order[stratum * window:(stratum + 1) * window]].reshape((-1, 2))
    return stratum, pairs


def best(candidates, scores, shortlist):
    relevant = scores[np.searchsorted(candidates, shortlist)]
    return int(shortlist[np.lexsort((shortlist, -relevant))[0]])


def matching_geometry(x, distance):
    sublattice = x[:, :-2] > 0
    variable = sublattice.any(axis=0) & ~sublattice.all(axis=0)
    indicator = sublattice[:, variable].astype(float)
    overlap = indicator @ indicator.T > 0
    np.fill_diagonal(overlap, False)
    undirected = overlap & np.triu(np.ones_like(overlap, dtype=bool), k=1)
    cap = float(np.percentile(distance[undirected], 90.0))
    eligible = overlap & (distance <= cap)
    info = {"distance_cap": cap, "shared_pairs": int(np.count_nonzero(undirected)),
            "admissible_pairs": int(np.count_nonzero(eligible) // 2),
            "variable_nominal_dimensions": int(variable.sum())}
    return eligible, info


def swap_labels(distance, control, paid, states, anchor):
    eligible, _ = control
    left = np.flatnonzero(~states & (paid != anchor))
    right = np.flatnonzero(states & (paid != anchor))
    requested = min(len(left), len(right))
    rotated = states.copy()
    pairs = []
    if requested:
        edge = eligible[np.ix_(paid[left], paid[right])]
        costs = distance[np.ix_(paid[left], paid[right])]
        rounded = np.round(costs, 12)
        max_pair = float(rounded[edge].max()) if np.any(edge) else 0.0
        unmatched = 1 + requested * max(1.0, max_pair)
        real = np.where(edge, rounded, 2 * unmatched)
        assigned_left, assigned_right = linear_sum_assignment(
            np.concatenate((real, np.full((len(left), len(left)), unmatched)), axis=1)
        )
        for i, j in zip(assigned_left, assigned_right):
            if j < len(right) and edge[i, j]:
                one, other = int(left[i]), int(right[j])
                rotated[one], rotated[other] = states[other], states[one]
                pairs.append([int(paid[one]), int(paid[other])])
        maximal_cardinality = np.count_nonzero(maximum_bipartite_matching(csr_matrix(edge)) >= 0)
        require(len(pairs) == maximal_cardinality, "matched control did not maximize the number of opposite-state swaps")
    traveled = [distance[one, other] for one, other in pairs]
    data = {"pairs": pairs, "matched_pair_count": len(pairs), "maximum_opposite_pair_count": requested,
            "attainable_fraction": len(pairs) / requested if requested else 0.0,
            "mean_distance": float(np.mean(traveled)) if traveled else 0.0,
            "max_distance": float(np.max(traveled)) if traveled else 0.0}
    return rotated, data


def structural_choice(arm, control, distance, scale, raw_paid, paid, anchor, stratum, pairs, states, candidates,
                      scores, settings, recorded):
    allocation = settings["allocation"]
    shifted, detail = swap_labels(distance, control, paid, states, anchor)
    rotated, p_shifted, moved_active = shortlist_with_labels(distance, scale, paid, pairs, shifted, anchor, allocation)
    if arm == ARMS[3]:
        return rotated, None
    intact, p_intact, active = shortlist_with_labels(distance, scale, paid, pairs, states, anchor, allocation)
    intact_choice = best(candidates, scores, intact)
    shifted_choice = best(candidates, scores, rotated)
    recipe_choice = best(candidates, scores, pairs[:, 0])
    expected = {"count": len(paid), "anchor": anchor, "paid": raw_paid, "stratum": stratum,
                "pairs": pairs.tolist(), "shortlists": {"recipe": pairs[:, 0].tolist(), "intact": intact.tolist(),
                                                          "rotated": rotated.tolist()},
                "choice": {"recipe": recipe_choice, "intact": intact_choice, "rotated": shifted_choice},
                "active": {"intact": active, "rotated": moved_active},
                "label_moved_fraction": float(np.mean(shifted[paid != anchor] != states[paid != anchor])),
                "mean_probability_shift": float(np.mean(np.abs(p_intact - p_shifted))),
                "choice_changed": intact_choice != shifted_choice, "swap": detail}
    compare(expected, recorded, "same-history shortlist, allocation and matched swap")
    return intact, expected


def endpoints(curves, settings):
    left, right = settings["counts"]["early"]
    return {arm: np.column_stack((matrix[:, left - 1:right].mean(axis=1), matrix[:, -1]))
            for arm, matrix in curves.items()}


def summarize(values):
    return {arm: dict(zip(ENDPOINTS, by_start.mean(axis=0).tolist())) for arm, by_start in values.items()}


def paired_intervals(values, settings):
    spec = settings["inference"]
    starts = len(values[INTACT])
    g = np.random.default_rng(spec["bootstrap_seed"])
    draws = g.integers(starts, size=(spec["bootstrap_draws"], starts))
    tail = spec["familywise_alpha"] / 12
    report = {}
    for arm in (ARMS[0], ARMS[1], ARMS[3]):
        gains = values[arm] - values[INTACT]
        lower, upper = np.quantile(gains[draws].mean(axis=1), [tail, 1 - tail], axis=0)
        report[arm] = {name: {"mean_gain": float(gains[:, i].mean()), "lower": float(lower[i]),
                              "upper": float(upper[i]), "wins": int((gains[:, i] > 0).sum()),
                              "ties": int((gains[:, i] == 0).sum()), "losses": int((gains[:, i] < 0).sum())}
                       for i, name in enumerate(ENDPOINTS)}
    return report


def audit_diagnostics(rows, settings, published):
    expected = settings["starts"] * ((settings["counts"]["total"] - settings["counts"]["start"]) // 2)
    require(len(rows) == expected, "incomplete same-history diagnostics")
    first = settings["counts"]["start"] + 2
    lo, hi = settings["counts"]["early"]
    threshold = settings["pairing_adequacy"]
    qualifying = [r for r in rows
                  if r["swap"]["matched_pair_count"] >= threshold["min_matched_pairs"]
                  and r["swap"]["attainable_fraction"] >= threshold["min_attainable_fraction"]
                  and r["mean_probability_shift"] >= threshold["min_probability_shift"]]
    qualify_ids = {(r["start"], r["count"]) for r in qualifying}
    by_start = np.bincount([r["start"] for r in qualifying], minlength=settings["starts"] + 1)[1:]
    qualified_starts = int((by_start >= threshold["min_active_steps_per_start"]).sum())
    adequacy = {"qualifying_slots": len(qualifying), "qualifying_starts": qualified_starts,
                "adequate": qualified_starts >= threshold["min_active_starts"],
                "qualifying_slots_per_start": by_start.tolist()}
    windows = {"first_local": [r for r in rows if r["count"] + 1 == first],
               "early": [r for r in rows if lo <= r["count"] + 1 <= hi], "all": rows}
    info = {}
    for key, window in windows.items():
        displaced = [r for r in window if r["swap"]["matched_pair_count"]]
        favored = [r for r in window if r["active"]["intact"]]
        supported = [r for r in window if min(r["retained"], r["lost"]) >= settings["allocation"]["min_count"]]
        info[key] = {
            "local_slots": len(window),
            "qualifying_slots": sum((r["start"], r["count"]) in qualify_ids for r in window),
            "intact_active_slots": len(favored),
            "rotated_active_slots": sum(r["active"]["rotated"] for r in window),
            "intact_active_starts": len({r["start"] for r in favored}),
            "slots_with_a_legal_swap": len(displaced),
            "matched_opposite_pairs": sum(r["swap"]["matched_pair_count"] for r in window),
            "intact_changes_vs_recipe": sum(r["choice"]["intact"] != r["choice"]["recipe"] for r in window),
            "intact_changes_vs_rotation": sum(r["choice_changed"] for r in window),
            "mean_probability_shift": float(np.mean([r["mean_probability_shift"] for r in window])),
            "maximum_donor_distance": max((r["swap"]["max_distance"] for r in displaced), default=0.0),
            "intact_pair_choices_changed_vs_recipe": sum(
                sum(a != b for a, b in zip(r["shortlists"]["intact"], r["shortlists"]["recipe"])) for r in window
            ),
            "intact_pair_choices_changed_vs_rotation": sum(
                sum(a != b for a, b in zip(r["shortlists"]["intact"], r["shortlists"]["rotated"])) for r in window
            ),
        }
        if key in ("early", "all"):
            activation = published["activation"][key]
            expected = {"local_slots": len(window), "count_supported_slots": len(supported),
                        "median_paid_nonincumbent_lost": float(np.median([r["lost"] for r in window])),
                        "median_paid_nonincumbent_retained": float(np.median([r["retained"] for r in window])),
                        "intact_active_slots": len(favored), "count_fallback_slots": len(window)-len(supported),
                        "spread_fallback_slots": len(supported)-len(favored),
                        "starts_with_count_support": len({r["start"] for r in supported}),
                        "starts_with_activation": len({r["start"] for r in favored}),
                        "intact_choices_differ_from_recipe": info[key]["intact_changes_vs_recipe"],
                        "intact_choices_differ_from_rotation": info[key]["intact_changes_vs_rotation"]}
            compare(expected, activation, f"{key} realized structural activation")
            info[key]["activation"] = expected
    rotation = published["rotation"]
    for name in windows:
        official = rotation if name == "all" else rotation[name]
        for key, independent in info[name].items():
            if key not in ("intact_active_starts", "activation"):
                compare(independent, official[key], f"{name} rotation diagnostic {key}")
    for key, independent in adequacy.items():
        compare(independent, rotation[key], f"rotation adequacy {key}")
    return {**info, **adequacy}


def optimizer_decision(contrasts, adeq, settings):
    spec = settings["inference"]
    recipes = (ARMS[0], ARMS[1])
    result = {}
    for endpoint, companion in zip(ENDPOINTS, ENDPOINTS[::-1]):
        joint = {
            "practical_gain_against_both_recipe_arms": min(contrasts[a][endpoint]["mean_gain"] for a in recipes)
            >= spec["practical_gain_mev_atom"],
            "positive_adjusted_bounds_against_all_comparators": min(contrasts[a][endpoint]["lower"] for a in contrasts)
            > 0,
            "companion_noninferiority_against_both_recipe_arms": min(contrasts[a][companion]["lower"] for a in recipes)
            > -spec["companion_harm_margin_mev_atom"],
            "rotation_adequate": adeq,
        }
        result[endpoint] = {**joint, "supports_practical_gain": all(joint.values())}
    return result


def compare(rebuilt, reported, topic):
    if isinstance(rebuilt, dict):
        require(rebuilt.keys() == reported.keys(), f"{topic} keys differ")
        for key, value in rebuilt.items():
            compare(value, reported[key], f"{topic} {key}")
    elif isinstance(rebuilt, (tuple, list)):
        require(len(rebuilt) == len(reported), f"{topic} length differs")
        for index, item in enumerate(rebuilt):
            compare(item, reported[index], f"{topic} [{index}]")
    elif isinstance(rebuilt, (float, np.floating)):
        require(np.isclose(rebuilt, reported, rtol=0, atol=2e-12), f"{topic}: {rebuilt} != {reported}")
    else:
        require(rebuilt == reported, f"{topic}: {rebuilt} != {reported}")


def audit_bindings(base, settings, prepared):
    bindings = {"experiment": settings["experiment"], "dataset_sha256": digest(prepared),
                "registration_sha256": digest(base / "registration.json"),
                "worker_sha256": digest(base / "worker.py")}
    source = read(base / "input_receipt.json")
    outcome_pin = base / "source_outcome_receipt.json"
    publisher = read(outcome_pin)
    support = read(base / "support_receipt.json")
    pins = {"nominal_metadata_sha256": "nominal_receipt.json", "nominal_roster_file_sha256": "nominal_roster.json",
            "support_receipt_sha256": "support_receipt.json"}
    for key, filename in pins.items():
        require(digest(base / filename) == settings[key] == source[key] == publisher[key],
                f"source binding changed {filename}")
    require(settings["experiment"] == source["experiment"] == support["experiment"] == publisher["experiment"] == 136,
            "independent E136 audit received a different experiment")
    require(settings["nominal_recipe_count"] == source["n_rows"] == support["n_rows"], "row counts differ")
    require(bindings["dataset_sha256"] == source["development_sha256"], "prepared dataset digest changed")
    require(digest(outcome_pin) == source["source_outcome_receipt_sha256"]
            and digest(base / "source_outcomes.sealed.zip") == source["source_sha256"] == publisher["source_sha256"],
            "sealed outcome-source binding changed")
    require(source["nominal_roster_sha256"] == settings["nominal_roster_sha256"] == publisher["nominal_roster_sha256"],
            "prepared source canonical nominal keys changed")
    require(source["registration_sha256"] == bindings["registration_sha256"] == publisher["registration_sha256"]
            and source["plan_review_sha256"] == digest(base / "PLAN_REVIEW.md") == publisher["plan_review_sha256"],
            "outcome bytes are bound to a different registration or plan review")
    require(support["geometry_schedule_sha256"] == settings["geometry_schedule_sha256"], "support schedule changed")
    return bindings


def verify_source_outcomes(base, public_ids, y, labels):
    source = read(base / "source_outcome_receipt.json")
    entries = {}
    with ZipFile(base / "source_outcomes.sealed.zip") as archive:
        require(archive.namelist() == [item["member"] for item in source["pages"]], "source bundle inventory")
        for page in source["pages"]:
            data = archive.read(page["member"])
            require(len(data) == page["bytes"] and hashlib.sha256(data).hexdigest() == page["sha256"],
                    f"inconsistent public response checksum {page['member']}")
            rows = json.loads(data)["data"]
            require(len(rows) == page["admitted_rows"], f"source row count mismatch {page['member']}")
            for rec in rows:
                ident = rec["id"]
                content = rec["data"]
                energy = content["dH"]["decomposition"]
                structure = content["perovskite"]
                require(ident not in entries and energy["unit"] == "eV" and structure in ("Yes", "No"),
                        "duplicate or invalid publisher outcome")
                entries[ident] = (-1000.0 * energy["value"], structure == "Yes")
    require(set(entries) == set(public_ids), "publisher outcome IDs differ from the canonical nominal roster")
    publisher = [entries[ident] for ident in public_ids]
    require(np.array_equal(y, [row[0] for row in publisher])
            and np.array_equal(labels, [row[1] for row in publisher]), "publisher energy or state join mismatch")


def audit_paths(distance, scale, control, y, marker, settings, raw, starts, stage, binding):
    arms = ARMS[:2] if stage == "headroom" else ARMS
    require(all(raw[key] == item for key, item in binding.items()), "raw replay bound to different inputs")
    require(raw["mode"] == stage and raw["development_rows"] == len(y) and raw["optimum"] == y.max(),
            "unexpected raw replay stage, evaluator size or optimum")
    trials = raw["trials"]
    compare(starts, [trial["paid"] for trial in trials], f"{stage} initialization")
    initial, total = settings["counts"]["start"], settings["counts"]["total"]
    curves = {arm: [] for arm in arms}
    numerical_ties, diagnostics = [], []
    all_rows = np.arange(len(y))
    for trial_num, trial in enumerate(trials, start=1):
        require(set(trial["arms"]) == set(arms), "wrong set of policies")
        if stage == "headroom":
            require("pairing" not in trial and marker is None, "structure in baseline-only qualification")
        for arm, result in trial["arms"].items():
            where = f"{stage} start {trial_num} policy {arm}"
            path = result["sites"]
            require(path[:initial] == trial["paid"] and len(path) == len(set(path)) == total
                    and all(type(site) is int and 0 <= site < len(y) for site in path), f"invalid {where} path")
            actual = y[path]
            require(np.array_equal(actual, result["assays"]), f"assay alignment {where}")
            regret = y.max() - np.maximum.accumulate(actual)
            require(np.array_equal(regret, result["regret"]), f"regret alignment {where}")
            curves[arm].append(regret)
            recorded = iter(trial["pairing"]) if arm == INTACT else iter(())
            for n in range(initial, total):
                paid = np.sort(path[:n])
                candidates = np.setdiff1d(all_rows, paid, assume_unique=True)
                offset = n + 1 - initial
                scores = expected_gain(distance, scale, paid, y[paid], candidates)
                shortlist = candidates
                if offset % 2 == 0 and arm != ARMS[0]:
                    anchor = int(paid[np.argmax(y[paid])])
                    stratum, pairs = local_geometry(distance, anchor, candidates, offset, settings)
                    shortlist = pairs[:, 0]
                    if arm in ARMS[2:]:
                        states = marker[paid].astype(bool)
                        shortlist, diagnostic = structural_choice(
                            arm, control, distance, scale, path[:n], paid, anchor, stratum, pairs, states,
                            candidates, scores, settings, next(recorded) if arm == INTACT else None,
                        )
                        if diagnostic is not None:
                            retained = int(states[paid != anchor].sum())
                            diagnostics.append({"start": trial_num, "retained": retained,
                                                "lost": len(paid) - 1 - retained, **diagnostic})
                predicted = best(candidates, scores, shortlist)
                actual_site = path[n]
                if predicted != actual_site:
                    require(actual_site in shortlist, f"unavailable recipe at {where} count {n + 1}")
                    values = scores[np.searchsorted(candidates, [predicted, actual_site])]
                    delta = float(values[0] - values[1])
                    require(abs(delta) <= 5e-13 and actual_site in candidates,
                            f"decision mismatch at {where} count {n + 1}: {predicted}, {actual_site}, EI gap {delta}")
                    numerical_ties.append({"stage": stage, "start": trial_num, "arm": arm, "assay": n + 1,
                                           "reference": predicted, "returned": actual_site, "ei_gap": delta})
            require(next(recorded, None) is None, f"unexpected extra pairing diagnostic at {where}")
    return {arm: np.asarray(rows) for arm, rows in curves.items()}, diagnostics, numerical_ties


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("base", type=Path)
    cli.add_argument("stage", choices=("headroom", "campaign"))
    args = cli.parse_args()
    base, stage = args.base, args.stage
    settings = read(base / "registration.json")
    prepared = base / "development.npz"
    bindings = audit_bindings(base, settings, prepared)
    x, public_ids = nominal_geometry(base, settings)
    with np.load(prepared, allow_pickle=False) as bank:
        require(np.array_equal(bank["x"], x) and bank["source_ids"].tolist() == public_ids,
                "prepared nominal geometry and source IDs disagree")
        y = bank["y"]
        require(np.array_equal(y, -1000 * bank["decomposition_ev_per_atom"]) and np.isfinite(y).all(),
                "prepared evaluator reward does not match the signed per-atom energy")
    distance = cdist(x, x)
    scale = float(np.median(pdist(x)))
    starts = start_sets(distance, settings)
    first, second = starts[:settings["starts"]], starts[settings["starts"]:]
    head_path = base / "headroom.json"
    headroom = read(head_path)
    head_curves, _, ties = audit_paths(distance, scale, None, y, None, settings, headroom, first, "headroom", bindings)
    means = summarize(endpoints(head_curves, settings))
    compare(means, headroom["baseline_regret"], "raw baseline endpoint means")
    margin = settings["headroom_margin"]
    limits = margin if isinstance(margin, dict) else dict.fromkeys(ENDPOINTS, margin)
    qualifies = [key for key in ENDPOINTS if min(arm[key] for arm in means.values()) >= limits[key]]
    gate_path = base / "headroom_gate.json"
    gate = read(gate_path)
    core = {**bindings, "headroom_sha256": digest(head_path), "baseline_regret": means,
            "continues": bool(qualifies), "qualifying_endpoints": qualifies}
    compare(core, {key: gate[key] for key in core}, "audited original headroom gate")
    audit = {**core, "headroom_gate_sha256": digest(gate_path), "stage": stage,
             "headroom_paths": len(first) * len(ARMS[:2]), "headroom_numerical_ties": ties}
    audit["baseline_optimum_counts"] = {
        arm: {"initial": int((regret[:, settings["counts"]["start"] - 1] == 0).sum()),
              "final": int((regret[:, -1] == 0).sum())} for arm, regret in head_curves.items()
    }
    if stage == "campaign":
        require(core["continues"], "independent audit found no qualifying endpoint. Topology stays sealed")
        campaign_path = base / "campaign.json"
        campaign = read(campaign_path)
        require(campaign["headroom_gate_sha256"] == audit["headroom_gate_sha256"]
                and campaign["headroom_sha256"] == core["headroom_sha256"], "campaign references stale headroom")
        with np.load(prepared, allow_pickle=False) as bank:
            labels = bank["structure"]
        require(labels.shape == y.shape and np.isin(labels, [0, 1]).all(), "invalid topology archive")
        support = read(base / "support_receipt.json")
        require(int(labels.sum()) == support["retained"] and len(y) - int(labels.sum()) == support["lost"],
                "topology and support census totals differ")
        verify_source_outcomes(base, public_ids, y, labels)
        control = matching_geometry(x, distance)
        compare(control[1], campaign["control_geometry"], "public chemistry-matching geometry")
        compare(control[1]["distance_cap"], settings["control"]["distance_cap"], "registered public distance cap")
        curves, diagnostics, ties = audit_paths(distance, scale, control, y, labels, settings, campaign, second,
                                                "campaign", bindings)
        vals = endpoints(curves, settings)
        audited_means, contrasts = summarize(vals), paired_intervals(vals, settings)
        published = read(base / "summary.json")
        compare(audited_means, published["campaign_endpoint_regret"], "campaign endpoint means")
        compare(contrasts, published["adjusted_paired_gains"], "campaign paired intervals")
        rotation = audit_diagnostics(diagnostics, settings, published)
        decisions = optimizer_decision(contrasts, rotation["adequate"], settings)
        compare(decisions, published["decision"], "campaign practical gain decision")
        audit.update(campaign_sha256=digest(campaign_path), campaign_paths=len(second) * len(ARMS),
                     campaign_numerical_ties=ties, endpoint_regret=audited_means, paired_gains=contrasts,
                     rotation=rotation, decisions=decisions)
    path = base / f"independent_{stage}_audit.json"
    path.write_text(json.dumps(audit, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(path.name)


if __name__ == "__main__":
    main()
