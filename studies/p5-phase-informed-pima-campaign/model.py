"""Campaign-only Gaussian BO with a physically anchored diffraction latent."""

from collections import OrderedDict
from dataclasses import dataclass, field
from hashlib import blake2b

import numpy as np
from scipy.linalg import cho_factor, cho_solve, helmert, solve_triangular
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.distance import cdist
from scipy.special import logsumexp, ndtr, softmax


PHASE_STEPS = 10
PROFILE_PRECISION = 32.0
PHASE_VARIANCE = 0.11
PHASE_NUGGET = 0.025
PHASE_LENGTH = 0.22
PHASE_UPDATES = 6
PROPERTY_LENGTHS = (0.12, 0.30, 0.65)
PROPERTY_NUGGET = 0.10
PHASE_CAPACITIES = (0.0, 0.5, 2.0)
PHASE_CAPACITY_PRIOR = (0.50, 0.35, 0.15)
JITTER = 1e-10
SCAN_CACHE_SIZE = 2048


@dataclass
class Geometry:
    x: np.ndarray
    blocks: np.ndarray | None
    phase: np.ndarray
    coordinates: np.ndarray
    shape: np.ndarray
    baseline_axis: np.ndarray
    chemistry_columns: tuple[int, ...] | None
    scan_cache: OrderedDict = field(default_factory=OrderedDict, repr=False)


def _phase_grid(count):
    levels = np.arange(PHASE_STEPS + 1)
    if count == 2:
        return np.column_stack((levels, PHASE_STEPS - levels)) / PHASE_STEPS
    a, b = np.meshgrid(levels, levels)
    last = PHASE_STEPS - a - b
    valid = last >= 0
    return np.column_stack((a[valid], b[valid], last[valid])) / PHASE_STEPS


def _remove_background(values, axis):
    values = values - np.mean(values, axis=-1, keepdims=True)
    return values - (values @ axis)[..., None] * axis


def prepare_geometry(x, blocks, templates, theta=None, *, chemistry_columns=None):
    """Prepare public recipe geometry and two or three external reference scans.

    Template rows use the same angle grid as acquired scans. Template peak
    intensities must be nonnegative. Real acquired scans can contain signed
    background-subtracted intensities. Blocks affect the repeat diagnostic
    only, since a new physical block may be unknown at recipe selection.
    """
    x = np.array(x, dtype=float, copy=True)
    if x.ndim != 2 or not x.shape[1] or not len(x) or not np.isfinite(x).all():
        raise ValueError("Recipes must form a finite nonempty public feature matrix.")
    if blocks is not None:
        blocks = np.array(blocks, copy=True)
        if blocks.shape != (len(x),):
            raise ValueError("Supply one optional physical block label per recipe.")
    if chemistry_columns is not None:
        chemistry_columns = tuple(chemistry_columns)
        if (not chemistry_columns or len(set(chemistry_columns)) != len(chemistry_columns)
                or any(not isinstance(c, (int, np.integer)) or c < 0 or c >= x.shape[1]
                       for c in chemistry_columns)):
            raise ValueError("Chemistry columns must be distinct valid feature indices.")

    templates = np.asarray(templates, dtype=float)
    if (templates.ndim != 2 or templates.shape[0] not in (2, 3) or templates.shape[1] < 4
            or not np.isfinite(templates).all() or np.any(templates < 0)
            or np.any(templates.max(axis=1) <= 0)):
        raise ValueError("Supply two or three finite nonnegative reference patterns on one grid.")
    bins = templates.shape[1]
    if theta is None:
        angle = np.arange(bins, dtype=float)
        shifts = (-1.0, 0.0, 1.0)
        widths = (0.0, 1.0)
    else:
        angle = np.asarray(theta, dtype=float)
        if angle.shape != (bins,) or not np.isfinite(angle).all() or np.any(np.diff(angle) <= 0):
            raise ValueError("Angles must increase strictly over the template bins.")
        shifts = (-0.15, 0.0, 0.15)
        widths = (0.0, 0.10 / np.median(np.diff(angle)))

    reference = templates / templates.sum(axis=1, keepdims=True)
    phase = _phase_grid(len(reference))
    profile = phase @ reference
    axis = angle - angle.mean()
    axis /= np.linalg.norm(axis)

    variants = []
    for width in widths:
        broadened = gaussian_filter1d(profile, width, axis=1, mode="nearest") if width else profile
        for shift in shifts:
            changed = np.array([np.interp(angle - shift, angle, each, left=0.0, right=0.0)
                                for each in broadened]) if shift else broadened
            variants.append(_remove_background(changed, axis))
    shape = np.ascontiguousarray(np.stack(variants))
    norm = np.linalg.norm(shape, axis=-1, keepdims=True)
    if np.any(np.max(norm, axis=0) < JITTER):
        raise ValueError("A reference mixture is indistinguishable from a linear background.")
    shape = np.divide(shape, norm, out=np.zeros_like(shape), where=norm > JITTER)
    coordinates = phase @ helmert(len(reference)).T

    return Geometry(x, blocks, phase, coordinates, shape, axis, chemistry_columns)


