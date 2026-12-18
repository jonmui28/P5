"""Exercise report estimands with fabricated, bounded examples."""

from paper_metrics import headroom_diagnostic, lineage_diagnostic, pairing_diagnostic


def fake(source, direct, matched):
    controls = {arm: {w: {"mean": value} for w in ("early", "final")}
                for arm, value in {"recipe_ei": 40, "ablation": 30, "nominal": 10, "swapped": 40}.items()}
    contrasts = {arm: {w: {"mean": value, "status": "within_practical_margin",
                          "rules_out_gain_at_margin": True} for w in ("early", "final")}
                 for arm, value in {"measured_vs_ei": direct, "measured_vs_property": matched,
                                    "measured_vs_swapped": 0}.items()}
    activity = {"passes_original_activity_rule": True, "starts": 4, "active_starts": 3,
                "windows": {t: {"active_swap_decisions": 8, "decisions": 32} for t in ("early", "later")}}
    return {"source_family": source, "regret": controls, "contrasts": contrasts, "activity": activity,
            "starts": 4, "endpoints": {w: {"matched_property_headroom_at_least_practical_margin": True}
                                      for w in ("early", "final")}}


case = fake("aflow", 30, 5)
tape = {"162:aflow": {"scopes": {"controlled_common": {"bounds": {w: {
    "lp_upper_bound": 5, "binary_feasible_lower_bound": 4} for w in ("early_13_20", "assay_40")}}}}}
assert headroom_diagnostic({"162:aflow": ({}, case)}, tape)["162:aflow"]["endpoints"]["early"]["diagnosis"] == "no_headroom_even_with_zero_regret"
case["regret"]["nominal"]["early"]["mean"] = 40
assert headroom_diagnostic({"162:aflow": ({}, case)}, tape)["162:aflow"]["endpoints"]["early"]["diagnosis"] == "headroom_exists_but_recorded_continuations_insufficient"
sample = {"162:aflow": ({}, case), "153:aflow": ({}, case), "164:li": ({}, fake("li", 0, -5))}
assert lineage_diagnostic(sample)["lineage_weighted_descriptive"]["early"]["matched_property"] == 0
assert lineage_diagnostic(sample)["case_weighted_descriptive"]["early"]["matched_property"] > 0
assert pairing_diagnostic(sample)["threshold_groups"]["adequate"]["by_endpoint"]["early"]["headroom_and_matched_upper_below_margin"] == 3
print("Verified ideal regret floor, lineage reweighting, and pairing summaries on fabricated cases.")
