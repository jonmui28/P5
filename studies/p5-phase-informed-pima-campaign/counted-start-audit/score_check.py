"""Audit frozen E114 template evidence from its 37 distinct counted starts only."""

from dataclasses import dataclass
from hashlib import file_digest
from pathlib import Path
from types import ModuleType
import json
import math
import sys
from zipfile import ZipFile

import numpy as np
from numpy.lib import format as npy
from scipy.signal import find_peaks
from scipy.special import softmax


HERE = Path(__file__).resolve().parent
FROZEN = HERE.parent / "p5-e114" / "release"
REGISTRATION_SHA256 = "81597823ad8076b4d68be4e27e2e570943f202f1851b88d6e491db9bce9f36e2"
OUTPUT = HERE / "score_check.json"
EXPECTED_PAID_SITES = 37
PIN_KEYS = {
    "public.npz": "input_sha256",
    "evaluator.npz": "evaluator_sha256",
    "templates.npz": "template_sha256",
    "model.py": "model_sha256",
}
QUANTILE_LEVELS = (0, 0.25, 0.5, 0.75, 1)
MARKER_TOLERANCE_DEG = 0.20
MARKER_SEPARATION_DEG = 0.60
EXPLORATORY_SNR = 4.0


@dataclass
class Inputs:
    registration: dict
    hashes: dict
    geometry: object
    model: ModuleType
    sites: np.ndarray
    seeds: dict
    ids: np.ndarray
    theta: np.ndarray
    templates: np.ndarray
    spectra: np.ndarray


