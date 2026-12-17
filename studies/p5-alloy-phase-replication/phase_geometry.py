"""Classify local FCC/BCC coordination from exact periodic neighbor shells."""

from itertools import product

import numpy as np


UNKNOWN, BCC, FCC = -1, 0, 1
MAX_RANK = 13
THRESHOLDS = {"bcc_g8_min": 0.075, "bcc_g12_max": 0.060, "fcc_g12_min": 0.150, "fcc_g8_max": 0.060,
              "antipodal_cosine_max": -0.95, "bcc_opposing_bonds_min": 6, "fcc_opposing_bonds_min": 10,
              "atom_consensus_min": 0.80}


def periodic_neighbor_shells(cell, fractional):
    """Return the first 13 distances and bond vectors, excluding the center's zero image."""
    cell = np.asarray(cell, dtype=float)
    fractional = np.asarray(fractional, dtype=float)
    if (cell.shape != (3, 3) or fractional.ndim != 2 or fractional.shape[1] != 3 or not len(fractional)
            or not np.isfinite(cell).all() or not np.isfinite(fractional).all()):
        raise ValueError("coordination requires a finite three-dimensional periodic structure")
    inverse = np.linalg.inv(cell)
    offsets = fractional[None, :, :] - fractional[:, None, :]
    offsets -= np.rint(offsets)
    initial_shifts = np.array(list(product(range(-1, 2), repeat=3)))
    direct = (offsets[:, :, None, :] + initial_shifts[None, None, :, :]) @ cell
    distances_squared = np.einsum("...i,...i->...", direct, direct)
    centers = np.arange(len(fractional))
    distances_squared[centers, centers, len(initial_shifts) // 2] = np.inf
    flat = distances_squared.reshape(len(fractional), -1)
    indices = np.argpartition(flat, MAX_RANK - 1, axis=1)[:, :MAX_RANK]
    nearest = np.take_along_axis(flat, indices, axis=1)
    vectors = np.take_along_axis(direct.reshape(len(fractional), -1, 3), indices[:, :, None], axis=1)
    upper = np.sqrt(nearest.max())
    # A Cartesian vector of length at most upper has fractional component i bounded by
    # upper times the norm of inverse[:, i]. Each wrapped site offset contributes at most 1/2.
    bounds = np.floor(upper * np.linalg.norm(inverse, axis=0) + 0.5 + 1e-12).astype(int)
    for shift in product(*(range(-radius, radius + 1) for radius in bounds)):
        if max(map(abs, shift)) <= 1:
            continue
        vector = (offsets + shift) @ cell
        squared = np.einsum("...i,...i->...", vector, vector)
        combined = np.concatenate((nearest, squared), axis=1)
        indices = np.argpartition(combined, MAX_RANK - 1, axis=1)[:, :MAX_RANK]
        nearest = np.take_along_axis(combined, indices, axis=1)
        vectors = np.take_along_axis(np.concatenate((vectors, vector), axis=1), indices[:, :, None], axis=1)
    order = np.argsort(nearest, axis=1)
    return np.sqrt(np.take_along_axis(nearest, order, axis=1)), np.take_along_axis(vectors, order[:, :, None], axis=1)


def opposing_bonds(vectors, distances, rank):
    unit = vectors[:, :rank] / distances[:, :rank, None]
    cosine = unit @ unit.swapaxes(1, 2)
    return np.count_nonzero(cosine.min(axis=2) <= THRESHOLDS["antipodal_cosine_max"], axis=1)


def classify(cell, fractional):
    distances, vectors = periodic_neighbor_shells(cell, fractional)
    if np.any(distances[:, 0] <= 1e-12):
        return UNKNOWN, None, None
    site_g8 = (distances[:, 8] - distances[:, 7]) / distances[:, 7]
    site_g12 = (distances[:, 12] - distances[:, 11]) / distances[:, 11]
    g8, g12 = float(np.median(site_g8)), float(np.median(site_g12))
    bcc_sites = ((site_g8 >= THRESHOLDS["bcc_g8_min"]) & (site_g12 <= THRESHOLDS["bcc_g12_max"])
                 & (opposing_bonds(vectors, distances, 8) >= THRESHOLDS["bcc_opposing_bonds_min"]))
    fcc_sites = ((site_g12 >= THRESHOLDS["fcc_g12_min"]) & (site_g8 <= THRESHOLDS["fcc_g8_max"])
                 & (opposing_bonds(vectors, distances, 12) >= THRESHOLDS["fcc_opposing_bonds_min"]))
    if np.mean(bcc_sites) >= THRESHOLDS["atom_consensus_min"]:
        return BCC, g8, g12
    if np.mean(fcc_sites) >= THRESHOLDS["atom_consensus_min"]:
        return FCC, g8, g12
    return UNKNOWN, g8, g12


def fabricate(bases, repeats):
    positions = np.array([np.array(offset) + basis
                          for offset in product(*(range(length) for length in repeats)) for basis in bases])
    return np.diag(np.asarray(repeats) * 3.5), positions / repeats


def preflight():
    fcc_bases = [(0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0)]
    bcc_bases = [(0, 0, 0), (.5, .5, .5)]
    rng = np.random.default_rng(141)
    transform = np.array([[1, 2, 0], [0, 1, 0], [0, 0, 1]])
    rotate, _ = np.linalg.qr(rng.normal(size=(3, 3)))
    for basis, repeats, label, gaps in ((fcc_bases, (4, 2, 2), FCC, (0, np.sqrt(2) - 1)),
                                       (bcc_bases, (4, 4, 2), BCC, (2 / np.sqrt(3) - 1, 0))):
        cell, positions = fabricate(basis, repeats)
        assert len(positions) == 64
        observed, *calculated = classify(cell, positions)
        assert observed == label
        np.testing.assert_allclose(calculated, gaps, atol=1e-13, rtol=0)
        changed_basis = (positions @ np.linalg.inv(transform) + [.51, -.61, 1.4]) % 1
        same_label, *same_gaps = classify(transform @ cell @ rotate, changed_basis)
        assert same_label == label
        np.testing.assert_allclose(same_gaps, gaps, atol=1e-13, rtol=0)
        displaced = positions + rng.uniform(-.025, .025, positions.shape) / repeats
        assert classify(cell, displaced)[0] == label
        strain = np.array([[1.02, .015, 0.], [0., .98, 0.], [0., 0., 1.01]])
        lightly_displaced = positions + (displaced - positions) / 2
        assert classify(cell @ strain, lightly_displaced)[0] == label
        # Physical neighbor ranks must also work in a repeated cell smaller than both shells.
        small_cell, small_positions = fabricate(basis, (1, 1, 1))
        small_label, *small_gaps = classify(small_cell, small_positions)
        assert small_label == label
        np.testing.assert_allclose(small_gaps, gaps, atol=1e-13, rtol=0)
    cell, points = fabricate([(0, 0, 0)], (4, 4, 4))
    assert classify(cell, points)[0] == UNKNOWN
    hcp_basis = [(0, 0, 0), (2 / 3, 1 / 3, .5)]
    _, hcp = fabricate(hcp_basis, (4, 4, 2))
    hcp_cell = np.diag([4, 4, 2]) @ np.array([[1, 0, 0], [-.5, np.sqrt(3) / 2, 0], [0, 0, np.sqrt(8 / 3)]])
    hcp_label, *hcp_gaps = classify(hcp_cell, hcp)
    np.testing.assert_allclose(hcp_gaps, [0, np.sqrt(2) - 1], atol=1e-13, rtol=0)
    assert hcp_label == UNKNOWN and classify(hcp_cell @ strain, hcp)[0] == UNKNOWN
    return {"fabricated_only": True, "ideal_fcc_and_bcc": True, "small_displacements": True,
            "homogeneous_strain": True, "rotated_and_sheared_basis": True, "periodic_image_multiplicity": True,
            "ideal_and_strained_hcp_abstention": True, "unknown_fixture": True}
