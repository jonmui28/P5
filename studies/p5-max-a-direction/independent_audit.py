"""Rebuild E137 paired donor fits, sequential choices, and regret from returned paths."""

import argparse
from collections import defaultdict
from itertools import combinations
import json
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist, pdist
from scipy.special import ndtr

from independent_nominal_audit import geometry_schedule, hash_file, nominal_inputs, read
from qualify import object_fields, value_start


ARMS = ("recipe_ei", "property_direction", "structure_direction", "rotated_direction")
ENDPOINTS = ("early", "final")


def require(valid, message):
    if not valid:
        raise ValueError(message)


def check(expected, observed, label):
    if isinstance(expected, dict):
        require(expected.keys() == observed.keys(), f"{label} keys differ")
        for key in expected:
            check(expected[key], observed[key], f"{label} {key}")
    elif isinstance(expected, list):
        require(len(expected) == len(observed), f"{label} length differs")
        for step, (left, right) in enumerate(zip(expected, observed)):
            check(left, right, f"{label} item {step}")
    elif isinstance(expected, (float, np.floating)):
        require(np.isclose(expected, observed, atol=2e-12, rtol=1e-13), f"{label}: {expected} != {observed}")
    else:
        require(expected == observed, f"{label}: {expected} != {observed}")


class IndependentFit:
    def __init__(self, keys, x, radii, al_radius, metadata):
        indexing = {family: i for i, family in enumerate(sorted({key[:2] for key in keys}))}
        self.family = np.array([indexing[key[:2]] for key in keys])
        self.anchor = np.array([key[2] == "Al" for key in keys])
        self.al_radius = al_radius
        self.radius_direction = radii - al_radius
        self.role_a = np.array([key[0] for key in keys])
        self.role_b = np.array([key[1] for key in keys])
        self.ideal_al = np.array([metadata["radii_angstrom"][key[0]] + al_radius for key in keys])
        self.distance = cdist(x, x)
        self.kernel_scale = np.median(pdist(x))

    def role_overlap(self, a, b):
        return bool(self.role_a[a] == self.role_a[b]), bool(self.role_b[a] == self.role_b[b])

    def predict(self, paid, obs, probes):
        sort = np.argsort(paid)
        paid, obs = paid[sort], obs[sort]
        center, scale = obs.mean(), max(obs.std(), 1e-9)
        y = (obs - center) / scale
        raw_train = self.distance[np.ix_(paid, paid)]
        raw_query = self.distance[np.ix_(paid, probes)]
        forecast, uncertainty, score = [], [], []
        for bandwidth in (0.5, 1.5):
            h = bandwidth * self.kernel_scale / np.sqrt(5.0)
            train, query = raw_train / h, raw_query / h
            cov = (1 + train + train**2 / 3) * np.exp(-train)
            cov.flat[::len(paid) + 1] += 0.1
            cross = (1 + query + query**2 / 3) * np.exp(-query)
            solved = np.linalg.solve(cov, np.column_stack((y, cross)))
            forecast.append(cross.T @ solved[:, 0])
            uncertainty.append(np.maximum(1 - np.einsum("ij,ij->j", cross, solved[:, 1:]), 1e-12))
            sign, logdet = np.linalg.slogdet(cov)
            require(sign > 0, "independent covariance lost positive definiteness")
            score.append(-0.5 * (logdet + y @ solved[:, 0]))
        likelihood = np.asarray(score)
        weights = np.exp(likelihood - likelihood.max())
        return np.asarray(forecast), np.asarray(uncertainty), weights / weights.sum(), center, scale, y.max()

    def matches(self, tape):
        paired = [(int(tape[i]), int(tape[i + 2])) for i in (0, 4, 8)]
        def is_legal(pair):
            a, b = pair
            return self.anchor[a] and self.anchor[b] and any(self.role_overlap(a, b))
        require(all(is_legal(pair) for pair in paired), "initial paid pairs must share a transition-metal role")
        earlier = set(tape[:12])
        al = sorted(int(site) for site in tape if self.anchor[site] and site not in earlier)
        used = set()
        possible = [(np.round(self.distance[a, b], 12), a, b) for a, b in combinations(al, 2) if is_legal((a, b))]
        for _, a, b in sorted(possible):
            if a not in used and b not in used:
                paired.append((a, b))
                used.update((a, b))
        return paired

    def paired_data(self, paid, obs, target_scale, contrast):
        paid_groups = defaultdict(list)
        for position, site in enumerate(paid):
            paid_groups[int(self.family[site])].append(position)
        anchor_sites, pairs, property_marker = {}, {}, {}
        for family, group in paid_groups.items():
            anchors = [i for i in group if self.anchor[paid[i]]]
            if not anchors:
                continue
            anchor = anchors[0]
            anchor_sites[family] = int(paid[anchor])
            others = [i for i in group if i != anchor]
            probes = np.array([anchor, *others[:1]])
            train = self.family[paid] != family
            mu, _, w, center, sdev, _ = self.predict(paid[train], obs[train], paid[probes])
            resid = (obs[probes] - (center + sdev * (w @ mu))) / target_scale
            property_marker[family] = float(np.clip(resid[0], -contrast["modifier_clip"], contrast["modifier_clip"]))
            if others:
                pairs[family] = (self.radius_direction[paid[others[0]]] / contrast["radius_scale_angstrom"],
                                 resid[1] - resid[0])
        return pairs, anchor_sites, property_marker

    def offsets(self, queries, pairs, marker, contrast):
        offset = np.zeros(len(queries))
        eligible = np.zeros(len(queries), dtype=bool)
        for family, value in marker.items():
            apply_here = (self.family[queries] == family) & (self.radius_direction[queries] != 0)
            support = [(d, response, marker[group]) for group, (d, response) in pairs.items()
                       if group != family and group in marker]
            if not apply_here.any() or len(support) < contrast["min_donors"]:
                continue
            d, response, z = np.asarray(support).T
            augmented = np.vstack((np.column_stack((d, d * z)), np.diag(np.sqrt(contrast["ridge_penalties"]))))
            slope = np.linalg.lstsq(augmented, np.r_[response, 0.0, 0.0], rcond=None)[0]
            shifted = (self.radius_direction[queries[apply_here]] / contrast["radius_scale_angstrom"]
                       * (slope[0] + value * slope[1]))
            offset[apply_here] = np.clip(shifted, -contrast["shift_clip"], contrast["shift_clip"])
            eligible[apply_here] = True
        return offset, eligible


