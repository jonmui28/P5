"""Known-prior Gaussian conditioning for the structural-information bridge.

No model/hyperparameter fitting or empirical field normalization occurs here.
The noiseless identities at rho=0 and proportional component covariances are
registered mathematical reductions, independently tested against block solves.
"""
from dataclasses import dataclass, field
from hashlib import sha256
import json

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.spatial.distance import cdist
from scipy.special import ndtr


KERNEL_SETTINGS = {'kernel': 'matern52', 'z_length': .12, 'u_proportional_length': .12,
                   'u_distinct_length': .45, 'component_variance': 1., 'latent_diagonal_residual': 1e-10,
                   'observation_noise_variance': 0.}
REGIMES = ('proportional', 'distinct_scales')
RHOS = (0., .5, 1.)


def array_digest(values):
    values = np.ascontiguousarray(values)
    prefix = json.dumps({'shape': list(values.shape), 'dtype': str(values.dtype)}, sort_keys=True).encode()
    return sha256(prefix+values.tobytes()).hexdigest()


def numeric(values, name):
    values = np.asarray(values)
    if values.dtype.kind not in 'iuf' or not np.isfinite(values).all():
        raise ValueError(name+' must be finite real numeric values.')
    return np.asarray(values, float)


def ternary_grid(denominator=25):
    if denominator != 25:
        raise ValueError('Registered full ternary grid denominator is25.')
    return np.array([[i/denominator, j/denominator, (denominator-i-j)/denominator]
                     for i in range(denominator+1) for j in range(denominator-i+1)], float)


def matern52(x, length, variance=1., residual=0.):
    radius = np.sqrt(5)*cdist(x, x)/length
    result = variance*(1+radius+radius**2/3)*np.exp(-radius)
    result += residual*np.eye(len(x))
    return result


@dataclass(frozen=True)
class Prior:
    regime: str
    composition: np.ndarray
    kz: np.ndarray
    ku: np.ndarray
    ky: np.ndarray
    metadata: dict
    _fingerprint: str = field(init=False, repr=False)

    def __post_init__(self):
        for value in [self.composition, self.kz, self.ku, self.ky]:
            value.setflags(write=False)
        object.__setattr__(self, '_fingerprint', sha256('|'.join(array_digest(value) for value in
            [self.composition, self.kz, self.ku, self.ky]).encode()).hexdigest())

    @property
    def fingerprint(self):
        return self._fingerprint


def build_priors(composition):
    x = numeric(composition, 'Public composition')
    if x.ndim != 2 or x.shape[1] != 3 or np.any(x < 0) or not np.allclose(x.sum(axis=1), 1., rtol=0, atol=1e-12):
        raise ValueError('Invalid ternary composition geometry.')
    settings = KERNEL_SETTINGS
    kz = matern52(x, settings['z_length'], settings['component_variance'], settings['latent_diagonal_residual'])
    ku_distinct = matern52(x, settings['u_distinct_length'], settings['component_variance'], settings['latent_diagonal_residual'])
    result = {}
    for regime, ku in [('proportional', kz.copy()), ('distinct_scales', ku_distinct)]:
        result[regime] = Prior(regime, x.copy(), kz.copy(), ku.copy(), kz+ku,
            dict(settings, regime=regime, y_mean=0., source_mean=0., empirical_normalization=False,
                 proportional_component_covariances=(regime == 'proportional')))
    return result


def source_innovation_covariance(prior, observed_indices, rho):
    ids = np.asarray(observed_indices, int)
    factor = cho_factor(prior.ky[np.ix_(ids, ids)], lower=True)
    yz = rho*prior.kz[np.ix_(ids, ids)]
    cross = rho*prior.kz[:, ids]-prior.ky[:, ids]@cho_solve(factor, yz)
    residual = prior.kz[np.ix_(ids, ids)]-yz@cho_solve(factor, yz)
    return cross, (residual+residual.T)/2


def posterior(prior, observed_indices, observed_y, observed_s=None, rho=0., use_structure=False,
              exploit_known_identity=True):
    ids = np.asarray(observed_indices)
    y = numeric(observed_y, 'Observed property')
    n = len(prior.composition)
    if (ids.ndim != 1 or ids.dtype.kind not in 'iu' or len(ids) == 0 or len(set(ids.tolist())) != len(ids)
            or np.any(ids < 0) or np.any(ids >= n) or y.shape != ids.shape or rho not in RHOS):
        raise ValueError('Observed rows/property values or coupling differ from registered scope.')
    ids = ids.astype(int)
    c = prior.ky[np.ix_(ids, ids)]
    factor = cho_factor(c, lower=True)
    cross_y = prior.ky[:, ids]
    solved_y = cho_solve(factor, y)
    mean = cross_y@solved_y
    variance = np.diag(prior.ky).copy()-np.sum(cross_y*cho_solve(factor, cross_y.T).T, axis=1)
    reason = None
    if not use_structure:
        reason = 'structure_disabled_same_marginal_prior'
    else:
        s = numeric(observed_s, 'Observed structure')
        if s.shape != ids.shape:
            raise ValueError('Only paired structure at the observed property rows is permitted.')
        if exploit_known_identity and rho == 0.:
            reason = 'rho_zero_independent_structure'
        elif exploit_known_identity and prior.regime == 'proportional':
            if not np.array_equal(prior.kz, prior.ku):
                raise ValueError('Proportional identity requested for unequal component matrices.')
            reason = 'proportional_component_covariances_noiseless_colocation'
        else:
            ys = rho*prior.kz[np.ix_(ids, ids)]
            residual_s = s-ys@solved_y
            cross, residual_cov = source_innovation_covariance(prior, ids, rho)
            residual_factor = cho_factor(residual_cov, lower=True)
            mean = mean+cross@cho_solve(residual_factor, residual_s)
            variance -= np.sum(cross*cho_solve(residual_factor, cross.T).T, axis=1)
    if not np.isfinite(mean).all() or not np.isfinite(variance).all() or variance.min() < -1e-8:
        raise ValueError('Known-prior conditioning produced invalid posterior moments; no jitter retry.')
    variance = np.maximum(variance, 0.)
    mean[ids] = y; variance[ids] = 0.
    return {'mean': mean, 'variance': variance, 'analytic_identity': reason,
            'prior_fingerprint': prior.fingerprint}


def expected_improvement(mean, variance, incumbent):
    mean = numeric(mean, 'Posterior mean'); variance = numeric(variance, 'Posterior variance')
    if mean.shape != variance.shape or np.any(variance < 0):
        raise ValueError('Invalid EI posterior variance.')
    sd = np.sqrt(variance); delta = mean-float(incumbent)
    z = np.divide(delta, sd, out=np.zeros_like(delta), where=sd > 0)
    return np.maximum(np.where(sd > 0, delta*ndtr(z)+sd*np.exp(-.5*z*z)/np.sqrt(2*np.pi), np.maximum(delta, 0.)), 0.)
