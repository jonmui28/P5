"""Check supervised splits and the reward-only leaves on fabricated data."""

from types import SimpleNamespace

import numpy as np
from scipy.spatial.distance import cdist

import frozen_worker as frozen
import strategy_m as strategy


def weighted_sse(values, weight):
    if weight.sum() == 0:
        return 0.0
    return weight @ (values - np.average(values, weights=weight)) ** 2


def reference_split(x, y, z, known, weights, order, minimum, influence):
    candidates = {}
    base = weighted_sse(y, weights) + influence * weighted_sse(z, weights * known)
    for feature in order:
        values = np.unique(x[:, feature])
        for lower, upper in zip(values[:-1], values[1:], strict=True):
            threshold = .5 * (lower + upper)
            left = x[:, feature] <= threshold
            if min(left.sum(), (~left).sum()) < minimum:
                continue
            error = sum(weighted_sse(y[mask], weights[mask]) +
                        influence * weighted_sse(z[mask], weights[mask] * known[mask]) for mask in (left, ~left))
            candidates.setdefault(feature, []).append((base - error, feature, threshold))
    candidates = list(candidates.values())[:int(np.ceil(np.sqrt(x.shape[1])))]
    _, feature, threshold = max(option for trials in candidates for option in trials)
    return feature, threshold


def fixture():
    rng = np.random.default_rng(123)
    x = rng.normal(size=(60, 6))
    x[:, 3] = x[:, 3] > 0
    x[:, 4] = 1
    sites = np.arange(16)
    q = np.arange(16, len(x))
    y = np.sin(x[sites, 0]) + .4 * x[sites, 1]
    y = (y - y.mean()) / y.std()
    distance = cdist(x, x)
    geometry = SimpleNamespace(x=x, distance=distance, median=np.median(distance[np.triu_indices(len(x), 1)]))
    kernels = tuple(frozen.kernel_bank(geometry, sites, q))
    context = SimpleNamespace(geometry=geometry, sites=sites, query=q, y=y, kernels=kernels)
    structural = np.where(x[sites, 1] > 0, 2.2, -1.2) + .1 * x[sites, 3]
    structural[[2, 7, 9]] = np.nan
    return context, structural


def main():
    context, labels = fixture()
    x = context.geometry.x[context.sites]
    x_query = context.geometry.x[context.query]
    influence = .35
    params = {"trees": 16, "seed": 162, "min_leaf": 2, "max_depth": 3, "leaf_prior": 2.0,
              "auxiliary_weight": influence}
    aux, known = strategy.auxiliary_target(strategy.STRUCTURE, context, labels)
    weights = np.array([1, 3, 1, 1, 2, 1, 3, 2, 1, 1, 2, 1, 1, 2, 1, 2], dtype=float)
    order = np.array([4, 2, 1, 0, 3, 5])
    expected = reference_split(x, context.y, aux, known, weights, order, 2, influence)
    np.testing.assert_array_equal(
        strategy.best_split(x, context.y, aux, known, weights, order, 2, influence), expected)

    leaf_only = params | {"max_depth": 0}
    masses = weights.sum()
    y = context.y
    weighted_mean = np.average(y, weights=weights)
    mean = weights @ y / (masses + 2)
    variance = (weights @ (y - weighted_mean) ** 2 + 2) / ((masses + 2) * (masses ** 2 / (weights @ weights) + 2))
    leaf_score = frozen.normal_ei(mean, np.sqrt(variance), y.max())
    actual = strategy.tree_improvement(x, x_query, y, aux, known, weights, np.empty((0, x.shape[1])), leaf_only)
    np.testing.assert_allclose(actual, leaf_score, atol=1e-12, rtol=0)

    structure = strategy.scores(strategy.STRUCTURE, context, labels, params)
    property_only = strategy.scores(strategy.PROPERTY, context, labels, params)
    assert not np.allclose(structure, property_only) and np.isfinite(structure).all()
    np.testing.assert_array_equal(structure, strategy.scores(strategy.STRUCTURE, context, labels, params))
    np.testing.assert_array_equal(structure, strategy.scores(strategy.STRUCTURE, context, 3 - 2 * labels, params))
    swapped = labels.copy()
    swapped[known] = labels[known][::-1]
    assert not np.allclose(structure, strategy.scores(strategy.STRUCTURE, context, swapped, params))
    np.testing.assert_array_equal(property_only, strategy.scores(strategy.PROPERTY, context, swapped, params))

    missing = np.full_like(labels, np.nan)
    np.testing.assert_array_equal(strategy.scores(strategy.PROPERTY, context, missing, params),
                                  strategy.scores(strategy.STRUCTURE, context, missing, params))
    np.testing.assert_array_equal(strategy.scores(strategy.STRUCTURE, context, missing, params),
                                  strategy.scores(strategy.STRUCTURE, context, np.full_like(labels, 8), params))
    context.geometry.x[context.query[0]] = -1000.0
    np.testing.assert_array_equal(structure[1:], strategy.scores(strategy.STRUCTURE, context, labels, params)[1:])
    print("Direct weighted SSE split, reward-only leaves, frozen ensemble, and matched masking verified.")


if __name__ == "__main__":
    main()