def _history(geometry, observed, y):
    observed = np.asarray(observed)
    y = np.asarray(y, dtype=float)
    if observed.ndim != 1 or (len(observed) and observed.dtype.kind not in "iu"):
        raise ValueError("Paid IDs must be a vector of integer candidate indices.")
    observed = observed.astype(np.intp, copy=False)
    if (np.any(observed < 0) or np.any(observed >= len(geometry.x))
            or len(np.unique(observed)) != len(observed)):
        raise ValueError("Paid IDs must be distinct and in range.")
    if y.shape != observed.shape or not np.isfinite(y).all():
        raise ValueError("Expected one finite confirmed property per paid candidate, in the same order.")
    return observed, y


def _scan_evidence(geometry, spectra, count):
    """Tempered likelihood over simplex grid points, using only supplied scans."""
    scans = np.ascontiguousarray(spectra, dtype=np.float64)
    if (scans.shape != (count, len(geometry.baseline_axis)) or not np.isfinite(scans).all()):
        raise ValueError("Only compact finite paid spectra are accepted at the reference angles.")

    outputs = []
    pending = {}
    for row in scans:
        key = blake2b(row.view(np.uint8), digest_size=16).digest()
        outputs.append(key)
        if key in geometry.scan_cache:
            geometry.scan_cache.move_to_end(key)
        elif key not in pending:
            pending[key] = row

    if pending:
        centered = _remove_background(np.array(list(pending.values())), geometry.baseline_axis)
        norm = np.linalg.norm(centered, axis=1, keepdims=True)
        unit = np.divide(centered, norm, out=np.zeros_like(centered), where=norm > JITTER)
        designs = geometry.shape.reshape(-1, unit.shape[1])
        explained = np.clip(unit @ designs.T, 0.0, 1.0)**2
        explained = explained.reshape(-1, *geometry.shape.shape[:2])

        # Positive profile scale is profiled out. Low template agreement
        # tempers the score evidence rather than forcing a pure-phase assignment.
        agreement = np.max(explained, axis=(1, 2))
        scores = logsumexp(PROFILE_PRECISION * agreement[:, None, None] * explained, axis=1)
        scores -= scores.max(axis=1, keepdims=True)
        for key, score, quality in zip(pending, scores, agreement):
            geometry.scan_cache[key] = (score, float(quality))

    records = [geometry.scan_cache[key] for key in outputs]
    while len(geometry.scan_cache) > SCAN_CACHE_SIZE:
        geometry.scan_cache.popitem(last=False)
    if not records:
        return np.empty((0, len(geometry.phase))), np.empty(0)
    score, quality = zip(*records)
    return np.array(score), np.array(quality)


def _matern(distance, length):
    scale = np.sqrt(5.0) * distance / length
    return (1.0 + scale + scale**2 / 3.0) * np.exp(-scale)


def _distance(geometry, left, right):
    return cdist(geometry.x[left], geometry.x[right]) / np.sqrt(geometry.x.shape[1])


def _phase_covariance(distance):
    return PHASE_VARIANCE * (0.75 * _matern(distance, PHASE_LENGTH) + 0.25 * _matern(distance, 0.65))