def expected_improvement(post, tilt=0.0):
    means, variance, weight, _, _, best = post
    surplus = means + tilt - best
    sigma = np.sqrt(variance)
    scaled = surplus / sigma
    return weight @ (surplus * ndtr(scaled) + sigma / np.sqrt(2.0 * np.pi) * np.exp(-0.5 * scaled**2))


def proposal(fit, arm, paid, observed, paid_bonds, settings, diagnostic=False):
    query = np.setdiff1d(np.arange(len(fit.family)), paid)
    base = fit.predict(paid, observed, query)
    base_scores = expected_improvement(base)
    if arm == ARMS[0]:
        return query, base_scores, None
    spec = settings["contrast"]
    donors, anchors, property_z = fit.paired_data(paid, observed, base[4], spec)
    if arm == ARMS[1]:
        tilt, _ = fit.offsets(query, donors, property_z, spec)
        return query, expected_improvement(base, tilt), None
    paid_source = dict(zip(paid, paid_bonds))
    z = {g: float(np.clip(np.log(paid_source[a] / fit.ideal_al[a]) / spec["bond_log_scale"],
                          -spec["modifier_clip"], spec["modifier_clip"])) for g, a in anchors.items()}
    wrong_z, swaps = dict(z), []
    for a, b in fit.matches(paid):
        g, h = fit.family[a], fit.family[b]
        wrong_z[g], wrong_z[h] = z[h], z[g]
        first, second = fit.role_overlap(a, b)
        swaps.append({"sites": [a, b], "shares_m1": first, "shares_m2": second,
                      "modifier_change": abs(z[g] - z[h])})
    chosen_z = z if arm == ARMS[2] else wrong_z
    shift, eligible = fit.offsets(query, donors, chosen_z, spec)
    scores = expected_improvement(base, shift)
    if arm != ARMS[2] or not diagnostic:
        return query, scores, None
    wrong_shift, _ = fit.offsets(query, donors, wrong_z, spec)
    property_shift, _ = fit.offsets(query, donors, property_z, spec)
    top_eight = np.lexsort((query, -base_scores))[:8]
    best_index = int(np.argmax(scores))
    donor_z = [z[group] for group in donors]
    info = {"count": len(paid), "paid": paid.tolist(), "paid_al_anchors": len(anchors), "donor_pairs": len(donors),
            "eligible_candidates": int(eligible.sum()), "donor_modifier_span": float(np.ptp(donor_z)),
            "clipped_al_modifiers": sum(abs(f) >= spec["modifier_clip"] for f in z.values()),
            "eligible_in_recipe_top_eight": int(eligible[top_eight].sum()), "eligible_selected": bool(eligible[best_index]),
            "intact_site": int(query[best_index]), "rotated_site": int(query[np.argmax(expected_improvement(base, wrong_shift))]),
            "recipe_site": int(query[np.argmax(base_scores)]),
            "property_site": int(query[np.argmax(expected_improvement(base, property_shift))]),
            "swaps": swaps,
            "mean_absolute_offset_change": float(np.mean(np.abs(shift[eligible] - wrong_shift[eligible])))
            if eligible.any() else 0.0}
    return query, scores, info


