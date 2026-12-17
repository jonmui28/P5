"""Fabricated-only checks for structure-conditioned Thompson sampling."""

import hashlib
import json
from types import SimpleNamespace

import numpy as np
from scipy.spatial.distance import cdist, pdist

import frozen_worker as frozen
import strategy_f


def direct_draw(training, cross, prior, paid, white):
    """Dense reference conditioning independent of the production solve."""
    solved_values = np.linalg.solve(training, paid)
    solved_cross = np.linalg.solve(training, cross)
    variance = prior - cross.T @ solved_cross
    return cross.T @ solved_values + np.linalg.cholesky(
        (variance + variance.T) / 2 + 1e-10 * np.eye(len(white))
    ) @ white


def reference(ctx, labels, with_phase):
    public_novelty = ctx.geometry.distance[np.ix_(ctx.query, ctx.sites)].min(axis=1)
    top = sorted(range(len(ctx.query)), key=lambda i: (-round(ctx.recipe_ei[i], 12), ctx.query[i]))[:8]
    novel = sorted(set(range(len(ctx.query))) - set(top),
                   key=lambda i: (-round(public_novelty[i], 12), ctx.query[i]))[:7]
    indexes = np.array(sorted(top + novel, key=lambda i: ctx.query[i]))
    public_ids = ctx.query[indexes]

    seed_material = json.dumps([66152, len(ctx.geometry.distance), ctx.sites.tolist()],
                               separators=(",", ":")).encode("ascii")
    seed = int.from_bytes(hashlib.sha256(seed_material).digest(), "little")
    rng = np.random.Generator(np.random.PCG64(seed))
    chosen_kernel = int(rng.random() >= ctx.weights[0])
    class_noise = rng.normal(size=len(indexes))
    reward_noise = rng.normal(size=len(indexes))
    lengths = (0.5, 1.5)
    distance = ctx.geometry.distance[np.ix_(public_ids, public_ids)]
    radius = (distance / (lengths[chosen_kernel] * ctx.geometry.median)) * np.sqrt(5)
    candidate_gram = np.exp(-radius) * (1 + radius + radius**2 / 3)

    training, cross = ctx.kernels[chosen_kernel]
    cross = cross[:, indexes]
    known = labels >= 0
    if with_phase:
        anchor = labels[np.flatnonzero(known)[0]]
        sign = np.zeros(len(labels))
        sign[known] = (labels[known] == anchor) * 2 - 1
        drawn_field = direct_draw(training[np.ix_(known, known)] + 0.5 * np.eye(known.sum()),
                                  cross[known], candidate_gram, sign[known], class_noise)
        candidate_sign = 2 * (drawn_field >= 0) - 1
        training = training * (0.75 + 0.25 * np.outer(sign, sign))
        training += np.diag(0.1 + 0.25 * (1 - sign**2))
        cross = cross * (0.75 + 0.25 * np.outer(sign, candidate_sign))
        candidate_gram = candidate_gram * (0.75 + 0.25 * np.outer(candidate_sign, candidate_sign))
    else:
        training = training + 0.1 * np.eye(len(labels))
    values = direct_draw(training, cross, candidate_gram, ctx.y, reward_noise)
    result = np.full(len(ctx.query), values.min() - 1)
    result[indexes] = values
    return result, indexes


def context(geometry, paid, query, y):
    kernels = tuple(frozen.kernel_bank(geometry, paid, query))
    _, ei, weights = frozen.recipe_fit(kernels, y)
    return SimpleNamespace(geometry=geometry, sites=paid, y=y, query=query,
                           kernels=kernels, recipe_ei=ei, weights=weights)


def main():
    rng = np.random.default_rng(66152)
    x = rng.uniform(size=(60, 4))
    geometry = SimpleNamespace(distance=cdist(x, x), median=float(np.median(pdist(x))))
    paid = np.arange(0, 26, 2)
    query = np.setdiff1d(np.arange(len(x)), paid)
    y = np.sin(x[paid, 0] * 6) + np.cos(x[paid, 2] * 5)
    y = (y - y.mean()) / y.std()
    ctx = context(geometry, paid, query, y)
    labels = np.array([1, 0, -1, 1, 0, 1, 0, -1, 0, 1, 0, 0, 1])
    params = {"ts_ei_count": 8, "ts_novel_count": 7}

    recipe = strategy_f.scores("recipe_thompson", ctx, labels, params)
    structured = strategy_f.scores("joint_phase_thompson", ctx, labels, params)
    for method, values in zip(strategy_f.METHODS, (structured, recipe), strict=True):
        expected, indexes = reference(ctx, labels, method == "joint_phase_thompson")
        np.testing.assert_allclose(values, expected, rtol=0, atol=1e-11)
        assert len(indexes) == 15 and set(np.argsort(-ctx.recipe_ei)[:8]) <= set(indexes)
        assert np.argmax(values) in indexes
        np.testing.assert_array_equal(strategy_f.scores(method, ctx, labels, params), values)
    assert not np.allclose(recipe, structured)

    swapped_names = np.where(labels >= 0, 1 - labels, -1)
    swapped_sites = labels.copy()
    swapped_sites[[0, 1]] = swapped_sites[[1, 0]]
    none = np.full_like(labels, -1)
    np.testing.assert_array_equal(strategy_f.scores("joint_phase_thompson", ctx, swapped_names, params), structured)
    np.testing.assert_array_equal(strategy_f.scores("joint_phase_thompson", ctx, none, params), recipe)
    np.testing.assert_array_equal(strategy_f.scores("recipe_thompson", ctx, swapped_sites, params), recipe)
    assert not np.allclose(strategy_f.scores("joint_phase_thompson", ctx, swapped_sites, params), structured)

    permute = rng.permutation(len(query))
    permuted = context(geometry, paid, query[permute], y)
    np.testing.assert_allclose(strategy_f.scores("joint_phase_thompson", permuted, labels, params),
                               structured[permute], rtol=0, atol=1e-11)
    print("E152 fabricated dense draws, exact label symmetry, shared randomness, and recipe fallback passed")


if __name__ == "__main__":
    main()
