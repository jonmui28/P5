"""Summarize fixed-400 C GPSS development scans into transferable nuisance scales."""

from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d, minimum_filter1d
from scipy.signal import find_peaks, peak_widths


HERE = Path(__file__).resolve().parent
GPSS = HERE.parent / "p5-e114" / "data-audit"
PUBLIC = GPSS / "gpss_development_public.npz"
PRIVATE = GPSS / "gpss_development_evaluator.npz"
Q = (0.10, 0.25, 0.50, 0.75, 0.90)
PINS = (
    "e28b6d6a3e25cf5bf6443f0bdbb4ca5cd0c17c0f79ea722b1ad675832a17d0d0",
    "e736147331e52282faf8011bc1806ab06490951acd1cb216f9cae0ccb67404cb",
)


def main():
    if tuple(sha256(path.read_bytes()).hexdigest() for path in (PUBLIC, PRIVATE)) != PINS:
        raise ValueError("GPSS development source changed.")
    with np.load(PUBLIC, allow_pickle=False) as public, np.load(PRIVATE, allow_pickle=False) as private:
        if not np.array_equal(public["ids"], private["ids"]) or not np.array_equal(public["theta"], private["angle"]):
            raise ValueError("Mismatched GPSS source IDs or angles.")
        subset = np.isclose(public["x"][:, -1], 2 / 3, rtol=0, atol=1e-12)
        axis = public["theta"]
        scans = private["spectra"][subset].astype(float)
        objective = private["y"][subset]
    if scans.shape != (167, 8282) or np.any(scans < 0) or not np.isfinite(scans).all() or not np.isfinite(objective).all():
        raise ValueError("Fixed 400 C GPSS cohort differs from the qualified release.")
    delta = np.diff(axis)
    angle_step = float(np.median(delta))
    if not np.allclose(delta, angle_step, rtol=0, atol=1.01e-8):
        raise ValueError("Unexpected incoherent GPSS angle grid.")
    smooth = gaussian_filter1d(scans, 1.0, axis=1)
    floor = gaussian_filter1d(minimum_filter1d(smooth, 81, axis=1), 35, axis=1)
    corrected = smooth - floor
    robust_noise = np.median(np.abs(np.diff(scans, n=2, axis=1)), axis=1) / 0.6744897501960817 / np.sqrt(6)
    bins = np.linspace(0, len(axis), 9, dtype=int)
    peak_table = []
    for sample, noise in zip(corrected, robust_noise):
        cutoff = max(8 * noise, 0.05 * np.max(sample))
        peaks, info = find_peaks(sample, prominence=cutoff, distance=int(0.12 / angle_step))
        widths = peak_widths(sample, peaks)[0] * angle_step
        peak_table.extend(zip(axis[peaks], info["prominences"], widths))
    peaks = np.array(peak_table)
    quantiles = lambda values: np.quantile(values, Q).tolist()
    target_summary = quantiles(objective)
    record = {
        "reference": "https://zenodo.org/records/19396297",
        "scope": "Aggregate development/instrument calibration. No measured row is used as a synthetic observation.",
        "cohort_rows": len(scans),
        "source_sha256": dict(zip(("public", "evaluator"), PINS)),
        "coordinate": "degrees 2theta",
        "axis": {"count": len(axis), "start": float(axis[0]), "step": angle_step, "stop": float(axis[-1])},
        "quantile_probability_order": list(Q),
        "background_bin_angle": [float(np.mean(axis[a:b])) for a, b in zip(bins[:-1], bins[1:])],
        "background_bin_median_counts": [float(np.median(floor[:, a:b])) for a, b in zip(bins[:-1], bins[1:])],
        "median_background_within_trace_quantiles": quantiles(np.median(floor, axis=1)),
        "second_difference_noise_counts_quantiles": quantiles(robust_noise),
        "max_corrected_peak_counts_quantiles": quantiles(np.max(corrected, axis=1)),
        "peak_center_deg_quantiles": quantiles(peaks[:, 0]),
        "peak_prominence_counts_quantiles": quantiles(peaks[:, 1]),
        "peak_fwhm_deg_quantiles": quantiles(peaks[:, 2]),
        "prominent_peak_count": len(peaks),
        "conductivity_units": "log10(S/cm)",
        "conductivity_quantiles": target_summary,
        "conductivity_iqr_equivalent_sd": (target_summary[3] - target_summary[1]) / 1.34898,
    }
    (HERE / "calibration.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(f"Calibrated from {len(scans)} GPSS scans and {len(peaks)} prominent peaks.")


if __name__ == "__main__":
    main()
