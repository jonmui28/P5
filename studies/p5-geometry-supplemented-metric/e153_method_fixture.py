"""Generated-only checks for the E153 property-anchored geometry supplement."""
from types import SimpleNamespace

import numpy as np
from scipy.spatial.distance import cdist, pdist

import frozen_worker as frozen
import strategy_e as strategy


def main():
    rng = np.random.default_rng(78153)
    comp = rng.dirichlet(np.ones(8), size=45)
    x = np.column_stack((comp, .4 * (comp[:, 0] - comp[:, 6])**2, .12 * comp[:, 5]))
    geometry = SimpleNamespace(composition=comp, x=x, distance=cdist(x, x),
                               median=float(np.median(pdist(x))))
    paid, query = np.arange(16), np.arange(16, len(comp))
    response = comp[paid, 1] - 2 * comp[paid, 2] + 3 * comp[paid, 3]
    y = (response - response.mean()) / response.std()
    kernels = tuple(frozen.kernel_bank(geometry, paid, query))
    mean, ei, weights = frozen.recipe_fit(kernels, y)
    context = SimpleNamespace(geometry=geometry, sites=paid, query=query, y=y, kernels=kernels,
                              recipe_mean=mean, recipe_ei=ei, weights=weights)
    structure = 3 * comp[paid, 5] - comp[paid, 0] + 1.5 * comp[paid, 7]
    structure[[1, 12]] = np.nan
    b_property = strategy.fraction_weights(context, structure, property_response=True)
    b_geometry = strategy.fraction_weights(context, structure, property_response=False)
    supplemented = strategy.supplemented_weights(context, structure)
    np.testing.assert_array_equal(supplemented, .75 * b_property + .25 * b_geometry)
    assert np.all((supplemented >= 1 / 3) & (supplemented <= 3))
    reweighted = x.copy()
    reweighted[:, :comp.shape[1]] *= np.sqrt(supplemented)
    np.testing.assert_allclose(pdist(reweighted, metric="sqeuclidean").mean(),
                               pdist(x, metric="sqeuclidean").mean(), atol=2e-14, rtol=0)

    score = strategy.scores("supplemented_metric", context, structure, {})
    prop = strategy.scores("property_metric", context, structure, {})
    assert np.isfinite(score).all() and not np.allclose(score, prop)
    constant = np.where(np.isfinite(structure), 12.0, np.nan)
    np.testing.assert_array_equal(strategy.scores("supplemented_metric", context, constant, {}), prop)
    np.testing.assert_array_equal(strategy.scores("supplemented_metric", context, np.full(16, np.nan), {}), ei)

    swapped = structure.copy()
    swapped[[2, 3]] = swapped[[3, 2]]
    np.testing.assert_array_equal(strategy.fraction_weights(context, swapped, property_response=True), b_property)
    assert not np.allclose(strategy.scores("supplemented_metric", context, swapped, {}), score)
    assert np.isfinite(strategy.scores("supplemented_metric", context, np.where(np.isfinite(structure),
                                                                            comp[paid, 4], np.nan), {})).all()
    print("E153 fabricated checks passed: exact mixture, nominal distance scale, paid mask control, and property fallback")


if __name__ == "__main__":
    main()
