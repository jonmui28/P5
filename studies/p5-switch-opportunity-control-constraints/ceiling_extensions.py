"""Analyze fixed E168 opportunity bounds without replaying optimization."""

import argparse
from dataclasses import dataclass
import json
from math import ceil
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp

from benchmark_ceiling import ENDPOINTS, TOLERANCE, active_bounds, archive_rows, manifest_document, require


CONTROLS = ("ablation", "nominal", "recipe_ei", "swapped")
PARENT_CAMPAIGN_SHA256 = "5317c40a46999f3217c0a73a843946751d635874e37cf51064631ed97a904f0a"
PUBLISHED_SUCCESS = {
    ENDPOINTS[0]: frozenset({"151:aflow", "159:aflow", "162:aflow", "164:aflow_full_holdout"}),
    ENDPOINTS[1]: frozenset({"151:aflow", "152:aflow", "153:aflow", "155:aflow", "158:aflow", "159:aflow",
                            "162:aflow", "164:aflow_full_holdout", "165:aflow_dd", "165:aflow_full_holdout",
                            "166:aflow_full_holdout"}),
}
MODES = {"influence": 169, "constraints": 170, "margins": 171, "activation-cap": 172}
ALL = tuple(range(len(CONTROLS)))
LEAVE_ONE_SECONDS = .10
STANDARD_SECONDS = 2.
SENSITIVITY_SECONDS = .20
PRACTICAL_GRID = (5, 10, 15, 20, 30, 40)
HARM_GRID = (0, 5, 10, 20, 40, None)
CAP_FRACTIONS = (.10, .25, .50, .75, 1.)


@dataclass(frozen=True)
class Case:
    identifiers: list
    gains: np.ndarray
    feasible: np.ndarray
    adequate: np.ndarray
    source: np.ndarray
    fallback: np.ndarray


def achieved(gains, selection, endpoint, target, guards, denominator):
    companion = 1 - endpoint
    mean_gain = (gains[selection].sum(axis=0) / denominator)
    target_values = mean_gain[np.asarray(target), endpoint]
    guard_values = mean_gain[np.asarray(guards, dtype=int), companion]
    return float(target_values.min()), mean_gain[:, endpoint], mean_gain[:, companion], guard_values


def solve(gains, feasible, identifiers, endpoint, harm_margin, *, target=ALL, guards=ALL, max_active=None,
          seconds=STANDARD_SECONDS, incumbent_patterns=()):
    """Solve one relaxed bound and find a real shared binary pattern on exactly this roster."""
    n = len(identifiers)
    require(n > 0 and 0 <= endpoint < len(ENDPOINTS) and target, "invalid focused opportunity scope")
    target_rows = gains[:, target, endpoint].T / n
    objective = np.r_[np.zeros(n), -1.]
    matrix = [np.c_[-target_rows, np.ones(len(target))]]
    right = [np.zeros(len(target))]
    if guards:
        guard_rows = gains[:, guards, 1 - endpoint].T / n
        matrix.append(np.c_[-guard_rows, np.zeros(len(guards))])
        right.append(np.full(len(guards), harm_margin))
    if max_active is not None:
        matrix.append(np.r_[np.ones(n), 0.][None, :])
        right.append(np.array([max_active]))
    matrix, right = np.vstack(matrix), np.concatenate(right)
    lower = np.zeros(n + 1)
    upper = np.r_[feasible.astype(float), np.inf]
    relaxed = linprog(objective, A_ub=matrix, b_ub=right, bounds=list(zip(lower, upper, strict=True)), method="highs")
    require(relaxed.success, f"could not solve shared relaxation: {relaxed.message}")
    integer = milp(objective, integrality=np.r_[np.ones(n), 0.], bounds=Bounds(lower, upper),
                   constraints=LinearConstraint(matrix, -np.inf, right), options={"time_limit": seconds})
    selected, score = np.zeros(n, dtype=bool), 0.
    candidates = list(incumbent_patterns)
    if integer.x is not None:
        rounded = np.rint(integer.x[:n]).astype(bool)
        if np.allclose(integer.x[:n], rounded, rtol=0, atol=1e-6):
            candidates.append(rounded)
    for choice in candidates:
        if np.any(choice & ~feasible) or (max_active is not None and choice.sum() > max_active):
            continue
        value, _, _, companion = achieved(gains, choice, endpoint, target, guards, n)
        if value >= score and np.all(companion >= -harm_margin - TOLERANCE):
            selected, score = choice, value
    _, target_gains, companion_gains, _ = achieved(gains, selected, endpoint, target, guards, n)
    ceiling = float(-relaxed.fun)
    require(score <= ceiling + TOLERANCE, "feasible pattern exceeds the relaxed upper bound")
    return {
        "lp_upper_bound": max(score, ceiling), "binary_feasible_lower_bound": score,
        "activated_ids": [ident for ident, active in zip(identifiers, selected, strict=True) if active],
        "binary_target_gains": dict(zip(CONTROLS, target_gains.tolist(), strict=True)),
        "binary_companion_gains": dict(zip(CONTROLS, companion_gains.tolist(), strict=True)),
        "binary_proven_optimal": bool(integer.success and abs(score + integer.fun) <= TOLERANCE),
        "lp_fractional_activations": int(np.sum((relaxed.x[:n] > 1e-6) & (relaxed.x[:n] < 1 - 1e-6))),
    }


