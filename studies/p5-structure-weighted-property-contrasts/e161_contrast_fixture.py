"""Fabricated reference checks for the contingent paid-contrast reward mean."""

from types import SimpleNamespace

import numpy as np
from scipy.spatial.distance import cdist, pdist

import frozen_worker as frozen
import strategy_l as strategy


PARAMS = {"contrast_ridge": 0.1, "contrast_match_width": 0.5,
          "contrast_strength": 0.5, "contrast_cap": 0.5}
STRUCTURE, PROPERTY = strategy.METHODS


def example():
    rng = np.random.default_rng(100551)
    x = rng.normal(size=(47, 7))
    geometry = SimpleNamespace(x=x, distance=cdist(x, x), median=float(np.median(pdist(x))))
    sites = np.arange(21)
    query = np.arange(21, len(x))
    y = x[sites, 0] + np.sin(x[sites, 1]) + (x[sites, 2] > 0) + rng.normal(0, 0.25, len(sites))
    y = (y - y.mean()) / y.std()
    kernels = tuple(frozen.kernel_bank(geometry, sites, query))
    _, ei, weights = frozen.recipe_fit(kernels, y)
    return SimpleNamespace(geometry=geometry, sites=sites, query=query, y=y,
                           kernels=kernels, recipe_ei=ei, weights=weights)


def direct_residuals(ctx):
    (short, _), (long, _) = ctx.kernels
    gram = (short + long) / 2 + frozen.NOISE * np.eye(len(ctx.y))
    residual = []
    for i, value in enumerate(ctx.y):
        keep = np.arange(len(ctx.y)) != i
        prediction = gram[i, keep] @ np.linalg.solve(gram[np.ix_(keep, keep)], ctx.y[keep])
        residual.append(value - prediction)
    return np.asarray(residual)


def reference(ctx, values, available):
    """Estimate the mean with an augmented least-squares problem."""
    pair_info = []
    scale = ctx.geometry.median
    spread = values[available].std()
    for i in range(len(ctx.y) - 1):
        for j in range(i + 1, len(ctx.y)):
            difference = (ctx.geometry.x[ctx.sites[i]] - ctx.geometry.x[ctx.sites[j]]) / scale
            distance = np.linalg.norm(difference)
            base = np.exp(-0.5 * distance**2)
            similarity = None
            if available[i] and available[j] and spread > 0:
                similarity = np.exp(-0.5 * ((values[i] - values[j]) / (0.5 * spread))**2)
            pair_info.append((difference, ctx.y[i] - ctx.y[j], base, similarity))

    total_observed = sum(base for _, _, base, a in pair_info if a is not None)
    mean = sum(base * a for _, _, base, a in pair_info if a is not None) / total_observed
    w = np.array([base if a is None else base * (1 + 0.5 * (a - mean))
                  for _, _, base, a in pair_info])
    np.testing.assert_allclose(w.sum(), sum(base for _, _, base, _ in pair_info), atol=6e-13, rtol=0)
    w = np.sqrt(w / w.sum())
    design = np.stack([difference for difference, _, _, _ in pair_info])
    differences = np.array([contrast for _, contrast, _, _ in pair_info])
    eye = np.eye(design.shape[1])
    slope = np.linalg.lstsq(np.vstack((w[:, None] * design, np.sqrt(0.1) * eye)),
                            np.r_[w * differences, np.zeros(len(eye))], rcond=None)[0]

    # Condition each unchanged GP with a direct covariance solve for both outputs.
    coordinates = ctx.geometry.x
    center = coordinates[ctx.sites].mean(axis=0)
    bound = 0.5 * ctx.y.std()
    trend = np.clip((coordinates - center) @ slope / scale, -bound, bound)
    residual = ctx.y - trend[ctx.sites]
    ei = np.zeros(len(ctx.query))
    for weight, (covariance, cross) in zip(ctx.weights, ctx.kernels, strict=True):
        gram = covariance + frozen.NOISE * np.eye(len(ctx.y))
        mean = trend[ctx.query] + cross.T @ np.linalg.solve(gram, residual)
        variance = 1 - np.sum(cross * np.linalg.solve(gram, cross), axis=0)
        ei += weight * frozen.normal_ei(mean, np.sqrt(np.maximum(variance, 1e-12)), ctx.y.max())
    return slope, ei


def main():
    ctx = example()
    marker = ctx.geometry.x[ctx.sites, 2].copy()
    marker[::5] = np.nan
    available = np.isfinite(marker)
    expected_slope, expected_ei = reference(ctx, marker, available)
    np.testing.assert_allclose(strategy.fit_trend(ctx, marker, available, 0.1, 0.5, 0.5),
                               expected_slope, atol=3e-14, rtol=0)
    measured = strategy.scores(STRUCTURE, ctx, marker, PARAMS)
    np.testing.assert_allclose(measured, expected_ei, atol=3e-14, rtol=0)
    np.testing.assert_allclose(strategy.scores(STRUCTURE, ctx, 19 - 2 * marker, PARAMS),
                               measured, atol=3e-14, rtol=0)

    residuals = direct_residuals(ctx)
    np.testing.assert_allclose(strategy.reward_residuals(ctx), residuals, atol=3e-14, rtol=0)
    _, expected_property = reference(ctx, residuals, available)
    matched = strategy.scores(PROPERTY, ctx, marker, PARAMS)
    np.testing.assert_allclose(matched, expected_property, atol=3e-14, rtol=0)
    np.testing.assert_array_equal(strategy.scores(PROPERTY, ctx, 19 - 2 * marker, PARAMS), matched)
    assert np.max(np.abs(measured - matched)) > 1e-6

    unweighted = strategy.scores(STRUCTURE, ctx, marker, dict(PARAMS, contrast_strength=0.0))
    for observation in (np.full(len(ctx.y), np.nan), np.ones(len(ctx.y))):
        np.testing.assert_array_equal(strategy.scores(STRUCTURE, ctx, observation, PARAMS), unweighted)
    np.testing.assert_allclose(strategy.scores(STRUCTURE, ctx, marker, dict(PARAMS, contrast_cap=0.0)),
                               ctx.recipe_ei, atol=3e-14, rtol=0)
    print("Fabricated contrast-mean checks passed for trend, residual EI, and fallback.")


if __name__ == "__main__":
    main()
