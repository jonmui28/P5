"""Fabricated-only checks for the two-expert online trust experiment."""

from types import SimpleNamespace

import numpy as np
from scipy.spatial.distance import cdist, pdist
from scipy.special import expit, logit, ndtr

import frozen_worker as frozen
import strategy_d


def reference(context, labels, index):
    y = context.y
    known = labels >= 0
    signed = np.where(known, 2 * labels - 1, 0)
    recipe_pi, phase_pi, phase_ei = [], [], []
    for covariance, cross in context.kernels:
        row = cross[:, index]
        comp_system = covariance + frozen.NOISE * np.eye(len(labels))
        comp_mean = row @ np.linalg.solve(comp_system, y)
        comp_std = np.sqrt(1 - row @ np.linalg.solve(comp_system, row))
        recipe_pi.append(ndtr((comp_mean - y.max()) / comp_std))

        phase_system = (0.75 + 0.25 * np.outer(signed, signed)) * covariance
        phase_system += np.diag(frozen.NOISE + 0.25 * (1 - signed**2))
        p = (1 + np.sum(row[labels == 1])) / (2 + np.sum(row[known]))
        estimates = []
        for state in (-1, 1):
            cross_phase = row * (0.75 + 0.25 * signed * state)
            expectation = cross_phase @ np.linalg.solve(phase_system, y)
            deviation = np.sqrt(1 - cross_phase @ np.linalg.solve(phase_system, cross_phase))
            estimates.append((ndtr((expectation - y.max()) / deviation),
                              frozen.normal_ei(expectation, deviation, y.max())))
        expected_pi, expected_ei = (1 - p) * np.array(estimates[0]) + p * np.array(estimates[1])
        phase_pi.append(expected_pi)
        phase_ei.append(expected_ei)
    return (context.weights @ recipe_pi, context.weights @ phase_pi, context.weights @ phase_ei)


def main():
    rng = np.random.default_rng(66150)
    x = rng.uniform(size=(35, 4))
    geometry = SimpleNamespace(distance=cdist(x, x), median=float(np.median(pdist(x))))
    paid = np.arange(0, 25, 2)
    query = np.setdiff1d(np.arange(len(x)), paid)
    y = np.sin(x[paid, 0] * 6) + np.cos(x[paid, 2] * 5)
    y = (y - y.mean()) / y.std()
    kernels = tuple(frozen.kernel_bank(geometry, paid, query))
    recipe_mean, recipe_ei, weights = frozen.recipe_fit(kernels, y)
    ctx = SimpleNamespace(geometry=geometry, sites=paid, query=query, y=y, kernels=kernels,
                          recipe_mean=recipe_mean, recipe_ei=recipe_ei, weights=weights, feedback=[])
    labels = np.array([1, 0, -1, 1, 0, 1, 0, -1, 0, 1, 0, 0, 1])
    first = strategy_d.scores("online_phase_trust", ctx, labels, {})
    fixed = strategy_d.scores("fixed_phase_trust", ctx, labels, {})
    np.testing.assert_array_equal(first, fixed)
    experts = np.array([reference(ctx, labels, i) for i in range(len(query))])
    np.testing.assert_allclose(first, 0.75 * recipe_ei + 0.25 * experts[:, 2], rtol=0, atol=1e-12)

    candidate = int(query[7])
    forecast = strategy_d.forecast("online_phase_trust", ctx, labels, {}, candidate)
    np.testing.assert_allclose(forecast, experts[7, :2], rtol=0, atol=1e-12)
    ctx.feedback = [-1.0, 0.15, -0.20, 0.05, 0.10, 0.25, 0.4]
    earned = np.asarray(ctx.feedback[-6:])
    expected = expit(logit(0.25) + earned @ 0.8 ** np.arange(5, -1, -1))
    np.testing.assert_allclose(strategy_d.trust_weight("online_phase_trust", ctx, {}), expected, rtol=0, atol=1e-14)
    adapted = strategy_d.scores("online_phase_trust", ctx, labels, {})
    np.testing.assert_allclose(adapted, (1 - expected) * recipe_ei + expected * experts[:, 2], rtol=0, atol=1e-12)
    np.testing.assert_array_equal(strategy_d.scores("fixed_phase_trust", ctx, labels, {}), fixed)
    np.testing.assert_array_equal(strategy_d.forecast("online_phase_trust", ctx, labels, {}, candidate), forecast)

    relabeled = np.where(labels >= 0, 1 - labels, -1)
    np.testing.assert_allclose(strategy_d.scores("online_phase_trust", ctx, relabeled, {}), adapted, rtol=0, atol=1e-12)
    none = np.full_like(labels, -1)
    np.testing.assert_array_equal(strategy_d.scores("online_phase_trust", ctx, none, {}), recipe_ei)
    recipe_probability, phase_probability = strategy_d.forecast("online_phase_trust", ctx, none, {}, candidate)
    assert recipe_probability == phase_probability
    try:
        strategy_d.forecast("online_phase_trust", ctx, labels, {}, int(paid[0]))
    except ValueError:
        pass
    else:
        raise AssertionError("forecast unexpectedly accepted an already paid recipe")
    print("E150 fabricated dense expert reference, earned-feedback window, fixed ablation, and pre-assay separation passed")


if __name__ == "__main__":
    main()
