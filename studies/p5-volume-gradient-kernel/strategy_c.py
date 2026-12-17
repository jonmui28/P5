"""Adapt the composition GP's local length scales using paid continuous geometry."""
import numpy as np

import frozen_worker as frozen


def length_factors(context, readout):
    """Map a paid-only smooth geometry gradient to a bounded local shortening."""
    values = np.asarray(readout, dtype=float)
    if values.shape != context.sites.shape or np.isinf(values).any():
        raise ValueError("continuous structure must align to paid sites and use NaN for missing observations")
    observed = np.isfinite(values)
    geometry = context.geometry
    if np.count_nonzero(observed) < 2:
        return np.ones(len(geometry.x))
    values = values[observed]
    spread = values.std()
    if spread <= 1e-12 * max(1.0, float(np.max(np.abs(values)))):
        return np.ones(len(geometry.x))

    normalized = (values - values.mean()) / spread
    paid = context.sites[observed]
    h = 0.5 * geometry.median
    weights = np.exp(-0.5 * (geometry.distance[paid, :] / h)**2).T
    denominator = 1 + weights.sum(axis=1)
    predicted = (weights @ normalized) / denominator
    centered_weights = weights * (normalized[None, :] - predicted[:, None])
    # Each derivative uses the public composition displacement to a paid site.
    # The extra term in the denominator is a fixed zero-mean background anchor.
    derivative = (centered_weights @ geometry.x[paid]
                  - geometry.x * centered_weights.sum(axis=1, keepdims=True))
    scaled_slope = np.linalg.norm(derivative, axis=1) / (h * denominator)
    return 1 / (1 + 0.5 * scaled_slope / (1 + scaled_slope))


def metric_terms(distance, left, right, dimension, reference):
    """Paciorek–Schervish metric and normalization for isotropic local lengths."""
    left = left[:, None]
    right = right[None, :]
    mean_squared = 0.5 * (left**2 + right**2)
    normalization = (left * right / mean_squared)**(0.5 * dimension)
    scaled_distance = np.sqrt(5) * distance / (reference * np.sqrt(mean_squared))
    return normalization, scaled_distance


def matern(terms, multiplier):
    normalization, scaled_distance = terms
    radius = scaled_distance / multiplier
    return normalization * (1 + radius + radius**2 / 3) * np.exp(-radius)


def local_length_kernels(context, factors):
    """Build the paid covariance and unmeasured cross-covariance for both prior scales."""
    geometry, paid, query = context.geometry, context.sites, context.query
    dimension = geometry.x.shape[1]
    within = metric_terms(geometry.distance[np.ix_(paid, paid)], factors[paid], factors[paid],
                          dimension, geometry.median)
    cross = metric_terms(geometry.distance[np.ix_(paid, query)], factors[paid], factors[query],
                         dimension, geometry.median)
    return tuple((matern(within, multiplier), matern(cross, multiplier)) for multiplier in (0.5, 1.5))


def scores(method, context, labels, params):
    if method not in ("volume_gradient", "volume_gradient_global") or params:
        raise ValueError("unknown E149 model or nonempty parameter lock")
    factors = length_factors(context, labels)
    if np.all(factors == 1):
        return context.recipe_ei.copy()
    if method == "volume_gradient_global":
        factors.fill(factors.mean())
    return frozen.recipe_fit(local_length_kernels(context, factors), context.y)[1]