def _sha256(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def _load_pinned_model(path):
    module = ModuleType("p5_e114_frozen_audit_model")
    module.__file__ = str(path)
    sys.modules[module.__name__] = module
    exec(compile(path.read_bytes(), str(path), "exec"), vars(module))
    return module


def _registered_starts(registration, candidate_count):
    seeds = {}
    expected_initial = registration["counts"]["initial"]
    starts = registration["starts"]
    if expected_initial != 12 or len(starts) != 12 or len({start["seed"] for start in starts}) != 12:
        raise ValueError("Expected the 12 pinned starts with 12 counted rows each.")
    for start in starts:
        indices = start["sites"]
        if (len(indices) != expected_initial or len(set(indices)) != expected_initial
                or any(type(site) is not int or not 0 <= site < candidate_count for site in indices)):
            raise ValueError("A frozen start contains an invalid candidate row.")
        for site in indices:
            seeds.setdefault(site, []).append(start["seed"])
    if len(seeds) != EXPECTED_PAID_SITES:
        raise ValueError("Expected exactly 37 distinct counted-start sites.")
    return np.asarray(sorted(seeds), dtype=int), seeds


def _get_selected_rows(vault, selected, candidate_count, n_angles):
    """Seek past other rows in deflate; decode only the selected scan rows as arrays."""
    selected = np.asarray(selected)
    if (selected.ndim != 1 or selected.dtype.kind not in "iu"
            or np.any(selected < 0) or np.any(selected >= candidate_count)
            or np.any(np.diff(selected) <= 0)):
        raise ValueError("Counted row indices must be sorted, distinct, and in range.")
    with ZipFile(vault, "r") as archive, archive.open("spectra.npy", "r") as spectrum:
        version = npy.read_magic(spectrum)
        if version == (1, 0):
            shape, fortran, dtype = npy.read_array_header_1_0(spectrum)
        elif version == (2, 0):
            shape, fortran, dtype = npy.read_array_header_2_0(spectrum)
        else:
            raise ValueError("Unexpected frozen NPY header version.")
        if shape != (candidate_count, n_angles) or fortran or dtype.kind not in "iuf":
            raise ValueError("The frozen spectrum member has an unexpected dense row schema.")
        begin = spectrum.tell()
        stride = n_angles * dtype.itemsize
        rows = np.empty((len(selected), n_angles), dtype=dtype)
        for output, site in enumerate(selected):
            spectrum.seek(begin + int(site) * stride)
            data = spectrum.read(stride)
            if len(data) != stride:
                raise ValueError("Truncated spectrum array while reading a counted row.")
            rows[output] = np.frombuffer(data, dtype=dtype, count=n_angles)
    return rows


def _inputs():
    frozen_registration = FROZEN / "registration.json"
    registration_hash = _sha256(frozen_registration)
    if registration_hash != REGISTRATION_SHA256:
        raise ValueError("The release registration does not match its pinned digest.")
    registration = json.loads(frozen_registration.read_text(encoding="utf-8"))
    hashes = {"registration.json": registration_hash}
    for name, key in PIN_KEYS.items():
        hashes[name] = _sha256(FROZEN / name)
        if hashes[name] != registration[key]:
            raise ValueError(f"The frozen {name} differs from the registered digest.")

    with np.load(FROZEN / "public.npz", allow_pickle=False) as public:
        x, blocks, ids, theta = (public[field] for field in ("x", "blocks", "ids", "theta"))
    if (ids.tolist() != registration["site_ids"] or len(np.unique(ids)) != len(ids)
            or registration["candidate_count"] != len(ids)):
        raise ValueError("Public lot IDs do not match the original registration.")
    with np.load(FROZEN / "templates.npz", allow_pickle=False) as reference:
        templates = reference["templates"]
        if not np.array_equal(reference["theta"], theta) or reference["phase_names"].tolist() != registration["phase_names"]:
            raise ValueError("The frozen template labels or angle grid do not match.")
    vault = FROZEN / "evaluator.npz"
    # Do not request any other keys from the evaluator container.
    with np.load(vault, allow_pickle=False) as evaluator:
        if not np.array_equal(evaluator["ids"], ids) or not np.array_equal(evaluator["angle"], theta):
            raise ValueError("The evaluator lot IDs or angle grid do not match the counted public inputs.")

    sites, seeds = _registered_starts(registration, len(ids))
    spectra = _get_selected_rows(vault, sites, len(ids), len(theta))
    model = _load_pinned_model(FROZEN / "model.py")
    geometry = model.prepare_geometry(x, blocks, templates, theta,
                                      chemistry_columns=registration["chemistry_columns"])
    return Inputs(registration, hashes, geometry, model, sites, seeds, ids, theta, templates, spectra)


def _phase_marker_indices(theta, templates):
    """Register simple, template-only separated peak markers without measured scans."""
    peaks = [find_peaks(profile, height=float(profile.max()) * 0.15)[0] for profile in templates]
    indices = []
    for j, candidates in enumerate(peaks):
        competing = np.concatenate([items for k, items in enumerate(peaks) if k != j])
        ranked = sorted(candidates, key=lambda i: (-templates[j, i], int(i)))
        chosen = []
        for i in ranked:
            angle = theta[i]
            if (angle - theta[0] < 0.62 or theta[-1] - angle < 0.62
                    or np.any(np.abs(theta[competing] - angle) < MARKER_SEPARATION_DEG)
                    or any(abs(theta[current] - angle) < MARKER_SEPARATION_DEG for current in chosen)):
                continue
            chosen.append(int(i))
            if len(chosen) == 4:
                break
        indices.append(chosen)
    return indices


def _peak_proxies(theta, raw, indices):
    """Count local peak-shaped excursions; this is not a phase identification."""
    smoothed = np.convolve(np.asarray(raw, dtype=float), np.ones(5) / 5, mode="same")
    output = []
    for group in indices:
        markers = []
        for index in group:
            distances = np.abs(theta - theta[index])
            local = np.flatnonzero(distances <= MARKER_TOLERANCE_DEG)
            flank = (distances >= 0.32) & (distances <= 0.60)
            height = float(np.median(smoothed[flank]))
            dispersion = max(float(1.4826 * np.median(np.abs(smoothed[flank] - height))), 1.0)
            best = int(local[np.argmax(smoothed[local])])
            excess = float(smoothed[best] - height)
            snr = excess / dispersion
            markers.append({
                "marker_angle_deg": float(theta[index]),
                "local_max_angle_deg": float(theta[best]),
                "background_subtracted_height_counts": excess,
                "robust_local_contrast_snr": snr,
                "excursion_above_4_mad_scales": bool(snr >= EXPLORATORY_SNR),
            })
        output.append(markers)
    return output


def _distribution(grid, probability):
    entropy = float(-np.dot(probability, np.log(probability)))
    map_index = int(np.argmax(probability))
    interval = []
    for values in grid.T:
        order = np.argsort(values)
        cdf = np.cumsum(probability[order])
        bounds = order[np.searchsorted(cdf, [0.05, 0.95])]
        interval.append([float(values[index]) for index in bounds])
    return {
        "mean_by_phase_order": (probability @ grid).tolist(),
        "central_90pct_grid_interval_by_phase_order": interval,
        "map_grid_index_first_in_frozen_order": map_index,
        "map_probability": float(probability[map_index]),
        "effective_number_of_grid_points": math.exp(entropy),
        "grid_probabilities": probability.tolist(),
    }


def _summary(values):
    return np.quantile(values, QUANTILE_LEVELS).tolist()


def main():
    data = _inputs()
    geometry = data.geometry
    log_evidence, agreements = data.model._scan_evidence(geometry, data.spectra, len(data.sites))
    phase_names = data.registration["phase_names"]
    marker_indices = _phase_marker_indices(data.theta, data.templates)
    sites_by_lot_id = {}
    for site, raw, evidence, agreement in zip(data.sites, data.spectra, log_evidence, agreements):
        log_span = float(np.ptp(evidence))
        bound = float(data.model.PROFILE_PRECISION * agreement**2)
        if log_span > bound + 1e-12:
            raise ArithmeticError("The frozen likelihood exceeds the analytic profile-agreement bound.")
        peak = _peak_proxies(data.theta, raw, marker_indices)
        sites_by_lot_id[str(data.ids[site])] = {
            "site_index": int(site),
            "initial_seeds": data.seeds[site],
            "profile_agreement": float(agreement),
            "log_evidence": evidence.tolist(),
            "max_min_log_evidence_span": log_span,
            "max_min_evidence_ratio": math.exp(log_span),
            "max_min_log_evidence_span_bound": bound,
            "max_min_evidence_ratio_bound": math.exp(bound),
            "flat_phase_posterior": _distribution(geometry.phase, softmax(evidence)),
            "peak_fingerprint_by_phase": dict(zip(phase_names, peak)),
        }

    quantile_fields = (
        "profile_agreement",
        "max_min_log_evidence_span",
        "max_min_evidence_ratio",
        "max_min_evidence_ratio_bound",
    )
    result = {
        "schema_version": 1,
        "scope": "Exploratory scan evidence audit of exactly the 37 unique counted GPSS E114 starting lots.",
        "boundary": {
            "never_opened_npz_member": "y.npy",
            "adaptive_rows_loaded": 0,
            "new_bayesian_optimization_trajectories": 0,
            "note": "Deflate seek internally skips stream bytes. Only registered starting scan rows were decoded into numeric arrays.",
        },
        "source_sha256": data.hashes,
        "counted_unique_sites": len(data.sites),
        "phase_order": phase_names,
        "spinel_column_zero_based": phase_names.index("Li2MgCl4_spinel_family"),
        "phase_grid_weights": geometry.phase.tolist(),
        "phase_grid_helmert_coordinates": geometry.coordinates.tolist(),
        "log_evidence_normalization": "Frozen E114 nuisance-marginalized log-score relative to each scan's maximum grid log-score.",
        "phase_posterior_definition": "Softmax of frozen log_evidence. Uses a discrete flat prior on the frozen phase grid and no recipe or property information.",
        "interpretation": "Prototype profile evidence and phase-grid weights are model-dependent proxies, not known physical phase fractions.",
        "profile_precision": data.model.PROFILE_PRECISION,
        "peak_fingerprint_definition": (
            "Exploratory template-only markers at least 0.60 degrees from competing strong template peaks, "
            "with local five-bin smoothed scan maxima within 0.20 degrees and flank-median contrast. "
            "A nearby excursion can come from a different phase or nuisance; these proxies are not phase identifications."
        ),
        "peak_fingerprint_markers_deg_by_phase": {
            name: [float(data.theta[i]) for i in indices] for name, indices in zip(phase_names, marker_indices)
        },
        "quantile_probabilities": list(QUANTILE_LEVELS),
        "summary_quantiles": {
            field: _summary([row[field] for row in sites_by_lot_id.values()]) for field in quantile_fields
        },
        "flat_phase_posterior_effective_grid_points_quantiles": _summary([
            row["flat_phase_posterior"]["effective_number_of_grid_points"] for row in sites_by_lot_id.values()
        ]),
        "sites_by_lot_id": sites_by_lot_id,
    }
    temporary = OUTPUT.with_suffix(".tmp")
    temporary.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(OUTPUT)
    print(json.dumps({"counted_unique_sites": result["counted_unique_sites"],
                      "phase_order": result["phase_order"],
                      "profile_agreement": result["summary_quantiles"]["profile_agreement"],
                      "max_min_evidence_ratio": result["summary_quantiles"]["max_min_evidence_ratio"],
                      "max_min_evidence_ratio_bound": result["summary_quantiles"]["max_min_evidence_ratio_bound"],
                      "site_json": str(OUTPUT)}, indent=2))


if __name__ == "__main__":
    main()
