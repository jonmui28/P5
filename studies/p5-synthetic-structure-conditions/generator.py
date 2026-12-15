"""Construct matched synthetic libraries with a counted noisy phase readout."""

from functools import lru_cache
import json
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
INPUT_FILES = ("calibration.json",)
COUPLING = 0.60
SHARED_RESIDUAL_FRACTION = 0.50
SPATIAL_LENGTH = 0.19
CALIBRATION_SEEDS = tuple(range(117001, 117009))
MARKERS = ((31.65, 46.50), (32.55, 47.40))


@lru_cache(maxsize=1)
def calibration():
    return json.loads((HERE / "calibration.json").read_text(encoding="utf-8"))


def public_geometry():
    """Exact W–Re–Os nominal recipe lattice, normalized to fractions."""
    return np.array(
        [(w, re, 100 - w - re) for w in range(3, 94, 3) for re in range(3, 94, 3) if w + re <= 96],
        dtype=float,
    ) / 100.0


@lru_cache(maxsize=1)
def _geometry():
    composition = public_geometry()
    roots = np.sqrt(composition)
    distance = np.sqrt(np.sum((roots[:, None] - roots[None, :]) ** 2, axis=2) / 2.0)
    radius = np.sqrt(3.0) * distance / SPATIAL_LENGTH
    kernel = (1.0 + radius) * np.exp(-radius)
    nominal = np.rint(100 * composition).astype(int)
    one_hop = np.abs(nominal[:, None] - nominal[None, :]).sum(axis=2) == 6
    return composition, distance, np.linalg.cholesky(kernel + 1e-10 * np.eye(len(composition))), np.where(one_hop)


def _level(summary, key):
    """Median and log-IQR equivalent sigma for count or width summaries."""
    q = summary[key]
    return q[2], np.log(q[3] / q[1]) / 1.34898


def _line(intensity, axis, center, shifts, fwhm, strength):
    use = np.flatnonzero(np.abs(axis - center) < 1.8)
    offset = axis[None, use] - center - shifts[:, None]
    reduced = 2.0 * offset / fwhm[:, None]
    profile = 0.88 * np.exp(-np.log(2.0) * reduced**2) + 0.12 / (1.0 + reduced**2)
    intensity[:, use] += strength[:, None] * profile


def _read_codes(counts, axis):
    def local_prominence(center):
        offset = np.abs(axis - center)
        central = counts[:, offset <= 0.17].mean(axis=1)
        shoulders = counts[:, (offset >= 0.30) & (offset <= 0.47)].mean(axis=1)
        return central - shoulders

    signatures = np.array([sum(local_prominence(center) for center in marker) for marker in MARKERS])
    return (signatures[1] > signatures[0]).astype(np.uint8)


def _sensor(seed, n, *, keep_counts=False):
    """Realize both counterfactual scans at each site under common instrument settings."""
    p = calibration()
    rng = np.random.default_rng(seed)
    header = p["axis"]
    axis = np.linspace(header["start"], header["stop"], header["count"])
    envelope = np.interp(axis, p["background_bin_angle"], p["background_bin_median_counts"])
    _, floor_sigma = _level(p, "median_background_within_trace_quantiles")
    marker_amp, texture_sigma = _level(p, "peak_prominence_counts_quantiles")
    width, width_sigma = _level(p, "peak_fwhm_deg_quantiles")
    max_amp, _ = _level(p, "max_corrected_peak_counts_quantiles")
    background_scale = rng.lognormal(0, floor_sigma, size=n)
    phase = rng.uniform(-np.pi, np.pi, size=n)
    wave = 1.0 + 0.10 * np.sin((axis - axis[0])[None, :] / 18.0 + phase[:, None])
    baseline = background_scale[:, None] * envelope[None, :] * wave
    base_width = np.clip(width * rng.lognormal(0, width_sigma, size=n), 0.18, 0.80)
    shifts = rng.normal(0, 0.035, size=n)
    common = (15.3, 21.0, 25.2, 29.4, 35.4, 38.1, 44.0, 55.3, 58.3, 67.0, 73.6, 80.4)
    for i, center in enumerate(common):
        amplitude = marker_amp * rng.lognormal(0, min(texture_sigma, 0.55), size=n)
        if i in (3, 4):
            amplitude *= 0.60 * max_amp / marker_amp
        _line(baseline, axis, center, shifts, base_width, amplitude)
    codes = []
    traces = [] if keep_counts else None
    obscured = rng.random(n) < 0.24
    marker_scale = rng.lognormal(0, 0.35, size=(len(MARKERS[0]), n))
    competitor_scale = rng.lognormal(0, 0.32, size=(len(MARKERS[0]), n))
    for code, signature in enumerate(MARKERS):
        counts = baseline.copy()
        for i, (center, competing_center) in enumerate(zip(signature, MARKERS[1 - code])):
            _line(counts, axis, center, shifts, base_width, marker_amp * marker_scale[i])
            competitor_strength = marker_amp * np.where(obscured, 1.38, 0.20) * competitor_scale[i]
            _line(counts, axis, competing_center, shifts, base_width * 1.10, competitor_strength)
        # The calibrated baseline gives Poisson fluctuations close to the observed count scale.
        counts = rng.poisson(counts)
        codes.append(_read_codes(counts, axis))
        if traces is not None:
            traces.append(counts.astype(np.uint32))
    return np.array(codes), axis, traces


