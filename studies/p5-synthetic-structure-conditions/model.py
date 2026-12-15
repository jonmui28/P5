"""Paid binary structure coupled to a shared nominal-composition Bayesian optimizer."""

from dataclasses import dataclass

import numpy as np
from scipy.linalg import cho_factor, solve_triangular
from scipy.spatial.distance import cdist
from scipy.special import ndtr, softmax


LENGTHS = (0.4, 1.0, 2.5)
NUGGET = 0.10
JITTER = 1e-10
CAPACITIES = (0.0, 0.5)
CAPACITY_PRIOR = (0.5, 0.5)
CLASS_COUNT_PRIOR = 0.5
PHASE_SHRINK_COUNT = 2.0
PHASE_FEATURE = np.array([-1., 1.]) / np.sqrt(2.0)


@dataclass(frozen=True)
class Geometry:
    x: np.ndarray
    distance: np.ndarray
    hops: np.ndarray
    kernels: tuple[np.ndarray, ...]


def _matern(distance, length):
    r = np.sqrt(5.0) * distance / length
    return (1.0 + r + r * r / 3.0) * np.exp(-r)


def prepare_geometry(x):
    x = np.array(x, dtype=float, copy=True)
    if (x.ndim != 2 or x.shape[1] != 3 or not len(x) or not np.isfinite(x).all()
            or np.any(x < 0) or not np.allclose(x.sum(axis=1), 1.0, atol=1e-8, rtol=0)):
        raise ValueError("Expected finite nonnegative ternary nominal composition.")
    atomic = np.rint(100 * x).astype(int)
    if not np.allclose(100 * x, atomic, atol=1e-8, rtol=0):
        raise ValueError("Expected exact integer atomic-percent recipes.")
    l1 = np.abs(atomic[:, None, :] - atomic[None, :, :]).sum(axis=2)
    if np.any(l1 % 6):
        raise ValueError("Expected a 3 atomic-percent exchange lattice.")
    distance = cdist(np.sqrt(x), np.sqrt(x)) / np.sqrt(2.0)
    nonzero = distance[distance > 0]
    if not len(nonzero):
        raise ValueError("Need distinct recipes.")
    length = float(np.median(nonzero))
    return Geometry(x, distance, l1 // 6,
                    tuple(_matern(distance, scale * length) for scale in LENGTHS))


def _paid_history(geometry, observed, y, labels):
    observed = np.asarray(observed)
    y = np.asarray(y, dtype=float)
    if observed.ndim != 1 or (observed.size and observed.dtype.kind not in "iu"):
        raise ValueError("Paid indices must be a vector of integers.")
    observed = observed.astype(np.intp, copy=False)
    if (np.any(observed < 0) or np.any(observed >= len(geometry.x))
            or len(np.unique(observed)) != len(observed)):
        raise ValueError("Paid indices must be distinct and in range.")
    if y.shape != observed.shape or not np.isfinite(y).all():
        raise ValueError("Expected one finite property per compact paid observation.")
    if labels is not None:
        labels = np.asarray(labels)
        if (labels.shape != observed.shape or labels.dtype.kind not in "biu"
                or np.any(labels < 0) or np.any(labels > 1)):
            raise ValueError("Expected binary structural codes for compact paid observations only.")
    order = np.argsort(observed)
    return observed[order], y[order], None if labels is None else labels[order].astype(np.intp)


def _phase_forecast(geometry, observed, query, labels):
    affinities = geometry.kernels[0][np.ix_(query, observed)]
    prior = (float(labels.sum()) + CLASS_COUNT_PRIOR) / (len(labels) + 2 * CLASS_COUNT_PRIOR)
    probability = (affinities @ labels + PHASE_SHRINK_COUNT * prior) / (
        affinities.sum(axis=1) + PHASE_SHRINK_COUNT
    )
    return probability, prior


def _ei(mean, var, incumbent):
    sd = np.sqrt(np.maximum(var, JITTER))
    delta = mean - incumbent
    z = delta / sd
    return np.maximum(delta * ndtr(z) + sd * np.exp(-0.5 * z * z) / np.sqrt(2 * np.pi), 0)


def _component(train, cross, target, phase_train, phase_cross, capacity):
    """Conditional property means and observational EI given either phase class."""
    if capacity:
        train = train + capacity * phase_train
    factor = cho_factor(train, lower=True, check_finite=False)
    lower = factor[0]
    target_white = solve_triangular(lower, target, lower=True, check_finite=False)
    cross_white = solve_triangular(lower, cross.T, lower=True, check_finite=False)
    base_mean = cross_white.T @ target_white
    base_var = (1.0 + NUGGET) - np.sum(cross_white**2, axis=0)
    if capacity:
        phase_white = solve_triangular(lower, capacity * phase_cross.T, lower=True, check_finite=False)
        phase_mean = phase_white.T @ target_white
        phase_variance = 0.5 * capacity - 0.5 * np.sum(phase_white**2, axis=0)
        covariance = np.sum(cross_white * phase_white, axis=0)
        mean = base_mean[:, None] + phase_mean[:, None] * PHASE_FEATURE
        var = (base_var + phase_variance)[:, None] - 2.0 * covariance[:, None] * PHASE_FEATURE
    else:
        mean = np.broadcast_to(base_mean[:, None], (len(base_mean), 2))
        var = np.broadcast_to(base_var[:, None], mean.shape)
    logp = -np.log(np.diag(lower)).sum() - 0.5 * (target_white @ target_white)
    return mean, _ei(mean, var, np.max(target)), logp