def _phase_models(geometry, evidence, train_distance, query_distance, mode):
    """Approximate grid inference and propagation through a shared recipe GP."""
    grid = geometry.coordinates
    cov = _phase_covariance(train_distance)
    cov += (PHASE_NUGGET + JITTER) * np.eye(len(cov))
    factor = cho_factor(cov, lower=True, check_finite=False)
    point_posterior = softmax(evidence, axis=1)
    point_mean = point_posterior @ grid
    if mode == "pima":
        # A mean-field coordinate update uses the recipe conditional and the
        # specimen's acquired scan likelihood. No outcome enters this update.
        precision = cho_solve(factor, np.eye(len(cov)), check_finite=False)
        grid_norm = np.sum(grid**2, axis=1)
        for _ in range(PHASE_UPDATES):
            for i, row in enumerate(precision):
                off_diagonal_sum = row @ point_mean - row[i] * point_mean[i]
                log_prior = -0.5 * row[i] * grid_norm - grid @ off_diagonal_sum
                point_posterior[i] = softmax(evidence[i] + log_prior)
                point_mean[i] = point_posterior[i] @ grid

    delta = grid[None, :, :] - point_mean[:, None, :]
    point_cov = np.einsum("ib,ibd,ibe->ide", point_posterior, delta, delta)
    cross = _phase_covariance(query_distance)
    weights = cho_solve(factor, cross.T, check_finite=False).T
    query_mean = weights @ point_mean
    variance = np.maximum(PHASE_VARIANCE + PHASE_NUGGET - np.sum(weights * cross, axis=1), JITTER)
    query_cov = np.einsum("qi,ide->qde", weights**2, point_cov)
    query_cov += variance[:, None, None] * np.eye(grid.shape[1])
    difference = grid[None, :, :] - query_mean[:, None, :]
    inverse = np.linalg.inv(query_cov)
    query_weight = softmax(-0.5 * np.einsum("qbd,qde,qbe->qb", difference, inverse, difference), axis=1)
    return point_mean, point_cov, query_weight


def _expected_improvement(mean, variance, incumbent):
    sd = np.sqrt(np.maximum(variance, JITTER))
    delta = mean - incumbent
    normalized = delta / sd
    return np.maximum(delta * ndtr(normalized) + sd * np.exp(-0.5 * normalized**2) / np.sqrt(2.0 * np.pi), 0.0)


def _property_component(train, cross, target, capacity, phase):
    """Analytic GP update conditional on phase-grid predictions."""
    if capacity:
        point_mean, point_cov, grid, query_weight = phase
        train = train + capacity * (point_mean @ point_mean.T + np.diag(np.trace(point_cov, axis1=1, axis2=2)))
    factor = cho_factor(train, lower=True, check_finite=False)
    lower = factor[0]
    target_whitened = solve_triangular(lower, target, lower=True, check_finite=False)
    cross_whitened = solve_triangular(lower, cross.T, lower=True, check_finite=False)
    mean = cross_whitened.T @ target_whitened
    var = 1.0 + PROPERTY_NUGGET - np.sum(cross_whitened**2, axis=0)

    if capacity:
        phase_whitened = solve_triangular(lower, capacity * point_mean, lower=True, check_finite=False)
        grid_whitened = phase_whitened @ grid.T
        mean = mean[:, None] + (grid_whitened.T @ target_whitened)[None, :]
        var = (var[:, None] - 2.0 * (cross_whitened.T @ grid_whitened)
               + capacity * np.sum(grid**2, axis=1)[None, :] - np.sum(grid_whitened**2, axis=0)[None, :])
        ei = np.sum(query_weight * _expected_improvement(mean, var, np.max(target)), axis=1)
    else:
        ei = _expected_improvement(mean, var, np.max(target))
    score = -np.log(np.diag(lower)).sum() - 0.5 * (target_whitened @ target_whitened)
    return ei, score


