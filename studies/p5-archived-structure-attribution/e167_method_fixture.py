"""Fabricated checks for the E167 archived paired-attribution audit."""

from decimal import Decimal

import numpy as np

import benchmark_attribution as benchmark


def trial(first, weak=False):
    paid = list(range(first, first + 12))
    rewards = {"recipe_ei": 1.0, "measured": 4.0, "nominal": 2.0, "swapped": 2.5, "ablation": 3.0}
    arms = {}
    for i, arm in enumerate(benchmark.ARMS):
        assays = [0.0] * 12 + [rewards[arm]] * 28
        arms[arm] = {"sites": paid + list(range(20 + 35 * i, 48 + 35 * i)), "assays": assays,
                     "regret": (10 - np.maximum.accumulate(assays)).tolist()}
    trace = []
    for count in range(12, 40):
        choices = {arm: path["sites"][count] for arm, path in arms.items()}
        trace.append({"assays_paid": count, "choices": choices, "known_labels": count,
                      "effective_swap": 0 if weak else count // 2})
    return {"paid": paid, "arms": arms, "trace": trace}


def main():
    audited_bank = {"rows": 210, "optimum": 10.0, "trials": [trial(0), trial(1), trial(2)]}
    scope = {"rows": 210, "starts": 3, "family": "fixture", "nominal_sha256": "nom", "evaluation_sha256": "eval"}

    def audit(property_only, bank=audited_bank):
        return benchmark.audit_bank(bank, scope, property_only, 1.0, 1.0, 0.01,
                                    np.random.default_rng(5167), {}, draws=200)

    result = audit(True)
    for endpoint in benchmark.ENDPOINTS:
        contrasts = result["contrasts"]
        assert contrasts["measured_vs_ei"][endpoint]["interval"] == [3.0, 3.0]
        assert contrasts["property_vs_ei"][endpoint]["interval"] == [2.0, 2.0]
        assert contrasts["measured_vs_property"][endpoint]["interval"] == [1.0, 1.0]
        assert result["endpoints"][endpoint]["claim"] == "practical_gain_attributed_to_correctly_paired_structure"
        assert result["endpoints"][endpoint]["matched_property_headroom_at_least_practical_margin"]
        for row in result["paired_starts"]:
            effect = row["contrasts_decimal_mev_atom"][endpoint]
            assert Decimal(effect["measured_vs_ei"]) == (Decimal(effect["property_vs_ei"]) +
                                                         Decimal(effect["measured_vs_property"]))
    assert result["activity"]["active_starts"] == result["activity"]["required_active_starts"] == 3
    assert result["activity"]["windows"]["early"]["active_swap_decisions"] == 24

    missing = audit(False)
    assert "measured_vs_property" not in missing["contrasts"]
    assert "measured_vs_structural_variant" in missing["contrasts"]
    assert missing["endpoints"]["early"]["claim"] == "no_structure_free_matched_counterfactual"
    weak = audit(True, audited_bank | {"trials": [trial(0, True), trial(1), trial(2)]})
    assert weak["activity"]["active_starts"] == 2 and not weak["activity"]["passes_original_activity_rule"]
    assert weak["endpoints"]["early"]["claim"] == "gain_vs_ei_with_incremental_structure_unestablished"
    assert weak["contrasts"] == result["contrasts"]

    assert benchmark.interval_label(-22, -31, -8, 20)["status"] == "practical_harm"
    assert benchmark.interval_label(2, -3, 12, 20)["status"] == "within_practical_margin"
    assert benchmark.interval_label(0, -25, 25, 20)["status"] == "indeterminate_at_practical_margin"
    fractional = dict(zip(benchmark.ARMS, map(Decimal, ["19.12345234", "0.12312324", "0", "50", "0.001"])))
    effect = benchmark.exact_contrasts(fractional, True)
    assert effect["property_vs_ei"] + effect["measured_vs_property"] == effect["measured_vs_ei"]

    corrupt = trial(0)
    corrupt["arms"]["measured"]["regret"][19] += 0.1
    try:
        audit(True, audited_bank | {"trials": [corrupt, trial(1), trial(2)]})
    except ValueError as error:
        assert "confirmed regret" in str(error)
    else:
        raise AssertionError("corrupt recorded regret must fail before decomposition")

    lines = benchmark.lineage_summary([{"experiment": i, "banks": {"fixture": result}} for i in (1, 2)])
    assert lines["fixture"]["repeated_trial_rows"] == 6
    assert lines["fixture"]["unique_start_memberships_within_exact_evaluators"] == 3
    print("E167 fabricated checks passed for exact regret, paired decomposition, controls and lineage repeats.")


if __name__ == "__main__":
    main()
