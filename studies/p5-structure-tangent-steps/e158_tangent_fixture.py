"""Fabricated checks for the contingent E158 tangent-step policy."""

from types import SimpleNamespace

import numpy as np
from scipy.spatial.distance import cdist, pdist

import frozen_worker as frozen
import strategy_i as strategy


PARAMS = {"tangent_assays": [13, 15, 17, 19, 23, 27, 31, 35, 39],
          "tangent_neighbors": 8, "tangent_shortlist": 12, "tangent_ridge": 1.0}
STRUCTURE, PROPERTY = strategy.METHODS


def example(seed, n_paid=12):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(70, 18))
    geometry = SimpleNamespace(x=x, distance=cdist(x, x), median=float(np.median(pdist(x))))
    sites = np.arange(n_paid)
    query = np.arange(n_paid, len(x))
    y = rng.normal(size=n_paid)
    return SimpleNamespace(geometry=geometry, sites=sites, query=query, y=y,
                           kernels=tuple(frozen.kernel_bank(geometry, sites, query)),
                           recipe_ei=rng.uniform(size=len(query)))


def reference(ctx, source, available, params):
    """Build the expected shortlist with a direct primal linear solve."""
    observed = np.flatnonzero(available)
    anchor = min(observed, key=lambda i: (-round(ctx.y[i], 12), ctx.sites[i]))
    others = sorted((i for i in observed if i != anchor),
                    key=lambda i: (round(ctx.geometry.distance[ctx.sites[anchor], ctx.sites[i]], 12),
                                   ctx.sites[i]))[:params["tangent_neighbors"]]
    offsets = ctx.geometry.x[ctx.sites[others]] - ctx.geometry.x[ctx.sites[anchor]]
    offsets /= ctx.geometry.median
    weights = np.exp(-np.linalg.norm(offsets, axis=1)**2 / 2)
    differences = (source[others] - source[anchor]) / source[observed].std()
    gram = offsets.T @ (offsets * weights[:, None])
    rhs = offsets.T @ (weights * differences)
    g = np.linalg.solve(gram + params["tangent_ridge"] * np.eye(gram.shape[0]), rhs)
    shortlist = frozen.ordered_scores(ctx.query, ctx.recipe_ei)[:params["tangent_shortlist"]]

    def slope(i):
        direction = ctx.geometry.x[ctx.query[i]] - ctx.geometry.x[ctx.sites[anchor]]
        return round(abs(g @ direction) / np.linalg.norm(direction), 12)

    ranked = sorted(shortlist, key=slope)
    included = ranked[:(len(shortlist) + 1) // 2]
    expected = np.full(ctx.recipe_ei.shape, -1.0)
    expected[included] = ctx.recipe_ei[included]
    return expected


def reference_residuals(ctx):
    (short, _), (long, _) = ctx.kernels
    gram = (short + long) / 2 + frozen.NOISE * np.eye(len(ctx.y))
    result = []
    for omit, actual in enumerate(ctx.y):
        keep = np.arange(len(ctx.y)) != omit
        prediction = gram[omit, keep] @ np.linalg.solve(gram[np.ix_(keep, keep)], ctx.y[keep])
        result.append(actual - prediction)
    return np.asarray(result)


def main():
    ctx = example(2189)
    labels = ctx.geometry.x[ctx.sites, 0].copy()
    labels[[0, 2, 5]] = np.nan
    available = np.isfinite(labels)
    expected = reference(ctx, labels, available, PARAMS)
    measured = strategy.scores(STRUCTURE, ctx, labels, PARAMS)
    np.testing.assert_array_equal(measured, expected)
    np.testing.assert_array_equal(strategy.scores(STRUCTURE, ctx, 17 - 4 * labels, PARAMS), measured)
    residual = reference_residuals(ctx)
    np.testing.assert_allclose(strategy.reward_residuals(ctx), residual, atol=2e-14, rtol=0)
    property_only = strategy.scores(PROPERTY, ctx, labels, PARAMS)
    np.testing.assert_array_equal(property_only, reference(ctx, residual, available, PARAMS))
    np.testing.assert_array_equal(strategy.scores(PROPERTY, ctx, -7 * labels, PARAMS), property_only)
    assert not np.array_equal(measured, property_only)

    ctx = example(2190, 13)
    labels = ctx.geometry.x[ctx.sites, 0]
    for method in strategy.METHODS:
        np.testing.assert_array_equal(strategy.scores(method, ctx, labels, PARAMS), ctx.recipe_ei)

    ctx = example(2191)
    labels = np.full(len(ctx.y), np.nan)
    for method in strategy.METHODS:
        np.testing.assert_array_equal(strategy.scores(method, ctx, labels, PARAMS), ctx.recipe_ei)
    labels[[2, 4]] = [3, -2]
    one_contrast = strategy.scores(STRUCTURE, ctx, labels, PARAMS)
    np.testing.assert_array_equal(one_contrast, reference(ctx, labels, np.isfinite(labels), PARAMS))
    np.testing.assert_array_equal(strategy.scores(STRUCTURE, ctx, np.zeros(len(ctx.y)), PARAMS), ctx.recipe_ei)
    print("Fabricated E158 checks passed for the direct slope reference, LOO refits and fallback conditions.")


if __name__ == "__main__":
    main()
