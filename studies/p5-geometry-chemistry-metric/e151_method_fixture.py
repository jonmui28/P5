"""Fabricated validation for the E151 paired chemistry metric comparison."""
from types import SimpleNamespace

import numpy as np
from scipy.spatial.distance import cdist, pdist

import frozen_worker as frozen
import strategy_e as strategy


def fixture(seed):
    rng = np.random.default_rng(seed)
    composition = rng.dirichlet(np.ones(7), size=49)
    radius = composition @ np.linspace(0.0, 0.5, 7)
    extra = np.column_stack((radius, 0.3 * np.sin(radius)))
    x = np.column_stack((composition, extra))
    sites = np.arange(19)
    query = np.setdiff1d(np.arange(len(x)), sites)
    y = 2.4 * composition[sites, 2] - composition[sites, 5] + np.sin(radius[sites] * 7)
    y = (y - y.mean()) / y.std()
    geometry = SimpleNamespace(composition=composition, x=x, distance=cdist(x, x),
                               median=float(np.median(pdist(x))))
    old = tuple(frozen.kernel_bank(geometry, sites, query))
    mean, ei, w = frozen.recipe_fit(old, y)
    context = SimpleNamespace(geometry=geometry, sites=sites, query=query, y=y, kernels=old,
                              recipe_mean=mean, recipe_ei=ei, weights=w)
    labels = 6 * composition[sites, 0] - 4 * composition[sites, 3] + rng.normal(0, 0.02, len(sites))
    labels[[4, 7, 12]] = np.nan
    return context, labels


def independently_check_weights(context, labels, weights, property_response):
    observed = np.isfinite(labels)
    design = context.geometry.composition[context.sites[observed]]
    design = design - design.mean(axis=0)
    response = context.y[observed] if property_response else labels[observed]
    response = (response - response.mean()) / response.std()
    dimensions = design.shape[1]
    slope = np.linalg.solve(design.T @ design + 0.25 * np.eye(dimensions), design.T @ response)
    raw = 1 + 2 * slope**2 / (1 + np.max(slope**2))
    bank = context.geometry.composition
    squared = np.square(bank[:, None, :] - bank[None, :, :])
    mean_simulated = np.mean(squared @ raw)
    mean_original = np.mean(np.sum(squared, axis=2))
    independently_normalized = raw * mean_original / mean_simulated
    np.testing.assert_allclose(weights, independently_normalized, atol=2e-14, rtol=0)

    transformed = context.geometry.x.copy()
    transformed[:, :dimensions] *= np.sqrt(weights)
    np.testing.assert_allclose(pdist(transformed, metric="sqeuclidean").mean(),
                               pdist(context.geometry.x, metric="sqeuclidean").mean(), rtol=0, atol=1e-14)
    within, cross = strategy.chemistry_kernels(context, weights)[0]
    np.testing.assert_array_equal(np.diag(within), np.ones(len(context.sites)))
    delta = context.geometry.x[context.sites[4]] - context.geometry.x[context.query[2]]
    corrected = np.square(delta[:dimensions]) @ weights + np.sum(np.square(delta[dimensions:]))
    d = np.sqrt(5 * corrected) / (0.5 * context.geometry.median)
    expected = (1 + d + d**2 / 3) * np.exp(-d)
    np.testing.assert_allclose(cross[4, 2], expected, rtol=0, atol=2e-14)


def main():
    ctx, labels = fixture(99151)
    outcomes = []
    for method in ("chemistry_metric", "property_metric"):
        use_property = method == "property_metric"
        weights = strategy.fraction_weights(ctx, labels, property_response=use_property)
        assert np.all((1 / 3 <= weights) & (weights <= 3)) and np.ptp(weights) > 0
        independently_check_weights(ctx, labels, weights, use_property)
        score = strategy.scores(method, ctx, labels, {})
        assert score.shape == ctx.query.shape and np.isfinite(score).all() and (score >= 0).all()
        np.testing.assert_allclose(strategy.scores(method, ctx, -4 * labels + 2, {}), score, rtol=0, atol=2e-13)
        for missing in (np.full_like(labels, np.nan), np.where(np.arange(len(labels)) == 0, 1, np.nan)):
            np.testing.assert_array_equal(strategy.scores(method, ctx, missing, {}), ctx.recipe_ei)
        outcomes.append(score)

    np.testing.assert_array_equal(strategy.scores("chemistry_metric", ctx, np.full_like(labels, 8), {}), ctx.recipe_ei)
    substitute = np.where(np.isfinite(labels), 1000 * np.sin(np.arange(len(labels))), np.nan)
    np.testing.assert_array_equal(strategy.scores("property_metric", ctx, substitute, {}), outcomes[1])
    assert not np.allclose(*outcomes)
    print("E151 fabricated tests passed: primal-vs-dual ridge, exact public distance-scale conservation, independent kernel entry, positive weights, mask parity, and exact fallbacks")


if __name__ == "__main__":
    main()
