"""Composition GP and an optional paid-only diffraction covariance."""

from dataclasses import dataclass
from hashlib import blake2b

import numpy as np
from scipy.linalg import cho_factor, solve_triangular
from scipy.spatial.distance import cdist
from scipy.special import ndtr, softmax


SCALE_MULTIPLIERS = (0.4, 1.0, 2.5)
NUGGET = 0.10
XRD_CAPACITY = 0.50
PROFILE_KERNEL_LENGTH = 0.45
BIN_WIDTH = 0.75
JITTER = 1e-10
_PERIOD_GROUPS = (
    (1, 18),
    (1, 2, 13, 14, 15, 16, 17, 18),
    (1, 2, 13, 14, 15, 16, 17, 18),
    tuple(range(1, 19)),
    tuple(range(1, 19)),
    (1, 2) + (3,) * 15 + tuple(range(4, 19)),
    (1, 2) + (3,) * 15 + tuple(range(4, 19)),
)


@dataclass
class Geometry:
    pair: np.ndarray
    distances: np.ndarray
    kernels: tuple[np.ndarray, ...]


def _matern(distance, length):
    r = np.sqrt(5.0) * distance / length
    return (1.0 + r + r * r / 3.0) * np.exp(-r)


def prepare_geometry(pairs):
    """Use only the unordered nominal cation pair and periodic-table coordinates."""
    pairs = np.asarray(pairs)
    if (pairs.ndim != 2 or pairs.shape[1] != 2 or pairs.dtype.kind not in "iu"
            or len(pairs) < 2 or np.any(pairs < 1) or np.any(pairs > 118)
            or np.any(pairs[:, 0] == pairs[:, 1])):
        raise ValueError("Require distinct valid cations in every nominal pair.")
    pairs = np.sort(pairs, axis=1)
    if len(np.unique(pairs, axis=0)) != len(pairs):
        raise ValueError("Every nominal composition must occur once.")
    used, inverse = np.unique(pairs, return_inverse=True)
    index = inverse.reshape(pairs.shape)
    period = np.repeat(np.arange(1, 8), [len(group) for group in _PERIOD_GROUPS])
    group = np.concatenate(_PERIOD_GROUPS)
    features = np.c_[used / 118.0, period[used - 1] / 7.0, group[used - 1] / 18.0]
    dsq = cdist(features, features, "sqeuclidean") + 0.10 * (used[:, None] != used[None, :])
    length = float(np.median(np.sqrt(dsq[dsq > 0.0])))
    i, j = index.T
    def aligned(matrix):
        return (matrix[np.ix_(i, i)], matrix[np.ix_(j, j)],
                matrix[np.ix_(i, j)], matrix[np.ix_(j, i)])

    same1, same2, swapped1, swapped2 = aligned(dsq)
    distances = np.sqrt(0.5 * np.minimum(same1 + same2, swapped1 + swapped2))
    kernels = []
    for scale in SCALE_MULTIPLIERS:
        element = _matern(np.sqrt(dsq), length * scale)
        same1, same2, swapped1, swapped2 = aligned(element)
        similarity = same1 * same2 + swapped1 * swapped2
        normalizer = np.sqrt(np.diag(similarity))
        kernels.append(similarity / np.outer(normalizer, normalizer))
    return Geometry(pairs, distances, tuple(kernels))


def fingerprint(peaks):
    """Bin the archived peak list twice and take square roots of area fractions."""
    peaks = np.ascontiguousarray(peaks, dtype=np.float64)
    if peaks.ndim != 3 or peaks.shape[1:] != (20, 2) or not np.isfinite(peaks).all():
        raise ValueError("Expected finite paid peak lists shaped n by 20 by 2.")
    angles, intensities = peaks[:, :, 0], peaks[:, :, 1]
    if (np.any(intensities < 0) or np.any(angles < 0) or np.any(angles > 180)
            or np.any((angles == 0) & (intensities > 0)) or np.any(intensities.sum(axis=1) <= 0)):
        raise ValueError("Invalid angles, relative intensities or zero-area paid spectra.")
    output = []
    bins = int(180 / BIN_WIDTH) + 2
    for shift in (0.0, 0.5):
        indices = np.floor(angles / BIN_WIDTH + shift).astype(int)
        areas = np.asarray([np.bincount(row, weights=weight, minlength=bins)
                            for row, weight in zip(indices, intensities)])
        output.append(np.sqrt(areas / (2.0 * areas.sum(axis=1, keepdims=True))))
    return np.concatenate(output, axis=1)


