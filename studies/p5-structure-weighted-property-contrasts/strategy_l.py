"""Fit a reward mean from paid contrasts, weighted by their structural similarity."""

import numpy as np
from scipy.linalg import cho_factor, cho_solve, cholesky, solve, solve_triangular

import frozen_worker as frozen


METHODS = ("structure_contrast_mean", "property_contrast_mean")


def reward_residuals(context):
    """Compute paid leave-one-out residuals for the fixed mixture of recipe kernels."""
    (short, _), (long, _) = context.kernels
    eye = np.eye(len(context.y))
    gram = (short + long) / 2 + frozen.NOISE * eye
    factor = cho_factor(gram, lower=True, check_finite=False)
    solved = cho_solve(factor, np.column_stack((context.y, eye)), check_finite=False)
    return solved[:, 0] / np.diag(solved[:, 1:])


def pair_weights(base, left, right, values, available, width, strength):
    """Change the allocation of pair weights while preserving their sum."""
    both = available[left] & available[right]
    readable = values[available]
    spread = readable.std() if len(readable) else 0.0
    total = base[both].sum()
    if strength == 0 or spread == 0 or total == 0:
        return base

    differences = (values[left[both]] - values[right[both]]) / (width * spread)
    affinity = np.exp(-0.5 * np.square(differences))
    average = (base[both] @ affinity) / total
    weight = base.copy()
    weight[both] *= 1 + strength * (affinity - average)
    return weight


def fit_trend(context, values, available, ridge, width, strength):
    """Fit one ridge-regularized composition slope to paid pair differences."""
    paid_x = context.geometry.x[context.sites]
    left, right = np.triu_indices(len(paid_x), k=1)
    median = context.geometry.median
    distance = context.geometry.distance[context.sites[left], context.sites[right]] / median
    base = np.exp(-0.5 * np.square(distance))
    if base.sum() == 0:
        return np.zeros(paid_x.shape[1])
    weight = pair_weights(base, left, right, values, available, width, strength)
    design = (paid_x[left] - paid_x[right]) / median
    contrast = context.y[left] - context.y[right]
    weighted_design = design * (weight / weight.sum())[:, None]
    gram = design.T @ weighted_design + ridge * np.eye(paid_x.shape[1])
    return solve(gram, weighted_design.T @ contrast, assume_a="pos", check_finite=False)


def residual_ei(context, paid_trend, query_trend):
    """Add the bounded mean to each frozen covariance's residual prediction."""
    residual = context.y - paid_trend
    components = []
    for covariance, cross in context.kernels:
        lower = cholesky(covariance + frozen.NOISE * np.eye(len(context.y)), lower=True, check_finite=False)
        alpha = solve_triangular(lower, residual, lower=True, check_finite=False)
        whitened = solve_triangular(lower, cross, lower=True, check_finite=False)
        mean = query_trend + whitened.T @ alpha
        sd = np.sqrt(np.maximum(1 - np.square(whitened).sum(axis=0), 1e-12))
        components.append(frozen.normal_ei(mean, sd, context.y.max()))
    return context.weights @ components


def scores(method, context, labels, params):
    """Optimize with the same property GP and a structurally weighted mean estimate."""
    if method not in METHODS:
        raise ValueError(f"unknown contrast-mean method {method!r}")
    ridge = float(params["contrast_ridge"])
    width = float(params["contrast_match_width"])
    strength = float(params["contrast_strength"])
    cap = float(params["contrast_cap"])
    if (not np.isfinite([ridge, width, strength, cap]).all() or ridge <= 0 or width <= 0 or
            not 0 <= strength < 1 or cap < 0):
        raise ValueError("invalid contrast-mean parameters")

    values = np.asarray(labels, dtype=float)
    if values.shape != context.y.shape or np.isinf(values).any():
        raise ValueError("expected one finite continuous marker or NaN per paid site")
    available = np.isfinite(values)
    if method == "property_contrast_mean" and available.sum() >= 2:
        values = reward_residuals(context)

    slope = fit_trend(context, values, available, ridge, width, strength)
    x = context.geometry.x
    center = x[context.sites].mean(axis=0)
    scale = context.geometry.median
    bound = cap * context.y.std()
    paid_trend = np.clip((x[context.sites] - center) @ slope / scale, -bound, bound)
    query_trend = np.clip((x[context.query] - center) @ slope / scale, -bound, bound)
    return residual_ei(context, paid_trend, query_trend)
