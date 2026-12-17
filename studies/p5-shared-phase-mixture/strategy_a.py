"""Paid winner phase as a shared composition GP with phase-marginal improvement."""
import numpy as np
from scipy.linalg import cholesky, solve_triangular

import frozen_worker as frozen


def phase_mixture(context, labels, *, local):
    """Fit one shared GP and average conditional EI over possible winning labels.

    Unknown paid phase is moment-marginalized under an independent balanced
    signed state. Candidate class probabilities use paid labels and public
    composition kernels. No structural value is required at any candidate.
    """
    labels = frozen.validate_labels(labels, context.y.shape)
    known = labels >= 0
    if not np.any(known):
        return context.recipe_ei.copy()

    signed = np.where(known, 2.0 * labels - 1.0, 0.0)
    shared, contrast = 0.75, 0.25
    label_covariance = shared + contrast * np.outer(signed, signed)
    diag_noise = frozen.NOISE + contrast * (1 - signed**2)
    identity = np.eye(len(signed))
    improvement_by_kernel = []
    for covariance, cross in context.kernels:
        lower = cholesky(covariance * label_covariance + identity * diag_noise,
                         lower=True, check_finite=False)
        whitened_y = solve_triangular(lower, context.y, lower=True, check_finite=False)
        signed_cross = contrast * signed[:, None]
        improvements = []
        for state in (-1, 1):
            conditional_cross = cross * (shared + state * signed_cross)
            whitened = solve_triangular(lower, conditional_cross, lower=True, check_finite=False)
            mean = whitened.T @ whitened_y
            sd = np.sqrt(np.maximum(1 - np.sum(whitened**2, axis=0), 1e-12))
            improvements.append(frozen.normal_ei(mean, sd, context.y.max()))
        probability = 0.5
        if local:
            positive = cross[labels == 1].sum(axis=0)
            probability = (1 + positive) / (2 + cross[known].sum(axis=0))
        neg_ei, pos_ei = improvements
        improvement_by_kernel.append((1 - probability) * neg_ei + probability * pos_ei)
    return context.weights @ improvement_by_kernel


def scores(method, context, labels, params):
    """Score identical candidate recipes under the registered phase mixture."""
    if method == "phase_mixture":
        return phase_mixture(context, labels, local=True)
    if method == "phase_mixture_flat":
        return phase_mixture(context, labels, local=False)
    raise ValueError(f"unknown E147 method {method!r}")