def status(bounds, margin):
    if bounds["lp_upper_bound"] < margin - TOLERANCE:
        return "relaxed_bound_below_practical_margin"
    if bounds["binary_feasible_lower_bound"] >= margin - TOLERANCE:
        return "feasible_binary_pattern_reaches_practical_margin"
    return "bounds_leave_practical_opportunity_unresolved"


def selected_pattern(identifiers, activated):
    return np.isin(identifiers, activated)


def concentration(gains, selected, endpoint):
    per_control = {}
    for arm, contributions in zip(CONTROLS, gains[selected, :, endpoint].T, strict=True):
        positive = np.sort(contributions[contributions > 0])[::-1]
        mass = positive.sum()
        shares = positive / mass if mass else positive
        squares = float(shares @ shares)
        per_control[arm] = {
            "positive_starts": len(positive), "negative_starts": int((contributions < 0).sum()),
            "net_gain_mev_atom_sum": float(contributions.sum()),
            "top_one_share_of_positive_gain": float(shares[:1].sum()) if mass else None,
            "top_three_share_of_positive_gain": float(shares[:3].sum()) if mass else None,
            "effective_positive_starts": 1 / squares if squares else None,
        }
    return per_control


def leave_one(case, endpoint, harm_margin, practical, full):
    n = len(case.identifiers)
    fixed = selected_pattern(case.identifiers, full["activated_ids"])
    require(n > 1, "leave-one-start-out requires a remaining roster")
    omitted_results = []
    for removed, identifier in enumerate(case.identifiers):
        keep = np.arange(n) != removed
        change, target, companion, _ = achieved(case.gains[keep], fixed[keep], endpoint, ALL, ALL, n - 1)
        feasible_fix = bool(np.all(companion >= -harm_margin - TOLERANCE))
        optimized = solve(case.gains[keep], case.feasible[keep], np.asarray(case.identifiers)[keep].tolist(), endpoint,
                          harm_margin, seconds=LEAVE_ONE_SECONDS, incumbent_patterns=(fixed[keep],))
        optimized["classification"] = status(optimized, practical)
        omitted_results.append({
            "omitted_id": identifier, "selected_in_fixed_pattern": bool(fixed[removed]), "denominator": n - 1,
            "fixed_pattern_still_companion_safe": feasible_fix,
            "fixed_binary_gain": change, "fixed_binary_gain_with_original_denominator": change * (n - 1) / n,
            "fixed_pattern_reaches_practical_margin": feasible_fix and change >= practical - TOLERANCE,
            "fixed_target_gains": dict(zip(CONTROLS, target.tolist(), strict=True)),
            "fixed_companion_gains": dict(zip(CONTROLS, companion.tolist(), strict=True)),
            "omitted_actual_target_gains_when_activated": dict(zip(CONTROLS, case.gains[removed, :, endpoint].tolist(),
                                                                  strict=True)) if fixed[removed] else None,
            "reoptimized": optimized,
            "reoptimized_change_bound_vs_full": [
                optimized["binary_feasible_lower_bound"] - full["lp_upper_bound"],
                optimized["lp_upper_bound"] - full["binary_feasible_lower_bound"],
            ],
        })
    return {
        "remaining_denominator": n - 1,
        "fixed_witness_remains_practical_count": sum(row["fixed_pattern_reaches_practical_margin"] for row in omitted_results),
        "reoptimized_feasible_practical_count": sum(row["reoptimized"]["classification"] ==
                                                    "feasible_binary_pattern_reaches_practical_margin"
                                                    for row in omitted_results),
        "reoptimized_below_practical_count": sum(row["reoptimized"]["classification"] ==
                                                 "relaxed_bound_below_practical_margin" for row in omitted_results),
        "omissions": omitted_results,
    }


