"""Check shared opportunity constraints on invented historical gains."""

from itertools import product

import numpy as np

from benchmark_ceiling import active_bounds
from ceiling_extensions import ALL, Case, concentration, leave_one, solve


def repeated_comparisons(early, final):
    paired = np.column_stack((early, final))
    return np.repeat(paired[:, None, :], len(ALL), axis=1).astype(float)


def fabricated_case(early, final):
    gains = repeated_comparisons(early, final)
    n = len(gains)
    return Case(list(range(n)), gains, np.ones(n, dtype=bool), np.ones(n, dtype=bool),
                np.ones(n, dtype=bool), np.full((n, 2), 100.))


def exact_binary(gain, allowed, endpoint, harm, target=ALL, guards=ALL, cap=None):
    means = []
    for mask in product((False, True), repeat=len(allowed)):
        chosen = np.asarray(mask)
        if (chosen & ~allowed).any() or (cap is not None and chosen.sum() > cap):
            continue
        average = gain[chosen].sum(axis=0) / len(allowed)
        if (average[np.asarray(guards, dtype=int), 1 - endpoint] >= -harm).all():
            means.append(average[np.asarray(target), endpoint].min())
    return max(means)


def check_influence():
    case = fabricated_case([90, 10, -20], [0, 0, 0])
    full = active_bounds(case.gains, case.feasible, case.identifiers, 0, 20., 2.)
    np.testing.assert_allclose(full["binary_feasible_lower_bound"], 100 / 3)
    largest = concentration(case.gains, np.array([True, True, False]), 0)["ablation"]
    assert largest["top_one_share_of_positive_gain"] == .9
    np.testing.assert_allclose(largest["effective_positive_starts"], 1 / (.9 ** 2 + .1 ** 2))
    left = leave_one(case, 0, 20., 20., full)
    assert left["fixed_witness_remains_practical_count"] == left["reoptimized_feasible_practical_count"] == 2
    assert left["reoptimized_below_practical_count"] == 1
    np.testing.assert_allclose([row["fixed_binary_gain"] for row in left["omissions"]], [5., 45., 50.])
    np.testing.assert_allclose([row["fixed_binary_gain_with_original_denominator"] for row in left["omissions"]],
                               [10. / 3, 30., 100. / 3])
    assert not left["omissions"][2]["selected_in_fixed_pattern"]

    case = fabricated_case([90, 10], [-60, 40])
    full = active_bounds(case.gains, case.feasible, case.identifiers, 0, 20., 2.)
    drop = leave_one(case, 0, 20., 20., full)["omissions"][1]
    assert not drop["fixed_pattern_still_companion_safe"]
    np.testing.assert_allclose(drop["reoptimized"]["lp_upper_bound"], 30.)
    assert drop["reoptimized"]["binary_feasible_lower_bound"] == 0.
    assert drop["reoptimized"]["classification"] == "bounds_leave_practical_opportunity_unresolved"


def check_bounds():
    rng = np.random.default_rng(169)
    gain = rng.integers(-50, 65, size=(7, 4, 2)).astype(float)
    allowed = np.array([True, True, False, True, False, True, True])
    for endpoint in (0, 1):
        current = solve(gain, allowed, list(range(len(gain))), endpoint, 20)
        original = active_bounds(gain, allowed, list(range(len(gain))), endpoint, 20, 2.)
        for key in ("lp_upper_bound", "binary_feasible_lower_bound"):
            np.testing.assert_allclose(current[key], original[key], atol=1e-8, rtol=0)
        np.testing.assert_allclose(current["binary_feasible_lower_bound"], exact_binary(gain, allowed, endpoint, 20.))
        assert 2 not in current["activated_ids"] and 4 not in current["activated_ids"]


if __name__ == "__main__":
    check_bounds()
    check_influence()
    print("Original bounds, fabricated binary enumeration, concentrated influence, and denominator handling verified.")
