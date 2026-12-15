"""Composition EI with an optional kernel from already-acquired diffraction."""

from collections import OrderedDict
from dataclasses import dataclass, field
from hashlib import blake2b

import numpy as np
from scipy.linalg import cho_factor, solve_triangular
from scipy.ndimage import gaussian_filter1d, grey_opening
from scipy.spatial.distance import cdist
from scipy.special import ndtr, softmax


LENGTHS = (0.4, 1.0, 2.5)
PROPERTY_NUGGET = 0.10
XRD_CAPACITY = 0.50
PROFILE_RBF_LENGTH = 0.45
BIN_WIDTH_DEG = 0.75
BACKGROUND_DEG = 3.0
SMOOTH_DEG = 0.10
JITTER = 1e-10
CACHE_SIZE = 512


@dataclass
class Geometry:
    x: np.ndarray
    theta: np.ndarray
    distances: np.ndarray
    kernels: tuple[np.ndarray, ...]
    bins: tuple[tuple[np.ndarray, int], ...]
    background_width: int
    smooth_width: float
    profile_cache: OrderedDict = field(default_factory=OrderedDict, repr=False)


def comp_distance(x):
    """Hellinger distance for public nonnegative nominal composition vectors."""
    x = np.asarray(x, dtype=float)
    if (x.ndim != 2 or x.shape[1] < 2 or not len(x) or not np.isfinite(x).all()
            or np.any(x < 0.0) or not np.allclose(x.sum(axis=1), 1.0, atol=1e-8, rtol=0.0)):
        raise ValueError("Expected finite nonnegative composition fractions with row sums one.")
    return cdist(np.sqrt(x), np.sqrt(x)) / np.sqrt(2.0)


def _matern(distance, length):
    r = np.sqrt(5.0) * distance / length
    return (1.0 + r + r**2 / 3.0) * np.exp(-r)


def prepare_geometry(x, theta):
    x = np.array(x, dtype=float, copy=True)
    distances = comp_distance(x)
    positive = distances[distances > 0.0]
    if not len(positive):
        raise ValueError("Need distinct compositions.")
    length = float(np.median(positive))
    kernels = tuple(_matern(distances, multiplier * length) for multiplier in LENGTHS)
    theta = np.asarray(theta, dtype=float)
    if theta.ndim != 1 or len(theta) < 20 or not np.isfinite(theta).all() or np.any(np.diff(theta) <= 0):
        raise ValueError("Expected a common finite increasing diffraction grid.")
    step = float(np.median(np.diff(theta)))
    if not np.allclose(np.diff(theta), step, rtol=1e-3, atol=1e-8):
        raise ValueError("The fixed angle-window processing needs a regular instrument grid.")
    bins = []
    for shift in (0.0, 0.5 * BIN_WIDTH_DEG):
        index = np.floor((theta - theta[0] + shift) / BIN_WIDTH_DEG).astype(int)
        bins.append((index, int(index.max() + 1)))
    width = max(3, 2 * int(round(BACKGROUND_DEG / (2 * step))) + 1)
    return Geometry(x, theta, distances, kernels, tuple(bins), width, SMOOTH_DEG / step)


def _history(geometry, observed, y):
    observed = np.asarray(observed)
    y = np.asarray(y, dtype=float)
    if observed.ndim != 1 or (observed.size and observed.dtype.kind not in "iu"):
        raise ValueError("Counted site IDs must be a one-dimensional integer vector.")
    observed = observed.astype(np.intp, copy=False)
    if (np.any(observed < 0) or np.any(observed >= len(geometry.x))
            or len(np.unique(observed)) != len(observed)):
        raise ValueError("Counted site IDs must be distinct and in range.")
    if y.shape != observed.shape or not np.isfinite(y).all():
        raise ValueError("Expected one finite confirmed target per counted site.")
    return observed, y


def _new_fingerprint(geometry, counts):
    background = grey_opening(counts, size=geometry.background_width, mode="reflect")
    signal = np.maximum(counts - background, 0.0)
    signal = gaussian_filter1d(signal, geometry.smooth_width, mode="reflect")
    mass = float(signal.sum())
    if mass <= JITTER:
        return np.zeros(sum(n for _, n in geometry.bins))
    # Squared feature distances combine two staggered Hellinger profiles.
    return np.concatenate([
        np.sqrt(np.bincount(index, weights=signal, minlength=count) / (2.0 * mass))
        for index, count in geometry.bins
    ])


def fingerprints(geometry, spectra, count):
    """Process compact supplied spectra without fitting a corpus transform."""
    spectra = np.ascontiguousarray(spectra, dtype=np.float64)
    if spectra.shape != (count, len(geometry.theta)) or not np.isfinite(spectra).all():
        raise ValueError("Only finite compact paid scans on the common angle grid may be used.")
    profiles = []
    for scan in spectra:
        key = blake2b(scan.view(np.uint8), digest_size=16).digest()
        if key in geometry.profile_cache:
            geometry.profile_cache.move_to_end(key)
        else:
            geometry.profile_cache[key] = _new_fingerprint(geometry, scan)
        profiles.append(geometry.profile_cache[key])
    while len(geometry.profile_cache) > CACHE_SIZE:
        geometry.profile_cache.popitem(last=False)
    return np.asarray(profiles).reshape(count, sum(n for _, n in geometry.bins))


