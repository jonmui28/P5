"""Compare blinded, counted-lot E114 evidence to author refinement families."""

import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np
from scipy.special import softmax
from scipy.stats import spearmanr


def family(entry):
    group = entry["space_group_number"]
    native = entry["source_phase_label"]
    formula = entry["nominal_formula_text"]
    elements = set(re.findall(r"[A-Z][a-z]?", formula or native))
    if group == 227 and (native.casefold() == "spinel" or ("Cl" in elements and "O" not in elements)):
        return "spinel"
    if group == 225 and formula == "LiCl":
        return "LiCl"
    if group == 227 or group is None:
        return "unresolved"
    if group == 225 and formula is None:
        return "unresolved"
    return "omitted"


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


def correlation(a, b):
    if len(a) < 3 or np.ptp(a) <= 1e-12 or np.ptp(b) <= 1e-12:
        return None
    return float(spearmanr(a, b).statistic)


def classify(author, scores):
    phase_grid = np.asarray(scores["phase_grid_weights"])
    evidence_by_lot = scores["sites_by_lot_id"]
    labs = {str(item["lot_id"]): item for item in author["lots"]}
    if set(evidence_by_lot) != set(labs) or len(labs) != 37:
        raise ValueError("The scan and manual phase receipts must join all 37 exact counted lots.")
    rows = []
    fractions = {}
    for lot_id in sorted(labs, key=int):
        a = labs[lot_id]
        b = evidence_by_lot[lot_id]
        by_family = {name: 0.0 for name in ("spinel", "LiCl", "omitted", "unresolved")}
        terms = []
        for phase in a["phases"]:
            amount = phase["relative_listed_phase_weight_fraction"]
            if amount is None or not np.isfinite(amount) or amount < 0:
                raise ValueError(f"Manual relative weights are unavailable for counted lot {lot_id}.")
            kind = family(phase)
            by_family[kind] += amount
            terms.append({"space_group": phase["space_group_number"], "family": kind,
                          "name": phase["source_phase_label"], "listed_weight": amount})
        if abs(sum(by_family.values()) - 1) > 1e-8:
            raise ValueError(f"Manual relative weights did not normalize for lot {lot_id}.")
        rwp = a["global_profile"]["rwp_percent"]
        coverage = by_family["spinel"] + by_family["LiCl"]
        if by_family["unresolved"] <= 1e-12 and not a["internal_standard_marker"] and rwp is not None:
            fractions[lot_id] = by_family["spinel"]
        posterior = softmax(np.asarray(b["log_evidence"], dtype=float))
        rows.append({
            "lot_id": int(lot_id), "reported_components": terms, "listed_fraction_by_family": by_family,
            "listed_fraction_in_represented_families": coverage, "author_rwp_percent": rwp,
            "e114_profile_agreement": b["profile_agreement"], "e114_evidence_ratio": b["max_min_evidence_ratio"],
            "e114_flat_prior_expected_spinel_score": float(posterior @ phase_grid[:, 0]),
        })
    covered = np.array([row["listed_fraction_in_represented_families"] for row in rows])
    omitted = np.array([row["listed_fraction_by_family"]["omitted"] for row in rows])
    profile = np.array([row["e114_profile_agreement"] for row in rows])
    evidence_ratios = np.array([row["e114_evidence_ratio"] for row in rows])
    model_phase = np.array([row["e114_flat_prior_expected_spinel_score"] for row in rows])
    authors_phase = np.array([row["listed_fraction_by_family"]["spinel"] for row in rows])
    full = covered >= 1 - 1e-10
    return {
        "counted_lots": len(rows), "author_refinement_components": sum(len(row["reported_components"]) for row in rows),
        "unrepresented_any": int(np.sum(omitted > 1e-10)), "unrepresented_majority": int(np.sum(omitted > 0.50)),
        "represented_families_only": int(np.sum(full)),
        "unresolved_family_lots": sum(row["listed_fraction_by_family"]["unresolved"] > 1e-10 for row in rows),
        "median_author_relative_omitted": float(np.median(omitted)),
        "median_profile_agreement": float(np.median(profile)),
        "median_agreement_families_only": float(np.median(profile[full])) if np.any(full) else None,
        "median_agreement_with_omitted_phases": float(np.median(profile[omitted > 1e-10])) if np.any(omitted > 1e-10) else None,
        "coverage_agreement_spearman": correlation(covered, profile),
        "model_author_spinel_score_spearman_all": correlation(model_phase, authors_phase),
        "model_author_spinel_score_spearman_families_only": correlation(model_phase[full], authors_phase[full]),
        "median_model_evidence_ratio": float(np.median(evidence_ratios)),
        "model_ratio_at_most_2_lots": int(np.sum(evidence_ratios <= 2.0)),
        "model_ratio_at_most_1p10_lots": int(np.sum(evidence_ratios <= 1.10)),
        "author_relative_weight_scope": "Listed phases only, as normalized from the same-scan manual refinement.",
        "scope": "Phase family coverage only. Multiple substitutions within the spinel family share one E114 prototype.",
        "lots": rows,
    }, {"spinel_fraction_by_lot_id": fractions,
        "scope": "Counted lots with explicit relative phase-scale weights and supported family classification. No property access."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("annotations", type=Path)
    parser.add_argument("scores", type=Path)
    parser.add_argument("coverage", type=Path)
    parser.add_argument("fractions", type=Path)
    args = parser.parse_args()
    coverage, fractions = classify(json.loads(args.annotations.read_text(encoding="utf-8")),
                                   json.loads(args.scores.read_text(encoding="utf-8")))
    for item in (coverage, fractions):
        item["annotation_sha256"] = hashlib.sha256(args.annotations.read_bytes()).hexdigest()
        item["score_sha256"] = hashlib.sha256(args.scores.read_bytes()).hexdigest()
    write(args.coverage, coverage)
    write(args.fractions, fractions)
    print(json.dumps({k: v for k, v in coverage.items() if k != "lots"}, indent=2))


if __name__ == "__main__":
    main()