def audit_paths(raw, mode, starts, fit, y, bonds, spec, binding):
    require(all(raw[key] == value for key, value in binding.items()), f"{mode} return binding differs")
    require(raw["mode"] == mode and raw["development_rows"] == len(y) and raw["optimum"] == np.max(y),
            f"{mode} return evaluator differs")
    trials = raw["trials"]
    check(starts, [r["paid"] for r in trials], f"{mode} paid initial memberships")
    initial, total = spec["counts"]["start"], spec["counts"]["total"]
    arms = ARMS[:2] if mode == "headroom" else ARMS
    regrets, same_history, ties = {arm: [] for arm in arms}, [], []
    for number, trial in enumerate(trials, 1):
        require(set(trial["arms"]) == set(arms), f"stage {mode} arm set")
        if mode == "headroom":
            require("pairing" not in trial and bonds is None, "unexpected structure in headroom")
        for arm, trajectory in trial["arms"].items():
            context = f"{mode} start {number} {arm}"
            seq = trajectory["sites"]
            require(len(seq) == len(set(seq)) == total and seq[:initial] == trial["paid"]
                    and all(type(s) is int and 0 <= s < len(y) for s in seq), f"{context} paid path invalid")
            actual = y[seq]
            curve = y.max() - np.maximum.accumulate(actual)
            require(np.array_equal(actual, trajectory["assays"]) and np.array_equal(curve, trajectory["regret"]),
                    f"{context} confirmed history does not reproduce")
            regrets[arm].append(curve)
            history = iter(trial["pairing"]) if arm == ARMS[2] else iter(())
            for count in range(initial, total):
                paid = np.asarray(seq[:count])
                acquired = bonds[paid] if arm in ARMS[2:] else None
                query, scores, info = proposal(fit, arm, paid, y[paid], acquired, spec, diagnostic=True)
                choice, observed = int(query[np.argmax(scores)]), seq[count]
                if choice != observed:
                    indices = np.searchsorted(query, [choice, observed])
                    gap = float(scores[indices[0]] - scores[indices[1]])
                    require(abs(gap) <= 5e-13, f"{context} count {count + 1} choice {choice} != {observed}, EI gap {gap}")
                    ties.append({"arm": arm, "start": number, "assay": count + 1, "EI_gap": gap})
                if info is not None:
                    check(info, next(history), f"{context} count {count + 1} same-history controls")
                    same_history.append({"start": number, **info})
            require(next(history, None) is None, f"{context} has surplus structural receipts")
    return {arm: np.asarray(trajectories) for arm, trajectories in regrets.items()}, same_history, ties


def endpoints(curves, settings):
    low, high = settings["counts"]["early"]
    return {arm: np.column_stack((curve[:, low - 1:high].mean(axis=1), curve[:, -1])) for arm, curve in curves.items()}


