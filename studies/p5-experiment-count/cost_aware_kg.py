"""Conditional joint-Gaussian cost-aware KG prototype; no experiment runner.

Outputs are property y and two fixed observed-only PCA scores. Hyperparameters,
loadings and encoder are conditional/frozen here. This is not PIMA and does not
integrate parameter/encoder uncertainty. Benchmark execution needs a new budget.
"""
from dataclasses import dataclass
import numpy as np
from scipy.linalg import cho_factor, cho_solve, solve_triangular
from scipy.spatial.distance import cdist


@dataclass(frozen=True)
class Action:
    candidate: int
    mode: str
    cost: float
    noise_variances: tuple[float, ...]

    def outputs(self, candidate_count):
        if not 0 <= self.candidate < candidate_count:
            raise ValueError("Candidate is outside the fixed recommendation set.")
        tasks = {"property": (0,), "xrd": (1, 2), "paired": (0, 1, 2)}
        if self.mode not in tasks or not np.isfinite(self.cost) or self.cost <= 0:
            raise ValueError("Action needs a known measurement mode and positive finite cost.")
        if len(self.noise_variances) != len(tasks[self.mode]) or any(
            not np.isfinite(v) or v < 0 for v in self.noise_variances
        ):
            raise ValueError("Observation-noise variances must match the measured outputs.")
        return np.array([task * candidate_count + self.candidate for task in tasks[self.mode]], dtype=int)


@dataclass
class KGEstimate:
    action: Action
    expected_property_gain: float
    gain_per_cost: float
    paired_mc_standard_error: float
    fantasies: int