def compact_features(geometry, paid, y, peaks, cache=None):
    paid = np.asarray(paid)
    y = np.asarray(y, dtype=float)
    if (paid.ndim != 1 or paid.dtype.kind not in "iu" or not len(paid)
            or np.any(paid < 0) or np.any(paid >= len(geometry.pair)) or len(np.unique(paid)) != len(paid)):
        raise ValueError("Use a compact tape of distinct valid paid indices.")
    if y.shape != paid.shape or not np.isfinite(y).all():
        raise ValueError("Use one finite recorded target for each paid row.")
    features = None
    if peaks is not None:
        peaks = np.ascontiguousarray(peaks, dtype=np.float64)
        if peaks.shape != (len(paid), 20, 2):
            raise ValueError("Only paid peak lists can enter this structural arm.")
        if cache is None:
            features = fingerprint(peaks)
        else:
            keys = [blake2b(row.view(np.uint8), digest_size=16).digest() for row in peaks]
            missing = {key: row for key, row in zip(keys, peaks) if key not in cache}
            if missing:
                cache.update(zip(missing, fingerprint(np.stack(list(missing.values())))))
            features = np.asarray([cache[key] for key in keys])
    order = np.argsort(paid)
    return paid[order], y[order], None if features is None else features[order]


def _weights(geometry, paid, query):
    affinity = geometry.kernels[1][np.ix_(query, paid)]
    mass = affinity.sum(axis=1)
    shrink = np.divide(affinity.max(axis=1), mass, out=np.zeros(len(mass)), where=mass > 0)
    return affinity * shrink[:, None]


def _profile_kernel(left, right):
    return np.exp(-0.5 * cdist(left, right, "sqeuclidean") / PROFILE_KERNEL_LENGTH**2)


def centered_profile_kernel(profile):
    kernel = _profile_kernel(profile, profile)
    average = kernel.mean(axis=0)
    return kernel - average[:, None] - average[None, :] + average.mean()


def _structural_terms(geometry, paid, query, profiles, test_profiles=None):
    seen = centered_profile_kernel(profiles)
    if test_profiles is None:
        weights = _weights(geometry, paid, query)
        cross = weights @ seen
        return seen, cross, np.sum(cross * weights, axis=1)

    # Same paid kernel and scaling for the own-scan diagnostic. Only the
    # held-out cross-covariance changes with access to its observed peaks.
    raw = _profile_kernel(profiles, profiles)
    raw_cross = _profile_kernel(test_profiles, profiles)
    average = raw.mean(axis=0)
    cross = raw_cross - raw_cross.mean(axis=1, keepdims=True) - average[None, :] + average.mean()
    diagonal = 1.0 - 2.0 * raw_cross.mean(axis=1) + average.mean()
    return seen, cross, diagonal


def _ei(mean, variance, incumbent):
    sd = np.sqrt(np.maximum(variance, JITTER))
    diff = mean - incumbent
    normalized = diff / sd
    return np.maximum(diff * ndtr(normalized) + sd * np.exp(-0.5 * normalized**2) / np.sqrt(2 * np.pi), 0)