def mean_regret(values):
    return {arm: dict(zip(ENDPOINTS, vals.mean(axis=0).tolist())) for arm, vals in values.items()}


def inference(values, settings):
    spec = settings["inference"]
    n = len(values[ARMS[2]])
    rng = np.random.default_rng(spec["bootstrap_seed"])
    sampled = rng.integers(n, size=(spec["bootstrap_draws"], n))
    tail = spec["familywise_alpha"] / 12
    contrasts = {}
    for arm in (ARMS[0], ARMS[1], ARMS[3]):
        gain = values[arm] - values[ARMS[2]]
        lower, upper = np.quantile(gain[sampled].mean(axis=1), [tail, 1 - tail], axis=0)
        contrasts[arm] = {name: {"mean_gain": float(gain[:, i].mean()), "lower": float(lower[i]),
                                 "upper": float(upper[i]), "wins": int((gain[:, i] > 0).sum()),
                                 "ties": int((gain[:, i] == 0).sum()), "losses": int((gain[:, i] < 0).sum())}
                          for i, name in enumerate(ENDPOINTS)}
    return contrasts


def audit_controls(rows, settings):
    limits = settings["pairing_adequacy"]
    qualifying = []
    for row in rows:
        substantial = sum(x["modifier_change"] >= limits["min_modifier_change"] for x in row["swaps"])
        if (substantial >= limits["min_swaps"] and
                (row["mean_absolute_offset_change"] >= limits["min_mean_absolute_offset_change"]
                 or row["intact_site"] != row["rotated_site"])):
            qualifying.append((row["start"], row["count"]))
    qualifying_ids = set(qualifying)
    per_start = [sum(start == i for start, _ in qualifying) for i in range(1, settings["starts"] + 1)]
    adequate_starts = sum(count >= limits["min_active_steps_per_start"] for count in per_start)
    low, high = settings["counts"]["early"]
    subset = [d for d in rows if low <= d["count"] + 1 <= high]

    def summarize(window):
        return {
            "opportunities": len(window),
            "qualifying_opportunities": sum((r["start"], r["count"]) in qualifying_ids for r in window),
            "mean_eligible_candidates": float(np.mean([r["eligible_candidates"] for r in window])),
            "mean_eligible_in_recipe_top_eight": float(np.mean([r["eligible_in_recipe_top_eight"] for r in window])),
            "choices_eligible": sum(r["eligible_selected"] for r in window),
            "changes_vs_recipe": sum(r["intact_site"] != r["recipe_site"] for r in window),
            "changes_vs_property": sum(r["intact_site"] != r["property_site"] for r in window),
            "changes_vs_rotation": sum(r["intact_site"] != r["rotated_site"] for r in window),
        }

    return {"all": summarize(rows), "early": summarize(subset), "qualifying_steps_per_start": per_start,
            "qualifying_starts": adequate_starts, "adequate": adequate_starts >= limits["min_active_starts"]}


def decisions(contrasts, adequate, settings):
    spec = settings["inference"]
    output = {}
    for endpoint, partner in zip(ENDPOINTS, ENDPOINTS[::-1]):
        tests = {"practical_gain_against_both_recipe_arms": min(contrasts[a][endpoint]["mean_gain"] for a in ARMS[:2])
                 >= spec["practical_gain_mev_atom"],
                 "positive_adjusted_bounds_against_all_comparators": min(contrasts[a][endpoint]["lower"] for a in contrasts) > 0,
                 "companion_noninferiority_against_both_recipe_arms": min(contrasts[a][partner]["lower"] for a in ARMS[:2])
                 > -spec["companion_harm_margin_mev_atom"], "rotation_adequate": adequate}
        output[endpoint] = {**tests, "supports_practical_gain": all(tests.values())}
    return output