def _scan_kernel(profiles):
    active = np.flatnonzero(np.linalg.norm(profiles, axis=1) > JITTER)
    result = np.zeros((len(profiles), len(profiles)))
    if len(active) < 2:
        return result
    squared = cdist(profiles[active], profiles[active], metric="sqeuclidean")
    cov = np.exp(-0.5 * squared / PROFILE_RBF_LENGTH**2)
    average = cov.mean(axis=0)
    cov = cov - average[None, :] - average[:, None] + average.mean()
    result[np.ix_(active, active)] = cov
    return result


def _transport_weights(geometry, train, test):
    affinity = geometry.kernels[1][np.ix_(test, train)]
    # Remaining mass is the zero-centered prior feature off paid support.
    mass = affinity.sum(axis=1)
    shrink = np.divide(affinity.max(axis=1), mass, out=np.zeros(len(mass)), where=mass > 0.0)
    return affinity * shrink[:, None]


def _xrd_terms(geometry, observed, query, profiles):
    # W is computed from the registered compositions and the paid IDs only.
    # Its columns are the paid specimens. S is computed from their spectra only.
    paid_kernel = _scan_kernel(profiles)
    if np.max(np.abs(paid_kernel)) <= JITTER:
        return None
    # Counted rows use their own realized Hellinger features. Unknown rows
    # use only a composition-local convex combination of the paid features.
    w_query = _transport_weights(geometry, observed, query)
    latent = w_query @ paid_kernel
    return (XRD_CAPACITY * paid_kernel,
            XRD_CAPACITY * latent,
            XRD_CAPACITY * np.sum(latent * w_query, axis=1))


def _expected_improvement(mean, var, best):
    sigma = np.sqrt(np.maximum(var, JITTER))
    delta = mean - best
    z = delta / sigma
    return np.maximum(delta * ndtr(z) + sigma * np.exp(-0.5 * z**2) / np.sqrt(2 * np.pi), 0.0)


def acquisition(geometry, observed, y, spectra, mode):
    """Return sorted uncommitted IDs and EI under one matched policy."""
    if mode not in {"recipe", "whole_pattern"}:
        raise ValueError("Mode must be recipe or whole_pattern.")
    observed, y = _history(geometry, observed, y)
    query = np.setdiff1d(np.arange(len(geometry.x)), observed, assume_unique=True)
    if not len(query):
        raise ValueError("No uncommitted composition remains.")
    profiles = fingerprints(geometry, spectra, len(observed)) if mode == "whole_pattern" and spectra is not None else None
    if not len(observed):
        return query, np.ones(len(query))
    ordering = np.argsort(observed)
    observed, y = observed[ordering], y[ordering]
    terms = _xrd_terms(geometry, observed, query, profiles[ordering]) if profiles is not None else None
    centered = y - y.mean()
    scale = max(float(centered.std()), 1e-8 * float(np.max(np.abs(y))))
    if scale > 0.0:
        centered /= scale
    best = float(np.max(centered))

    ei, likelihood = [], []
    noise = (PROPERTY_NUGGET + JITTER) * np.eye(len(observed))
    for kernel in geometry.kernels:
        train = kernel[np.ix_(observed, observed)] + noise
        cross = kernel[np.ix_(query, observed)]
        diagonal = np.full(len(query), 1.0 + PROPERTY_NUGGET)
        if terms is not None:
            train += terms[0]
            cross += terms[1]
            diagonal += terms[2]
        factor = cho_factor(train, lower=True, check_finite=False)
        lower = factor[0]
        target = solve_triangular(lower, centered, lower=True, check_finite=False)
        projected = solve_triangular(lower, cross.T, lower=True, check_finite=False)
        mean = projected.T @ target
        var = diagonal - np.sum(projected**2, axis=0)
        ei.append(_expected_improvement(mean, var, best))
        likelihood.append(-np.log(np.diag(lower)).sum() - 0.5 * (target @ target))
    return query, softmax(likelihood) @ np.asarray(ei)


def choose(geometry, observed, y, spectra, mode):
    query, value = acquisition(geometry, observed, y, spectra, mode)
    return int(query[np.argmax(value)])


def transfer_diagnostic(geometry, observed, spectra):
    """Predict fingerprints across three geometry groups in the counted start.

    The test spectra are used only as completed diagnostic labels. This
    routine sees no property and does not pass any state to the acquisition
    beyond deterministic cache entries keyed by the actual scan bytes.
    """
    observed = np.asarray(observed)
    if (observed.shape != (12,) or observed.dtype.kind not in "iu"
            or len(np.unique(observed)) != 12 or np.any(observed < 0) or np.any(observed >= len(geometry.x))):
        raise ValueError("The diagnostic expects the twelve distinct counted initial IDs.")
    order = np.argsort(observed)
    observed = observed[order]
    profile = fingerprints(geometry, spectra, len(observed))[order]
    remaining = observed.copy()
    folds = []
    for _ in range(3):
        nearest = np.lexsort((remaining, geometry.distances[remaining[0], remaining]))
        test = remaining[nearest[:4]]
        train = np.setdiff1d(observed, test)
        remaining = np.setdiff1d(remaining, test)
        train_profile = profile[np.searchsorted(observed, train)]
        observed_test_profile = profile[np.searchsorted(observed, test)]
        average = train_profile.mean(axis=0)
        forecast = average + _transport_weights(geometry, train, test) @ (train_profile - average)
        folds.append({
            "train": train.tolist(),
            "test": test.tolist(),
            "forecast_mean_squared_feature_distance": float(np.mean(np.sum((forecast - observed_test_profile)**2, axis=1))),
            "training_mean_squared_feature_distance": float(np.mean(np.sum((average - observed_test_profile)**2, axis=1))),
        })
    return {"status": "descriptive", "folds": folds}
