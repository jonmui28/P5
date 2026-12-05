"""Known Gaussian conditioning with general asymmetric property/source blocks."""
from dataclasses import dataclass, field
from hashlib import sha256
import json

import numpy as np
from scipy.linalg import block_diag, cho_factor, cho_solve
from scipy.spatial.distance import cdist
from scipy.special import ndtr


KERNEL_SETTINGS = {'kernel': 'matern52', 'z_length': .12, 'u_length': .45,
    'component_variance': 1., 'latent_diagonal_residual': 1e-10, 'observation_noise_variance': 0.}
MEAN_A = 1.
MEAN_B = 0.
VARIANTS = ('near', 'far', 'null')


def numeric(values, name):
    values = np.asarray(values)
    if values.dtype.kind not in 'iuf' or not np.isfinite(values).all():
        raise ValueError(name+' must contain finite real values.')
    return np.asarray(values, float)


def array_digest(values):
    values = np.ascontiguousarray(values)
    header = json.dumps({'shape': list(values.shape), 'dtype': str(values.dtype)}, sort_keys=True).encode()
    return sha256(header+values.tobytes()).hexdigest()


def ternary_grid():
    return np.array([[i/25, j/25, (25-i-j)/25] for i in range(26) for j in range(26-i)], float)


def matern52(x, length):
    radius = np.sqrt(5)*cdist(x, x)/length
    return KERNEL_SETTINGS['component_variance']*(1+radius+radius**2/3)*np.exp(-radius)+KERNEL_SETTINGS['latent_diagonal_residual']*np.eye(len(x))


@dataclass(frozen=True)
class Prior:
    variant: str
    composition: np.ndarray
    region_ids: np.ndarray
    y_mean: np.ndarray
    ky: np.ndarray
    ks: np.ndarray
    kys: np.ndarray
    metadata: dict
    target_fingerprint: str = field(init=False)
    fingerprint: str = field(init=False)

    def __post_init__(self):
        arrays = [self.composition, self.region_ids, self.y_mean, self.ky, self.ks, self.kys]
        for value in arrays:
            value.setflags(write=False)
        target = sha256('|'.join(array_digest(value) for value in arrays[:4]).encode()).hexdigest()
        object.__setattr__(self, 'target_fingerprint', target)
        object.__setattr__(self, 'fingerprint', sha256((target+'|'+array_digest(self.ks)+'|'+array_digest(self.kys)).encode()).hexdigest())


def build_priors(base_composition):
    x = numeric(base_composition, 'Public base composition')
    if x.ndim != 2 or x.shape[1] != 3 or np.any(x < 0) or not np.allclose(x.sum(axis=1), 1., rtol=0, atol=1e-12):
        raise ValueError('Invalid public ternary geometry.')
    kz = matern52(x, KERNEL_SETTINGS['z_length']); ku = matern52(x, KERNEL_SETTINGS['u_length'])
    ky = block_diag(kz+ku, kz+ku); ks = block_diag(kz, kz)
    mean = np.r_[np.full(len(x), MEAN_A), np.full(len(x), MEAN_B)]
    composition = np.vstack([x, x]); regions = np.r_[np.zeros(len(x), int), np.ones(len(x), int)]
    zero = np.zeros_like(kz)
    cross = {'near': block_diag(kz, zero), 'far': block_diag(zero, kz), 'null': np.zeros_like(ky)}
    priors = {variant: Prior(variant, composition, regions, mean, ky, ks, cross[variant],
        dict(KERNEL_SETTINGS, variant=variant, known_mean_A=MEAN_A, known_mean_B=MEAN_B,
             independent_regions=True, source_mean=0., empirical_normalization=False)) for variant in VARIANTS}
    return priors, {'kz_base': kz, 'ku_base': ku,
                    'factor_z': np.linalg.cholesky(kz), 'factor_u': np.linalg.cholesky(ku)}


def innovation_covariance(prior, indices):
    ids = np.asarray(indices, int)
    factor = cho_factor(prior.ky[np.ix_(ids, ids)], lower=True)
    ys = prior.kys[np.ix_(ids, ids)]
    cross = prior.kys[:, ids]-prior.ky[:, ids]@cho_solve(factor, ys)
    residual = prior.ks[np.ix_(ids, ids)]-ys.T@cho_solve(factor, ys)
    return cross, (residual+residual.T)/2


def posterior(prior, indices, observed_y, observed_s=None, *, use_structure, exploit_null_identity=True):
    ids = np.asarray(indices)
    y = numeric(observed_y, 'Observed property')
    if (ids.ndim != 1 or ids.dtype.kind not in 'iu' or len(ids) == 0 or len(set(ids.tolist())) != len(ids)
            or np.any(ids < 0) or np.any(ids >= len(prior.y_mean)) or y.shape != ids.shape):
        raise ValueError('Invalid observed material/property alignment.')
    ids = ids.astype(int)
    factor = cho_factor(prior.ky[np.ix_(ids, ids)], lower=True)
    centered_y = y-prior.y_mean[ids]
    solved_y = cho_solve(factor, centered_y)
    cross_y = prior.ky[:, ids]
    mean = prior.y_mean+cross_y@solved_y
    variance = np.diag(prior.ky).copy()-np.sum(cross_y*cho_solve(factor, cross_y.T).T, axis=1)
    identity = 'structure_disabled_same_target_prior' if not use_structure else None
    if use_structure:
        s = numeric(observed_s, 'Observed characterization')
        if s.shape != ids.shape:
            raise ValueError('Characterization must be co-located with the observed property rows.')
        if prior.variant == 'null' and exploit_null_identity:
            if np.any(prior.kys != 0.):
                raise ValueError('Null identity requested for a nonzero cross-covariance.')
            identity = 'registered_independent_null_source'
        else:
            ys = prior.kys[np.ix_(ids, ids)]
            residual_s = s-ys.T@solved_y
            cross, residual = innovation_covariance(prior, ids)
            residual_factor = cho_factor(residual, lower=True)
            mean = mean+cross@cho_solve(residual_factor, residual_s)
            variance -= np.sum(cross*cho_solve(residual_factor, cross.T).T, axis=1)
    if not np.isfinite(mean).all() or not np.isfinite(variance).all() or variance.min() < -1e-8:
        raise ValueError('Invalid known-Gaussian posterior; no empirical jitter or retry.')
    variance = np.maximum(variance, 0.)
    mean[ids] = y; variance[ids] = 0.
    return {'mean': mean, 'variance': variance, 'analytic_identity': identity}


def expected_improvement(mean, variance, incumbent):
    mean = numeric(mean, 'Posterior mean'); variance = numeric(variance, 'Posterior variance')
    if mean.shape != variance.shape or np.any(variance < 0):
        raise ValueError('Invalid EI posterior variance.')
    sd = np.sqrt(variance); delta = mean-float(incumbent)
    z = np.divide(delta, sd, out=np.zeros_like(delta), where=sd > 0)
    return np.maximum(np.where(sd > 0, delta*ndtr(z)+sd*np.exp(-.5*z*z)/np.sqrt(2*np.pi), np.maximum(delta, 0.)), 0.)
