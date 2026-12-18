"""Fabricated reference checks for the contingent repeat-avoidance policy."""

from types import SimpleNamespace

import numpy as np
from scipy.spatial.distance import cdist, pdist

import frozen_worker as frozen
import strategy_j as strategy


PARAMS = {"diversity_assays": [14, 16, 18, 20, 24, 28, 32, 36],
          "diversity_shortlist": 20, "readout_match_width": 0.5,
          "separation_fraction": 0.25, "exclusion_strength": 0.5}
STRUCTURE, PROPERTY = strategy.METHODS


def example(x, paid_count):
    geometry = SimpleNamespace(distance=cdist(x, x), median=float(np.median(pdist(x))))
    sites = np.arange(paid_count)
    query = np.arange(paid_count, len(x))
    y = np.cos(sites * 0.73)
    return SimpleNamespace(geometry=geometry, sites=sites, query=query, y=y,
                           kernels=tuple(frozen.kernel_bank(geometry, sites, query)),
                           recipe_ei=np.linspace(0.91, 0.17, len(query)))


def reference(ctx, values, mask):
    """Use scalar loops to check marker matches and query clearances."""
    known = np.flatnonzero(mask)
    difference_scale = values[known].std() if len(known) else 0
    paid_overlap = np.zeros(len(ctx.sites))
    if difference_scale > 0:
        for i in known:
            for j in known:
                distance = ctx.geometry.distance[ctx.sites[i], ctx.sites[j]]
                proxy = distance / (distance + 0.25 * ctx.geometry.median)
                marker_gap = (values[i] - values[j]) / (0.5 * difference_scale)
                paid_overlap[i] = max(paid_overlap[i], proxy * np.exp(-0.5 * marker_gap**2))

    candidates = frozen.ordered_scores(ctx.query, ctx.recipe_ei)[:PARAMS["diversity_shortlist"]]

    def clearance(index):
        return min(ctx.geometry.distance[site, ctx.query[index]] / (1 + 0.5 * paid_overlap[i])
                   for i, site in enumerate(ctx.sites))

    chosen = max(candidates, key=lambda i: round(clearance(i), 12))
    return ctx.query[chosen], paid_overlap


def selected(ctx, method, labels):
    score = strategy.scores(method, ctx, labels, PARAMS)
    return ctx.query[frozen.ordered_scores(ctx.query, score)[0]]


def main():
    # The two paid recipes at 0 and 10 look alike, so the alternative gap
    # beside the distinct readout at 20 wins over the wider geometric gap.
    x = np.r_[0, 10, 20, np.arange(100, 110), 5, 16][:, None]
    ctx = example(x, 13)
    labels = np.r_[0.0, 0.0, 100.0, np.full(10, np.nan)]
    assert selected(ctx, STRUCTURE, np.full(13, np.nan)) == 13
    assert selected(ctx, STRUCTURE, labels) == 14
    assert selected(ctx, STRUCTURE, np.zeros(13)) == 13
    assert selected(ctx, STRUCTURE, np.r_[0.0, np.full(12, np.nan)]) == 13

    rng = np.random.default_rng(43919)
    for paid_count in (13, 15, 19, 23, 31, 35):
        ctx = example(rng.normal(size=(90, 8)), paid_count)
        labels = rng.normal(size=paid_count)
        labels[::3] = np.nan
        available = np.isfinite(labels)
        expected, overlap = reference(ctx, labels, available)
        np.testing.assert_allclose(strategy.redundancy(ctx, labels, available, 0.5, 0.25),
                                   overlap, atol=2e-15, rtol=0)
        assert selected(ctx, STRUCTURE, labels) == expected
        assert selected(ctx, STRUCTURE, 13 - 4 * labels) == expected
        property_expected, _ = reference(ctx, strategy.reward_residuals(ctx), available)
        assert selected(ctx, PROPERTY, labels) == property_expected
        assert selected(ctx, PROPERTY, -7 * labels) == property_expected

    ctx = example(rng.normal(size=(90, 8)), 12)
    for method in strategy.METHODS:
        np.testing.assert_array_equal(strategy.scores(method, ctx, ctx.y, PARAMS), ctx.recipe_ei)
    print("Fabricated E159 checks passed for all-paid matching, selection, and fallback.")


if __name__ == "__main__":
    main()
