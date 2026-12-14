"""Render fixed powder diffraction references without reading any sample spectra."""

import argparse
import hashlib
import itertools
import json
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks


LICL = """
data_LiCl_NBS
_cell_length_a 5.140
_cell_length_b 5.140
_cell_length_c 5.140
_cell_angle_alpha 90
_cell_angle_beta 90
_cell_angle_gamma 90
_space_group_name_H-M_alt 'F m -3 m'
loop_
_atom_site_label
_atom_site_type_symbol
_atom_site_fract_x
_atom_site_fract_y
_atom_site_fract_z
_atom_site_occupancy
Cl1 Cl 0 0 0 1
Li1 Li 0.5 0.5 0.5 1
"""


def peaks_from_structure(gemmi, structure, lower, upper, wavelength):
    cell = structure.cell
    resolution = wavelength / (2 * np.sin(np.deg2rad(upper / 2)))
    limits = cell.get_hkl_limits(resolution)
    calculator = gemmi.StructureFactorCalculatorX(cell)
    space_group = gemmi.find_spacegroup_by_name(structure.spacegroup_hm)
    operations = space_group.operations() if space_group is not None else None
    lines = {}
    for hkl in itertools.product(*(range(-limit, limit + 1) for limit in limits)):
        if hkl == (0, 0, 0) or (operations is not None and operations.is_systematically_absent(hkl)):
            continue
        ratio = wavelength / (2 * cell.calculate_d(hkl))
        if not 0 < ratio < 1:
            continue
        theta = float(np.arcsin(ratio))
        angle = float(2 * np.rad2deg(theta))
        if not lower <= angle <= upper:
            continue
        value = calculator.calculate_sf_from_small_structure(structure, hkl)
        lorentz = (1 + np.cos(2 * theta)**2) / (np.sin(theta)**2 * np.cos(theta))
        key = round(angle, 6)
        lines[key] = lines.get(key, 0.0) + float(abs(value)**2 * lorentz)
    if not lines or max(lines.values()) <= 0:
        raise ValueError("Reference structure had no usable reflections on this grid.")
    largest = max(lines.values())
    return [(angle, intensity / largest) for angle, intensity in sorted(lines.items())
            if intensity >= 0.0001 * largest]


def profile(theta, peaks, sigma):
    line_profile = np.zeros(len(theta))
    for angle, strength in peaks:
        if theta[0] - 3 * sigma <= angle <= theta[-1] + 3 * sigma:
            line_profile += strength * np.exp(-0.5 * ((theta - angle) / sigma)**2)
    if np.sum(line_profile) <= 0:
        raise ValueError("No reference peak overlaps the acquisition grid.")
    return line_profile / line_profile.sum()


def envelope_audit(theta, profiles):
    offset = float(np.median(np.diff(theta)))
    variants = []
    top = []
    for pattern in profiles:
        options = []
        for shift, extra in itertools.product((-0.15, 0.0, 0.15), (0.0, 0.10)):
            adjusted = np.interp(theta - shift, theta, pattern, left=0, right=0)
            if extra:
                adjusted = gaussian_filter1d(adjusted, extra / offset, mode="constant")
            options.append(adjusted / np.linalg.norm(adjusted))
        variants.append(np.stack(options))
        detected, _ = find_peaks(pattern, prominence=0.04 * np.max(pattern))
        strongest = sorted(detected, key=lambda index: -pattern[index])[:12]
        top.append(sorted(float(theta[index]) for index in strongest))
    cross_cosine = [[float(np.max(a @ b.T)) for b in variants] for a in variants]
    markers = [[angle for angle in group if all(
        abs(angle - other) > 0.50 for j, alt in enumerate(top) if j != i for other in alt
    )] for i, group in enumerate(top)]
    return {"max_cross_cosine": cross_cosine, "strong_peaks_deg": top,
            "separated_strong_markers_deg": markers}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("geometry", type=Path)
    parser.add_argument("host_cif", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--secondary-cif", type=Path)
    parser.add_argument("--wavelength", type=float, required=True)
    parser.add_argument("--host-name", required=True)
    parser.add_argument("--secondary-name", default="LiCl_rocksalt")
    parser.add_argument("--support", type=Path)
    args = parser.parse_args()
    if args.support is not None:
        sys.path.insert(0, str(args.support))
    import gemmi

    with np.load(args.geometry, allow_pickle=False) as archive:
        theta = np.asarray(archive["theta"], dtype=float)
    if not np.isfinite(theta).all() or np.any(np.diff(theta) <= 0):
        raise ValueError("Expected a finite, increasing diffraction axis.")
    host = gemmi.make_small_structure_from_block(gemmi.cif.read_file(str(args.host_cif)).sole_block())
    secondary_text = args.secondary_cif.read_text(encoding="utf-8") if args.secondary_cif else LICL
    secondary = gemmi.make_small_structure_from_block(gemmi.cif.read_string(secondary_text).sole_block())
    names = np.asarray([args.host_name, args.secondary_name])
    stacks = []
    for structure in (host, secondary):
        peaks = peaks_from_structure(gemmi, structure, max(0.5, theta[0] - 1),
                                     min(178, theta[-1] + 1), args.wavelength)
        stacks.append(profile(theta, peaks, sigma=0.045))
    profiles = np.stack(stacks)
    audit = envelope_audit(theta, profiles)
    if audit["max_cross_cosine"][0][1] >= 0.98:
        raise ValueError("External phase profiles are effectively inseparable on this public grid.")
    np.savez_compressed(args.output, theta=theta, templates=profiles, phase_names=names)
    receipt = {
        "phase_names": names.tolist(), "wavelength_angstrom": args.wavelength,
        "gemmi": gemmi.__version__, "base_sigma_deg": 0.045,
        "host_cif_sha256": hashlib.sha256(args.host_cif.read_bytes()).hexdigest(),
        "secondary_cif_sha256": hashlib.sha256(secondary_text.encode()).hexdigest(),
        "template_sha256": hashlib.sha256(args.output.read_bytes()).hexdigest(),
        "cells": [list(structure.cell.parameters) for structure in (host, secondary)], **audit,
    }
    args.output.with_suffix(".json").write_text(json.dumps(receipt, indent=2), encoding="utf-8", newline="\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
