"""Paid initial-to-relaxed FCC geometry with exact periodic pair differences."""

from itertools import product

import numpy as np


def minimum_image_squared(fractional, cell):
    """Compute the closest Cartesian periodic image in the full lattice metric."""
    reduced = fractional - np.rint(fractional)
    reciprocal = np.linalg.inv(cell)
    direct = reduced @ cell
    limit = np.sqrt(np.max(np.einsum("ij,ij->i", direct, direct)))
    # Any shorter image has fractional component i bounded by this norm.
    bounds = np.floor(limit * np.linalg.norm(reciprocal, axis=0) + 0.5 + 1e-12).astype(int)
    shifts = np.array(list(product(*(range(-n, n + 1) for n in bounds))))
    cartesian = (reduced[:, None, :] + shifts[None, :, :]) @ cell
    squared = np.einsum("ijk,ijk->ij", cartesian, cartesian)
    return squared.min(axis=1)


def normalized_nonaffine(initial_cell, relaxed_cell, initial_fractional, relaxed_fractional,
                         initial_species, relaxed_species):
    """Return pairwise translation-free RMS normalized by the initial FCC NN scale.

    The source must preserve atom identity in file order and the same periodic
    basis in the initial and relaxed configurations. Fractional differences
    remove affine cell change. Pairwise differences of those shifts remove the
    origin translation without selecting a Cartesian branch for each atom.
    """
    before, after = np.asarray(initial_cell, dtype=float), np.asarray(relaxed_cell, dtype=float)
    initial = np.asarray(initial_fractional, dtype=float)
    relaxed = np.asarray(relaxed_fractional, dtype=float)
    species, final_species = np.asarray(initial_species), np.asarray(relaxed_species)
    if (before.shape != (3, 3) or after.shape != (3, 3) or initial.ndim != 2 or initial.shape[1] != 3
            or len(initial) < 2 or relaxed.shape != initial.shape or species.shape != (len(initial),)
            or not np.array_equal(species, final_species)
            or not all(np.isfinite(item).all() for item in (before, after, initial, relaxed))):
        raise ValueError("invalid periodic lattice, coordinates, or source-ordered species correspondence")
    volume = abs(float(np.linalg.det(before)))
    final_volume = abs(float(np.linalg.det(after)))
    if not np.isfinite(volume + final_volume) or volume <= 0 or final_volume <= 0:
        raise ValueError("initial and relaxed cells must have finite positive volume")

    shifts = relaxed - initial
    left, right = np.triu_indices(len(initial), 1)
    squared = minimum_image_squared(shifts[left] - shifts[right], after)
    rms = np.sqrt(squared.sum()) / len(initial)
    initial_fcc_neighbor = np.cbrt(4 * volume / len(initial)) / np.sqrt(2)
    return float(rms / initial_fcc_neighbor)


def preflight():
    rng = np.random.default_rng(140)
    before = np.array([[4., 0, 0], [1.6, 3.5, 0], [0.8, 1.3, 3.7]])
    after = before @ np.array([[1.1, .07, 0], [0, .94, .03], [.04, 0, 1.02]])
    initial = rng.uniform(0, 1, size=(10, 3))
    species = np.array([13, 13, 24, 24, 26, 26, 28, 28, 29, 29])
    shift = rng.normal(0, .012, size=initial.shape)
    translated = (initial + [.45, -.63, .59]) % 1
    assert normalized_nonaffine(before, after, initial, translated, species, species) < 1e-15
    target = normalized_nonaffine(before, after, initial, initial + shift, species, species)
    wrapped = normalized_nonaffine(before, after, initial, (initial + shift + [.45, -.63, .59]) % 1,
                                   species, species)
    expected = np.sqrt(np.mean(np.sum(((shift - shift.mean(axis=0)) @ after) ** 2, axis=1)))
    expected *= np.sqrt(2) / np.cbrt(4 * abs(np.linalg.det(before)) / len(initial))
    np.testing.assert_allclose([target, wrapped], expected, atol=1e-15, rtol=0)

    skew = np.array([[4., 0, 0], [3.8, .5, 0], [3.6, .3, .9]])
    fractional = rng.uniform(-1, 1, size=(30, 3))
    brute_shifts = np.array(list(product(range(-7, 8), repeat=3)))
    brute = (fractional[:, None, :] + brute_shifts[None, :, :]) @ skew
    np.testing.assert_allclose(minimum_image_squared(fractional, skew), np.sum(brute ** 2, axis=2).min(axis=1),
                               atol=1e-13, rtol=0)
    bad_species = np.roll(species, 1)
    try:
        normalized_nonaffine(before, after, initial, translated, species, bad_species)
    except ValueError:
        pass
    else:
        raise AssertionError("mismatched atom identities must fail closed")
    return {"fabricated_only": True, "pure_affine_and_translation_zero": True, "periodic_wrap_invariance": True,
            "unwrapped_centroid_rms_parity": True, "skew_exact_minimum_image": True, "species_guard": True}
