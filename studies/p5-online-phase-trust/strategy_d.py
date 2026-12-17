"""Blend structure-aware improvement with recipe EI using paid forecast feedback."""

import numpy as np
from scipy.linalg import cholesky, solve_triangular
from scipy.special import expit, logit, ndtr

import frozen_worker as frozen


METHODS = ("online_phase_trust", "fixed_phase_trust")


def conditional_value(lower, whitened_y, cross, incumbent, evaluate):
    whitened = solve_triangular(lower, cross, lower=True, check_finite=False)
    mean = whitened.T @ whitened_y
    sd = np.sqrt(np.maximum(1 - np.sum(whitened**2, axis=0), 1e-12))
    return evaluate(mean, sd, incumbent)


def recipe_probability(context, kernels):
    incumbent = context.y.max()
    eye = np.eye(len(context.y))
    probs = []
    for covariance, cross in kernels:
        lower = cholesky(covariance + frozen.NOISE * eye, lower=True, check_finite=False)
        whitened_y = solve_triangular(lower, context.y, lower=True, check_finite=False)
        probs.append(conditional_value(lower, whitened_y, cross, incumbent, improvement_probability))
    return context.weights @ probs


def improvement_probability(mean, sd, incumbent):
    return ndtr((mean - incumbent) / sd)


def phase_prediction(context, labels, kernels, evaluate):
    """Reuse the E147 shared phase posterior and locally smoothed occupancy."""
    known = labels >= 0
    signed = np.where(known, 2.0 * labels - 1.0, 0.0)
    shared, contrast = 0.75, 0.25
    label_covariance = shared + contrast * np.outer(signed, signed)
    diag_noise = frozen.NOISE + contrast * (1 - signed**2)
    eye = np.eye(len(signed))
    incumbent = context.y.max()
    values = []
    for covariance, cross in kernels:
        lower = cholesky(covariance * label_covariance + eye * diag_noise, lower=True, check_finite=False)
        whitened_y = solve_triangular(lower, context.y, lower=True, check_finite=False)
        signed_cross = contrast * signed[:, None]
        phase_minus, phase_plus = (
            conditional_value(lower, whitened_y, cross * (shared + state * signed_cross), incumbent, evaluate)
            for state in (-1, 1)
        )
        probability = (1 + cross[labels == 1].sum(axis=0)) / (2 + cross[known].sum(axis=0))
        values.append((1 - probability) * phase_minus + probability * phase_plus)
    return context.weights @ values


def forecast(method, context, labels, params, candidate):
    """Return the two experts' pre-assay probabilities of beating the incumbent."""
    if method not in METHODS:
        raise ValueError(f"unknown phase trust method {method!r}")
    if type(candidate) is not int and not isinstance(candidate, np.integer):
        raise ValueError("forecast candidate must be one unmeasured recipe ID")
    column = np.flatnonzero(context.query == candidate)
    if len(column) != 1:
        raise ValueError("forecast candidate must be one unmeasured recipe ID")
    labels = frozen.validate_labels(labels, context.y.shape)
    kernels = tuple((covariance, cross[:, column]) for covariance, cross in context.kernels)
    recipe = recipe_probability(context, kernels)[0]
    phase = phase_prediction(context, labels, kernels, improvement_probability)[0] if np.any(labels >= 0) else recipe
    return float(np.clip(recipe, 0, 1)), float(np.clip(phase, 0, 1))


def trust_weight(method, context, params):
    prior = float(params.get("trust_prior", 0.25))
    if not np.isfinite(prior) or not 0 < prior < 1:
        raise ValueError("the prior phase weight must lie strictly between zero and one")
    if method == "fixed_phase_trust":
        return prior

    decay = float(params.get("trust_decay", 0.8))
    window = params.get("trust_window", 6)
    if not np.isfinite(decay) or not 0 <= decay <= 1 or type(window) is not int or window < 1:
        raise ValueError("trust decay and window must be a probability and a positive integer")
    history = np.asarray(context.feedback, dtype=float)
    if history.ndim != 1 or not np.isfinite(history).all() or np.any(np.abs(history) > 1):
        raise ValueError("feedback must contain chronological finite Brier differences in [-1, 1]")
    recent = history[-window:]
    if not recent.size:
        return prior
    ages = np.arange(len(recent) - 1, -1, -1)
    return float(expit(logit(prior) + recent @ (decay**ages)))


def scores(method, context, labels, params):
    """Blend frozen expert acquisitions using only already-earned feedback."""
    if method not in METHODS:
        raise ValueError(f"unknown phase trust method {method!r}")
    labels = frozen.validate_labels(labels, context.y.shape)
    if not np.any(labels >= 0):
        return context.recipe_ei.copy()
    phase = phase_prediction(context, labels, context.kernels, frozen.normal_ei)
    weight = trust_weight(method, context, params)
    return (1 - weight) * context.recipe_ei + weight * phase
