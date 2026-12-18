"""Steer scheduled composition steps along locally inferred structure contours."""

import numpy as np
from scipy.linalg import cho_factor, cho_solve, solve

import frozen_worker as frozen


METHODS = ("structure_tangent_steps", "property_tangent_steps")


def reward_residuals(context):
    """Leave-one-out errors for a fixed composition covariance on paid rewards."""
    (short, _), (long, _) = context.kernels
    eye = np.eye(len(context.y))
    gram = (short + long) / 2 + frozen.NOISE * eye
    factor = cho_factor(gram, lower=True, check_finite=False)
    solutions = cho_solve(factor, np.column_stack((context.y, eye)), check_finite=False)
    return solutions[:, 0] / np.diag(solutions[:, 1:])


def tangent(context, values, anchor, neighbors, ridge):
    """Fit a weighted local linear slope using paid contrasts to one anchor."""
    values_at_sites = context.geometry.x[context.sites]
    scale = context.geometry.median
    directions = (values_at_sites[neighbors] - values_at_sites[anchor]) / scale
    weight = np.exp(-0.5 * np.square(directions).sum(axis=1))
    design = np.sqrt(weight)[:, None] * directions
    response = np.sqrt(weight) * (values[neighbors] - values[anchor])
    # Solve the dual ridge system, whose dimension is the number of paid contrasts.
    dual = design @ design.T + ridge * np.eye(len(neighbors))
    return design.T @ solve(dual, response, assume_a="pos", check_finite=False)


def scores(method, context, labels, params):
    """Retain EI on the flatter half of a fixed shortlist at scheduled assays."""
    if method not in METHODS:
        raise ValueError(f"unknown tangent-step method {method!r}")
    slots = tuple(params["tangent_assays"])
    n_neighbors = int(params["tangent_neighbors"])
    n_shortlist = int(params["tangent_shortlist"])
    ridge = float(params["tangent_ridge"])
    if (slots != tuple(sorted(set(slots))) or not slots or slots[0] < 13 or slots[-1] > 40 or
            n_neighbors < 1 or n_shortlist < 2 or not np.isfinite(ridge) or ridge <= 0):
        raise ValueError("invalid tangent-step parameters")

    if len(context.sites) + 1 not in slots:
        return context.recipe_ei

    values = np.asarray(labels, dtype=float)
    if values.shape != context.y.shape or np.isinf(values).any():
        raise ValueError("expected one finite continuous marker or NaN per paid site")
    readable = np.flatnonzero(np.isfinite(values))
    if len(readable) < 2 or len(context.query) < 2:
        return context.recipe_ei
    if method == "property_tangent_steps":
        values = reward_residuals(context)

    deviation = values[readable].std()
    if deviation == 0:
        return context.recipe_ei
    values = values / deviation
    rank = np.lexsort((context.sites[readable], -np.round(context.y[readable], 12)))
    anchor, *others = readable[rank]
    others = np.asarray(others, dtype=int)
    anchor_site = context.sites[anchor]
    distance = context.geometry.distance[anchor_site, context.sites[others]]
    close = np.lexsort((context.sites[others], np.round(distance, 12)))[:n_neighbors]
    gradient = tangent(context, values, anchor, others[close], ridge)

    shortlist = frozen.ordered_scores(context.query, context.recipe_ei)[:n_shortlist]
    directions = (context.geometry.x[context.query[shortlist]] - context.geometry.x[anchor_site])
    norm = np.linalg.norm(directions, axis=1)
    slope = np.divide(np.abs(directions @ gradient), norm, out=np.zeros_like(norm), where=norm > 0)
    order = np.lexsort((np.arange(len(shortlist)), np.round(slope, 12)))
    local = shortlist[order[:(len(shortlist) + 1) // 2]]
    result = np.full(context.recipe_ei.shape, -1.0)
    result[local] = context.recipe_ei[local]
    return result
