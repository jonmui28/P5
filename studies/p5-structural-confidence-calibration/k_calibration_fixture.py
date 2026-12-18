"""Independently check confidence-only EI on fabricated paid histories."""

from types import SimpleNamespace

import numpy as np
from scipy.special import ndtr
from scipy.spatial.distance import cdist

import frozen_worker as frozen
import strategy_k as strategy


def standardize(values):
    return (values - values.mean()) / values.std() if values.std() > 1e-12 else np.zeros_like(values)


def omitted_fit(kernel, observed):
    """Refit explicitly after removing each row to check the precision formula."""
    residual = np.empty(len(observed))
    variance = np.empty(len(observed))
    for row in range(len(observed)):
        retained = np.flatnonzero(np.arange(len(observed)) != row)
        matrix = kernel[np.ix_(retained, retained)] + frozen.NOISE * np.eye(len(retained))
        column = kernel[retained, row]
        fitted = column @ np.linalg.solve(matrix, observed[retained])
        variance[row] = kernel[row, row] + frozen.NOISE - column @ np.linalg.solve(matrix, column)
        residual[row] = (observed[row] - fitted) / np.sqrt(variance[row])
    return residual, variance


def direct_adjustment(context, structure, geometric, params):
    present = np.flatnonzero(np.isfinite(structure))
    (within, cross), _ = context.kernels
    residual, nominal_variance = omitted_fit(within[np.ix_(present, present)], standardize(structure[present]))
    novelty = np.abs(residual) if geometric else nominal_variance
    rounded = np.round(novelty, 12)
    rank = np.array([np.sum(rounded < value) + .5 * np.sum(rounded == value) for value in rounded])
    rank = standardize(rank)
    reward_residual, _ = omitted_fit(within, context.y)
    response = np.log1p(np.minimum(reward_residual[present] ** 2, 9.0))
    slope = np.sum(rank * (response - response.mean())) / (np.sum(rank ** 2) + params["ridge"])
    projected_rank = np.array([np.dot(rank, column) / (params["projection_shrinkage"] + np.sum(column))
                               for column in cross[present].T])
    return np.clip(slope * projected_rank, -params["log_variance_limit"], params["log_variance_limit"])


def direct_ei(context, log_variance):
    means, expected_improvement = [], []
    for within, cross in context.kernels:
        matrix = within + frozen.NOISE * np.eye(len(within))
        mean = cross.T @ np.linalg.solve(matrix, context.y)
        variance = 1 - np.sum(cross * np.linalg.solve(matrix, cross), axis=0)
        sd = np.sqrt(variance * np.exp(log_variance))
        delta = mean - context.y.max()
        standardized = delta / sd
        expected_improvement.append(delta * ndtr(standardized) +
                                    sd * np.exp(-standardized ** 2 / 2) / np.sqrt(2 * np.pi))
        means.append(mean)
    return context.weights @ means, context.weights @ expected_improvement


def fixture():
    sites = np.array([0, 1, 2, 5, 8, 9, 11, 13, 22, 24, 28, 34, 36, 39, 47])
    locations = np.column_stack((np.linspace(-2.0, 2.5, 48), np.cos(np.linspace(0, 6, 48))))
    distance = cdist(locations, locations)
    geometry = SimpleNamespace(distance=distance, median=np.median(distance[np.triu_indices(48, 1)]))
    query = np.setdiff1d(np.arange(len(locations)), sites)
    reward = standardize(np.array([0, .1, -.3, 1.5, .25, .6, .8, .9, -1.4, .2, 1.1, .9, -1.1, .4, .5]))
    kernels = tuple(frozen.kernel_bank(geometry, sites, query))
    means, ei, weights = frozen.recipe_fit(kernels, reward)
    labels = np.array([5, 5.1, 4.95, 5.8, 5.08, np.nan, 5.2, 5.22, 4.68, 5.35, 5.6, 5.45, 4.4, 5.65, 5.8])
    assert not np.isfinite(labels).all()
    context = SimpleNamespace(y=reward, query=query, kernels=kernels, weights=weights, recipe_ei=ei, recipe_mean=means)
    return context, labels


def main():
    context, readout = fixture()
    params = {"ridge": 12.0, "projection_shrinkage": 2.0, "log_variance_limit": .35}
    outputs = {}
    for method in (strategy.STRUCTURE, strategy.COMPOSITION):
        actual = strategy.query_log_variance(method, context, readout, params)
        expected = direct_adjustment(context, readout, method == strategy.STRUCTURE, params)
        np.testing.assert_allclose(actual, expected, atol=1e-12, rtol=0)
        mean, ei = direct_ei(context, expected)
        np.testing.assert_allclose(mean, context.recipe_mean, atol=1e-12, rtol=0)
        np.testing.assert_allclose(strategy.scores(method, context, readout, params), ei, atol=1e-12, rtol=0)
        assert np.max(np.abs(actual)) > .001
        outputs[method] = actual
        for unavailable in (np.full_like(readout, np.nan), np.r_[1.0, np.full(len(readout) - 1, np.nan)]):
            assert strategy.scores(method, context, unavailable, params) is context.recipe_ei
    assert not np.allclose(outputs[strategy.STRUCTURE], outputs[strategy.COMPOSITION])
    assert strategy.scores(strategy.STRUCTURE, context, np.full_like(readout, 4.0), params) is context.recipe_ei
    changed = -4 * readout + 17
    np.testing.assert_allclose(strategy.query_log_variance(strategy.STRUCTURE, context, changed, params),
                               outputs[strategy.STRUCTURE], atol=1e-12, rtol=0)
    disturbed = readout.copy()
    disturbed[np.isfinite(readout)] = readout[np.isfinite(readout)][::-1]
    assert not np.allclose(strategy.query_log_variance(strategy.STRUCTURE, context, disturbed, params),
                           outputs[strategy.STRUCTURE])
    np.testing.assert_array_equal(strategy.query_log_variance(strategy.COMPOSITION, context, disturbed, params),
                                  outputs[strategy.COMPOSITION])
    limit = 1e-4
    clipped = strategy.query_log_variance(strategy.STRUCTURE, context, readout,
                                          params | {"log_variance_limit": limit})
    assert np.max(np.abs(clipped)) == limit
    print("Explicit LOO refits, fixed recipe means, EI, matched controls and confidence limits verified.")


if __name__ == "__main__":
    main()
