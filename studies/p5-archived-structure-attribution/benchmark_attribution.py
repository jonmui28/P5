"""Audit exact paired regret and attribution controls for calculated P5 replays."""

import argparse
from collections import Counter, defaultdict
from decimal import Decimal, localcontext
import hashlib
import json
from pathlib import Path

import numpy as np


SCOPE = tuple(n for n in range(147, 167) if n != 156)
ARMS = ("recipe_ei", "measured", "nominal", "swapped", "ablation")
ENDPOINTS = ("early", "final")
COUNTS = {"start": 12, "early": [13, 20], "total": 40}
DRAWS, BOOTSTRAP_SEED, ALPHA = 20000, 16720261218, 0.05

# Prespecified using the exact registrations and control implementations.
CONTROLS = {
    147: ("phase_mixture", "phase_mixture_flat", "The flat mixture retains fitted phase experts."),
    148: ("structure_information", "structure_information_uniform", "Uniform target weighting retains structural observations."),
    149: ("volume_gradient", "volume_gradient_global", "Global shortening retains the scale learned from geometry."),
    150: ("online_phase_trust", "fixed_phase_trust", "Fixed fusion retains the measured phase expert."),
    151: ("chemistry_metric", "property_metric", None),
    152: ("joint_phase_thompson", "recipe_thompson", None),
    153: ("supplemented_metric", "property_metric", None),
    154: ("supplemented_metric", "property_metric", None),
    155: ("joint_topology_gp", "joint_topology_gp_uncoupled", None),
    157: ("paid_state_portfolio", "paid_residual_portfolio", None),
    158: ("structure_tangent_steps", "property_tangent_steps", None),
    159: ("structural_repeat_avoidance", "property_repeat_avoidance", None),
    160: ("structure_calibration", "composition_calibration", None),
    161: ("structure_contrast_mean", "property_contrast_mean", None),
    162: ("structure_supervised_forest", "property_supervised_forest", None),
    163: ("structure_interpolation", "property_interpolation", None),
    164: ("structure_supervised_forest", "property_supervised_forest", None),
    165: ("structural_repeat_avoidance", "property_repeat_avoidance", None),
    166: ("structure_block_allocation", "property_block_allocation", None),
}

