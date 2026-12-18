"""Allocate selected assays away from neighborhoods with repeated paid readouts."""

import numpy as np
from scipy.linalg import cho_factor, cho_solve

import frozen_worker as frozen


METHODS = ("structural_repeat_avoidance", "property_repeat_avoidance")


def reward_residuals(context):
    """Leave-one-out residuals under the fixed short/long recipe covariance."""
    (short, _), (long, _) = context.kernels
    eye = np.eye(len(context.y))
    gram = (short + long) / 2 + frozen.NOISE * eye
    factor = cho_factor(gram, lower=True, check_finite=False)
    solved = cho_solve(factor, np.column_stack((context.y, eye)), check_finite=False)
    return solved[:, 0] / np.diag(solved[:, 1:])


def redundancy(context, observations, available, width, separation_fraction):
    """Score each paid marker by its strongest match at another paid recipe."""
    repeated = np.zeros(len(context.sites), dtype=float)
    readable = np.flatnonzero(available)
    if len(readable) < 2:
        return repeated

    shown = observations[readable]
    scale = shown.std()
    if scale == 0:
        return repeated

    paid = context.sites[readable]
    distance = context.geometry.distance[np.ix_(paid, paid)]
    separation = distance / (distance + separation_fraction * context.geometry.median)
    standardized = (shown - shown.mean()) / (width * scale)
    difference = standardized[:, None] - standardized[None, :]
    matches = separation * np.exp(-0.5 * np.square(difference))
    repeated[readable] = matches.max(axis=1)
    return repeated


def scores(method, context, labels, params):
    """Use maximin coverage within an unchanged recipe-EI shortlist on fixed assays."""
    if method not in METHODS:
        raise ValueError(f"unknown repeat-avoidance method {method!r}")
    slots = tuple(params["diversity_assays"])
    shortlist_size = int(params["diversity_shortlist"])
    width = float(params["readout_match_width"])
    separation = float(params["separation_fraction"])
    strength = float(params["exclusion_strength"])
    if (slots != tuple(sorted(set(slots))) or not slots or slots[0] < 13 or slots[-1] > 40 or
            shortlist_size < 1 or not np.isfinite([width, separation, strength]).all() or
            width <= 0 or separation <= 0 or strength < 0):
        raise ValueError("invalid structure coverage parameters")

    if len(context.sites) + 1 not in slots:
        return context.recipe_ei

    observations = np.asarray(labels, dtype=float)
    if observations.shape != context.y.shape or np.isinf(observations).any():
        raise ValueError("expected one finite continuous marker or NaN per paid site")
    available = np.isfinite(observations)
    if method == "property_repeat_avoidance" and available.sum() >= 2:
        observations = reward_residuals(context)
    radius = 1 + strength * redundancy(context, observations, available, width, separation)
    shortlist = frozen.ordered_scores(context.query, context.recipe_ei)[:shortlist_size]
    distance = context.geometry.distance[np.ix_(context.sites, context.query[shortlist])]
    clearance = np.min(distance / radius[:, None], axis=0)
    # Shortlist entries already follow the frozen EI order, with candidate ID ties.
    chosen = shortlist[np.argmax(np.round(clearance, 12))]
    result = np.full(context.recipe_ei.shape, -1.0)
    result[chosen] = 1.0
    return result
