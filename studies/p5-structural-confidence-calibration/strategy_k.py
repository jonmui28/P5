"""Change frozen composition EI's query uncertainty using paid model errors."""

import numpy as np
from scipy.linalg import cho_solve, cholesky, solve_triangular
from scipy.stats import rankdata

import frozen_worker as frozen


STRUCTURE = "structure_calibration"
COMPOSITION = "composition_calibration"


def predictive_precision(kernel):
    lower = cholesky(kernel + frozen.NOISE * np.eye(len(kernel)), lower=True, check_finite=False)
    return cho_solve((lower, True), np.eye(len(kernel)), check_finite=False)


def standardize(values):
    spread = values.std()
    if spread <= 1e-12:
        return np.zeros_like(values, dtype=float)
    return (values - values.mean()) / spread


def query_log_variance(method, context, labels, params):
    """Estimate one paid association and carry it to queries via public chemistry."""
    if method not in (STRUCTURE, COMPOSITION):
        raise ValueError(f"unexpected confidence calibration method {method!r}")
    labels = np.asarray(labels, dtype=float)
    readable = np.isfinite(labels)
    if readable.sum() < 2:
        return np.zeros(len(context.query))
    (within, cross), _ = context.kernels
    readable_precision = predictive_precision(within[np.ix_(readable, readable)])
    diag = readable_precision.diagonal()
    if method == STRUCTURE:
        values = standardize(labels[readable])
        source = np.abs(readable_precision @ values) / np.sqrt(diag)
    else:
        source = 1.0 / diag
    paid_score = standardize(rankdata(np.round(source, 12), method="average"))
    if not paid_score.any():
        return np.zeros(len(context.query))

    full_precision = readable_precision if readable.all() else predictive_precision(within)
    errors = (full_precision @ context.y) / np.sqrt(full_precision.diagonal())
    spread = np.log1p(np.minimum(errors[readable] ** 2, 9.0))
    ridge = params.get("ridge", 12.0)
    coefficient = (paid_score @ (spread - spread.mean())) / (paid_score @ paid_score + ridge)
    similarities = cross[readable]
    shrinkage = params.get("projection_shrinkage", 2.0)
    query_score = (paid_score @ similarities) / (shrinkage + similarities.sum(axis=0))
    limit = params.get("log_variance_limit", .35)
    return np.clip(coefficient * query_score, -limit, limit)


def scores(method, context, labels, params):
    adjustment = query_log_variance(method, context, labels, params)
    if not adjustment.any():
        return context.recipe_ei
    scale = np.exp(.5 * adjustment)
    improvements = []
    for within, cross in context.kernels:
        lower = cholesky(within + frozen.NOISE * np.eye(len(context.y)), lower=True, check_finite=False)
        alpha = solve_triangular(lower, context.y, lower=True, check_finite=False)
        whitened = solve_triangular(lower, cross, lower=True, check_finite=False)
        mean = whitened.T @ alpha
        sd = np.sqrt(np.maximum(1 - np.sum(whitened ** 2, axis=0), 1e-12))
        improvements.append(frozen.normal_ei(mean, scale * sd, context.y.max()))
    return context.weights @ improvements
