"""Thompson sampling with a jointly drawn paid-phase map and reward surface."""

import hashlib
import json

import numpy as np
from scipy.linalg import cholesky, solve_triangular

import frozen_worker as frozen


METHODS = ("joint_phase_thompson", "recipe_thompson")
DRAW_JITTER = 1e-10


def shortlist(context, ei_count, novel_count):
    """Use identical public candidates in both Thompson arms."""
    order = frozen.ordered_scores(context.query, context.recipe_ei)
    chosen = order[:ei_count]
    remaining = order[ei_count:]
    if novel_count and remaining.size:
        nearest_paid = context.geometry.distance[np.ix_(context.query[remaining], context.sites)].min(axis=1)
        novelty_order = np.lexsort((context.query[remaining], -np.round(nearest_paid, 12)))
        chosen = np.r_[chosen, remaining[novelty_order[:novel_count]]]
    return chosen[np.argsort(context.query[chosen])]


def common_draws(context, seed, size):
    """Keep kernels and Gaussian randomness common on every shared paid set."""
    payload = json.dumps([seed, len(context.geometry.distance), sorted(map(int, context.sites))],
                         separators=(",", ":")).encode("ascii")
    stream_seed = int.from_bytes(hashlib.sha256(payload).digest(), "little")
    rng = np.random.Generator(np.random.PCG64(stream_seed))
    uniform = rng.random()
    class_normal, reward_normal = rng.standard_normal((2, size))
    scale = min(int(np.searchsorted(np.cumsum(context.weights), uniform, side="right")),
                len(context.kernels) - 1)
    return scale, class_normal, reward_normal


def posterior_draw(gram, cross, prior, paid, normal):
    """Draw a latent vector after conditioning on the paid values."""
    lower = cholesky(gram, lower=True, check_finite=False)
    whitened = solve_triangular(lower, cross, lower=True, check_finite=False)
    whitened_paid = solve_triangular(lower, paid, lower=True, check_finite=False)
    mean = whitened.T @ whitened_paid
    covariance = prior - whitened.T @ whitened
    covariance = (covariance + covariance.T) * 0.5 + DRAW_JITTER * np.eye(len(normal))
    return mean + cholesky(covariance, lower=True, check_finite=False) @ normal


def phase_conditioned(covariance, cross, prior, labels, class_normal, label_noise):
    """Sample a coherent class map and form the conditional reward kernel."""
    known = labels >= 0
    # Canonicalize the two phase names at the lowest readable paid ID.
    anchor = labels[np.flatnonzero(known)[0]]
    signed = np.where(known, np.where(labels == anchor, 1.0, -1.0), 0.0)
    phase_gram = covariance[np.ix_(known, known)] + label_noise * np.eye(int(known.sum()))
    phase_draw = posterior_draw(phase_gram, cross[known], prior, signed[known], class_normal)
    query_sign = np.where(phase_draw >= 0, 1.0, -1.0)
    train = covariance * (0.75 + 0.25 * np.outer(signed, signed))
    train += np.diag(frozen.NOISE + 0.25 * (1 - signed**2))
    conditioned_cross = cross * (0.75 + 0.25 * np.outer(signed, query_sign))
    conditioned_prior = prior * (0.75 + 0.25 * np.outer(query_sign, query_sign))
    return train, conditioned_cross, conditioned_prior


def scores(method, context, labels, params):
    """Score a shortlist using one common joint posterior draw."""
    if method not in METHODS:
        raise ValueError(f"unknown Thompson method {method!r}")
    seed = params.get("ts_seed", 66152)
    ei_count = params.get("ts_ei_count", 32)
    novel_count = params.get("ts_novel_count", 16)
    label_noise = float(params.get("ts_label_noise", 0.5))
    if (type(seed) is not int or seed < 0 or type(ei_count) is not int or ei_count < 1
            or type(novel_count) is not int or novel_count < 0
            or not np.isfinite(label_noise) or label_noise <= 0):
        raise ValueError("invalid Thompson seed, candidate counts, or phase observation variance")
    labels = frozen.validate_labels(labels, context.sites.shape)
    selected = shortlist(context, ei_count, novel_count)
    scale, class_normal, reward_normal = common_draws(context, seed, len(selected))
    covariance, cross = context.kernels[scale]
    cross = cross[:, selected]
    chosen = context.query[selected]
    prior, _ = tuple(frozen.kernel_bank(context.geometry, chosen, chosen))[scale]

    if method == "joint_phase_thompson" and np.any(labels >= 0):
        gram, cross, prior = phase_conditioned(covariance, cross, prior, labels, class_normal, label_noise)
    else:
        gram = covariance + frozen.NOISE * np.eye(len(labels))
    sampled = posterior_draw(gram, cross, prior, context.y, reward_normal)
    result = np.full(len(context.query), sampled.min() - 1)
    result[selected] = sampled
    return result
