"""Use paid structure to supervise public recipe splits in a small regression forest."""

import numpy as np
from scipy.linalg import cho_factor, cho_solve

import frozen_worker as frozen


STRUCTURE = "structure_supervised_forest"
PROPERTY = "property_supervised_forest"


def auxiliary_target(method, context, labels):
    """Keep the same paid availability and scale for both training channels."""
    if method not in (STRUCTURE, PROPERTY):
        raise ValueError(f"unexpected forest method {method!r}")
    labels = np.asarray(labels, dtype=float)
    readable = np.isfinite(labels)
    target = np.zeros_like(labels)
    if readable.sum() < 2:
        return target, readable
    if method == STRUCTURE:
        values = labels[readable]
    else:
        (within, _), _ = context.kernels
        factor = cho_factor(within + frozen.NOISE * np.eye(len(labels)), lower=True, check_finite=False)
        precision = cho_solve(factor, np.eye(len(labels)), check_finite=False)
        residual = (precision @ context.y) / np.sqrt(precision.diagonal())
        values = residual[readable]
    spread = values.std()
    if spread > 1e-12:
        target[readable] = np.clip((values - values.mean()) / spread, -2.0, 2.0)
    return target, readable


def split_gain(values, weight):
    """Compute every weighted squared-error reduction after sorting a feature."""
    left_count = np.cumsum(weight, axis=0)[:-1]
    right_count = weight.sum(axis=0) - left_count
    left_total = np.cumsum(weight * values, axis=0)[:-1]
    right_total = (weight * values).sum(axis=0) - left_total
    left_mean = np.divide(left_total, left_count, out=np.zeros_like(left_total), where=left_count > 0)
    right_mean = np.divide(right_total, right_count, out=np.zeros_like(right_total), where=right_count > 0)
    population = left_count + right_count
    weight_between = np.divide(left_count * right_count, population, out=np.zeros_like(population),
                               where=population > 0)
    return weight_between * (left_mean - right_mean) ** 2


def best_split(x, reward, auxiliary, readable, weights, feature_order, min_leaf, auxiliary_weight):
    """Select the best valid midpoint among a fixed random subset of usable nominal features."""
    order = np.argsort(x, axis=0, kind="stable")
    values = np.take_along_axis(x, order, axis=0)
    valid = values[:-1] < values[1:]
    valid[:min_leaf - 1] = False
    valid[len(x) - min_leaf:] = False
    usable = valid.any(axis=0)
    count = int(np.ceil(np.sqrt(x.shape[1])))
    features = feature_order[usable[feature_order]][:count]
    if len(features) == 0:
        return None
    order = order[:, features]
    sample_weight = weights[order]
    gain = split_gain(reward[order], sample_weight)
    gain += auxiliary_weight * split_gain(auxiliary[order], sample_weight * readable[order])
    gain = np.round(gain, 12)
    gain[~valid[:, features]] = -np.inf
    boundary_index, feature_index = np.unravel_index(np.argmax(gain), gain.shape)
    if gain[boundary_index, feature_index] <= 1e-12:
        return None
    feature = features[feature_index]
    lower, upper = values[boundary_index:boundary_index + 2, feature]
    return feature, lower + .5 * (upper - lower)


def tree_improvement(x, q, reward, auxiliary, readable, counts, feature_orders, params):
    """Fit splits with the auxiliary channel and predict rewards from leaf rewards alone."""
    out = np.empty(len(q))
    minimum = params.get("min_leaf", 2)
    depth_limit = params.get("max_depth", 3)
    auxiliary_weight = params.get("auxiliary_weight", .35)
    prior = params.get("leaf_prior", 2.0)
    incumbent = reward.max()

    def visit(node, depth, training, query):
        if len(query) == 0:
            return
        weight = counts[training]
        observed = reward[training]
        split = None
        if depth < depth_limit and len(training) >= 2 * minimum:
            split = best_split(x[training], observed, auxiliary[training], readable[training], weight,
                               feature_orders[node], minimum, auxiliary_weight)
        if split is None:
            sample_mass = weight.sum()
            total = weight @ observed
            empirical_mean = total / sample_mass
            residual = observed - empirical_mean
            effective = sample_mass ** 2 / (weight @ weight)
            mean = total / (sample_mass + prior)
            variance = (weight @ residual ** 2 + prior) / ((sample_mass + prior) * (effective + prior))
            out[query] = frozen.normal_ei(mean, np.sqrt(variance), incumbent)
            return
        feature, threshold = split
        train_left = x[training, feature] <= threshold
        query_left = q[query, feature] <= threshold
        visit(2 * node + 1, depth + 1, training[train_left], query[query_left])
        visit(2 * node + 2, depth + 1, training[~train_left], query[~query_left])

    visit(0, 0, np.flatnonzero(counts), np.arange(len(q)))
    return out


def scores(method, context, labels, params):
    x = context.geometry.x[context.sites]
    query = context.geometry.x[context.query]
    auxiliary, readable = auxiliary_target(method, context, labels)
    trees = params.get("trees", 16)
    internal_nodes = 2 ** params.get("max_depth", 3) - 1
    seed = params.get("seed", 162)
    ensemble = np.zeros(len(query))
    for tree in range(trees):
        rng = np.random.default_rng(np.random.SeedSequence([seed, len(x), tree]))
        counts = np.bincount(rng.integers(len(x), size=len(x)), minlength=len(x)).astype(float)
        feature_orders = np.argsort(rng.random((internal_nodes, x.shape[1])), axis=1)
        ensemble += tree_improvement(x, query, context.y, auxiliary, readable, counts, feature_orders, params)
    return ensemble / trees
