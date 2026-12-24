"""Prototype GP-EI for paid structural contrasts on local composition edges."""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
from scipy.linalg import cho_factor, cho_solve, solve_triangular
from scipy.optimize import minimize
from scipy.spatial.distance import cdist, pdist
from scipy.special import ndtr


@dataclass(frozen=True)
class Settings:
    """Lengths use Euclidean distance between closed atomic fractions."""

    max_pair_distance: float = 0.12
    taper_radii: float = 3.0
    variance_grid: tuple[float, ...] = (0.0, 0.025, 0.075, 0.15, 0.30, 0.50)
    variance_penalty_scale: float = 0.15

    def __post_init__(self):
        if not np.isfinite([self.max_pair_distance, self.taper_radii, self.variance_penalty_scale]).all():
            raise ValueError("Settings must be finite.")
        if min(self.max_pair_distance, self.taper_radii, self.variance_penalty_scale) <= 0:
            raise ValueError("Distances, taper radius and penalty scale must be positive.")
        if (not self.variance_grid or self.variance_grid[0] != 0 or
                tuple(sorted(set(self.variance_grid))) != self.variance_grid or
                not np.isfinite(self.variance_grid).all()):
            raise ValueError("Variance grid must start at zero and increase strictly.")


def _composition(values):
    x = np.asarray(values, dtype=float)
    if x.ndim != 2 or x.shape[1] < 2 or not np.isfinite(x).all() or np.any(x < 0):
        raise ValueError("Composition must be a finite nonnegative matrix of atomic fractions.")
    sums = x.sum(axis=1, keepdims=True)
    if np.any(sums <= 0):
        raise ValueError("Each recipe needs a positive composition total.")
    return x / sums


def _matern(squared_distance, length):
    radius2 = 5 * squared_distance / length**2
    radius = np.sqrt(radius2)
    decay = np.exp(-radius)
    return (1 + radius + radius2 / 3) * decay, radius2 * (1 + radius) * decay / 3


def _fit_base(x, target):
    # E207's unit-variance Matérn 5/2, log-normal regularization and noise fit.
    distances = pdist(x)
    positive = distances[distances > 1e-12]
    scale = np.median(positive) if len(positive) else 0.20
    squared = cdist(x, x, "sqeuclidean")
    identity = np.eye(len(x))
    center = np.array([np.log(scale), np.log(0.10)])
    bounds = [(np.log(0.08 * scale), np.log(8.0 * scale)), (np.log(0.002), 0.0)]

    def objective(theta):
        length, noise = np.exp(theta)
        kernel, gradient = _matern(squared, length)
        factor = cho_factor(kernel + noise * identity, lower=True)
        alpha = cho_solve(factor, target)
        partial = 0.5 * (cho_solve(factor, identity) - np.outer(alpha, alpha))
        offset = theta - center
        value = 0.5 * target @ alpha + np.log(factor[0].diagonal()).sum() + 0.5 * offset @ offset
        derivative = np.array([(gradient * partial).sum(), noise * partial.trace()]) + offset
        return value, derivative

    starts = [center + [np.log(ratio), 0.0] for ratio in (0.5, 1.0, 1.5)]
    attempts = [minimize(objective, start, jac=True, method="L-BFGS-B", bounds=bounds) for start in starts]
    successes = [result for result in attempts if result.success and np.isfinite(result.fun)]
    if not successes:
        raise RuntimeError("Matérn MAP hyperparameter fit did not converge.")
    result = min(successes, key=lambda attempt: attempt.fun)
    return np.exp(result.x), squared


class _PaidContrasts:
    def __init__(self, x, descriptors, mode, permutation, settings):
        first, second = np.triu_indices(len(x), 1)
        differences = x[second] - x[first]
        lengths = np.linalg.norm(differences, axis=1)
        allowed = (lengths > 1e-12) & (lengths <= settings.max_pair_distance)
        self.pairs = np.column_stack((first[allowed], second[allowed]))
        self.lengths = lengths[allowed]
        self.midpoints = (x[first[allowed]] + x[second[allowed]]) * 0.5
        self.directions = differences[allowed] / self.lengths[:, None]
        self.taper_radii = settings.taper_radii
        self.weights = np.ones(len(self.pairs)) if mode == "geometry" else np.zeros(len(self.pairs))
        if mode in {"structure", "reassigned"}:
            z = np.asarray(descriptors, dtype=float)
            if z.ndim != 2 or z.shape[0] != len(x) or not z.shape[1] or not np.isfinite(z).all():
                raise ValueError("Provide one finite XRD descriptor row for every paid recipe.")
            if mode == "reassigned":
                keys = np.asarray(permutation)
                if (keys.shape != (len(x),) or not np.issubdtype(keys.dtype, np.integer) or
                        not np.array_equal(np.sort(keys), np.arange(len(x)))):
                    raise ValueError("Reassignment must be a permutation of the paid row indices.")
                z = z[keys]
            scale = np.linalg.norm(z[self.pairs[:, 0]] - z[self.pairs[:, 1]], axis=1)
            nonzero = scale[scale > 1e-12]
            if len(nonzero):
                self.weights = scale / (scale + np.median(nonzero))
        self.multiplier = 1.0
        # The active structural and geometry arms share one unit of mean paid prior variance.
        # This normalization leaves the relative contrast weights intact.
        features = self.transform(x)
        mean_variance = np.sum(features**2) / len(x)
        if mean_variance > 0:
            self.multiplier = 1 / np.sqrt(mean_variance)

    def transform(self, x):
        axes = (x[:, None, :] - self.midpoints) / self.lengths[None, :, None]
        radial2 = np.sum(axes**2, axis=-1)
        projection = np.einsum("ipd,pd->ip", axes, self.directions)
        taper = np.maximum(1 - radial2 / self.taper_radii**2, 0) ** 2
        signed_local = np.exp(-radial2 / 2) * np.tanh(projection) * taper
        return self.multiplier * signed_local * np.sqrt(self.weights)


