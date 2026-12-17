"""Reward-directed acquisition of information about paid structural phase labels."""

import numpy as np

import frozen_worker as frozen


METHODS = ("structure_information", "structure_information_uniform")


def posterior_kernel_cross(kernels, weights):
    """Use the same public kernel scales and weights as the frozen recipe model."""
    return sum(weight * cross for weight, (_, cross) in zip(weights, kernels, strict=True))


def target_leverage(context, shortlist, paid_known_mass, target_weight):
    """Weighted squared movement from one hypothetical readable phase label."""
    candidate_kernels = frozen.kernel_bank(context.geometry, context.query[shortlist], context.query)
    cross = posterior_kernel_cross(candidate_kernels, context.weights)
    step = cross / (1 + paid_known_mass + cross)

    # The queried recipe becomes paid and cannot benefit as a later search target.
    step[np.arange(len(shortlist)), shortlist] = 0.0
    available_weight = target_weight.sum() - target_weight[shortlist]
    squares = (step**2) @ target_weight
    return np.divide(squares, available_weight, out=np.zeros_like(squares), where=available_weight > 0)


def scores(method, context, labels, params):
    """Add a bounded structural-information bonus without changing the reward GP."""
    if method not in METHODS:
        raise ValueError(f"unknown structural-information method {method!r}")
    strength = float(params.get("information_strength", 0.25))
    candidate_limit = params.get("information_candidates", 32)
    if not np.isfinite(strength) or not 0 <= strength <= 1:
        raise ValueError("information strength must be finite and between zero and one")
    if type(candidate_limit) is not int or candidate_limit < 1:
        raise ValueError("information candidate limit must be a positive integer")

    labels = frozen.validate_labels(labels, context.sites.shape)
    known = labels >= 0
    ei = np.asarray(context.recipe_ei, dtype=float)
    best = float(ei.max(initial=0))
    if not known.any() or len(ei) < 2 or best <= 0 or strength == 0:
        return ei.copy()

    shortlist = frozen.ordered_scores(context.query, ei)[:candidate_limit]
    paid_cross = posterior_kernel_cross(context.kernels, context.weights)
    known_mass = paid_cross[known].sum(axis=0)

    # Uniform Beta prior for readability and Jeffreys prior for the readable phase.
    readability = (1 + known_mass[shortlist]) / (2 + paid_cross[:, shortlist].sum(axis=0))
    probability = (0.5 + paid_cross[labels == 1][:, shortlist].sum(axis=0)) / (1 + known_mass[shortlist])
    uncertainty = 4 * probability * (1 - probability)

    target_weight = ei if method == "structure_information" else np.ones_like(ei)
    squared_leverage = target_leverage(context, shortlist, known_mass, target_weight)
    max_leverage = squared_leverage.max(initial=0)
    if max_leverage <= 0:
        return ei.copy()

    result = ei.copy()
    result[shortlist] += strength * best * readability * uncertainty * squared_leverage / max_leverage
    return result
