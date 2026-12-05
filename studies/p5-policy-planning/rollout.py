"""Full-horizon EI-base simulation from legitimate conditional Gaussian fantasies.

This module contains no actual scientific-field access. Its fantasy worlds are
algorithmic integration draws, shared across alternative first experiments.
"""
from dataclasses import dataclass
from hashlib import sha256

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.special import ndtr


PLANNER_MASTER = 2026120512


def fantasy_seed(library_seed, model_name, observed_count, phase):
    text = f'planning|{PLANNER_MASTER}|{library_seed}|{model_name}|{observed_count}|{phase}'
    return int.from_bytes(sha256(text.encode()).digest()[:8], 'little')


@dataclass
class Context:
    mean: np.ndarray
    covariance: np.ndarray
    prior_mean: np.ndarray
    prior_factor: np.ndarray
    observed_outputs: np.ndarray
    observed_values: np.ndarray
    observation_factor: object
    prior_cross: np.ndarray
    observed_candidates: np.ndarray
    target_count: int
    paired: bool
    incumbent: float


class GaussianModel:
    """One fixed known prior; every real decision conditions on its own data."""
    def __init__(self, prior, paired):
        self.prior = prior; self.paired = bool(paired); self.n = len(prior.y_mean)
        self.mean = np.r_[prior.y_mean, np.zeros(self.n)] if paired else prior.y_mean.copy()
        self.covariance = (np.block([[prior.ky, prior.kys], [prior.kys.T, prior.ks]])
                           if paired else prior.ky.copy())
        self.factor = np.linalg.cholesky(self.covariance)

    def condition(self, observed_candidates, y, s=None):
        candidates = np.asarray(observed_candidates, int); y = np.asarray(y, float)
        if y.shape != candidates.shape or len(set(candidates.tolist())) != len(candidates):
            raise ValueError('Actual observed property rows are not aligned.')
        if self.paired:
            s = np.asarray(s, float)
            if s.shape != y.shape:
                raise ValueError('Paired actual data must include only acquired co-located structure.')
            outputs = np.r_[candidates, self.n+candidates]; values = np.r_[y, s]
        else:
            outputs = candidates; values = y
        factor = cho_factor(self.covariance[np.ix_(outputs, outputs)], lower=True)
        cross = self.covariance[:, outputs]
        mean = self.mean+cross@cho_solve(factor, values-self.mean[outputs])
        covariance = self.covariance-cross@cho_solve(factor, cross.T)
        covariance = (covariance+covariance.T)/2
        mean[outputs] = values; covariance[outputs, :] = 0.; covariance[:, outputs] = 0.
        return Context(mean, covariance, self.mean, self.factor, outputs, values, factor, cross,
                       candidates, self.n, self.paired, float(y.max()))


