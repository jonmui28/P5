"""Fabricated-only checks for paid-phase information scoring."""

from types import SimpleNamespace

import numpy as np
from scipy.spatial.distance import cdist, pdist

import frozen_worker as frozen
import strategy_b


def reference(ctx, labels, limit, weighted):
    """Direct scalar calculation for a small fixture."""
    def kernel(distance):
        values = []
        for factor in (0.5, 1.5):
            t = distance * np.sqrt(5) / (factor * ctx.geometry.median)
            values.append((1 + t + t * t / 3) * np.exp(-t))
        return float(np.dot(ctx.weights, values))

    best = float(ctx.recipe_ei.max())
    order = np.lexsort((ctx.query, -np.round(ctx.recipe_ei, 12)))[:limit]
    opportunity, factors = [], []
    for position in order:
        x = ctx.query[position]
        influence = [kernel(ctx.geometry.distance[x, index]) for index in ctx.sites]
        usable = sum(w for w, label in zip(influence, labels, strict=True) if label >= 0)
        right = sum(w for w, label in zip(influence, labels, strict=True) if label == 1)
        availability = (1 + usable) / (2 + sum(influence))
        phase = (0.5 + right) / (1 + usable)
        factors.append(4 * availability * phase * (1 - phase))
        values, weights = [], []
        for target, value in zip(ctx.query, ctx.recipe_ei, strict=True):
            if target == x:
                continue
            observed = sum(kernel(ctx.geometry.distance[target, index])
                           for index, label in zip(ctx.sites, labels, strict=True) if label >= 0)
            proposed = kernel(ctx.geometry.distance[target, x])
            values.append((proposed / (1 + observed + proposed)) ** 2)
            weights.append(value if weighted else 1.0)
        opportunity.append(float(np.average(values, weights=weights)))
    result = ctx.recipe_ei.copy()
    result[order] += 0.25 * best * np.array(factors) * np.array(opportunity) / max(opportunity)
    return result


def main():
    rng = np.random.default_rng(66148)
    x = rng.uniform(size=(46, 4))
    geometry = SimpleNamespace(distance=cdist(x, x), median=float(np.median(pdist(x))))
    paid = np.arange(0, 26, 2)
    query = np.setdiff1d(np.arange(len(x)), paid)
    y = np.sin(x[paid, 0] * 6) + np.cos(x[paid, 2] * 5)
    y = (y - y.mean()) / y.std()
    kernels = tuple(frozen.kernel_bank(geometry, paid, query))
    recipe_mean, recipe_ei, weights = frozen.recipe_fit(kernels, y)
    ctx = SimpleNamespace(geometry=geometry, sites=paid, query=query, y=y, kernels=kernels,
                          recipe_mean=recipe_mean, recipe_ei=recipe_ei, weights=weights)
    labels = np.array([1, 0, -1, 1, 0, 1, 0, -1, 0, 1, 0, 0, 1])
    swapped_names = np.where(labels >= 0, 1 - labels, -1)
    swapped_sites = labels.copy()
    swapped_sites[[0, 1]] = swapped_sites[[1, 0]]
    params = {"information_candidates": 7}
    scores = []
    order = frozen.ordered_scores(query, recipe_ei)
    for method in strategy_b.METHODS:
        output = strategy_b.scores(method, ctx, labels, params)
        np.testing.assert_allclose(output, reference(ctx, labels, 7, not method.endswith("_uniform")),
                                   rtol=1e-13, atol=1e-14)
        np.testing.assert_allclose(output, strategy_b.scores(method, ctx, swapped_names, params),
                                   rtol=1e-13, atol=1e-14)
        np.testing.assert_array_equal(output[order[7:]], recipe_ei[order[7:]])
        np.testing.assert_array_equal(strategy_b.scores(method, ctx, np.full_like(labels, -1), params), recipe_ei)
        np.testing.assert_array_equal(strategy_b.scores(method, ctx, labels, {"information_strength": 0}), recipe_ei)
        assert np.isfinite(output).all() and (output >= recipe_ei).all()
        assert np.max(output - recipe_ei) <= 0.25 * recipe_ei.max() + 1e-15
        assert not np.allclose(output, strategy_b.scores(method, ctx, swapped_sites, params))
        scores.append(output)
    assert not np.allclose(*scores)
    print("E148 fabricated reference equation, phase symmetry, matched reassignment, shortlist and bonus bound passed")


if __name__ == "__main__":
    main()
