"""Check the E157 grouping and fixed-slot policy on fabricated observations."""

from types import SimpleNamespace

import numpy as np
from scipy.spatial.distance import cdist, pdist

import frozen_worker as frozen
import strategy_h as strategy


SLOTS = [14, 16, 18, 20, 24, 28, 32, 36]
PARAMS = {"local_assays": SLOTS, "neighbors_per_anchor": 2}
STRUCTURE, PROPERTY = strategy.METHODS


def example(paid_count):
    x = np.arange(128, dtype=float)[:, None]
    geometry = SimpleNamespace(distance=cdist(x, x), median=float(np.median(pdist(x))))
    sites = 2 * np.arange(paid_count)
    query = np.setdiff1d(np.arange(len(x)), sites)
    y = np.cos(0.73 * sites)
    y[0] = 10
    y[2] = 9
    return SimpleNamespace(geometry=geometry, sites=sites, query=query, y=y,
                           kernels=tuple(frozen.kernel_bank(geometry, sites, query)),
                           recipe_ei=query / len(x))


def allowed(ctx, method, markers):
    score = strategy.scores(method, ctx, markers, PARAMS)
    local = score >= 0
    np.testing.assert_array_equal(score[local], ctx.recipe_ei[local])
    return ctx.query[local]


def check_reward_groups(ctx):
    available = ctx.sites % 6 != 0
    (short, _), (long, _) = ctx.kernels
    covariance = (short + long) / 2 + 0.10 * np.eye(len(ctx.y))
    observed = list(np.flatnonzero(available))

    def omitted(index):
        others = np.arange(len(ctx.y)) != index
        beta = np.linalg.solve(covariance[np.ix_(others, others)], ctx.y[others])
        return ctx.y[index] - covariance[index, others] @ beta

    order = sorted(observed, key=lambda i: (round(omitted(i), 12), ctx.sites[i]))
    expected = np.full(len(ctx.y), -1)
    expected[order[:len(order) // 2]] = 0
    expected[order[len(order) // 2:]] = 1
    np.testing.assert_array_equal(strategy.reward_groups(ctx, available), expected)

    labels = np.where(available, 0, -1)
    a = allowed(ctx, PROPERTY, labels)
    np.testing.assert_array_equal(allowed(ctx, PROPERTY, np.where(available, 1, -1)), a)
    assert len(a) == PARAMS["neighbors_per_anchor"]


def main():
    for assay in range(13, 41):
        ctx = example(assay - 1)
        labels = np.full(len(ctx.y), -1)
        labels[0], labels[2] = 1, 0
        result = allowed(ctx, STRUCTURE, labels)
        if assay not in SLOTS:
            np.testing.assert_array_equal(result, ctx.query)
        elif SLOTS.index(assay) % 2 == 0:
            np.testing.assert_array_equal(result, [1, 3])
        else:
            np.testing.assert_array_equal(result, [3, 5])
        reversed_labels = np.where(labels < 0, -1, 1 - labels)
        np.testing.assert_array_equal(allowed(ctx, STRUCTURE, reversed_labels), result)

    for assay in (14, 16):
        ctx = example(assay - 1)
        missing = np.full(len(ctx.y), -1)
        np.testing.assert_array_equal(allowed(ctx, STRUCTURE, missing), ctx.query)
        only = missing.copy()
        only[0] = 0
        expected = [1, 3] if assay == 14 else ctx.query
        np.testing.assert_array_equal(allowed(ctx, STRUCTURE, only), expected)
    check_reward_groups(example(15))

    ctx = example(13)
    ctx.y[2] = ctx.y[0]
    equal = np.full(len(ctx.y), -1)
    equal[0] = equal[2] = 0
    np.testing.assert_array_equal(allowed(ctx, STRUCTURE, equal), [1, 3])
    print("E157 fabricated checks passed for all slots, fallbacks, LOO groups, and ties.")


if __name__ == "__main__":
    main()