def sample_worlds(context, fantasies, seed):
    if fantasies < 2 or fantasies % 2:
        raise ValueError('An even antithetic fantasy count is required.')
    rng = np.random.Generator(np.random.PCG64(seed))
    normals = rng.normal(size=(fantasies//2, len(context.mean)))
    normals = np.vstack([normals, -normals])
    worlds = context.prior_mean+normals@context.prior_factor.T
    residual = context.observed_values[None, :]-worlds[:, context.observed_outputs]
    worlds += cho_solve(context.observation_factor, residual.T).T@context.prior_cross.T
    worlds[:, context.observed_outputs] = context.observed_values
    return worlds


def ei_matrix(mean, variance, incumbent):
    sd = np.sqrt(np.maximum(variance, 0.))
    delta = mean-incumbent[:, None]
    z = np.divide(delta, sd, out=np.zeros_like(delta), where=sd > 0)
    return np.maximum(np.where(sd > 0, delta*ndtr(z)+sd*np.exp(-.5*z*z)/np.sqrt(2*np.pi), np.maximum(delta, 0.)), 0.)


def complete_ei(context, worlds, first_candidate, horizon):
    """Batched exact Gaussian rank1/2 updates; each tail choice searches all N."""
    if horizon < 1 or first_candidate in context.observed_candidates:
        raise ValueError('Invalid unmeasured first action or remaining horizon.')
    worlds = np.asarray(worlds, float)
    f, dimension = worlds.shape; n = context.target_count
    if dimension != len(context.mean) or not np.isfinite(worlds).all():
        raise ValueError('Fantasy-world dimensions differ from the legitimate posterior.')
    channels = 2 if context.paired else 1
    mean = np.broadcast_to(context.mean, (f, dimension)).copy()
    variance = np.broadcast_to(np.diag(context.covariance)[:n], (f, n)).copy()
    features = np.zeros((f, dimension, channels*horizon))
    eligible = np.ones((f, n), bool); eligible[:, context.observed_candidates] = False
    best = np.full(f, context.incumbent)
    paths = np.empty((f, horizon), dtype=np.uint16)
    world_ids = np.arange(f)
    for step in range(horizon):
        if step == 0:
            candidate = np.full(f, first_candidate, int)
        else:
            scores = ei_matrix(mean[:, :n], variance, best)
            scores[~eligible] = -np.inf
            candidate = np.argmax(scores, axis=1)
        paths[:, step] = candidate
        if not np.all(eligible[world_ids, candidate]):
            raise ValueError('A hypothetical material was synthesized twice.')
        outputs = np.column_stack([candidate, n+candidate]) if context.paired else candidate[:, None]
        rank = step*channels
        cross = context.covariance[:, outputs].transpose(1, 0, 2).copy()
        if rank:
            selected_features = features[world_ids[:, None], outputs, :rank]
            cross -= np.matmul(features[:, :, :rank], selected_features.transpose(0, 2, 1))
        predictive = cross[world_ids[:, None], outputs, :]
        innovation = worlds[world_ids[:, None], outputs]-mean[world_ids[:, None], outputs]
        first_variance = predictive[:, 0, 0]
        if np.any(first_variance <= 0.):
            raise ValueError('Nonpositive hypothetical property variance; no numerical jitter retry.')
        l00 = np.sqrt(first_variance)
        new = np.empty((f, dimension, channels)); new[:, :, 0] = cross[:, :, 0]/l00[:, None]
        eps0 = innovation[:, 0]/l00
        if context.paired:
            l10 = predictive[:, 1, 0]/l00
            second_variance = predictive[:, 1, 1]-l10**2
            if np.any(second_variance <= 0.):
                raise ValueError('Nonpositive hypothetical conditional-source variance; no jitter retry.')
            l11 = np.sqrt(second_variance)
            new[:, :, 1] = (cross[:, :, 1]-new[:, :, 0]*l10[:, None])/l11[:, None]
            eps1 = (innovation[:, 1]-l10*eps0)/l11
            mean += new[:, :, 0]*eps0[:, None]+new[:, :, 1]*eps1[:, None]
        else:
            mean += new[:, :, 0]*eps0[:, None]
        variance -= np.sum(new[:, :n, :]**2, axis=2)
        if variance.min() < -1e-8:
            raise ValueError('Materially negative hypothetical posterior variance.')
        variance = np.maximum(variance, 0.)
        features[:, :, rank:rank+channels] = new
        mean[world_ids[:, None], outputs] = worlds[world_ids[:, None], outputs]
        variance[world_ids, candidate] = 0.; eligible[world_ids, candidate] = False
        best = np.maximum(best, worlds[world_ids, candidate])
    return {'paths': paths, 'terminal_best_observed': best}


def evaluate_actions(context, worlds, candidates, horizon):
    candidates = np.asarray(candidates, int)
    values = np.empty((len(candidates), len(worlds)))
    paths = np.empty((len(candidates), len(worlds), horizon), dtype=np.uint16)
    for position, candidate in enumerate(candidates):
        result = complete_ei(context, worlds, int(candidate), horizon)
        values[position] = result['terminal_best_observed']; paths[position] = result['paths']
    return {'candidates': candidates, 'terminal_best_observed': values, 'paths': paths,
            'mean_terminal_best_observed': values.mean(axis=1)}


def shortlist(context, region_ids, count=24):
    """Fixed approximation: EI8, variance4/region, variance reduction4/region."""
    n = context.target_count
    region_ids = np.asarray(region_ids, int)
    available = np.setdiff1d(np.arange(n), context.observed_candidates)
    q = context.covariance
    var = np.diag(q)[:n]
    ei = ei_matrix(context.mean[None, :n], var[None, :], np.array([context.incumbent]))[0]
    if np.any(var[available] <= 0):
        raise ValueError('Nonpositive available target variance.')
    property_cross = q[:n, :n]
    reduction = np.sum(property_cross**2, axis=0)/np.maximum(var, np.finfo(float).tiny)
    if context.paired:
        source_var = np.diag(q)[n:]-np.diag(q[:n, n:])**2/np.maximum(var, np.finfo(float).tiny)
        residual = q[:n, n:]-property_cross*(np.diag(q[:n, n:])/np.maximum(var, np.finfo(float).tiny))[None, :]
        if np.any(source_var[available] <= 0):
            raise ValueError('Nonpositive available conditional source variance.')
        reduction += np.sum(residual**2, axis=0)/np.maximum(source_var, np.finfo(float).tiny)
    def ranked(ids, score):
        return ids[np.lexsort((ids, -score[ids]))]
    chosen = list(ranked(available, ei)[:8])
    for score in [var, reduction]:
        for region in [0, 1]:
            chosen.extend(ranked(available[region_ids[available] == region], score)[:4])
    unique = list(dict.fromkeys(int(row) for row in chosen))
    for row in ranked(available, ei):
        if len(unique) >= min(count, len(available)):
            break
        if int(row) not in unique:
            unique.append(int(row))
    return np.array(sorted(unique[:count]), int)


def evaluate_actions_chunked(context, worlds, candidates, horizon, chunk_size=128):
    """Chunk only worlds, preserving exact per-world paths and antithetic order."""
    candidates = np.asarray(candidates, int)
    values = np.empty((len(candidates), len(worlds)))
    paths = np.empty((len(candidates), len(worlds), horizon), dtype=np.uint16)
    for begin in range(0, len(worlds), chunk_size):
        end = min(begin+chunk_size, len(worlds))
        result = evaluate_actions(context, worlds[begin:end], candidates, horizon)
        values[:, begin:end] = result['terminal_best_observed']
        paths[:, begin:end] = result['paths']
    return {'candidates': candidates, 'terminal_best_observed': values, 'paths': paths,
            'mean_terminal_best_observed': values.mean(axis=1)}
