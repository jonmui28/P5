"""Fabricated-only checks of the joint topology GP and its marginal control."""

from types import SimpleNamespace

import numpy as np
from scipy.spatial.distance import cdist, pdist
from scipy.special import softmax

import frozen_worker as frozen
import strategy_g


def reference(context, labels, shared, topology_noise):
    """Rebuild and solve both signed models separately for comparison."""
    (short, short_cross), (long, long_cross) = context.kernels
    reward = (1 - shared) * short + shared * long + 0.1 * np.eye(len(context.y))
    cross_reward = (1 - shared) * short_cross + shared * long_cross
    solo = np.linalg.solve(reward, cross_reward)
    marginal = frozen.normal_ei(solo.T @ context.y, np.sqrt(1 - (cross_reward * solo).sum(axis=0)),
                                context.y.max())

    likelihood, improvement = [], []
    known = np.flatnonzero(labels >= 0)
    obs = np.r_[context.y, 2 * labels[known] - 1]
    for sign in (-1, 1):
        link = np.sqrt(shared) * sign
        block = np.block([
            [reward, link * long[:, known]],
            [link * long[known, :], long[np.ix_(known, known)] + topology_noise * np.eye(len(known))],
        ])
        assert np.linalg.eigvalsh(block).min() > 0
        x = np.r_[cross_reward, link * long_cross[known]]
        fitted = np.linalg.solve(block, x)
        deviation = np.sqrt(1 - (x * fitted).sum(axis=0))
        improvement.append(frozen.normal_ei(fitted.T @ obs, deviation, context.y.max()))
        det_sign, logdet = np.linalg.slogdet(block)
        assert det_sign == 1
        likelihood.append(-0.5 * (logdet + obs @ np.linalg.solve(block, obs)))
    return softmax(likelihood) @ improvement, marginal


def main():
    rng = np.random.default_rng(66155)
    points = rng.uniform(size=(48, 5))
    geometry = SimpleNamespace(distance=cdist(points, points), median=float(np.median(pdist(points))))
    paid = np.arange(0, 26, 2)
    query = np.setdiff1d(np.arange(len(points)), paid)
    y = np.sin(points[paid, 0] * 6) + np.cos(points[paid, 2] * 5)
    y = (y - y.mean()) / y.std()
    ctx = SimpleNamespace(y=y, kernels=tuple(frozen.kernel_bank(geometry, paid, query)))
    labels = np.array([1, 0, -1, 1, 0, 1, 0, -1, 0, 1, 0, 0, 1])
    expected, expected_uncoupled = reference(ctx, labels, 0.25, 0.5)

    intact, uncoupled = (strategy_g.scores(method, ctx, labels, {}) for method in strategy_g.METHODS)
    np.testing.assert_allclose(intact, expected, rtol=0, atol=1e-12)
    np.testing.assert_allclose(uncoupled, expected_uncoupled, rtol=0, atol=1e-12)
    assert np.isfinite(intact).all() and (intact >= 0).all()
    assert not np.allclose(intact, uncoupled)

    inverted = np.where(labels < 0, -1, 1 - labels)
    np.testing.assert_allclose(strategy_g.scores("joint_topology_gp", ctx, inverted, {}), intact,
                               rtol=0, atol=1e-12)
    none = np.full_like(labels, -1)
    np.testing.assert_array_equal(strategy_g.scores("joint_topology_gp", ctx, none, {}), uncoupled)
    swapped = labels.copy()
    swapped[[0, 1]] = swapped[[1, 0]]
    np.testing.assert_array_equal(strategy_g.scores("joint_topology_gp_uncoupled", ctx, swapped, {}), uncoupled)
    assert not np.allclose(strategy_g.scores("joint_topology_gp", ctx, swapped, {}), intact)
    zero = {"topology_shared_fraction": 0}
    np.testing.assert_array_equal(strategy_g.scores("joint_topology_gp", ctx, labels, zero),
                                  strategy_g.scores("joint_topology_gp_uncoupled", ctx, labels, zero))
    print("E155 fabricated block positive definiteness, dense reference, marginal parity and pairing passed")


if __name__ == "__main__":
    main()