def acquisition(geometry, observed, y, spectra, mode, *, phase_capacity=None):
    """Return uncommitted candidate indices and model-averaged EI scores."""
    if mode not in {"recipe", "simple", "pima"}:
        raise ValueError("Mode must be recipe, simple, or pima.")
    if phase_capacity is not None and (not np.isfinite(phase_capacity) or phase_capacity < 0.0):
        raise ValueError("Phase capacity override must be finite and nonnegative.")
    observed, y = _history(geometry, observed, y)
    query = np.setdiff1d(np.arange(len(geometry.x)), observed, assume_unique=True)
    if not len(query):
        raise ValueError("No uncommitted recipe remains.")
    evidence = _scan_evidence(geometry, spectra, len(observed))[0] if mode != "recipe" and spectra is not None else None
    if not len(observed):
        return query, np.ones(len(query))
    order = np.argsort(observed)
    observed, y = observed[order], y[order]
    if evidence is not None:
        evidence = evidence[order]
    train_distance = _distance(geometry, observed, observed)
    query_distance = _distance(geometry, query, observed)
    target = y - y.mean()
    scale = max(float(target.std()), 1e-8 * float(np.max(np.abs(y))))
    if scale > 0:
        target /= scale

    phase = None
    capacities, priors = (0.0,), (1.0,)
    if evidence is not None and phase_capacity != 0.0 and np.any(np.ptp(evidence, axis=1) > JITTER):
        paid_mean, paid_cov, query_weight = _phase_models(geometry, evidence, train_distance, query_distance, mode)
        phase = (paid_mean, paid_cov, geometry.coordinates, query_weight)
        if phase_capacity is None:
            capacities, priors = PHASE_CAPACITIES, PHASE_CAPACITY_PRIOR
        else:
            capacities = (phase_capacity,)

    ei, likelihood = [], []
    noise = (PROPERTY_NUGGET + JITTER) * np.eye(len(observed))
    for length in PROPERTY_LENGTHS:
        train = _matern(train_distance, length) + noise
        cross = _matern(query_distance, length)
        for capacity, prior in zip(capacities, priors):
            value, logp = _property_component(train, cross, target, capacity, phase)
            ei.append(value)
            likelihood.append(logp + np.log(prior))
    return query, softmax(likelihood) @ np.array(ei)


def choose(geometry, observed, y, spectra, mode):
    """Select a recipe using only its public inputs and compact paid history."""
    query, value = acquisition(geometry, observed, y, spectra, mode)
    return int(query[np.argmax(value)])


def _score_spread(means, pairs):
    differences = np.array([means[i] - means[j] for i, j in pairs])
    return float(np.sqrt(np.mean(np.sum(differences**2, axis=1))))


def diagnostic(geometry, observed, y, spectra):
    """Counted-start phase contrast divided by independent same-recipe spread.

    The registered chemistry columns distinguish controllable setting changes
    from changes in chemistry. This score is for analysis, never acquisition.
    """
    observed, _ = _history(geometry, observed, y)
    meta = {"reason": None, "same_recipe_pairs": 0, "setting_change_pairs": 0,
            "same_recipe_spread": None, "setting_change_spread": None,
            "median_profile_agreement": None}
    if spectra is None:
        meta["reason"] = "spectra_unavailable"
        return None, meta
    evidence, quality = _scan_evidence(geometry, spectra, len(observed))
    if len(quality):
        meta["median_profile_agreement"] = float(np.median(quality))
    if geometry.blocks is None or len(set(geometry.blocks[observed])) < 2:
        meta["reason"] = "independent_physical_blocks_unavailable"
        return None, meta
    if geometry.chemistry_columns is None:
        meta["reason"] = "chemistry_columns_unregistered"
        return None, meta

    x = geometry.x[observed]
    physical = geometry.blocks[observed]
    chemical = list(geometry.chemistry_columns)
    settings = sorted(set(range(x.shape[1])) - set(chemical))
    repeats, contrast = [], []
    for i in range(len(x)):
        for j in range(i):
            if physical[i] == physical[j] or not np.allclose(x[i, chemical], x[j, chemical], rtol=0.0, atol=1e-9):
                continue
            changes = np.count_nonzero(np.abs(x[i, settings] - x[j, settings]) > 1e-9)
            if changes == 0:
                repeats.append((i, j))
            elif changes == 1:
                contrast.append((i, j))
    meta["same_recipe_pairs"] = len(repeats)
    meta["setting_change_pairs"] = len(contrast)
    if len(repeats) < 2 or len(contrast) < 2:
        meta["reason"] = "insufficient_independent_repeat_or_setting_pairs"
        return None, meta

    if not np.any(np.ptp(evidence, axis=1) > JITTER):
        meta["reason"] = "no_diagnostic_phase_evidence"
        return None, meta
    mean = softmax(evidence, axis=1) @ geometry.phase
    within = _score_spread(mean, repeats)
    between = _score_spread(mean, contrast)
    meta["same_recipe_spread"] = within
    meta["setting_change_spread"] = between
    if within <= JITTER:
        meta["reason"] = "unresolved_repeat_variation"
        return None, meta
    return between / within, meta
