"""Learn relative sensitivity to elemental substitutions from paid readouts."""
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.spatial.distance import cdist

import frozen_worker as frozen


def fraction_weights(context, labels, *, property_response):
    """Fit a shrunk chemical metric with the same nominal mean squared distance."""
    geometry = context.geometry
    fractions = geometry.composition
    readout = np.asarray(labels, dtype=float)
    if readout.shape != context.sites.shape or np.isinf(readout).any():
        raise ValueError("chemistry metric requires one finite or missing readout per paid recipe")
    observed = np.isfinite(readout)
    neutral = np.ones(fractions.shape[1])
    if np.count_nonzero(observed) < 2:
        return neutral
    response = context.y[observed] if property_response else readout[observed]
    scale = response.std()
    if scale <= 1e-12 * max(1.0, float(np.max(np.abs(response)))):
        return neutral

    standardized = (response - response.mean()) / scale
    paid = fractions[context.sites[observed]]
    centered = paid - paid.mean(axis=0)
    ridge = centered @ centered.T + 0.25 * np.eye(len(paid))
    dual = cho_solve(cho_factor(ridge, lower=True, check_finite=False), standardized, check_finite=False)
    squared_slope = (centered.T @ dual)**2
    raw = 1 + 2 * squared_slope / (1 + squared_slope.max())

    # The uniform nominal mean squared difference in coordinate j is twice
    # its population variance. This normalization preserves their weighted sum.
    spread = fractions.var(axis=0)
    if spread.sum() == 0 or np.all(raw == 1):
        return neutral
    return raw / ((raw @ spread) / spread.sum())


def chemistry_kernels(context, weights):
    """Redistribute fraction-coordinate sensitivity in the original property GP."""
    geometry = context.geometry
    dimensions = len(weights)
    if not np.array_equal(geometry.x[:, :dimensions], geometry.composition):
        raise ValueError("public composition fractions no longer match the property's first feature columns")
    fitted_coordinates = geometry.x.copy()
    fitted_coordinates[:, :dimensions] *= np.sqrt(weights)
    paid = fitted_coordinates[context.sites]
    query = fitted_coordinates[context.query]
    within, cross = cdist(paid, paid), cdist(paid, query)

    def matern(distance, length):
        r = (np.sqrt(5) / length) * distance
        return (1 + r + r**2 / 3) * np.exp(-r)

    return tuple((matern(within, multiplier * geometry.median), matern(cross, multiplier * geometry.median))
                 for multiplier in (0.5, 1.5))


def supplemented_weights(context, labels):
    """Keep property weights when paid structure cannot inform the metric."""
    property_weights = fraction_weights(context, labels, property_response=True)
    geometry_weights = fraction_weights(context, labels, property_response=False)
    if np.all(geometry_weights == 1):
        return property_weights
    # Both component metrics already have unit nominal variance-weighted mean.
    return 0.75 * property_weights + 0.25 * geometry_weights


def scores(method, context, labels, params):
    if method not in ("chemistry_metric", "property_metric", "supplemented_metric") or params:
        raise ValueError("unknown chemistry metric model or nonempty parameter lock")
    if method == "supplemented_metric":
        weights = supplemented_weights(context, labels)
    else:
        weights = fraction_weights(context, labels, property_response=method == "property_metric")
    if np.all(weights == 1):
        return context.recipe_ei.copy()
    return frozen.recipe_fit(chemistry_kernels(context, weights), context.y)[1]