def _predict(geometry, observed, y, query, labels, *, force_zero=False):
    """Average fixed priors over recipe length and phase capacity on paid y."""
    location = float(np.mean(y))
    centered = y - location
    scale = max(float(centered.std()), 1e-8 * float(np.max(np.abs(y))))
    if not scale:
        scale = 1.0
    target = centered / scale
    noise = (NUGGET + JITTER) * np.eye(len(observed))
    caps = CAPACITIES if labels is not None and not force_zero else (0.0,)
    priors = CAPACITY_PRIOR if len(caps) > 1 else (1.0,)
    phase_train = phase_cross = None
    if len(caps) > 1:
        code = PHASE_FEATURE[labels]
        # The product of a recipe covariance and the centered class covariance
        # is PSD. This permits different phase effects in different regions.
        phase_train = geometry.kernels[1][np.ix_(observed, observed)] * np.outer(code, code)
        phase_cross = geometry.kernels[1][np.ix_(query, observed)] * code[None, :]
    mean, ei, logweights = [], [], []
    for kernel in geometry.kernels:
        train = kernel[np.ix_(observed, observed)] + noise
        cross = kernel[np.ix_(query, observed)]
        for capacity, prior in zip(caps, priors):
            expected, improvement, likelihood = _component(train, cross, target, phase_train,
                                                           phase_cross, capacity)
            mean.append(expected)
            ei.append(improvement)
            logweights.append(likelihood + np.log(prior))
    mixture = softmax(logweights)
    return (location + scale * np.tensordot(mixture, mean, axes=1), np.tensordot(mixture, ei, axes=1))


def acquisition(geometry, observed, y, labels, mode, *, force_zero=False):
    if mode not in {"recipe", "structure"}:
        raise ValueError("Choose the recipe or structure policy.")
    observed, y, labels = _paid_history(geometry, observed, y, labels if mode == "structure" else None)
    query = np.setdiff1d(np.arange(len(geometry.x)), observed, assume_unique=True)
    if not len(query):
        raise ValueError("No eligible uncommitted recipe remains.")
    if not len(observed):
        return query, np.ones(len(query))
    if mode == "structure" and labels is None:
        raise ValueError("Structure requires a compact tape of paid binary codes.")
    _, by_class = _predict(geometry, observed, y, query, labels, force_zero=force_zero)
    if labels is None or force_zero:
        value = by_class[:, 0]
    else:
        probability, _ = _phase_forecast(geometry, observed, query, labels)
        value = (1.0 - probability) * by_class[:, 0] + probability * by_class[:, 1]
    return query, value


def _contrast_error(prediction, y):
    return float(abs((prediction[1] - prediction[0]) - (y[1] - y[0])))


def diagnostic(geometry, starts, properties, signals):
    """Leave one of six counted close pairs out; held scans label only the audit."""
    starts = np.asarray(starts)
    properties = np.asarray(properties, dtype=float)
    signals = np.asarray(signals)
    if starts.shape != (12,) or not np.all(geometry.hops[starts[::2], starts[1::2]] == 1):
        raise ValueError("The frozen diagnostic needs six paired, one-hop counted sets.")
    _paid_history(geometry, starts, properties, signals)
    positions = np.arange(12)
    folds = []
    for start in range(0, 12, 2):
        test_pos = positions[start:start+2]
        train_pos = np.setdiff1d(positions, test_pos)
        paid, known, labels = _paid_history(geometry, starts[train_pos], properties[train_pos], signals[train_pos])
        test = starts[test_pos]
        true = properties[test_pos]
        measured_code = signals[test_pos].astype(np.intp)
        recipe, _ = _predict(geometry, paid, known, test, None)
        by_class, _ = _predict(geometry, paid, known, test, labels)
        probability, prior = _phase_forecast(geometry, paid, test, labels)
        forecast = (1.0 - probability) * by_class[:, 0] + probability * by_class[:, 1]
        own = by_class[np.arange(2), measured_code]
        folds.append({
            "test_pair": test.tolist(),
            "pair_structure_class_disagrees": bool(measured_code[0] != measured_code[1]),
            "recipe_contrast_abs_error": _contrast_error(recipe[:, 0], true),
            "hidden_structure_contrast_abs_error": _contrast_error(forecast, true),
            "own_readout_contrast_abs_error": _contrast_error(own, true),
            "phase_forecast_brier": float(np.mean((probability - measured_code)**2)),
            "phase_frequency_brier": float(np.mean((prior - measured_code)**2)),
        })
    mean = {key: float(np.mean([f[key] for f in folds])) for key in (
        "recipe_contrast_abs_error", "hidden_structure_contrast_abs_error", "own_readout_contrast_abs_error",
        "phase_forecast_brier", "phase_frequency_brier")}
    gain = mean["recipe_contrast_abs_error"] - mean["hidden_structure_contrast_abs_error"]
    class_count = int(len(np.unique(signals)))
    return {
        "hidden_structure_contrast_mae_gain": gain,
        "own_readout_contrast_mae_gain": mean["recipe_contrast_abs_error"] - mean["own_readout_contrast_abs_error"],
        "phase_forecast_brier_gain": mean["phase_frequency_brier"] - mean["phase_forecast_brier"],
        "initial_observed_class_count": class_count,
        "diagnostic_eligible": class_count == 2,
        "diagnostic_positive": bool(class_count == 2 and gain > 0),
        "n_structure_discordant_pairs": sum(f["pair_structure_class_disagrees"] for f in folds),
        "errors": mean,
        "folds": folds,
    }
