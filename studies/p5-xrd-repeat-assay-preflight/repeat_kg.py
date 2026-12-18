"""Heteroscedastic GP and exact finite-candidate knowledge gradient for one target."""

from dataclasses import dataclass
from math import exp, expm1, fsum, isfinite, log, pi, sqrt

import numpy as np
from scipy.linalg import cholesky, solve_triangular
from scipy.spatial.distance import cdist
from scipy.special import log_ndtr


LOG_SQRT_TWO_PI = log(2 * pi) / 2


@dataclass(frozen=True)
class Posterior:
    """Latent property moments. Assay noise is kept outside the covariance."""

    mean: np.ndarray
    covariance: np.ndarray


def matern52(descriptors, length_scale, signal_variance=1.0):
    """Construct a common nominal-descriptor signal kernel."""
    x = np.asarray(descriptors, dtype=float)
    if (x.ndim != 2 or not x.size or not np.isfinite(x).all() or not isfinite(length_scale) or length_scale <= 0
            or not isfinite(signal_variance) or signal_variance < 0):
        raise ValueError("expected finite descriptors, positive length and nonnegative signal variance")
    distance = sqrt(5) * cdist(x, x) / length_scale
    return signal_variance * (1 + distance + distance ** 2 / 3) * np.exp(-distance)


def _indices(values, size):
    rows = np.asarray(values)
    if rows.ndim != 1 or (rows.size and (not np.issubdtype(rows.dtype, np.integer)
                                       or np.any((rows < 0) | (rows >= size)))):
        raise ValueError("candidate IDs must be an in-range one-dimensional integer sequence")
    return rows.astype(np.intp)


def _variances(values, size):
    noise = np.asarray(values, dtype=float)
    if noise.ndim == 0:
        noise = np.full(size, float(noise))
    if noise.shape != (size,) or not np.isfinite(noise).all() or np.any(noise < 0):
        raise ValueError("expected one finite nonnegative assay variance per row")
    return noise


def _aggregate(sites, rewards, noise):
    """Combine independent repeats using precision weights, with exact observations taking precedence."""
    unique, groups = np.unique(sites, return_inverse=True)
    means = np.empty(len(unique))
    variances = np.empty(len(unique))
    for i in range(len(unique)):
        here = groups == i
        y, v = rewards[here], noise[here]
        exact = y[v == 0]
        if len(exact):
            if np.any(exact != exact[0]):
                raise ValueError("inconsistent noiseless measurements on the same specimen")
            means[i], variances[i] = exact[0], 0.0
        else:
            least = float(v.min())
            relative = least / v
            total = fsum(relative)
            means[i] = fsum((relative / total) * y)
            variances[i] = least / total
    return unique, means, variances


def _whiten(system, cross, residual):
    try:
        lower = cholesky(system, lower=True, check_finite=False)
    except np.linalg.LinAlgError:
        # An exact observation can make a valid finite GP singular, for example at duplicate descriptors.
        eigenvalues, vectors = np.linalg.eigh(system)
        spectral_scale = np.max(np.abs(eigenvalues))
        tolerance = np.finfo(float).eps * len(eigenvalues) * spectral_scale
        if np.any(eigenvalues < -tolerance):
            raise ValueError("assay covariance is not positive semidefinite")
        kept = eigenvalues > tolerance
        null_component = vectors[:, ~kept].T @ residual
        if np.linalg.norm(null_component) > 100 * np.finfo(float).eps * max(1.0, np.linalg.norm(residual)):
            raise ValueError("noiseless observations are inconsistent with the supported GP")
        projection = vectors[:, kept].T / np.sqrt(eigenvalues[kept])[:, None]
        return projection @ cross, projection @ residual
    return (solve_triangular(lower, cross, lower=True, check_finite=False),
            solve_triangular(lower, residual, lower=True, check_finite=False))