LINEAGE = {
    "aflow": ("aflow", "The original 1,036-recipe B1/B2 AFLOW bank and E146 starts."),
    "aflow_full_holdout": ("aflow", "The same 1,036 AFLOW recipes with fresh starting memberships."),
    "aflow_dd": ("aflow", "A nominal d-block subset of full AFLOW, disjoint from aflow_dm."),
    "aflow_dm": ("aflow", "A nominal d-block/main-group subset of full AFLOW, disjoint from aflow_dd."),
    "li64": ("li", "64-ion paired calculations from the Li–Hattrick-Simpers source."),
    "li27": ("li", "27-ion paired calculations from the Li–Hattrick-Simpers source."),
    "sqs_displacement": ("li", "975 individual FCC27 records, including one original FID from each of the 968 Li27 pairs."),
    "sqs_interpolation": ("li", "Same FCC27 evaluator as sqs_displacement with new interpolation-oriented starts."),
    "se": ("bare_morelock_musgrave", "The previously used mixed-cation selenium oxide archive."),
    "oxynitride": ("castelli_oxynitride", "The E139 Castelli cubic oxynitride archive."),
    "max_carbide": ("nykiel_strachan_max", "The E137–E138 Nykiel–Strachan MAX carbide archive."),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(value):
    return digest(json.dumps(value, separators=(",", ":"), allow_nan=False).encode())


def sealed_json(base, name, expected):
    path = (base / name).resolve()
    require(path.is_relative_to(base.resolve()), f"input path escapes the frozen bundle: {name}")
    data = path.read_bytes()
    require(digest(data) == expected, f"changed input fingerprint: {name}")
    return json.loads(data)


def recorded_endpoints(path, paid, optimum, n_rows, seen):
    sites = path["sites"]
    require(len(sites) == len(set(sites)) == 40 and sites[:12] == paid and
            all(type(site) is int and 0 <= site < n_rows for site in sites), "invalid counted campaign path")
    assays, losses = (np.asarray(path[key], dtype=float) for key in ("assays", "regret"))
    require(assays.shape == losses.shape == (40,) and np.isfinite(assays).all() and np.isfinite(losses).all() and
            np.all(losses >= 0) and np.array_equal(losses, optimum - np.maximum.accumulate(assays)),
            "recorded confirmed regret does not match the paid path")
    for site, value in zip(sites, assays, strict=True):
        require(seen.setdefault(site, float(value)) == value, "replayed source IDs returned different recorded rewards")
    with localcontext() as ctx:
        ctx.prec = 80
        early = sum(Decimal(str(value)) for value in path["regret"][12:20]) / 8
        return {"early": early, "final": Decimal(str(path["regret"][39]))}


def pairing_trace(trial, n_rows):
    trace, sites = trial["trace"], trial["arms"]["measured"]["sites"]
    require(len(trace) == 28, "missing measured same-history records")
    changed, active, available = Counter(), Counter(), Counter()
    for count, step in enumerate(trace, 12):
        choices = step["choices"]
        known, moved = step["known_labels"], step["effective_swap"]
        require(step["assays_paid"] == count and set(choices) == set(ARMS) and choices["measured"] == sites[count] and
                all(type(site) is int and 0 <= site < n_rows and site not in sites[:count] for site in choices.values()) and
                type(known) is type(moved) is int and 0 <= known <= count and 0 <= moved <= known // 2,
                "invalid recorded same-history pairing diagnostic")
        window = "early" if count < 20 else "later"
        available[window] += known
        for arm in ARMS:
            if arm != "measured" and choices[arm] != choices["measured"]:
                changed[(window, arm)] += 1
        active[window] += int(moved >= 4 and 5 * moved >= known and choices["swapped"] != choices["measured"])
    return changed, active, available


def exact_contrasts(values, property_only):
    """Positive differences favor the first named policy in each contrast."""
    ei, measured, nominal, swap, alternative = (values[arm] for arm in ARMS)
    with localcontext() as ctx:
        ctx.prec = 80
        direct = ei - measured
        result = {"measured_vs_ei": direct, "measured_vs_nominal": nominal - measured,
                  "measured_vs_swapped": swap - measured}
        if property_only:
            method_only, structure_increment = ei - alternative, alternative - measured
            require(direct == method_only + structure_increment, "paired decimal decomposition failed")
            result.update(property_vs_ei=method_only, measured_vs_property=structure_increment)
        else:
            result["measured_vs_structural_variant"] = alternative - measured
        return result


def interval_label(mean, low, high, margin):
    if mean >= margin and low > 0:
        label = "practical_gain"
    elif mean <= -margin and high < 0:
        label = "practical_harm"
    elif low > -margin and high < margin:
        label = "within_practical_margin"
    else:
        label = "indeterminate_at_practical_margin"
    direction = "positive" if low > 0 else "negative" if high < 0 else "unresolved"
    return {"status": label, "direction": direction, "rules_out_gain_at_margin": high < margin,
            "rules_out_harm_at_margin": low > -margin}


def summarize(values, indices, tail, margin):
    array = np.asarray(values, dtype=float)
    mean = float(array.mean())
    low, high = map(float, np.quantile(array[indices].mean(axis=1), [tail, 1 - tail]))
    return {"mean": mean, "interval": [low, high], "positive_starts": int((array > 0).sum()),
            "tied_starts": int((array == 0).sum()), **interval_label(mean, low, high, margin)}


def scope_endpoint(contrasts, activity, baseline, margin, harm_margin, endpoint):
    other = "final" if endpoint == "early" else "early"
    direct = contrasts["measured_vs_ei"][endpoint]
    matched = contrasts.get("measured_vs_property")
    support = contrasts["measured_vs_swapped"][endpoint]
    nominal = contrasts["measured_vs_nominal"][endpoint]
    companion_safe = bool(matched and all(contrasts[name][other]["interval"][0] >= -harm_margin
                                        for name in ("measured_vs_ei", "measured_vs_property")))
    adequate = activity["passes_original_activity_rule"]
    if matched is None:
        verdict = "no_structure_free_matched_counterfactual"
    elif matched[endpoint]["status"] == "practical_harm":
        verdict = "controlled_harm_vs_matched_property"
    elif (direct["status"] == matched[endpoint]["status"] == "practical_gain" and companion_safe
          and adequate and support["direction"] == nominal["direction"] == "positive"):
        verdict = "practical_gain_attributed_to_correctly_paired_structure"
    elif direct["status"] == "practical_gain":
        verdict = "gain_vs_ei_with_incremental_structure_unestablished"
    elif matched[endpoint]["status"] == "within_practical_margin":
        verdict = "matched_effect_within_practical_margin"
    else:
        verdict = "indeterminate"
    return {"claim": verdict, "companion_endpoint_no_practical_harm": companion_safe,
            "paired_structure_specificity": "unresolved_control_activity" if not adequate else support["direction"],
            "recipe_ei_headroom_at_least_practical_margin": baseline["recipe_ei"][endpoint]["mean"] >= margin,
            "matched_property_headroom_at_least_practical_margin":
                baseline["ablation"][endpoint]["mean"] >= margin if matched is not None else None}


def audit_bank(bank, scope, property_only, margin, harm_margin, tail, rng, seen, draws=DRAWS):
    n_rows, optimum, trials = bank["rows"], bank["optimum"], bank["trials"]
    require(n_rows == scope["rows"] and len(trials) == scope["starts"] and np.isfinite(optimum),
            "campaign bank differs from its registered scope")
    endpoints = defaultdict(list)
    observed = defaultdict(list)
    changed, active, available = Counter(), Counter(), Counter()
    starts, rows, active_starts = [], [], 0
    for trial in trials:
        paid = trial["paid"]
        require(len(paid) == len(set(paid)) == 12 and set(trial["arms"]) == set(ARMS),
                "campaign arms did not use the same counted start")
        trial_metrics = {arm: recorded_endpoints(trial["arms"][arm], paid, optimum, n_rows, seen) for arm in ARMS}
        trial_contrasts = {}
        for endpoint in ENDPOINTS:
            values = {arm: trial_metrics[arm][endpoint] for arm in ARMS}
            for name, value in values.items():
                observed[(name, endpoint)].append(value)
            effects = exact_contrasts(values, property_only)
            for name, value in effects.items():
                endpoints[(name, endpoint)].append(value)
            trial_contrasts[endpoint] = {name: str(value) for name, value in effects.items()}
        starts.append(paid)
        selected, perturbed, available_counts = pairing_trace(trial, n_rows)
        changed.update(selected)
        active.update(perturbed)
        available.update(available_counts)
        active_starts += sum(perturbed.values()) >= 5
        rows.append({"paid": paid, "contrasts_decimal_mev_atom": trial_contrasts})

    expected_unique = {tuple(sorted(start)) for start in starts}
    require(len(expected_unique) == len(starts), "duplicate unordered starting memberships within a registered bank")
    indices = rng.integers(len(trials), size=(draws, len(trials)))
    contrasts = defaultdict(dict)
    for (name, endpoint), values in endpoints.items():
        contrasts[name][endpoint] = summarize(values, indices, tail, margin)
    regret = defaultdict(dict)
    for (arm, endpoint), values in observed.items():
        existing = np.asarray(values, dtype=float)
        regret[arm][endpoint] = {"mean": float(existing.mean()), "zero_regret_starts": int((existing == 0).sum())}
    activity = {"active_starts": active_starts, "total_starts": len(starts),
                "required_active_starts": int(np.ceil(0.75 * len(starts))),
                "passes_original_activity_rule": active_starts >= int(np.ceil(0.75 * len(starts))),
                "windows": {window: {"decisions": n * len(trials), "active_swap_decisions": active[window],
                                     "mean_available_paid_markers": available[window] / (n * len(trials)),
                                     "choices_changed_vs_measured": {arm: changed[(window, arm)]
                                                                      for arm in ARMS if arm != "measured"}}
                            for window, n in (("early", 8), ("later", 20))}}
    return {"rows": n_rows, "starts": len(starts), "source_family": scope["family"],
            "nominal_sha256": scope["nominal_sha256"], "evaluation_sha256": scope["evaluation_sha256"],
            "ordered_starts_sha256": fingerprint(starts), "regret": dict(regret), "contrasts": dict(contrasts),
            "activity": activity, "endpoints": {endpoint: scope_endpoint(contrasts, activity, regret, margin,
                                                                           harm_margin, endpoint)
                                                       for endpoint in ENDPOINTS}, "paired_starts": rows}


def lineage_summary(results):
    families = {}
    for run in results:
        for name, bank in run["banks"].items():
            fam = bank["source_family"]
            group = families.setdefault(fam, {"experiments": set(), "banks": set(), "cases": 0, "start_rows": 0,
                                              "panels": set(), "evaluators": set(), "memberships": set(),
                                              "claims": Counter()})
            evaluator = bank["evaluation_sha256"]
            group["experiments"].add(run["experiment"])
            group["banks"].add(name)
            group["cases"] += 1
            group["start_rows"] += bank["starts"]
            group["panels"].add((evaluator, bank["ordered_starts_sha256"]))
            group["evaluators"].add(evaluator)
            group["memberships"].update((evaluator, tuple(sorted(row["paid"]))) for row in bank["paired_starts"])
            group["claims"].update(value["claim"] for value in bank["endpoints"].values())
    return {family: {"experiments": sorted(data["experiments"]), "banks": sorted(data["banks"]),
                     "experiment_bank_cases": data["cases"], "repeated_trial_rows": data["start_rows"],
                     "unique_evaluator_panel_pairs": len(data["panels"]), "distinct_evaluator_files": len(data["evaluators"]),
                     "unique_start_memberships_within_exact_evaluators": len(data["memberships"]),
                     "claim_counts_descriptive_only": dict(data["claims"])} for family, data in sorted(families.items())}


def audit(manifest_path):
    source = manifest_path.read_bytes()
    manifest = json.loads(source)
    rows = manifest["runs"]
    require(manifest.get("schema_version", manifest.get("schema")) == 1 and
            tuple(sorted(row["experiment"] for row in rows)) == SCOPE, "unexpected or incomplete benchmark scope")
    results, evaluator_seen, evaluator_optima = [], {}, {}
    for row in sorted(rows, key=lambda entry: entry["experiment"]):
        n = row["experiment"]
        reg = sealed_json(manifest_path.parent, row["registration"], row["registration_sha256"])
        raw = sealed_json(manifest_path.parent, row["campaign"], row["campaign_sha256"])
        method, ablation, limitation = CONTROLS[n]
        require(raw["experiment"] == reg["experiment"] == n and raw["mode"] == "campaign" and
                raw["bindings"]["registration_sha256"] == row["registration_sha256"] and
                set(reg["arms"]) == set(ARMS) and reg["counts"] == COUNTS and
                set(reg["banks"]) == set(raw["banks"]) and reg["method"] == method and
                reg["ablation_method"] == ablation, "exact registration and archived comparison disagree")
        property_only = limitation is None
        stats = reg["inference"]
        margin, harm = stats["practical_gain_mev_atom"], stats["harm_margin_mev_atom"]
        require(margin > 0 and harm > 0, "invalid original regret margins")
        comparisons = 5 if property_only else 4
        family_size = len(reg["banks"]) * len(ENDPOINTS) * comparisons
        tail = ALPHA / (2 * family_size)
        rng = np.random.default_rng(np.random.SeedSequence([BOOTSTRAP_SEED, n]))
        banks = {}
        for name in sorted(raw["banks"]):
            scope, bank = reg["banks"][name], raw["banks"][name]
            require(LINEAGE[name][0] == scope["family"], "source-family lineage differs from frozen scope")
            evaluator = scope["evaluation_sha256"]
            require(evaluator_optima.setdefault(evaluator, bank["optimum"]) == bank["optimum"],
                    "exact repeated evaluator has a different optimum")
            banks[name] = audit_bank(bank, scope, property_only, margin, harm, tail, rng,
                                     evaluator_seen.setdefault(evaluator, {}))
        results.append({"experiment": n, "method": method, "registered_ablation": ablation,
                        "structure_free_matched_ablation": property_only, "attribution_limit": limitation,
                        "matching_note": "Recipe Thompson shares acquisition and candidate scope; the phase reward model is the intervention."
                                         if n == 152 else None,
                        "registration_sha256": row["registration_sha256"], "campaign_sha256": row["campaign_sha256"],
                        "familywise_reported_contrasts": family_size, "two_sided_quantile_tail": tail,
                        "practical_gain_margin_mev_atom": margin, "companion_harm_margin_mev_atom": harm, "banks": banks})
    return {"experiment": 167, "schema_version": 1, "input_manifest_sha256": digest(source), "counts": COUNTS,
            "included_historical_rounds": list(SCOPE), "excluded": {"156": "New synthetic mechanism outside calculated archive audit."},
            "inference": {"paired_bootstrap_draws": DRAWS, "seed": BOOTSTRAP_SEED, "familywise_alpha": ALPHA,
                          "interval_scope": "Bonferroni percentile within each historical experiment, all banks, endpoints and contrasts in this audit; no across-history confirmatory inference.",
                          "sampling_unit": "Whole matched starts within a fixed archived candidate bank.",
                          "aggregation": "No pooled effect or independent trial count across adaptive rounds. Each source family is retained as one lineage with descriptive case counts.",
                          "decomposition": "All gains are regret(comparator) minus regret(policy). On each start and endpoint the decimal measured-vs-EI gain exactly equals property-vs-EI plus measured-vs-property.",
                          "adequacy": "Recorded same-history swap changes the choice, moves at least four and at least 20% of known paid markers. A start needs at least five such decisions and a bank needs at least 75% adequate starts. Activity qualifies attribution and never filters outcome rows."},
            "source_lineage": {name: {"family": family, "note": note} for name, (family, note) in LINEAGE.items()},
            "source_family_summary": lineage_summary(results), "runs": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = audit(args.manifest)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    print(f"Audited {len(result['runs'])} frozen experiments across {len(result['source_family_summary'])} source families.")


if __name__ == "__main__":
    main()