def coverage_diagnostics(rows, trials, y, fit, settings):
    low, high = settings["counts"]["early"]
    early = [r for r in rows if low <= r["count"] + 1 <= high]
    limit = settings["pairing_adequacy"]

    def window(records):
        on_frontier = [r for r in records if r["eligible_in_recipe_top_eight"]]
        return {
            "steps_with_eligible_recipe_top_eight": len(on_frontier),
            "choices_vs_property_with_eligible_top_eight": sum(r["intact_site"] != r["property_site"] for r in on_frontier),
            "choices_vs_swap_with_eligible_top_eight": sum(r["intact_site"] != r["rotated_site"] for r in on_frontier),
            "steps_with_two_moved_modifiers": sum(sum(s["modifier_change"] >= limit["min_modifier_change"]
                                                       for s in r["swaps"]) >= limit["min_swaps"] for r in records),
            "mean_absolute_offset_change": float(np.mean([r["mean_absolute_offset_change"] for r in records])),
        }

    best = np.flatnonzero(y == y.max())
    best_non_al_families = set(fit.family[best[~fit.anchor[best]]])
    times = (settings["counts"]["start"], high, settings["counts"]["total"] - 1)
    reach = {}
    for count in times:
        passed = 0
        for trial in trials:
            observed = np.asarray(trial["arms"][ARMS[2]]["sites"][:count])
            anchor_families = set(fit.family[observed[fit.anchor[observed]]])
            passed += bool(best_non_al_families & anchor_families)
        reach[str(count)] = passed
    return {"scope": "Evaluator-only reach after candidate paths were frozen. No advancement or policy use.",
            "early": window(early), "all": window(rows), "number_of_archive_optima": len(best),
            "number_of_non_al_archive_optima": int(np.count_nonzero(~fit.anchor[best])),
            "starts_with_paid_al_family_of_non_al_archive_optimum": reach}