class LocalContrastEI:
    """A paid-history policy whose scoring API takes only candidate compositions."""

    def __init__(self, settings=None):
        self.settings = Settings() if settings is None else settings

    def fit(self, paid_compositions, paid_values, *, descriptors=None, mode="structure", permutation=None):
        if mode not in {"composition", "structure", "geometry", "reassigned"}:
            raise ValueError("Unknown contrast mode.")
        if permutation is not None and mode != "reassigned":
            raise ValueError("Only reassigned mode uses a permutation.")
        x = _composition(paid_compositions)
        y = np.asarray(paid_values, dtype=float)
        if y.shape != (len(x),) or not len(y) or not np.isfinite(y).all():
            raise ValueError("Provide one finite property value per paid recipe.")
        y_mean, y_scale = y.mean(), max(y.std(), 1e-9)
        y_standard = (y - y_mean) / y_scale
        (length, noise), squared = _fit_base(x, y_standard)
        contrast = _PaidContrasts(x, descriptors, mode, permutation, self.settings)
        features = contrast.transform(x)
        structural = features @ features.T
        matrix, _ = _matern(squared, length)
        matrix += noise * np.eye(len(x))
        active = bool(np.any(structural))
        grid = self.settings.variance_grid if active else (0.0,)
        fits = []
        for variance in grid:
            factor = cho_factor(matrix + variance * structural, lower=True)
            alpha = cho_solve(factor, y_standard)
            value = (0.5 * y_standard @ alpha + np.log(factor[0].diagonal()).sum() +
                     variance / self.settings.variance_penalty_scale)
            fits.append((value, variance, factor, alpha))
        _, selected_variance, factor, alpha = min(fits, key=lambda fit: fit[0])
        receipt = {
            "mode": mode, "settings": asdict(self.settings), "length": float(length),
            "noise_variance": float(noise), "contrast_variance": float(selected_variance),
            "modeled_paid_pairs": contrast.pairs.tolist(), "weights": contrast.weights.tolist(),
            "paid_permutation": None if permutation is None else np.asarray(permutation).tolist(),
            "scores_by_variance": {str(variance): float(value) for value, variance, _, _ in fits},
            "effective_paid_feature_variance": float(np.mean(np.sum(features**2, axis=1))),
        }
        self.x, self.y_mean, self.y_scale, self.incumbent = x, y_mean, y_scale, y.max()
        self.length, self.noise, self.contrast, self.features = length, noise, contrast, features
        self.variance, self.factor, self.alpha, self.receipt = selected_variance, factor, alpha, receipt
        return self

    def structural_features(self, candidate_compositions):
        """Return the signed local basis before the inferred overall variance."""
        x = _composition(candidate_compositions)
        return self.contrast.transform(x)

    def posterior(self, candidate_compositions):
        x = _composition(candidate_compositions)
        cross, _ = _matern(cdist(self.x, x, "sqeuclidean"), self.length)
        prior_variance = np.ones(len(x))
        if self.variance:
            features = self.contrast.transform(x)
            cross += self.variance * (self.features @ features.T)
            prior_variance += self.variance * np.sum(features**2, axis=1)
        white = solve_triangular(self.factor[0], cross, lower=True)
        mean = self.y_mean + self.y_scale * (cross.T @ self.alpha)
        sd = self.y_scale * np.sqrt(np.maximum(prior_variance - np.sum(white**2, axis=0), 1e-12))
        return mean, sd

    def score(self, candidate_compositions):
        """Return expected improvement for maximizing the measured property."""
        prediction, deviation = self.posterior(candidate_compositions)
        gain = prediction - self.incumbent
        z = gain / deviation
        return gain * ndtr(z) + deviation * np.exp(-0.5 * z**2) / np.sqrt(2 * np.pi)