def fit_posterior(prior_covariance, sites, outcomes, assay_variances, prior_mean=None):
    """Condition the latent finite GP using paid observations, allowing repeated specimen IDs."""
    kernel = np.asarray(prior_covariance, dtype=float)
    if (kernel.ndim != 2 or not kernel.size or kernel.shape[0] != kernel.shape[1] or
            not np.isfinite(kernel).all() or not np.allclose(kernel, kernel.T, atol=1e-12, rtol=0)
            or np.any(kernel.diagonal() < 0)):
        raise ValueError("expected a finite symmetric prior covariance with nonnegative diagonal")
    size = len(kernel)
    mean = np.zeros(size) if prior_mean is None else np.asarray(prior_mean, dtype=float)
    if mean.ndim == 0:
        mean = np.full(size, float(mean))
    paid = _indices(sites, size)
    y = np.asarray(outcomes, dtype=float)
    noise = _variances(assay_variances, len(paid))
    if mean.shape != (size,) or not np.isfinite(mean).all() or y.shape != paid.shape or not np.isfinite(y).all():
        raise ValueError("expected finite prior means and one observed outcome per paid assay")
    if not paid.size:
        return Posterior(mean.copy(), kernel.copy())
    unique, averages, noise = _aggregate(paid, y, noise)
    cross = kernel[unique, :]
    observed = kernel[np.ix_(unique, unique)] + np.diag(noise)
    factor, target = _whiten(observed, cross, averages - mean[unique])
    mean = mean + factor.T @ target
    covariance = kernel - factor.T @ factor
    covariance = (covariance + covariance.T) / 2
    diagonal = covariance.diagonal()
    scale = max(1.0, float(kernel.diagonal().max()))
    if diagonal.min() < -1e-10 * scale:
        raise ValueError("conditioning produced invalid latent variance")
    np.fill_diagonal(covariance, np.maximum(diagonal, 0))
    fixed = unique[noise == 0]
    mean[fixed] = averages[noise == 0]
    covariance[fixed, :] = 0
    covariance[:, fixed] = 0
    return Posterior(mean, covariance)


def action_variances(public_variances, paid_sites, paid_overrides=None):
    """Overlay paid structural noise estimates onto a public fallback vector."""
    public = np.asarray(public_variances, dtype=float)
    if public.ndim != 1 or not len(public):
        raise ValueError("provide a public fallback variance for each candidate")
    result = _variances(public, len(public)).copy()
    paid = set(_indices(paid_sites, len(public)).tolist())
    if paid_overrides is None:
        return result
    for candidate, variance in paid_overrides.items():
        if not isinstance(candidate, (int, np.integer)) or isinstance(candidate, (bool, np.bool_)) or candidate not in paid:
            raise ValueError("structural noise overrides require an already paid specimen")
        if not isfinite(variance) or variance < 0:
            raise ValueError("paid structural noise estimates must be finite and nonnegative")
        result[candidate] = variance
    return result


def _crossing_improvement(point):
    """Return E[(Z - point)+] - (0 - point)+, evaluated without subtracting distant tails."""
    distance = abs(point)
    if distance >= 38:
        return 0.0
    log_density = -distance * distance / 2 - LOG_SQRT_TWO_PI
    if distance == 0:
        return exp(log_density)
    log_ratio = log(distance) + float(log_ndtr(-distance)) - log_density
    return exp(log_density) * -expm1(min(log_ratio, 0.0))


