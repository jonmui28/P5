"""Classify TMD coordination from periodic metal-to-chalcogen bond directions."""

from itertools import permutations, product

import numpy as np


UNKNOWN, T_LIKE, H_LIKE = -1, 0, 1
THRESHOLDS = {"shell_gap_min": 0.05, "triple_cosine_min": -0.78, "triple_cosine_max": -0.18,
              "top_or_bottom_normal_cosine_min": 0.15, "twist_similarity_min": 0.94,
              "twist_contrast_min": 0.20, "metal_site_consensus_min": 0.80}
ASSIGNMENTS = np.array(list(permutations(range(3))))


def nearest_bonds(cell, centers, ligands):
    """Return exact periodic shell distances and vectors through the seventh ligand."""
    rank = 7
    inv = np.linalg.inv(cell)
    fractional = ligands[None, :, :] - centers[:, None, :]
    fractional -= np.rint(fractional)
    shifts = np.array(list(product(range(-1, 2), repeat=3)))
    candidate = ((fractional[:, :, None, :] + shifts) @ cell).reshape(len(centers), -1, 3)
    squared = np.einsum("...i,...i->...", candidate, candidate)
    index = np.argpartition(squared, rank - 1, axis=1)[:, :rank]
    nearest = np.take_along_axis(squared, index, axis=1)
    vectors = np.take_along_axis(candidate, index[:, :, None], axis=1)
    upper_radius = np.sqrt(nearest.max())
    # An image at or below the candidate radius has |f[i]| <= radius ||inverse[:, i]||.
    bounds = np.floor(upper_radius * np.linalg.norm(inv, axis=0) + 0.5 + 1e-12).astype(int)
    for shift in product(*(range(-radius, radius + 1) for radius in bounds)):
        if max(map(abs, shift)) <= 1:
            continue
        candidate = (fractional + shift) @ cell
        squared = np.einsum("...i,...i->...", candidate, candidate)
        all_squared = np.concatenate((nearest, squared), axis=1)
        index = np.argpartition(all_squared, rank - 1, axis=1)[:, :rank]
        nearest = np.take_along_axis(all_squared, index, axis=1)
        vectors = np.take_along_axis(np.concatenate((vectors, candidate), axis=1), index[:, :, None], axis=1)
    order = np.argsort(nearest, axis=1)
    return np.sqrt(np.take_along_axis(nearest, order, axis=1)), np.take_along_axis(vectors, order[:, :, None], axis=1)


def site_label(distances, vectors, normal):
    if distances[0] <= 1e-12 or (distances[6] - distances[5]) / distances[5] < THRESHOLDS["shell_gap_min"]:
        return UNKNOWN
    heights = vectors[:6] @ normal
    # Require three ligands well above and three well below the metal along the layer normal.
    components = heights / distances[:6]
    above = components >= THRESHOLDS["top_or_bottom_normal_cosine_min"]
    below = components <= -THRESHOLDS["top_or_bottom_normal_cosine_min"]
    if np.count_nonzero(above) != 3 or np.count_nonzero(below) != 3:
        return UNKNOWN
    planar = vectors[:6] - heights[:, None] * normal
    norms = np.linalg.norm(planar, axis=1)
    if np.any(norms < 1e-12):
        return UNKNOWN
    tripod_above, tripod_below = (planar / norms[:, None])[above], (planar / norms[:, None])[below]
    a, b = np.triu_indices(3, 1)
    triples = np.concatenate(((tripod_above @ tripod_above.T)[a, b], (tripod_below @ tripod_below.T)[a, b]))
    if triples.min() < THRESHOLDS["triple_cosine_min"] or triples.max() > THRESHOLDS["triple_cosine_max"]:
        return UNKNOWN
    overlap = tripod_above @ tripod_below.T
    correspondence_costs = overlap[np.arange(3), ASSIGNMENTS].mean(axis=1)
    aligned, opposite = correspondence_costs.max(), -correspondence_costs.min()
    if aligned >= THRESHOLDS["twist_similarity_min"] and aligned - opposite >= THRESHOLDS["twist_contrast_min"]:
        return H_LIKE
    if opposite >= THRESHOLDS["twist_similarity_min"] and opposite - aligned >= THRESHOLDS["twist_contrast_min"]:
        return T_LIKE
    return UNKNOWN


def classify(cell, fractional, metal_mask):
    cell = np.asarray(cell, dtype=float)
    fractional = np.asarray(fractional, dtype=float)
    metal_mask = np.asarray(metal_mask, dtype=bool)
    if (cell.shape != (3, 3) or fractional.ndim != 2 or fractional.shape[1] != 3
            or metal_mask.shape != (len(fractional),) or not metal_mask.any() or np.all(metal_mask)
            or not np.isfinite(cell).all() or not np.isfinite(fractional).all() or np.linalg.det(cell) == 0):
        raise ValueError("local TMD classification requires a finite periodic cell, metal sites and chalcogen sites")
    normal = np.cross(cell[0], cell[1])
    normal /= np.linalg.norm(normal)
    distances, vectors = nearest_bonds(cell, fractional[metal_mask], fractional[~metal_mask])
    local = np.array([site_label(d, v, normal) for d, v in zip(distances, vectors, strict=True)])
    for label in (T_LIKE, H_LIKE):
        if np.mean(local == label) >= THRESHOLDS["metal_site_consensus_min"]:
            return label
    return UNKNOWN


def toy_fixture(twist, displacement=0.0):
    theta = np.deg2rad([0, 120, 240])
    upper = np.column_stack((np.cos(theta), np.sin(theta), np.full(3, .75)))
    lower_theta = theta + np.deg2rad(twist)
    lower = np.column_stack((np.cos(lower_theta), np.sin(lower_theta), np.full(3, -.75)))
    cell = np.diag([12., 11., 13.])
    positions = np.vstack(([0, 0, 0], upper, lower, [2.5, 2.5, 2.5]))
    positions[1:7] += np.random.default_rng(143).uniform(-displacement, displacement, (6, 3))
    return cell, positions @ np.linalg.inv(cell), np.arange(len(positions)) == 0


def preflight():
    basis = np.array([[1, 2, 0], [0, 1, 0], [1, 0, 1]])
    rotation, _ = np.linalg.qr(np.random.default_rng(143).normal(size=(3, 3)))
    for twist, label in ((0, H_LIKE), (60, T_LIKE), (30, UNKNOWN)):
        for perturbation in (0.0, 0.035):
            cell, positions, mask = toy_fixture(twist, perturbation)
            assert classify(cell, positions, mask) == label
            changed_positions = (positions @ np.linalg.inv(basis) + [.6, -.25, .8]) % 1
            assert classify(basis @ cell @ rotation, changed_positions, mask) == label
    cell, positions, mask = toy_fixture(0)
    positions[1, 2] *= -1
    assert classify(cell, positions, mask) == UNKNOWN
    return {"fabricated_only": True, "ideal_and_distorted_prism_and_octahedron": True,
            "intermediate_twist_abstains": True, "periodic_rotation_and_layer_basis_invariance": True,
            "wrong_upper_lower_coordination_abstains": True}
