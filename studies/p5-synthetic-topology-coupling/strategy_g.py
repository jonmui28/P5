"""Joint Gaussian conditioning on acquired topology and measured recipe rewards."""

import numpy as np
from scipy.linalg import cholesky, solve_triangular
from scipy.special import softmax

import frozen_worker as frozen


METHODS = ("joint_topology_gp", "joint_topology_gp_uncoupled")


def posterior(gram, cross, values):
    """Condition on the training block, keeping unit prior reward variance."""
    lower = cholesky(gram, lower=True, check_finite=False)
    white_cross = solve_triangular(lower, cross, lower=True, check_finite=False)
    white_values = solve_triangular(lower, values, lower=True, check_finite=False)
    mean = white_cross.T @ white_values
    sd = np.sqrt(np.maximum(1 - (white_cross**2).sum(axis=0), 1e-12))
    return mean, sd, white_values


def scores(method, context, labels, params):
    """Mix the two possible signs of topology coupling using paid likelihoods."""
    if method not in METHODS:
        raise ValueError(f"unknown joint topology method {method!r}")
    shared = float(params.get("topology_shared_fraction", 0.25))
    topology_noise = float(params.get("topology_noise", 0.5))
    if not np.isfinite([shared, topology_noise]).all() or not 0 <= shared <= 1 or topology_noise <= 0:
        raise ValueError("invalid shared fraction or topology observation variance")

    (short, short_cross), (long, long_cross) = context.kernels
    reward_gram = (1 - shared) * short + shared * long + frozen.NOISE * np.eye(len(context.y))
    reward_cross = (1 - shared) * short_cross + shared * long_cross
    labels = frozen.validate_labels(labels, context.y.shape)
    known = labels >= 0
    incumbent = context.y.max()
    if method == "joint_topology_gp_uncoupled" or not known.any() or shared == 0:
        mean, sd, _ = posterior(reward_gram, reward_cross, context.y)
        return frozen.normal_ei(mean, sd, incumbent)

    amplitude = np.sqrt(shared)
    reward_topology = amplitude * long[:, known]
    topology_gram = long[np.ix_(known, known)] + topology_noise * np.eye(int(known.sum()))
    joint = np.block([[reward_gram, reward_topology], [reward_topology.T, topology_gram]])
    cross = np.vstack((reward_cross, amplitude * long_cross[known]))
    topology = 2 * labels[known] - 1

    # Reversing the auxiliary responses implements the opposite coupling sign.
    # The two signs share a determinant and therefore a single factorization.
    values = np.column_stack((np.r_[context.y, topology], np.r_[context.y, -topology]))
    mean, sd, white_values = posterior(joint, cross, values)
    mixture = softmax(-0.5 * (white_values**2).sum(axis=0))
    return frozen.normal_ei(mean, sd[:, None], incumbent) @ mixture
