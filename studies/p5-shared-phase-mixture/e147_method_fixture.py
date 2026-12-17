"""Generated-only validation of the E147 phase-mixture scoring rule."""
from types import SimpleNamespace

import numpy as np
from scipy.spatial.distance import cdist, pdist

import frozen_worker as frozen
import strategies_a


def main():
    rng = np.random.default_rng(66147)
    x = rng.uniform(size=(25, 4))
    geometry = SimpleNamespace(distance=cdist(x, x), median=float(np.median(pdist(x))))
    paid = np.arange(0, 25, 2)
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
    signed = np.where(labels >= 0, 2 * labels - 1, 0)
    for covariance, _ in kernels:
        matrix = covariance * (0.75 + 0.25 * np.outer(signed, signed))
        matrix += np.diag(frozen.NOISE + 0.25 * (1 - signed**2))
        assert np.linalg.eigvalsh(matrix)[0] > 0

    outputs = {}
    for method in ("phase_mixture", "phase_mixture_flat"):
        score = strategies_a.scores(method, ctx, labels, {})
        assert score.shape == query.shape and np.isfinite(score).all() and (score >= 0).all()
        np.testing.assert_allclose(score, strategies_a.scores(method, ctx, swapped_names, {}), rtol=0, atol=1e-12)
        np.testing.assert_array_equal(strategies_a.scores(method, ctx, np.full_like(labels, -1), {}), recipe_ei)
        assert np.isfinite(strategies_a.scores(method, ctx, np.where(labels >= 0, 0, -1), {})).all()
        assert not np.allclose(score, strategies_a.scores(method, ctx, swapped_sites, {}))
        outputs[method] = score
    assert not np.allclose(outputs["phase_mixture"], outputs["phase_mixture_flat"])
    print("E147 fabricated covariance, symmetry, fallback, single-class and active-reassignment checks passed")


if __name__ == "__main__":
    main()
