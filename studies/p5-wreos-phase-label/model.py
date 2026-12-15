"""Shared nominal-composition GP/EI, optionally informed by paid phase categories."""

from dataclasses import dataclass, field

import numpy as np
from scipy.linalg import cho_factor, solve_triangular
from scipy.spatial.distance import cdist
from scipy.special import ndtr, softmax


PROPERTY_LENGTHS = (0.4, 1.0, 2.5)
PROPERTY_NUGGET = 0.10
PHASE_CAPACITY = 0.50
PHASE_SHRINK_COUNT = 2.0
PHASE_PRIOR_COUNT = 0.5
PHASE_COUNT = 5
JITTER = 1e-10


@dataclass
class Geometry:
    x: np.ndarray
    distances: np.ndarray
    hops: np.ndarray
    kernels: tuple[np.ndarray, ...]
    map_costs: dict[int, np.ndarray] = field(default_factory=dict, repr=False)


def _matern(distance, length):
    r = np.sqrt(5.0) * distance / length
    return (1.0 + r + r**2 / 3.0) * np.exp(-r)


def prepare_geometry(x):
    x = np.array(x, dtype=float, copy=True)
    if (x.ndim != 2 or x.shape[1] != 3 or not len(x) or not np.isfinite(x).all()
            or np.any(x < 0.0) or not np.allclose(x.sum(axis=1), 1.0, atol=1e-8, rtol=0.0)):
        raise ValueError("Expected finite ternary composition fractions summing to one.")
    nominal = np.rint(x * 100).astype(int)
    if not np.allclose(x * 100, nominal, atol=1e-8, rtol=0.0):
        raise ValueError("Expected exact integer atomic-percent library recipes.")
    l1 = np.abs(nominal[:, None, :] - nominal[None, :, :]).sum(axis=2)
    if np.any(l1 % 6):
        raise ValueError("Expected a 3 atomic-percent exchange lattice.")
    distance = cdist(np.sqrt(x), np.sqrt(x)) / np.sqrt(2.0)
    observed_distances = distance[distance > 0.0]
    if not len(observed_distances):
        raise ValueError("Composition geometry requires distinct recipes.")
    length = float(np.median(observed_distances))
    return Geometry(x, distance, l1 // 6,
                    tuple(_matern(distance, scale * length) for scale in PROPERTY_LENGTHS))


def _history(geometry, observed, y):
    observed = np.asarray(observed)
    y = np.asarray(y, dtype=float)
    if observed.ndim != 1 or (observed.size and observed.dtype.kind not in "iu"):
        raise ValueError("Paid indices must form a one-dimensional integer vector.")
    observed = observed.astype(np.intp, copy=False)
    if (np.any(observed < 0) or np.any(observed >= len(geometry.x))
            or len(np.unique(observed)) != len(observed)):
        raise ValueError("Paid indices must be distinct and in range.")
    if y.shape != observed.shape or not np.isfinite(y).all():
        raise ValueError("Expected one finite confirmed target per paid index.")
    return observed, y


def _phase_information(geometry, observed, query, labels):
    """The paid local count forecast supplies probabilities for every phase."""
    paid = np.eye(PHASE_COUNT)[labels]
    global_prob = (paid.sum(axis=0) + PHASE_PRIOR_COUNT) / (len(labels) + PHASE_COUNT * PHASE_PRIOR_COUNT)
    weights = geometry.kernels[0][np.ix_(query, observed)]
    probability = (weights @ paid + PHASE_SHRINK_COUNT * global_prob) / (
        weights.sum(axis=1, keepdims=True) + PHASE_SHRINK_COUNT
    )
    centered_paid = paid - 1.0 / PHASE_COUNT
    possible_phases = np.eye(PHASE_COUNT) - 1.0 / PHASE_COUNT
    return centered_paid, possible_phases, probability


def _expected_improvement(mean, variance, best):
    sigma = np.sqrt(np.maximum(variance, JITTER))
    delta = mean - best
    z = delta / sigma
    return np.maximum(delta * ndtr(z) + sigma * np.exp(-0.5 * z**2) / np.sqrt(2.0 * np.pi), 0.0)


def _component(train, cross, centered, best, phase, capacity):
    diagonal = 1.0 + PROPERTY_NUGGET
    if phase is not None:
        paid, possible, probability = phase
        train = train + capacity * (paid @ paid.T)
    factor = cho_factor(train, lower=True, check_finite=False)
    lower = factor[0]
    target = solve_triangular(lower, centered, lower=True, check_finite=False)
    projected = solve_triangular(lower, cross.T, lower=True, check_finite=False)
    mean = projected.T @ target
    variance = diagonal - np.sum(projected**2, axis=0)
    if phase is None:
        ei = _expected_improvement(mean, variance, best)
    else:
        phase_links = solve_triangular(lower, capacity * paid @ possible.T, lower=True, check_finite=False)
        mean = mean[:, None] + (phase_links.T @ target)[None, :]
        variance = (variance[:, None] - 2.0 * (projected.T @ phase_links)
                    + capacity * np.sum(possible**2, axis=1)[None, :] - np.sum(phase_links**2, axis=0)[None, :])
        ei = np.sum(probability * _expected_improvement(mean, variance, best), axis=1)
    ll = -np.log(np.diag(lower)).sum() - 0.5 * (target @ target)
    return ei, ll


def acquisition(geometry, observed, y, phases, mode, *, phase_capacity=PHASE_CAPACITY):
    """Use only the paid target/phase tapes to rank every uncommitted recipe."""
    if mode not in {"recipe", "phase"}:
        raise ValueError("Mode must be recipe or phase.")
    if not np.isfinite(phase_capacity) or phase_capacity < 0.0:
        raise ValueError("Phase kernel capacity must be finite and nonnegative.")
    observed, y = _history(geometry, observed, y)
    query = np.setdiff1d(np.arange(len(geometry.x)), observed, assume_unique=True)
    if not len(query):
        raise ValueError("No uncommitted recipes remain.")
    if mode == "phase" and phases is None and len(observed):
        raise ValueError("Phase-enabled acquisition requires compact paid phase codes.")
    if mode == "phase" and phases is not None:
        phases = np.asarray(phases)
        if (phases.shape != observed.shape or phases.dtype.kind not in "iu"
                or np.any(phases < 0) or np.any(phases >= PHASE_COUNT)):
            raise ValueError("Expected one valid phase code for each compact paid row.")
    else:
        phases = None
    if not len(observed):
        return query, np.ones(len(query))

    order = np.argsort(observed)
    observed, y = observed[order], y[order]
    centered = y - y.mean()
    scale = max(float(centered.std()), 1e-8 * float(np.max(np.abs(y))))
    if scale > 0:
        centered /= scale
    best = float(np.max(centered))
    phase = None
    if phases is not None and phase_capacity:
        phase = _phase_information(geometry, observed, query, phases[order])

    noise = (PROPERTY_NUGGET + JITTER) * np.eye(len(observed))
    values, likelihood = [], []
    for kernel in geometry.kernels:
        train = kernel[np.ix_(observed, observed)] + noise
        cross = kernel[np.ix_(query, observed)]
        ei, ll = _component(train, cross, centered, best, phase, phase_capacity)
        values.append(ei)
        likelihood.append(ll)
    return query, softmax(likelihood) @ np.asarray(values)


def choose(geometry, observed, y, phases, mode):
    query, values = acquisition(geometry, observed, y, phases, mode)
    return int(query[np.argmax(values)])