@lru_cache(maxsize=2)
def _family(seed):
    x, distance, covariance_factor, neighbor_edges = _geometry()
    n = len(x)
    rng = np.random.default_rng(np.random.SeedSequence([seed, 117, 1]))
    centers = rng.choice(n, 2, replace=False)
    mixture = np.exp(-0.5 * (distance[:, centers] / (0.14, 0.23)) ** 2)
    baseline = mixture @ np.array([1.0, 0.50]) + 0.32 * x @ rng.normal(size=x.shape[1])
    baseline = (baseline - baseline.mean()) / baseline.std()
    smooth, smooth_aux, smooth_null = (covariance_factor @ rng.normal(size=n) for _ in range(3))
    local, local_aux, local_null, measurement_error = rng.normal(size=(4, n))
    residual = np.sqrt(SHARED_RESIDUAL_FRACTION) * smooth + np.sqrt(1 - SHARED_RESIDUAL_FRACTION) * local
    p = calibration()
    standardized_response = np.sqrt(0.68) * baseline + np.sqrt(0.30) * residual + np.sqrt(0.02) * measurement_error
    y = p["conductivity_quantiles"][2] + p["conductivity_iqr_equivalent_sd"] * standardized_response
    sensor_seeds = np.random.SeedSequence([seed, 117, 2]).spawn(2)
    sensor, _, _ = _sensor(sensor_seeds[0], n)
    null_sensor, _, _ = _sensor(sensor_seeds[1], n)
    return {
        "x": x, "y": y, "baseline": baseline, "residual": residual,
        "neighbor_edges": neighbor_edges,
        "smooth": (smooth, smooth_aux, smooth_null),
        "local": (local, local_aux, local_null),
        "sensor": sensor, "null_sensor": null_sensor, "sensor_seeds": sensor_seeds,
    }


def _association(a, b):
    if not a.std() or not b.std():
        return None
    return float(np.corrcoef(a, b)[0, 1])


def world(seed, cell, *, include_spectra=False):
    """Return one factorial cell. The worker must expose only compact paid readouts."""
    strength, transport = cell
    if strength not in (0, 1) or transport not in (0, 1):
        raise ValueError("Expected two binary factor levels: strength and transport.")
    family = _family(int(seed))
    x, y = family["x"], family["y"]
    target_part, independent_phase, null = family["smooth" if transport else "local"]
    target_fraction = SHARED_RESIDUAL_FRACTION if transport else 1 - SHARED_RESIDUAL_FRACTION
    coefficient = COUPLING / np.sqrt(target_fraction) if strength else 0.0
    score = coefficient * target_part + np.sqrt(1.0 - coefficient**2) * independent_phase
    phase = (score > 0.0).astype(np.uint8)
    null_phase = (null > 0.0).astype(np.uint8)
    site = np.arange(len(x))
    signal = family["sensor"][phase, site]
    null_signal = family["null_sensor"][null_phase, site]
    edge_from, edge_to = family["neighbor_edges"]
    residual = family["residual"]
    output = {
        "x": x.copy(), "y": y.copy(),
        "signal": signal, "null_signal": null_signal,
        "phase": phase, "null_phase": null_phase,
        "property_residual": residual.copy(),
        "world_manifest": {
            "seed": int(seed), "cell": [int(strength), int(transport)],
            "objective_sd": float(np.std(y)),
            "y_units": "GPSS-scaled synthetic log10(S/cm)",
            "phase_positive_rate": float(phase.mean()),
            "decoded_positive_rate": float(signal.mean()),
            "null_phase_positive_rate": float(null_phase.mean()),
            "null_decoded_positive_rate": float(null_signal.mean()),
            "readout_accuracy": float(np.mean(signal == phase)),
            "null_readout_accuracy": float(np.mean(null_signal == null_phase)),
            "latent_aligned_residual_correlation": _association(phase, residual),
            "readout_aligned_residual_correlation": _association(signal, residual),
            "latent_neighbor_residual_correlation": _association(phase[edge_from], residual[edge_to]),
            "readout_neighbor_residual_correlation": _association(signal[edge_from], residual[edge_to]),
            "latent_neighbor_phase_agreement": float(np.mean(phase[edge_from] == phase[edge_to])),
            "readout_neighbor_phase_agreement": float(np.mean(signal[edge_from] == signal[edge_to])),
            "nominal_pointwise_gaussian_correlation": COUPLING if strength else 0.0,
            "analytic_cross_site_coupling": bool(strength and transport),
            "nominal_spatial_length_hellinger": SPATIAL_LENGTH if transport else None,
        },
    }
    if include_spectra:
        sensor, axis, counts = _sensor(family["sensor_seeds"][0], len(x), keep_counts=True)
        null_sensor, _, null_counts = _sensor(family["sensor_seeds"][1], len(x), keep_counts=True)
        if not np.array_equal(sensor[phase, site], signal) or not np.array_equal(null_sensor[null_phase, site], null_signal):
            raise RuntimeError("Retained spectra disagree with the fixed decoder.")
        output["theta"] = axis
        output["spectra"] = np.where(phase[:, None], counts[1], counts[0])
        output["null_spectra"] = np.where(null_phase[:, None], null_counts[1], null_counts[0])
    return output