def influence(name, case, endpoint, harm_margin, practical):
    full = active_bounds(case.gains, case.feasible, case.identifiers, endpoint, harm_margin, STANDARD_SECONDS)
    full["classification"] = status(full, practical)
    frozen_success = name in PUBLISHED_SUCCESS[ENDPOINTS[endpoint]]
    require(frozen_success == (full["classification"] == "feasible_binary_pattern_reaches_practical_margin"),
            f"recomputed result differs from published E168 opportunity scope for {name} {ENDPOINTS[endpoint]}")
    fixed = selected_pattern(case.identifiers, full["activated_ids"])
    result = {"full_roster": full, "full_denominator": len(case.identifiers),
              "fixed_witness_concentration": concentration(case.gains, fixed, endpoint)}
    if frozen_success:
        result["leave_one"] = leave_one(case, endpoint, harm_margin, practical, full)
    return result


def constraints(_name, case, endpoint, harm_margin, practical):
    """Remove one target constraint or companion guard at a time on the same histories."""
    full = solve(case.gains, case.feasible, case.identifiers, endpoint, harm_margin)
    full["classification"] = status(full, practical)
    base_pattern = selected_pattern(case.identifiers, full["activated_ids"])
    variants = {}
    scenarios = [("drop_all_companion_guards", ALL, ())]
    for index, arm in enumerate(CONTROLS):
        remaining = tuple(j for j in ALL if j != index)
        scenarios.extend(((f"drop_target_{arm}", remaining, ALL), (f"drop_companion_{arm}", ALL, remaining)))
    for label, target, guards in scenarios:
        relaxed = solve(case.gains, case.feasible, case.identifiers, endpoint, harm_margin, target=target, guards=guards,
                        seconds=SENSITIVITY_SECONDS, incumbent_patterns=(base_pattern,))
        require(relaxed["lp_upper_bound"] >= full["lp_upper_bound"] - TOLERANCE,
                "removing a common-mask constraint reduced the overall LP ceiling")
        require(relaxed["binary_feasible_lower_bound"] >= full["binary_feasible_lower_bound"] - TOLERANCE,
                "removing a constraint invalidated the intact feasible incumbent")
        relaxed["classification"] = status(relaxed, practical)
        relaxed["target_controls"] = [CONTROLS[i] for i in target]
        relaxed["companion_controls"] = [CONTROLS[i] for i in guards]
        improvement_low = max(0., relaxed["binary_feasible_lower_bound"] - full["lp_upper_bound"])
        improvement_high = max(improvement_low, relaxed["lp_upper_bound"] - full["binary_feasible_lower_bound"])
        relaxed["opportunity_increase_bound"] = [improvement_low, improvement_high]
        relaxed["restores_certified_practical_opportunity"] = (full["lp_upper_bound"] < practical - TOLERANCE and
                                                               relaxed["binary_feasible_lower_bound"] >= practical - TOLERANCE)
        variants[label] = relaxed
    return {"full_roster": full, "full_denominator": len(case.identifiers), "shared_feasible_starts": int(case.feasible.sum()),
            "relaxations": variants}


def margins(_name, case, endpoint, harm_margin, practical):
    """Trace the same four-control opportunity across predeclared harm and gain margins."""
    last = None
    tiers = []
    gain_grid = sorted({*PRACTICAL_GRID, practical})
    harm_grid = (*sorted({harm_margin, *(number for number in HARM_GRID if number is not None)}), None)
    for margin in harm_grid:
        incumbent = () if last is None else (selected_pattern(case.identifiers, last["activated_ids"]),)
        guards = () if margin is None else ALL
        allowed_harm = 0. if margin is None else margin
        current = solve(case.gains, case.feasible, case.identifiers, endpoint, allowed_harm, guards=guards,
                        seconds=STANDARD_SECONDS if margin == harm_margin else SENSITIVITY_SECONDS,
                        incumbent_patterns=incumbent)
        if last is not None:
            require(current["lp_upper_bound"] >= last["lp_upper_bound"] - TOLERANCE and
                    current["binary_feasible_lower_bound"] >= last["binary_feasible_lower_bound"] - TOLERANCE,
                    "larger allowed companion harm reduced a feasible or relaxed bound")
        current["companion_harm_margin"] = margin
        current["practical_thresholds"] = [{"practical_gain": threshold, "classification": status(current, threshold)}
                                            for threshold in gain_grid]
        tiers.append(current)
        last = current
    return {"full_denominator": len(case.identifiers), "tiers": tiers}


