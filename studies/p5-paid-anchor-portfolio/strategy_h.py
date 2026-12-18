"""Allocate fixed composition-search slots across two groups of paid anchors."""

import numpy as np
from scipy.linalg import cho_factor, cho_solve

import frozen_worker as frozen


METHODS = ("paid_state_portfolio", "paid_residual_portfolio")


def reward_groups(context, available):
    """Use a fixed composition GP's leave-one-out errors to group paid recipes."""
    groups = np.full(context.y.shape, -1, dtype=int)
    readable = np.flatnonzero(available)
    if len(readable) < 2:
        groups[readable] = 0
        return groups

    (short, _), (long, _) = context.kernels
    eye = np.eye(len(context.y))
    gram = 0.5 * (short + long) + frozen.NOISE * eye
    # For fixed covariance, the LOO residual is (K^-1 y)_i / (K^-1)_ii.
    factor = cho_factor(gram, lower=True, check_finite=False)
    solutions = cho_solve(factor, np.column_stack((context.y, eye)), check_finite=False)
    residual = solutions[:, 0] / np.diag(solutions[:, 1:])
    order = np.lexsort((context.sites[readable], np.round(residual[readable], 12)))
    partition = readable[order]
    groups[partition[:len(partition) // 2]] = 0
    groups[partition[len(partition) // 2:]] = 1
    return groups


def scores(method, context, labels, params):
    """Retain recipe EI and limit specified assays to a paid anchor's neighbors."""
    if method not in METHODS:
        raise ValueError(f"unknown paid-anchor portfolio method {method!r}")
    local_slots = tuple(params["local_assays"])
    neighborhood_size = int(params["neighbors_per_anchor"])
    if (local_slots != tuple(sorted(set(local_slots))) or not local_slots or
            local_slots[0] < 13 or local_slots[-1] > 40 or neighborhood_size < 1):
        raise ValueError("invalid paid-anchor portfolio schedule or neighborhood size")

    assay = len(context.sites) + 1
    if assay not in local_slots:
        return context.recipe_ei

    groups = frozen.validate_labels(labels, context.y.shape)
    if method == "paid_residual_portfolio":
        groups = reward_groups(context, groups >= 0)
    candidates = np.flatnonzero(groups >= 0)
    if not len(candidates):
        return context.recipe_ei

    # The first group contains the best readable paid reward. This role-based
    # order makes the schedule invariant to reversal of the binary names.
    order = np.lexsort((context.sites[candidates], -np.round(context.y[candidates], 12)))
    candidates = candidates[order]
    group = groups[candidates[0]]
    if local_slots.index(assay) % 2:
        group = 1 - group
    candidates = candidates[groups[candidates] == group]
    if not len(candidates):
        return context.recipe_ei

    anchor = context.sites[candidates[0]]
    distance = context.geometry.distance[anchor, context.query]
    local = np.lexsort((context.query, np.round(distance, 12)))[:neighborhood_size]
    result = np.full(context.recipe_ei.shape, -1.0)
    result[local] = context.recipe_ei[local]
    return result