def predict(geometry, paid, y, query, profiles=None, *, test_profiles=None, capacity=XRD_CAPACITY):
    """Return native posterior means and standardized observational EI."""
    offset = float(y.mean())
    target = y - offset
    scale = max(float(target.std()), 1e-8 * float(np.max(np.abs(y)))) or 1.0
    target /= scale
    noise = (NUGGET + JITTER) * np.eye(len(paid))
    terms = None
    if capacity and profiles is not None:
        terms = _structural_terms(geometry, paid, query, profiles, test_profiles)
    means, scores, likelihood = [], [], []
    for kernel in geometry.kernels:
        train = kernel[np.ix_(paid, paid)] + noise
        cross = kernel[np.ix_(query, paid)]
        diagonal = np.full(len(query), 1.0 + NUGGET)
        if terms is not None:
            train += capacity * terms[0]
            cross += capacity * terms[1]
            diagonal += capacity * terms[2]
        factor = cho_factor(train, lower=True, check_finite=False)
        lower = factor[0]
        whitened_y = solve_triangular(lower, target, lower=True, check_finite=False)
        whitened_cross = solve_triangular(lower, cross.T, lower=True, check_finite=False)
        mean = whitened_cross.T @ whitened_y
        var = diagonal - np.sum(whitened_cross**2, axis=0)
        means.append(mean)
        scores.append(_ei(mean, var, target.max()))
        likelihood.append(-np.log(np.diag(lower)).sum() - 0.5 * (whitened_y @ whitened_y))
    mix = softmax(likelihood)
    return offset + scale * (mix @ np.asarray(means)), mix @ np.asarray(scores)


def acquisition(geometry, paid, y, peaks, mode, *, capacity=XRD_CAPACITY, cache=None):
    if mode not in {"recipe", "structure"} or (mode == "structure" and peaks is None):
        raise ValueError("Provide the registered policy and its paid-only peak tape when needed.")
    paid, y, profiles = compact_features(geometry, paid, y, peaks if mode == "structure" else None, cache)
    query = np.setdiff1d(np.arange(len(geometry.pair)), paid, assume_unique=True)
    if not len(query):
        raise ValueError("No uncommitted candidate remains.")
    return query, predict(geometry, paid, y, query, profiles, capacity=capacity)[1]


def diagnostic(geometry, start, y, peaks, cache=None):
    """Leave out each counted pair. Its scans serve only as audit truth."""
    start = np.asarray(start, dtype=int)
    y = np.asarray(y, dtype=float)
    pa = np.asarray(peaks, dtype=float)
    if start.shape != (12,) or y.shape != start.shape or pa.shape != (12, 20, 2):
        raise ValueError("Expected six close pairs and their compact counted assay tapes.")
    result = []
    for i in range(0, 12, 2):
        hold = np.arange(i, i + 2)
        learn = np.setdiff1d(np.arange(12), hold)
        train, training_y, profiles = compact_features(geometry, start[learn], y[learn], pa[learn], cache)
        test = start[hold]
        reference = fingerprint(pa[hold])
        average = profiles.mean(axis=0)
        forecast = average + _weights(geometry, train, test) @ (profiles - average)
        recipe = predict(geometry, train, training_y, test)[0]
        hidden = predict(geometry, train, training_y, test, profiles)[0]
        own_scan = predict(geometry, train, training_y, test, profiles, test_profiles=reference)[0]
        actual = y[hold[1]] - y[hold[0]]
        error = [float(abs(p[1] - p[0] - actual)) for p in (recipe, hidden, own_scan)]
        result.append({
            "test": test.tolist(),
            "mean_fingerprint_squared_error": float(np.mean(np.sum((average - reference)**2, axis=1))),
            "forecast_fingerprint_squared_error": float(np.mean(np.sum((forecast - reference)**2, axis=1))),
            "recipe_contrast_error": error[0],
            "hidden_structure_contrast_error": error[1],
            "own_scan_contrast_error": error[2],
        })
    errors = {name: float(np.mean([row[name] for row in result])) for name in result[0] if name != "test"}
    return {
        "folds": result,
        "errors": errors,
        "hidden_fingerprint_gain": errors["mean_fingerprint_squared_error"] - errors["forecast_fingerprint_squared_error"],
        "hidden_structure_contrast_mae_gain": errors["recipe_contrast_error"] - errors["hidden_structure_contrast_error"],
        "own_scan_contrast_mae_gain": errors["recipe_contrast_error"] - errors["own_scan_contrast_error"],
    }
