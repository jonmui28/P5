"""Exercise the E149 gradient, kernel, fallbacks, and release-size scoring."""
from time import perf_counter
from types import SimpleNamespace

import numpy as np
from scipy.spatial.distance import cdist, pdist

import frozen_worker as frozen
import strategy_c as strategy


def context(x, paid_count):
    geometry = SimpleNamespace(x=x, distance=cdist(x, x), median=float(np.median(pdist(x))))
    sites = np.arange(paid_count)
    query = np.setdiff1d(np.arange(len(x)), sites)
    y = np.sin(7 * x[sites, 0]) + np.cos(5 * x[sites, 1] - x[sites, 2])
    y = (y - y.mean()) / y.std()
    kernels = tuple(frozen.kernel_bank(geometry, sites, query))
    return SimpleNamespace(geometry=geometry, sites=sites, query=query, y=y,
                           recipe_ei=frozen.recipe_fit(kernels, y)[1])


def verify_gradient(ctx, labels):
    observed = np.isfinite(labels)
    anchors = ctx.geometry.x[ctx.sites[observed]]
    y = labels[observed]
    y = (y - y.mean()) / y.std()
    h = 0.5 * ctx.geometry.median
    point = ctx.geometry.x[-1]

    def smooth(site):
        w = np.exp(-0.5 * np.sum(((anchors - site) / h)**2, axis=1))
        return (w @ y) / (1 + w.sum())

    steps = np.eye(len(point)) * 1e-6
    numeric = np.asarray([(smooth(point + step) - smooth(point - step)) / 2e-6 for step in steps])
    q = np.linalg.norm(numeric) * h
    expected = 1 / (1 + 0.5 * q / (1 + q))
    np.testing.assert_allclose(strategy.length_factors(ctx, labels)[-1], expected, rtol=0, atol=2e-10)


def main():
    rng = np.random.default_rng(289149)
    x = rng.uniform(size=(41, 6))
    ctx = context(x, 16)
    labels = np.sin(ctx.geometry.x[ctx.sites, 0] * 9) + 0.5 * ctx.geometry.x[ctx.sites, 1]
    labels[[0, 9]] = np.nan
    verify_gradient(ctx, labels)
    factors = strategy.length_factors(ctx, labels)
    terms = strategy.metric_terms(ctx.geometry.distance, factors, factors, x.shape[1], ctx.geometry.median)
    for multiplier in (0.5, 1.5):
        matrix = strategy.matern(terms, multiplier)
        assert np.linalg.eigvalsh(matrix).min() > 0
        np.testing.assert_array_equal(np.diag(matrix), np.ones(len(x)))
    assert np.all((2 / 3 <= factors) & (factors <= 1)) and np.ptp(factors) > 0
    methods = "volume_gradient", "volume_gradient_global"
    results = []
    for method in methods:
        score = strategy.scores(method, ctx, labels, {})
        assert score.shape == ctx.query.shape and np.isfinite(score).all() and (score >= 0).all()
        np.testing.assert_allclose(strategy.scores(method, ctx, -3 * labels + 5, {}), score, rtol=0, atol=2e-13)
        for invalid in (np.full_like(labels, np.nan), np.full_like(labels, 4.0),
                        np.where(np.arange(len(labels)) == 0, 1.0, np.nan)):
            np.testing.assert_array_equal(strategy.scores(method, ctx, invalid, {}), ctx.recipe_ei)
        shuffled = labels.copy()
        shuffled[[1, 2, 3]] = shuffled[[2, 3, 1]]
        assert not np.allclose(strategy.scores(method, ctx, shuffled, {}), score)
        results.append(score)
    assert not np.allclose(*results)

    large = context(rng.uniform(size=(1036, 22)), 40)
    labels_large = rng.normal(size=40)
    begin = perf_counter()
    for _ in range(64):
        strategy.scores("volume_gradient", large, labels_large, {})
    print(f"E149 fabricated checks passed. 1,036 nominees and 40 paid, {1000 * (perf_counter() - begin) / 64:.2f} ms per score.")


if __name__ == "__main__":
    main()