@dataclass
class JointGaussian:
    mean: np.ndarray
    covariance: np.ndarray
    candidate_count: int

    def __post_init__(self):
        self.mean = np.array(self.mean, dtype=float, copy=True)
        self.covariance = np.array(self.covariance, dtype=float, copy=True)
        size = 3 * self.candidate_count
        if (self.candidate_count < 1 or self.mean.shape != (size,) or self.covariance.shape != (size, size)
                or not np.isfinite(self.mean).all() or not np.isfinite(self.covariance).all()
                or not np.allclose(self.covariance, self.covariance.T, rtol=1e-10, atol=1e-12)
                or np.any(np.diag(self.covariance) < -1e-10)):
            raise ValueError("Invalid joint-Gaussian moments.")
        self.covariance = (self.covariance + self.covariance.T) / 2
        tolerance = 1e-10 * max(1.0, float(np.diag(self.covariance).max()))
        # Tolerance is only for validation; the actual covariance is not inflated.
        try:
            np.linalg.cholesky(self.covariance + tolerance * np.eye(size))
        except np.linalg.LinAlgError as error:
            raise ValueError("Joint covariance is not positive semidefinite.") from error

    def observation_moments(self, action):
        ids = action.outputs(self.candidate_count)
        predictive = self.covariance[np.ix_(ids, ids)] + np.diag(action.noise_variances)
        return ids, self.mean[ids], predictive

    def _observation_basis(self, predictive):
        values, vectors = np.linalg.eigh(predictive)
        tolerance = 1e-12 * max(1.0, float(np.max(np.abs(values))))
        if values.min() < -tolerance:
            raise ValueError("Predictive observation covariance is not positive semidefinite.")
        keep = values > tolerance
        return values[keep], vectors[:, keep], vectors[:, ~keep]

    def condition(self, action, values):
        ids, mean, predictive = self.observation_moments(action)
        values = np.asarray(values, dtype=float)
        if values.shape != mean.shape or not np.isfinite(values).all():
            raise ValueError("Observed values must match the measured outputs.")
        # Rank-aware conditioning removes already known noiseless channels rather
        # than adding fictitious jitter and treating them as new information.
        variance, basis, null = self._observation_basis(predictive)
        residual = values - mean
        if null.shape[1] and np.linalg.norm(null.T @ residual) > 1e-8:
            raise ValueError("Observation contradicts an already known exact channel.")
        cross = self.covariance[:, ids] @ basis
        updated_mean = self.mean + (cross / variance) @ (basis.T @ residual)
        updated_cov = self.covariance - (cross / variance) @ cross.T
        return JointGaussian(updated_mean, updated_cov, self.candidate_count)

    def kg(self, action, fantasies=4096, seed=0, standard_normals=None):
        if fantasies < 4 or fantasies % 2:
            raise ValueError("Use an even number of at least four antithetic fantasies.")
        ids, _, predictive = self.observation_moments(action)
        variance, basis, _ = self._observation_basis(predictive)
        cross = self.covariance[:self.candidate_count, ids] @ basis
        # mu_y^+ = mu_y + C_yA Q_A Lambda_A^-1/2 z; this integrates jointly predicted
        # unknown outputs rather than substituting a predicted mean spectrum.
        sensitivity = cross / np.sqrt(variance)
        if len(variance) == len(ids):
            # Preserve property-first common random numbers for full-rank paired
            # actions. Independent nuisance scores then cannot create a spurious
            # raw KG difference from a property-only action through MC noise.
            factor = np.linalg.cholesky(predictive)
            sensitivity = solve_triangular(factor,
                self.covariance[:self.candidate_count, ids].T, lower=True).T
        if standard_normals is None:
            base = np.random.default_rng(seed).normal(size=(fantasies // 2, len(ids)))
        else:
            base = np.asarray(standard_normals, dtype=float)
            if base.shape != (fantasies // 2, len(ids)) or not np.isfinite(base).all():
                raise ValueError("Fantasy normals do not match the action's output dimension.")
        current = self.mean[:self.candidate_count]
        movement = base[:, :len(variance)] @ sensitivity.T
        plus = np.max(current[None, :] + movement, axis=1)
        minus = np.max(current[None, :] - movement, axis=1)
        paired_gains = (plus + minus) / 2 - current.max()
        gain = float(paired_gains.mean())
        if gain < -1e-10:
            raise ValueError("Antithetic convex KG became materially negative.")
        gain = max(gain, 0.0)
        se = float(paired_gains.std(ddof=1) / np.sqrt(len(paired_gains)))
        return KGEstimate(action, gain, gain / action.cost, se, fantasies)

    def rank_actions(self, actions, remaining_budget, reserve_property_cost=0.0, fantasies=4096, seed=0):
        if (not np.isfinite(remaining_budget) or remaining_budget < 0
                or not np.isfinite(reserve_property_cost) or reserve_property_cost < 0):
            raise ValueError("Budget and terminal confirmation reserve must be finite and nonnegative.")
        # Common random numbers reduce noise in comparisons of different modes.
        shared = np.random.default_rng(seed).normal(size=(fantasies // 2, 3))
        ranked = []
        for action in actions:
            dimension = len(action.outputs(self.candidate_count))
            if action.cost + reserve_property_cost <= remaining_budget + 1e-12:
                ranked.append(self.kg(action, fantasies, standard_normals=shared[:, :dimension]))
        return sorted(ranked, key=lambda item: (-item.gain_per_cost, item.action.cost, item.action.candidate, item.action.mode))


def latent_joint_prior(x, loadings, shared_lengths=(0.35, 0.35), private_length=0.7, private_variance=0.25):
    """g1,g2 spatial GPs; y=a1*g1+a2*g2+h with a distinct property-private GP."""
    x, loadings = np.asarray(x, dtype=float), np.asarray(loadings, dtype=float)
    if (x.ndim != 2 or not len(x) or not np.isfinite(x).all() or loadings.shape != (2,)
            or not np.isfinite(loadings).all() or len(shared_lengths) != 2
            or any(not np.isfinite(v) or v <= 0 for v in (*shared_lengths, private_length))
            or not np.isfinite(private_variance) or private_variance <= 0):
        raise ValueError("Invalid shared/private latent-GP parameters.")
    distance = cdist(x, x)
    shared = [np.exp(-0.5 * (distance / length) ** 2) for length in shared_lengths]
    radius = np.sqrt(5) * distance / private_length
    private = private_variance * (1 + radius + radius ** 2 / 3) * np.exp(-radius)
    n = len(x)
    covariance = np.zeros((3 * n, 3 * n))
    covariance[:n, :n] = private
    for j, kernel in enumerate(shared):
        sl = slice((j + 1) * n, (j + 2) * n)
        covariance[:n, :n] += loadings[j] ** 2 * kernel
        covariance[:n, sl] = loadings[j] * kernel
        covariance[sl, :n] = loadings[j] * kernel
        covariance[sl, sl] = kernel
    return JointGaussian(np.zeros(3 * n), covariance, n)


@dataclass
class ObservedEncoder:
    origin: np.ndarray
    basis: np.ndarray
    location: np.ndarray
    scale: np.ndarray

    def transform(self, measured_spectra):
        return ((np.asarray(measured_spectra) - self.origin) @ self.basis.T - self.location) / self.scale


@dataclass
class FittedPrototype:
    posterior: JointGaussian
    encoder: ObservedEncoder
    property_location: float
    property_scale: float
    loadings: np.ndarray
    parameters: dict

    def raw_property_kg(self, action, fantasies=4096, seed=0):
        result = self.posterior.kg(action, fantasies=fantasies, seed=seed)
        return KGEstimate(action, result.expected_property_gain * self.property_scale,
                          result.gain_per_cost * self.property_scale,
                          result.paired_mc_standard_error * self.property_scale, result.fantasies)


def fit_initial_paired(candidates, observed_indices, observed_y, observed_spectra,
                       noise_variances=(1e-4, 1e-4, 1e-4), ridge=0.1):
    """Fit only revealed initial pairs; no unqueried spectra/labels are accepted.

    Initial PCA/scalers and plug-in regression loadings are frozen. Kernel lengths
    are declared constants here, not truth-tuned. This is a readiness prototype.
    """
    x = np.asarray(candidates, dtype=float)
    ids = np.asarray(observed_indices, dtype=int)
    y, scans = np.asarray(observed_y, dtype=float), np.asarray(observed_spectra, dtype=float)
    if (x.ndim != 2 or len(ids) < 4 or len(set(ids)) != len(ids) or np.any(ids < 0) or np.any(ids >= len(x))
            or y.shape != (len(ids),) or scans.ndim != 2 or scans.shape[0] != len(ids)
            or not all(np.isfinite(v).all() for v in (x, y, scans))
            or len(noise_variances) != 3 or any(not np.isfinite(v) or v < 0 for v in noise_variances)
            or not np.isfinite(ridge) or ridge <= 0):
        raise ValueError("Initial fitting requires unique revealed pairs and valid noise assumptions.")
    origin = scans.mean(axis=0)
    _, singular, basis = np.linalg.svd(scans - origin, full_matrices=False)
    if len(singular) < 2 or singular[1] <= 1e-10 * max(1.0, singular[0]):
        raise ValueError("Two identifiable observed PCA scores are required; use a declared property-only fallback in a runner.")
    encoded = (scans - origin) @ basis[:2].T
    location = encoded.mean(axis=0)
    scale = encoded.std(axis=0)
    encoder = ObservedEncoder(origin, basis[:2], location, scale)
    z = encoder.transform(scans)
    y_location, y_scale = float(y.mean()), float(y.std()) or 1.0
    standard_y = (y - y_location) / y_scale
    loadings = np.linalg.solve(z.T @ z + ridge * np.eye(2), z.T @ standard_y)
    residual = standard_y - z @ loadings
    variance = max(float(np.mean(residual ** 2)), 0.05)
    unit = float(np.sqrt(np.mean(cdist(x[ids], x[ids]) ** 2))) or 1.0
    coordinates = (x - x[ids].mean(axis=0)) / unit
    prior = latent_joint_prior(coordinates, loadings, private_variance=variance)
    selected = np.r_[ids, len(x) + ids, 2 * len(x) + ids]
    values = np.r_[standard_y, z[:, 0], z[:, 1]]
    noises = np.repeat(noise_variances, len(ids))
    predictive = prior.covariance[np.ix_(selected, selected)] + np.diag(noises)
    factor = cho_factor(predictive, lower=True)
    cross = prior.covariance[:, selected]
    posterior = JointGaussian(prior.mean + cross @ cho_solve(factor, values),
                              prior.covariance - cross @ cho_solve(factor, cross.T), len(x))
    return FittedPrototype(posterior, encoder, y_location, y_scale, loadings,
        {"shared_lengths": [0.35, 0.35], "private_length": 0.7, "private_variance": variance,
         "standardized_noise_variances": list(noise_variances), "loadings_ridge": ridge,
         "conditional_on_frozen_encoder_and_parameters": True})