def target_rows(blob, ids, field):
    columns = {key: lo for key, lo, _ in object_fields(blob, value_start(blob, 0))}
    if field == "sites":
        column = "structure"
    else:
        column = field
    return {key: json.loads(blob[lo:hi]) for key, lo, hi in object_fields(blob, columns[column]) if key in ids}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("mode", choices=("headroom", "campaign"))
    parser.add_argument("--source", type=Path, required=True)
    args = parser.parse_args()
    base = args.base
    reg_path = base / "registration.json"
    settings = read(reg_path)
    dataset = base / "development.npz"
    binding = {"experiment": 137, "registration_sha256": hash_file(reg_path),
               "dataset_sha256": hash_file(dataset), "worker_sha256": hash_file(base / "worker.py")}
    require(settings["experiment"] == 137 and binding["worker_sha256"] == settings["frozen_worker_sha256"],
            "reviewed worker or experiment changed")
    pins = {"nominal_metadata_sha256": "source_nominal_receipt.json",
            "nominal_roster_file_sha256": "nominal_roster.json", "nominal_inputs_sha256": "nominal.npz",
            "nominal_input_receipt_sha256": "nominal_input_receipt.json",
            "nominal_support_receipt_sha256": "nominal_support_receipt.json",
            "geometry_preflight_sha256": "geometry_preflight.json"}
    for key, name in pins.items():
        require(hash_file(base / name) == settings[key], f"registered nominal pin differs {name}")
    require(hash_file(args.source) == settings["source_sha256"], "official source byte pin changed")
    receipt = read(base / "input_receipt.json")
    require(receipt["registration_sha256"] == binding["registration_sha256"]
            and receipt["development_sha256"] == binding["dataset_sha256"]
            and receipt["source_sha256"] == settings["source_sha256"]
            and receipt["plan_review_sha256"] == hash_file(base / "PLAN_REVIEW.md"),
            "prepared tape did not bind the approved source and review")
    keys, x, radii, al_radius, metadata = nominal_inputs(base)
    fit = IndependentFit(keys, x, radii, al_radius, metadata)
    n = settings["starts"]
    paths, _, _ = geometry_schedule(keys, fit.distance, radii, al_radius, settings["seed"], n)
    supports = read(base / "nominal_support_receipt.json")
    check(paths, supports["initial_schedule"], "independent nominal array schedule")
    require(supports["geometry_schedule_sha256"] == settings["panels_sha256"], "registered schedule hash mismatch")
    rows = read(base / "nominal_roster.json")
    identity = [row["id"] for row in rows]
    with np.load(dataset, allow_pickle=False) as bank:
        y = bank["y"]
        require(np.array_equal(bank["x"], x) and np.array_equal(bank["source_ids"], identity)
                and np.array_equal(bank["is_al"], fit.anchor) and np.array_equal(bank["family"], fit.family),
                "prepared paid input arrays differ from public nominal geometry")
    blob = args.source.read_bytes()
    source_y = target_rows(blob, set(identity), "formation_energy_per_atom")
    require(set(source_y) == set(identity) and np.array_equal(y, [-1000.0 * source_y[g] for g in identity]),
            "raw source property index or signed per-atom scale differs")
    head_path, gate_path = base / "headroom.json", base / "headroom_gate.json"
    head = read(head_path)
    baseline, _, head_ties = audit_paths(head, "headroom", paths[:n], fit, y, None, settings, binding)
    baseline_means = mean_regret(endpoints(baseline, settings))
    check(baseline_means, head["baseline_regret"], "baseline return means")
    qualifies = [e for e in ENDPOINTS if min(values[e] for values in baseline_means.values()) >= settings["headroom_margin"]]
    decision = {**binding, "headroom_sha256": hash_file(head_path), "continues": bool(qualifies),
                "qualifying_endpoints": qualifies, "baseline_regret": baseline_means}
    check(decision, read(gate_path), "independent headroom decision")
    audit = {**decision, "headroom_gate_sha256": hash_file(gate_path), "headroom_paths": 2 * n,
             "headroom_numerical_ties": head_ties, "headroom_reconstructed_choices":
             2 * n * (settings["counts"]["total"] - settings["counts"]["start"])}
    if args.mode == "campaign":
        require(bool(qualifies), "reserved labels stay sealed without a common passing independently audited endpoint")
        raw_path = base / "campaign.json"
        raw = read(raw_path)
        require(raw["headroom_sha256"] == decision["headroom_sha256"]
                and raw["headroom_gate_sha256"] == audit["headroom_gate_sha256"], "campaign gate differs")
        with np.load(dataset, allow_pickle=False) as bank:
            bonds = bank["bond_ma"]
        al_ids = {identity[index] for index in np.flatnonzero(fit.anchor)}
        source_bonds = target_rows(blob, al_ids, "r_MA")
        source_sites = target_rows(blob, al_ids, "sites")
        require(np.isnan(bonds[~fit.anchor]).all() and set(source_bonds) == set(source_sites) == al_ids,
                "source contains an unexpected structural observation set")
        for pos in np.flatnonzero(fit.anchor):
            key = identity[pos]
            names = [source_sites[key]["sites"][i]["species"][0]["element"] for i in (3, 6)]
            require(names == [keys[pos][0], "Al"] and bonds[pos] == source_bonds[key] > 0,
                    "Al bond differs from the exact publisher row or role definition")
        curves, histories, campaign_ties = audit_paths(raw, "campaign", paths[n:], fit, y, bonds, settings, binding)
        values = endpoints(curves, settings)
        official = read(base / "summary.json")
        regret, paired, swaps = mean_regret(values), inference(values, settings), audit_controls(histories, settings)
        assessed = decisions(paired, swaps["adequate"], settings)
        check(regret, official["campaign_endpoint_regret"], "reserved endpoint regret")
        check(paired, official["adjusted_paired_gains"], "reserved paired regret contrasts")
        check(swaps, official["rotation"], "same-history rotation summary")
        check(assessed, official["decision"], "registered evidence decision")
        audit.update(campaign_sha256=hash_file(raw_path), campaign_paths=4*n, campaign_numerical_ties=campaign_ties,
                     same_history_checks=len(histories), endpoint_regret=regret, adjusted_paired_gains=paired,
                     rotation=swaps, decision=assessed,
                     coverage_diagnostics=coverage_diagnostics(histories, raw["trials"], y, fit, settings),
                     starts_with_paid_sources=len({r["start"] for r in histories if r["eligible_candidates"]}),
                     mean_donor_modifier_span=float(np.mean([r["donor_modifier_span"] for r in histories])),
                     max_clipped_al_modifiers=max(r["clipped_al_modifiers"] for r in histories))
    target = base / f"independent_{args.mode}_audit.json"
    target.write_text(json.dumps(audit, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(target.name)


if __name__ == "__main__":
    main()