def normal_envelope_gain(intercepts, slopes):
    """Return E[max_j(intercept_j + slope_j Z)] - max_j(intercept_j) for Z ~ N(0,1)."""
    a = np.asarray(intercepts, dtype=float)
    b = np.asarray(slopes, dtype=float)
    if a.ndim != 1 or not len(a) or b.shape != a.shape or not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("expected nonempty aligned finite envelope lines")
    # Larger intercepts come first for exactly equal slopes.
    order = np.lexsort((-a, b))
    hull_a, hull_b, crossings = [], [], []
    for i in order:
        offset, slope = float(a[i]), float(b[i])
        if hull_b and slope == hull_b[-1]:
            continue
        crossing = -np.inf
        while hull_b:
            crossing = (hull_a[-1] - offset) / (slope - hull_b[-1])
            if crossing > crossings[-1]:
                break
            hull_a.pop()
            hull_b.pop()
            crossings.pop()
        hull_a.append(offset)
        hull_b.append(slope)
        crossings.append(crossing if len(hull_b) > 1 else -np.inf)
    # A convex piecewise-linear envelope is a line plus positive slope jumps times hinge functions.
    # Subtracting its value at zero leaves only the expected gains at the crossings.
    return fsum((hull_b[i] - hull_b[i - 1]) * _crossing_improvement(crossings[i])
                for i in range(1, len(hull_b)))


def knowledge_gradient(posterior, assay_variances, actions=None, recommendations=None, *, expand_recommendations=False,
                       batch_size=64):
    """Score each assay's expected gain over the current best eligible posterior mean.

    With expand_recommendations, the selected action becomes eligible for the terminal recommendation.
    An assay at an already eligible specimen leaves the recommendation roster unchanged.
    """
    mean, covariance = posterior.mean, posterior.covariance
    size = len(mean)
    if (not size or covariance.shape != (size, size) or type(batch_size) is not int or batch_size < 1):
        raise ValueError("expected finite candidate moments and a positive batch size")
    action_rows = np.arange(size) if actions is None else _indices(actions, size)
    terminal_rows = np.arange(size) if recommendations is None else _indices(recommendations, size)
    variances = _variances(assay_variances, size)
    if (not terminal_rows.size or len(np.unique(action_rows)) != len(action_rows)
            or len(np.unique(terminal_rows)) != len(terminal_rows)):
        raise ValueError("require unique eligible actions and at least one distinct recommendation")
    current_best = mean[terminal_rows].max()
    terminal_mean = mean[terminal_rows] - current_best
    terminal_mask = np.zeros(size, dtype=bool)
    terminal_mask[terminal_rows] = True
    output = np.zeros(len(action_rows))
    for start in range(0, len(action_rows), batch_size):
        batch = action_rows[start:start + batch_size]
        denominator = np.sqrt(covariance[batch, batch] + variances[batch])
        cross = covariance[np.ix_(terminal_rows, batch)]
        slopes = np.divide(cross, denominator, out=np.zeros_like(cross), where=denominator > 0)
        for i, candidate in enumerate(batch):
            column = slopes[:, i]
            if expand_recommendations and not terminal_mask[candidate]:
                additional_mean = mean[candidate] - current_best
                additional_slope = covariance[candidate, candidate] / denominator[i] if denominator[i] > 0 else 0.
                incremental = normal_envelope_gain(np.r_[terminal_mean, additional_mean],
                                                   np.r_[column, additional_slope])
                output[start + i] = max(0., additional_mean) + incremental
            else:
                output[start + i] = normal_envelope_gain(terminal_mean, column)
    return output


def choose_action(actions, scores, *, tolerance=1e-12):
    """Resolve numerical ties toward the smallest canonical candidate ID."""
    ids = np.asarray(actions)
    values = np.asarray(scores, dtype=float)
    if (ids.ndim != 1 or values.shape != ids.shape or not ids.size or
            not np.issubdtype(ids.dtype, np.integer) or np.any(ids < 0) or not np.isfinite(values).all()
            or not isfinite(tolerance) or tolerance < 0):
        raise ValueError("expected nonempty aligned candidate IDs and scores with a nonnegative tie tolerance")
    return int(ids[values >= values.max() - tolerance].min())


def recommend(posterior, candidates=None, *, tolerance=1e-12):
    """Return the eligible candidate with highest posterior mean latent property."""
    ids = np.arange(len(posterior.mean)) if candidates is None else _indices(candidates, len(posterior.mean))
    return choose_action(ids, posterior.mean[ids], tolerance=tolerance)
