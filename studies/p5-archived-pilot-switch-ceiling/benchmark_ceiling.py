"""Bound hindsight activation using only matched, already recorded campaign branches."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp

import benchmark_attribution as prior


START = 12
TOTAL = 40
ENDPOINTS = ("early_13_20", "assay_40")
TOLERANCE = 1e-8


def require(condition, message):
    if not condition:
        raise ValueError(message)


def endpoint_values(regret):
    return np.asarray([regret[12:20].mean(), regret[39]])


def validate_path(path, pilot_count, reference=None):
    sites = path["sites"]
    regret = np.asarray(path["regret"], dtype=float)
    require(len(sites) == len(set(sites)) == TOTAL and all(type(site) is int and site >= 0 for site in sites),
            "each branch must contain 40 distinct recorded assay IDs")
    require(regret.shape == (TOTAL,) and np.isfinite(regret).all() and
            np.min(regret) >= -TOLERANCE and (np.diff(regret) <= TOLERANCE).all(),
            "expected nonnegative, nonincreasing recorded confirmed regret")
    assays = None
    if "assays" in path:
        assays = np.asarray(path["assays"], dtype=float)
        require(assays.shape == regret.shape and np.isfinite(assays).all(), "invalid recorded rewards")
        optimum = regret + np.maximum.accumulate(assays)
        require(np.allclose(optimum, optimum[0], rtol=0, atol=TOLERANCE), "regret differs from the recorded rewards")
    prefix = sites[:pilot_count], regret[:pilot_count], None if assays is None else assays[:pilot_count]
    if reference is not None:
        ref_sites, ref_regret, ref_assays = reference
        require(prefix[0] == ref_sites and np.allclose(prefix[1], ref_regret, rtol=0, atol=TOLERANCE),
                "compared branches do not share an actual paid history through the pilot")
        if assays is not None and ref_assays is not None:
            require(np.allclose(prefix[2], ref_assays, rtol=0, atol=TOLERANCE),
                    "shared pilot assays have inconsistent archived rewards")
    return endpoint_values(regret), prefix


def archive_rows(rows, pilot_count, arms, swapped):
    identifiers = [row["id"] for row in rows]
    require(rows and len(set(identifiers)) == len(identifiers), "an archive requires unique registered start IDs")
    available = ("rule_feasible", "source_supported", "swap_adequate")
    flags = {key: np.zeros(len(rows), dtype=bool) for key in available}
    flags["swap_recorded"] = np.zeros(len(rows), dtype=bool)
    gains = np.zeros((len(rows), len(arms), 2))
    falls = np.empty((len(rows), 2))
    for i, row in enumerate(rows):
        for key in available:
            require(type(row[key]) is bool, f"{key} must be an explicit technical verdict")
            flags[key][i] = row[key]
        falls[i], prefix = validate_path(row["fallback"], pilot_count)
        if flags["rule_feasible"][i]:
            needed = {"measured", *arms} - ({swapped} if not flags["swap_adequate"][i] else set())
            active = row.get("active", {})
            require(needed <= set(active), "missing a recorded path on a technically eligible common history")
            flags["swap_recorded"][i] = swapped in active
            measured, _ = validate_path(active["measured"], pilot_count, prefix)
            for column, arm in enumerate(arms):
                if arm in active:
                    comparator, _ = validate_path(active[arm], pilot_count, prefix)
                    gains[i, column] = comparator - measured
    return identifiers, flags, gains, falls


def active_bounds(gain, eligible, identifiers, primary, harm_margin, seconds):
    """Maximize the worst mean over controls using one common activation per start."""
    n, comparators, _ = gain.shape
    companion = 1 - primary
    target = gain[:, :, primary].T / n
    guard = gain[:, :, companion].T / n
    matrix = np.block([[-target, np.ones((comparators, 1))], [-guard, np.zeros((comparators, 1))]])
    right = np.r_[np.zeros(comparators), np.full(comparators, harm_margin)]
    objective = np.r_[np.zeros(n), -1.]
    upper = np.r_[eligible.astype(float), np.inf]
    lower = np.zeros(n + 1)
    relaxed = linprog(objective, A_ub=matrix, b_ub=right, bounds=list(zip(lower, upper, strict=True)), method="highs")
    require(relaxed.success, f"could not calculate the relaxed activation bound: {relaxed.message}")
    integer = milp(objective, integrality=np.r_[np.ones(n), 0.], bounds=Bounds(lower, upper),
                   constraints=LinearConstraint(matrix, -np.inf, right), options={"time_limit": seconds})

    selected = np.zeros(n, dtype=bool)
    achieved = 0.
    used_incumbent = False
    if integer.x is not None:
        rounded = np.rint(integer.x[:n]).astype(bool)
        candidate = float(np.min(target @ rounded))
        if (np.allclose(integer.x[:n], rounded, rtol=0, atol=1e-6) and not np.any(rounded & ~eligible)
                and np.min(guard @ rounded) >= -harm_margin - TOLERANCE and candidate >= 0):
            selected = rounded
            achieved = candidate
            used_incumbent = True
    relaxed_bound = float(-relaxed.fun)
    require(achieved <= relaxed_bound + TOLERANCE, "feasible activation exceeded the relaxed bound")
    return {
        "lp_upper_bound": max(achieved, relaxed_bound),
        "binary_feasible_lower_bound": achieved,
        "activated_ids": [identifier for identifier, activate in zip(identifiers, selected, strict=True) if activate],
        "binary_target_gains": (target @ selected).tolist(),
        "binary_companion_gains": (guard @ selected).tolist(),
        "binary_used_solver_incumbent": used_incumbent,
        "binary_proven_optimal": bool(integer.success and used_incumbent),
        "lp_fractional_activations": int(np.sum((relaxed.x[:n] > 1e-6) & (relaxed.x[:n] < 1 - 1e-6))),
    }


def assess(document):
    """Read technical availability separately from observed gains and evaluate fixed-bank hindsight."""
    pilot = document["pilot_count"]
    require(type(pilot) is int and START <= pilot < TOTAL, "pilot must be one shared paid prefix between 12 and 39")
    controls = tuple(document["comparators"])
    extra = tuple(document.get("controlled_comparators", ()))
    swapped = document.get("swapped_arm", "swapped")
    named = (*controls, *extra, swapped)
    require(controls and len(set(named)) == len(named) and "measured" not in named,
            "require distinct main comparators and a separate reassignment arm name")
    practical = float(document.get("practical_gain", 20))
    harm = float(document.get("harm_margin", 20))
    seconds = float(document.get("binary_seconds", 2))
    require(np.isfinite([practical, harm, seconds]).all() and practical >= 0 and harm >= 0 and seconds > 0,
            "invalid predeclared practical, harm or solver limits")
    all_controls = named
    archives = {}
    for name, rows in document["archives"].items():
        identifiers, flags, gains, fallback = archive_rows(rows, pilot, all_controls, swapped)
        eligible = flags["rule_feasible"]
        recorded = eligible & flags["swap_recorded"]
        adequate = recorded & flags["swap_adequate"]
        active_control = int(adequate.sum()) >= int(np.ceil(.75 * len(rows)))
        scopes = {
            "main": (controls, gains[:, :len(controls)], eligible),
            "controlled_common": (all_controls, gains, recorded),
            "with_adequate_reassignment": (all_controls, gains, adequate),
        }
        results = {}
        for scope, (arms, gain, usable) in scopes.items():
            bounds = {}
            for index, endpoint in enumerate(ENDPOINTS):
                bound = active_bounds(gain, usable, identifiers, index, harm, seconds)
                if bound["lp_upper_bound"] < practical - TOLERANCE:
                    classification = "relaxed_bound_below_practical_margin"
                elif bound["binary_feasible_lower_bound"] >= practical - TOLERANCE:
                    classification = "feasible_hindsight_pattern_reaches_practical_margin"
                else:
                    classification = "bounds_leave_practical_opportunity_unresolved"
                bound["classification"] = classification
                if scope != "main":
                    selected = set(bound["activated_ids"])
                    weak = [identity for identity, active in zip(identifiers, adequate, strict=True)
                            if identity in selected and not active]
                    bound["activated_with_inadequate_swap"] = weak
                    bound["pairing_specificity"] = ("adequacy_rule_met" if active_control and selected and not weak
                                                    else "unresolved_control_activity")
                bounds[endpoint] = bound
            results[scope] = {"comparators": list(arms), "usable_starts": int(usable.sum()), "bounds": bounds}
        archives[name] = {
            "starts": len(identifiers),
            "rule_feasible_starts": int(flags["rule_feasible"].sum()),
            "source_supported_starts": int(flags["source_supported"].sum()),
            "jointly_usable_starts": int((eligible & flags["source_supported"]).sum()),
            "recorded_swap_starts": int(recorded.sum()),
            "adequately_perturbed_starts": int(adequate.sum()),
            "passes_e167_bank_activity_rule": active_control,
            "inadequate_swap_on_usable_ids": [ident for ident, status in zip(identifiers, recorded & ~adequate, strict=True)
                                            if status],
            "shared_fallback_regret": dict(zip(ENDPOINTS, fallback.mean(axis=0).tolist(), strict=True)),
            "scopes": results,
        }
    require(archives, "require one or more independent fixed archive rosters")
    return {
        "pilot_count": pilot, "practical_gain": practical, "companion_harm_margin": harm,
        "source_artifacts": document.get("source_artifacts", {}),
        "interpretation": "Hindsight only. One shared activation per start. Forced fallback starts remain in all means.",
        "archives": archives,
    }


def from_manifest(manifest_path):
    """Recover exactly the E167 method-matched, public calculated histories."""
    payload = manifest_path.read_bytes()
    manifest = json.loads(payload)
    entries = manifest["runs"]
    require(manifest["schema_version"] == 1 and
            tuple(sorted(entry["experiment"] for entry in entries)) == prior.SCOPE and
            "156" in manifest["excluded"], "unexpected or incomplete E167 archived input manifest")
    reference = {}
    archives = {}
    margins = set()
    exclusions = dict(manifest["excluded"])
    included = []
    histories = {}
    evaluator_optima = {}
    for entry in sorted(entries, key=lambda row: row["experiment"]):
        n = entry["experiment"]
        method, ablation, limitation = prior.CONTROLS[n]
        if limitation is not None:
            exclusions[str(n)] = limitation
            continue
        base = manifest_path.parent
        registration = prior.sealed_json(base, entry["registration"], entry["registration_sha256"])
        campaign = prior.sealed_json(base, entry["campaign"], entry["campaign_sha256"])
        bindings = campaign["bindings"]
        require(campaign["experiment"] == registration["experiment"] == n and campaign["mode"] == "campaign" and
                registration["counts"] == prior.COUNTS and set(registration["arms"]) == set(prior.ARMS) and
                registration["method"] == method and registration["ablation_method"] == ablation and
                bindings["registration_sha256"] == entry["registration_sha256"] and
                bindings["worker_sha256"] == registration["runner_sha256"] and
                bindings["strategy_sha256"] == registration["strategy_sha256"] and
                set(campaign["banks"]) == set(registration["banks"]), "campaign and frozen E167 comparison disagree")
        margins.add((registration["inference"]["practical_gain_mev_atom"], registration["inference"]["harm_margin_mev_atom"]))
        included.append(n)
        for bank_name, bank in sorted(campaign["banks"].items()):
            scope = registration["banks"][bank_name]
            family = prior.LINEAGE[bank_name][0]
            count, optimum, trials = bank["rows"], bank["optimum"], bank["trials"]
            scope_id = f"{n}:{bank_name}"
            require(family == scope["family"] and not scope.get("synthetic", False) and
                    count == scope["rows"] and len(trials) == scope["starts"] and np.isfinite(optimum),
                    f"changed fixed public scope for {scope_id}")
            evaluator = scope["evaluation_sha256"]
            seen = histories.setdefault(evaluator, {})
            require(evaluator_optima.setdefault(evaluator, optimum) == optimum,
                    f"changed known optimum under the same evaluator in {scope_id}")
            rows, starts = [], set()
            for position, trial in enumerate(trials):
                paid, arms = trial["paid"], trial["arms"]
                membership = frozenset(paid)
                require(len(paid) == len(membership) == START and membership not in starts and
                        set(arms) == set(prior.ARMS), "missing matched controls or duplicate twelve-counted start")
                starts.add(membership)
                for arm in prior.ARMS:
                    prior.recorded_endpoints(arms[arm], paid, optimum, count, seen)
                _, perturbed, available = prior.pairing_trace(trial, count)
                rows.append({"id": position, "rule_feasible": True, "source_supported": sum(available.values()) > 0,
                             "swap_adequate": sum(perturbed.values()) >= 5, "fallback": arms["recipe_ei"],
                             "active": {arm: arms[arm] for arm in prior.ARMS}})
            archives[scope_id] = rows
            reference[scope_id] = {"experiment": n, "bank": bank_name, "source_family": family,
                                   "registration_sha256": entry["registration_sha256"],
                                   "campaign_sha256": entry["campaign_sha256"], "archive_sha256": entry["archive_sha256"],
                                   "nominal_sha256": scope["nominal_sha256"], "evaluation_sha256": evaluator,
                                   "ordered_starts_sha256": prior.fingerprint([trial["paid"] for trial in trials])}
    require(len(margins) == 1, "expected common frozen practical and companion harm margins")
    practical, harm = margins.pop()
    result = assess({"pilot_count": START, "comparators": ["ablation"],
                     "controlled_comparators": ["nominal", "recipe_ei"],
                     "practical_gain": practical, "harm_margin": harm, "source_artifacts": reference,
                     "archives": archives})
    return {"experiment": 168, "schema_version": 1, "input_manifest_sha256": prior.digest(payload),
            "included_historical_rounds": included, "excluded": exclusions, **result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("matched", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    results = (json.dumps(from_manifest(args.matched), indent=2, allow_nan=False) + "\n").encode()
    with args.output.open("xb") as output:
        output.write(results)


if __name__ == "__main__":
    main()
