"""Analytic scalar-normal KG and audited multidimensional Gaussian fantasies."""
import numpy as np
from scipy.special import ndtr

from cost_aware_kg import JointGaussian, KGEstimate


def affine_normal_kg(intercepts, slopes):
    """E[max_i(a_i+b_i Z)] - max_i a_i using the upper affine envelope.

    Sum nonnegative hinge contributions instead of subtracting nearly equal
    expected maxima. This resolves rare-switch gains missed by finite fantasies.
    """
    a, b = np.asarray(intercepts, float), np.asarray(slopes, float)
    if a.ndim != 1 or not len(a) or a.shape != b.shape or not np.isfinite([a, b]).all():
        raise ValueError("Finite equally sized intercepts and slopes are required.")
    lines = sorted(zip(b, a))
    unique = []
    for slope, intercept in lines:
        if unique and slope == unique[-1][0]:
            unique[-1] = (slope, max(intercept, unique[-1][1]))
        else:
            unique.append((slope, intercept))
    hull, breaks = [], []
    for slope, intercept in unique:
        cut = -np.inf
        while hull:
            cut = (hull[-1][1] - intercept) / (slope - hull[-1][0])
            if cut > breaks[-1]:
                break
            hull.pop()
            breaks.pop()
        if not hull:
            cut = -np.inf
        hull.append((slope, intercept))
        breaks.append(cut)
    if len(hull) < 2:
        return 0.0
    crossings = np.abs(np.asarray(breaks[1:]))
    increments = np.diff([line[0] for line in hull])
    contribution = np.zeros_like(crossings)
    finite = np.isfinite(crossings)
    t = crossings[finite]
    contribution[finite] = np.maximum(np.exp(-0.5 * t * t) / np.sqrt(2 * np.pi) - t * ndtr(-t), 0)
    return float(increments @ contribution)


class AuditedGaussian(JointGaussian):
    """Exact rank-one property-mean updates; joint MC for higher effective rank."""

    def condition(self, action, values):
        posterior = super().condition(action, values)
        return AuditedGaussian(posterior.mean, posterior.covariance, posterior.candidate_count)

    def kg(self, action, fantasies=4096, seed=0, standard_normals=None):
        ids, _, predictive = self.observation_moments(action)
        variance, basis, _ = self._observation_basis(predictive)
        sensitivity = self.covariance[:self.candidate_count, ids] @ basis / np.sqrt(variance)
        left, singular, _ = np.linalg.svd(sensitivity, full_matrices=False)
        effective_rank = int(np.sum(singular > 1e-12 * max(1.0, float(singular[0])))) if len(singular) else 0
        if effective_rank <= 1:
            # Multiple observed outputs may move the property mean in only one
            # direction. Independent nuisance channels must not reintroduce MC
            # noise or false paired value when property-only KG is analytic.
            gain = affine_normal_kg(self.mean[:self.candidate_count], left[:, 0]*singular[0]) if effective_rank else 0.0
            return KGEstimate(action, gain, gain / action.cost, 0.0, 0)
        return super().kg(action, fantasies, seed, standard_normals)
