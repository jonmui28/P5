"""Promote exactly feasible mixtures of compatible, already assayed endmembers."""

from itertools import combinations

import numpy as np
from scipy.linalg import cho_factor, cho_solve

import frozen_worker as frozen


STRUCTURE = "structure_interpolation"
PROPERTY = "property_interpolation"
TOLERANCE = 1e-10


def support_groups(composition):
    groups = {}
    for i, row in enumerate(composition):
        support = tuple(np.flatnonzero(row > TOLERANCE))
        groups.setdefault(support, []).append(i)
    return groups


def mixture_weights(queries, vertices, minimum):
    """Find positive barycentric weights for archived compositions in a true line or triangle."""
    offsets = queries - vertices[0]
    basis = (vertices[1:] - vertices[0]).T
    gram = basis.T @ basis
    if np.linalg.matrix_rank(gram, tol=1e-12) != len(vertices) - 1:
        return np.zeros(len(queries), dtype=bool), np.zeros((len(queries), len(vertices)))
    coordinates = np.linalg.solve(gram, basis.T @ offsets.T).T
    residual = offsets - coordinates @ basis.T
    weights = np.column_stack((1 - coordinates.sum(axis=1), coordinates))
    inside = (np.abs(residual).max(axis=1) <= TOLERANCE) & (weights.min(axis=1) >= minimum - TOLERANCE)
    return inside, weights


def compatibility_values(method, context, labels, readable):
    if method not in (STRUCTURE, PROPERTY):
        raise ValueError(f"unexpected composition interpolation method {method!r}")
    if method == STRUCTURE:
        values = labels[readable]
    else:
        (within, _), _ = context.kernels
        factor = cho_factor(within + frozen.NOISE * np.eye(len(labels)), lower=True, check_finite=False)
        precision = cho_solve(factor, np.eye(len(labels)), check_finite=False)
        values = ((precision @ context.y) / np.sqrt(precision.diagonal()))[readable]
    scaled = np.zeros_like(labels)
    spread = values.std()
    if spread > 1e-12:
        scaled[readable] = np.clip((values - values.mean()) / spread, -2.0, 2.0)
    return scaled


def witness_scores(method, context, labels, params):
    labels = np.asarray(labels, dtype=float)
    readable = np.isfinite(labels)
    result = np.zeros(len(context.query))
    if readable.sum() < 2:
        return result
    chemistry = context.geometry.composition
    paid = chemistry[context.sites]
    query = chemistry[context.query]
    paid_groups = support_groups(paid)
    features = compatibility_values(method, context, labels, readable)
    width = params.get("compatibility_width", .75)
    cap = params.get("max_vertices", 8)
    for support, query_indices in support_groups(query).items():
        support_set = set(support)
        eligible = [j for subface, indices in paid_groups.items() if support_set.issuperset(subface)
                    for j in indices if readable[j]]
        if len(eligible) < 2:
            continue
        eligible = sorted(eligible, key=lambda j: (-round(float(context.y[j]), 12), int(context.sites[j])))[:cap]
        rows = np.asarray(query_indices)
        compositions = query[np.ix_(rows, support)]
        for size, default in ((2, .25), (3, .15)):
            minimum = params.get("pair_min_weight" if size == 2 else "triangle_min_weight", default)
            for witness in combinations(eligible, size):
                vertices = paid[np.ix_(witness, support)]
                inside, weights = mixture_weights(compositions, vertices, minimum)
                if not inside.any():
                    continue
                rows_inside = rows[inside]
                weights = weights[inside]
                aux = features[list(witness)]
                center = weights @ aux
                variance = np.sum(weights * (aux[None, :] - center[:, None]) ** 2, axis=1)
                compatibility = np.exp(-.5 * variance / width ** 2)
                quality = np.exp(.5 * (context.y[list(witness)].min() - context.y.max()))
                result[rows_inside] = np.maximum(result[rows_inside], quality * compatibility)
    return result


def scores(method, context, labels, params):
    witnesses = witness_scores(method, context, labels, params)
    if not witnesses.any():
        return context.recipe_ei
    baseline = context.recipe_ei / max(context.recipe_ei.max(), 1e-12)
    return baseline + params.get("witness_bonus", .30) * witnesses
