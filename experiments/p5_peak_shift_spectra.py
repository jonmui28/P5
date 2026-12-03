"""Create matched property-free Synthetic D spectra with displaced peak templates."""
import numpy as np
from scipy.integrate import trapezoid


def strongest_peak_width(grid, fingerprint):
    """Linearly interpolate both half-height crossings around the strongest peak."""
    peaks = np.flatnonzero((fingerprint[1:-1] > fingerprint[:-2]) & (fingerprint[1:-1] >= fingerprint[2:])) + 1
    peak = min(peaks, key=lambda i: (-fingerprint[i], i))
    half = fingerprint[peak] / 2.0
    left = np.flatnonzero(fingerprint[:peak] < half)
    right = np.flatnonzero(fingerprint[peak + 1:] < half)
    if not len(left) or not len(right):
        raise ValueError("The strongest fingerprint peak must have two interior half-height crossings.")
    lo, hi = int(left[-1]), int(peak + 1 + right[0])
    left_angle = np.interp(half, fingerprint[lo:lo + 2], grid[lo:lo + 2])
    right_angle = np.interp(half, fingerprint[hi - 1:hi + 1][::-1], grid[hi - 1:hi + 1][::-1])
    return float(right_angle - left_angle)


def translate_fingerprints(grid, fingerprints, shifts):
    """Translate each phase template on the original grid, with zero fill."""
    observed_area = fingerprints.sum(axis=1)
    translated = np.array([
        [np.interp(grid - shift, grid, basis, left=0.0, right=0.0)
         for basis, shift in zip(fingerprints, row_shifts)]
        for row_shifts in shifts
    ])
    area = translated.sum(axis=2)
    if not (np.isfinite(translated).all() and np.all(area > 0)):
        raise ValueError("Shifted templates must be finite and retain positive integrated intensity.")
    native_integral = trapezoid(fingerprints, x=grid, axis=1)
    area_loss = np.maximum(0, 1 - trapezoid(translated, x=grid, axis=2) / native_integral)
    return translated * (observed_area / area)[:, :, None], area_loss


def matched_spectra(composition, fractions, grid, fingerprints):
    """Hold composition, phase fractions and peak shapes fixed across spectral arms."""
    dx = np.ptp(composition[:, :2], axis=0)
    if np.any(dx <= 0):
        raise ValueError("Both named composition coordinates must vary on the grid.")
    u, v = (2 * (composition[:, :2] - composition[:, :2].min(axis=0)) / dx - 1).T
    width = np.array([strongest_peak_width(grid, basis) for basis in fingerprints])
    shifts = np.column_stack((width[0] * u / 2, width[1] * v / 2,
                              -width[2] * (u + v) / 4))
    zero, _ = translate_fingerprints(grid, fingerprints, np.zeros_like(shifts))
    shifted, loss = translate_fingerprints(grid, fingerprints, shifts)
    control = np.einsum("ip,ipq->iq", fractions, zero)
    treatment = np.einsum("ip,ipq->iq", fractions, shifted)
    expected = fractions @ fingerprints
    spacing = float(np.diff(grid).mean())
    checks = {
        "zero_shift_identity": bool(np.allclose(zero, fingerprints, rtol=1e-10, atol=1e-12) and
                                    np.allclose(control, expected, rtol=1e-10, atol=1e-12)),
        "zero_shift_max_abs_error": float(np.max(np.abs(control - expected))),
        "fwhm_degrees": width.tolist(),
        "max_abs_shift_channels_by_phase": (np.abs(shifts).max(axis=0) / spacing).tolist(),
        "max_abs_shift_in_fwhm_by_phase": (np.abs(shifts).max(axis=0) / width).tolist(),
        "max_area_loss": float(loss.max()),
        "grid_spacing_degrees": spacing,
    }
    return control, treatment, checks


def beyond_two(spectra):
    centered = spectra - spectra.mean(axis=0)
    energy = np.linalg.svd(centered, full_matrices=False, compute_uv=False) ** 2
    if not energy.sum():
        raise ValueError("The held-out spectra have zero total variance.")
    return float(energy[2:].sum() / energy.sum())