def activation_cap(_name, case, endpoint, harm_margin, practical):
    """Bound the smallest useful cap without attributing untested cap values to a solver."""
    n = len(case.identifiers)
    caps = sorted({0, 1, *(ceil(fraction * n) for fraction in CAP_FRACTIONS)})
    tiers = []
    last = None
    for cap in caps:
        incumbent = () if last is None else (selected_pattern(case.identifiers, last["activated_ids"]),)
        current = solve(case.gains, case.feasible, case.identifiers, endpoint, harm_margin, max_active=cap,
                        seconds=STANDARD_SECONDS if cap == n else SENSITIVITY_SECONDS, incumbent_patterns=incumbent)
        if last is not None:
            require(current["lp_upper_bound"] >= last["lp_upper_bound"] - TOLERANCE and
                    current["binary_feasible_lower_bound"] >= last["binary_feasible_lower_bound"] - TOLERANCE,
                    "larger activation cap reduced a feasible or relaxed bound")
        current["activation_cap"] = cap
        current["cap_fraction_of_roster"] = cap / n
        current["classification"] = status(current, practical)
        tiers.append(current)
        last = current
    impossible_caps = [tier["activation_cap"] for tier in tiers if tier["lp_upper_bound"] < practical - TOLERANCE]
    possible_counts = [len(tier["activated_ids"]) for tier in tiers
                       if tier["binary_feasible_lower_bound"] >= practical - TOLERANCE]
    all_impossible = n in impossible_caps
    return {"full_denominator": n, "tiers": tiers,
            "minimum_practical_activation_bound": {
                "minimum_cap_not_excluded": None if all_impossible else max(impossible_caps, default=-1) + 1,
                "smallest_feasible_witness_count": min(possible_counts, default=None),
                "unrestricted_bound_rules_out_practical_opportunity": all_impossible,
            }}


DISPATCH = {"influence": influence, "constraints": constraints, "margins": margins, "activation-cap": activation_cap}


def analyze(mode, manifest):
    document, provenance = manifest_document(manifest)
    require(len(document["archives"]) == 42 and document["pilot_count"] == 12, "changed E168 benchmark scope")
    for endpoint in ENDPOINTS:
        require(PUBLISHED_SUCCESS[endpoint] <= set(document["archives"]), "missing the published E168 follow-up scope")
    practical, harm_margin = document["practical_gain"], document["harm_margin"]
    archives = {}
    for name, rows in document["archives"].items():
        ids, flags, gains, fallback = archive_rows(rows, 12, CONTROLS, "swapped")
        feas = flags["rule_feasible"] & flags["swap_recorded"]
        adequate = feas & flags["swap_adequate"]
        require(feas.all(), f"an E168 comparison is missing its recorded branch: {name}")
        case = Case(ids, gains, feas, adequate, flags["source_supported"], fallback)
        results = {label: DISPATCH[mode](name, case, endpoint, harm_margin, practical)
                   for endpoint, label in enumerate(ENDPOINTS)}
        archives[name] = {"starts": len(ids), "matched_source": document["source_artifacts"][name],
                          "source_supported_starts": int(case.source.sum()), "adequate_swap_starts": int(adequate.sum()),
                          "pairing_specificity": "adequacy_rule_met" if adequate.sum() >= np.ceil(.75 * len(ids))
                          else "unresolved_control_activity",
                          "actual_common_fallback_regret": dict(zip(ENDPOINTS, fallback.mean(axis=0).tolist(), strict=True)),
                          "endpoints": results}
    settings = {"published_e168_campaign_sha256": PARENT_CAMPAIGN_SHA256, "comparators": list(CONTROLS),
                "pilot_count": document["pilot_count"], "practical_gain": practical, "companion_harm_margin": harm_margin,
                "interpretation": "One hindsight activation per start shared by all controls and endpoints in a solve."}
    if mode == "influence":
        settings["e168_successful_follow_ups"] = {endpoint: sorted(cases) for endpoint, cases in PUBLISHED_SUCCESS.items()}
        settings["leave_one_binary_seconds"] = LEAVE_ONE_SECONDS
    else:
        settings["sensitivity_binary_seconds"] = SENSITIVITY_SECONDS
    if mode == "margins":
        settings["practical_gain_grid"] = sorted({*PRACTICAL_GRID, practical})
        settings["companion_harm_grid"] = [*sorted({harm_margin, *(x for x in HARM_GRID if x is not None)}), None]
    elif mode == "activation-cap":
        settings["cap_grid_rule"] = "Always test zero and one, then round the registered roster fractions up."
        settings["cap_fractions"] = list(CAP_FRACTIONS)
    return {"experiment": MODES[mode], "schema_version": 1, **provenance, "mode": mode, "archives": archives, "settings": settings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=MODES)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    output = analyze(args.mode, args.manifest)
    with args.output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(output, stream, indent=2, allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    main()
