"""Measured-spectrum-anchored synthetic data, with no measured target access.

Calibration and generation are evaluator operations, never policy preprocessing.
The reference is one reused FeCoNi pool, not an independent physical library.
Only the separate AssayStore should serve observations to future BO policies.
"""
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import numpy as np


SOURCE_SHA256 = '868eb94a5e7a55be736e30076217c8b0d06a455068a95c2233860d9a8131cf16'
SOURCE_KEYS = ('x2', 'x1', 'q', 'x2_columns')
SCHEMA_VERSION = 'measured_anchor_synthetic_v1'
CONDITIONS = {
    'clean': {'alpha': 1., 'nuisance_fraction': 0., 'spectral_noise': 0., 'target_noise': 0.},
    'nuisance': {'alpha': 1., 'nuisance_fraction': .25, 'spectral_noise': 0., 'target_noise': 0.},
    'noisy': {'alpha': 1., 'nuisance_fraction': .25, 'spectral_noise': .02, 'target_noise': .05},
    'weak': {'alpha': .25, 'nuisance_fraction': .25, 'spectral_noise': .02, 'target_noise': .05},
    'no_direct_spectral_term': {'alpha': 0., 'nuisance_fraction': .25, 'spectral_noise': .02, 'target_noise': .05},
    'leading_signal': {'alpha': 1., 'nuisance_fraction': 0., 'spectral_noise': 0., 'target_noise': 0.},
}
DEFAULT_SETTINGS = {
    'split_seed': 20261204, 'calibration_fraction': 2/3, 'donor_neighbors': 8,
    'dominant_donor_weight': .9, 'max_shift_bins': .2,
    'structural_component_indices': [2, 3, 4, 5],
    'composition_rff_features': 64, 'composition_lengthscale': .25,
    'hidden_rff_features': 64, 'hidden_lengthscale': .10,
    'hidden_target_coefficient': .5,
}


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def stream(seed, name):
    value = int.from_bytes(sha256(f'{int(seed)}|{name}'.encode()).digest()[:8], 'little')
    return np.random.default_rng(value)


def numeric(value, name):
    array = np.asarray(value)
    if array.dtype.kind not in 'iuf' or not np.isfinite(array).all():
        raise ValueError(f'{name} must be finite real numeric values.')
    return np.asarray(array, dtype=np.float64)


def normalize(scans):
    scans = numeric(scans, 'Spectra')
    if scans.ndim != 2 or np.any(scans < 0):
        raise ValueError('Spectra must be a nonnegative matrix.')
    totals = scans.sum(axis=1, keepdims=True)
    if not np.isfinite(totals).all() or np.any(totals <= 0):
        raise ValueError('Spectral row sums must be positive and finite.')
    return scans/totals


@dataclass(frozen=True)
class Reference:
    composition: np.ndarray
    spectra: np.ndarray
    axis: np.ndarray
    metadata: dict


def validate_reference(arrays, *, expected_shape=(921, 89)):
    """Pure shape validator also used for fabricated fixtures; no target argument."""
    if set(arrays) != set(SOURCE_KEYS):
        raise ValueError('Reference decoder allowlist differs.')
    x = numeric(arrays['x2'], 'Composition')
    spectra = numeric(arrays['x1'], 'Reference spectra')
    q = numeric(arrays['q'], 'Spectral axis')
    columns = np.asarray(arrays['x2_columns'])
    n, channels = expected_shape
    if (x.shape != (n, 3) or spectra.shape != (n, channels) or q.shape != (channels,)
            or columns.dtype.kind not in 'US' or columns.tolist() != ['Fe', 'Co', 'Ni']):
        raise ValueError('Reference composition/spectral schema differs.')
    if (np.any(x < 0) or not np.allclose(x.sum(axis=1), 1., rtol=0, atol=1e-10)
            or len(np.unique(x, axis=0)) != n or not np.all(np.diff(q) > 0)):
        raise ValueError('Reference geometry or spectral axis invalid.')
    spectra = normalize(spectra)
    return Reference(x.copy(), spectra, q.copy(), {
        'reference_pool': 'FeCoNi_921_shared_pool',
        'decoded_arrays': list(SOURCE_KEYS), 'measured_targets_decoded': False,
        'spectra_preprocessing': 'Per-row positive sum normalization',
        'spectral_axis_units': 'Not stated in source NPZ',
        'independent_physical_validation_libraries': 0,
    })


def _load_checked(path, expected_sha256, expected_shape):
    """Private dimension override is for fabricated tests only."""
    raw = Path(path).read_bytes()
    actual = sha256(raw).hexdigest()
    if actual != expected_sha256:
        raise ValueError('Source checksum differs; no NPZ arrays were opened.')
    with np.load(BytesIO(raw), allow_pickle=False) as archive:
        if not set(SOURCE_KEYS) <= set(archive.files):
            raise ValueError('Pinned source lacks required geometry/spectral arrays.')
        # Deliberately never fetch y, even for schema/provenance validation.
        arrays = {key: archive[key] for key in SOURCE_KEYS}
    ref = validate_reference(arrays, expected_shape=expected_shape)
    return Reference(ref.composition, ref.spectra, ref.axis,
                     ref.metadata | {'source_sha256': actual, 'source_bytes': len(raw)})


def load_reference(path):
    return _load_checked(path, SOURCE_SHA256, (921, 89))


def fit_calibration(reference, settings=DEFAULT_SETTINGS):
    n = len(reference.composition)
    ids = stream(settings['split_seed'], 'calibration-split').permutation(n)
    cut = int(np.floor(n*settings['calibration_fraction']))
    calibration = np.sort(ids[:cut]); holdout = np.sort(ids[cut:])
    if len(calibration) < 9 or len(holdout) < 6:
        raise ValueError('Too few calibration/holdout rows; no redraw permitted.')
    spectra = reference.spectra[calibration]
    origin = spectra.mean(axis=0)
    _, singular, basis = np.linalg.svd(spectra-origin, full_matrices=False)
    component_indices = np.asarray(settings['structural_component_indices'], dtype=int)
    if (component_indices.tolist() != [2, 3, 4, 5] or len(singular) < 6
            or singular[5] <= 1e-12*max(1., singular[0])):
        raise ValueError('Reference lacks six nondegenerate spectral components; no redraw.')
    # SVD signs are canonicalized for cross-platform reproducibility.
    for row in basis:
        if row[np.argmax(np.abs(row))] < 0:
            row *= -1
    scores = (spectra-origin)@basis.T
    score_scale = np.maximum(scores.std(axis=0), 1e-12)
    donors_x = reference.composition[calibration]
    d2 = np.sum((donors_x[:, None]-donors_x[None, :])**2, axis=2)
    neighbors = int(settings['donor_neighbors'])
    if neighbors < 2 or neighbors >= len(calibration):
        raise ValueError('Invalid neighborhood count.')
    # Exclude each calibration row itself when calibrating a neighborhood scale.
    np.fill_diagonal(d2, np.inf)
    bandwidth = max(float(np.median(np.sqrt(np.partition(d2, neighbors-1, axis=1)[:, neighbors-1]))), 1e-6)
    return {'calibration_row_ids': calibration, 'holdout_row_ids': holdout,
            'origin': origin, 'basis': basis, 'score_scale': score_scale,
            'singular_values': singular, 'donor_bandwidth': bandwidth}


def standardize_truth(values):
    values = numeric(values, 'Synthetic component')
    center = float(values.mean()); scale = float(values.std())
    if scale <= 1e-12:
        raise ValueError('Degenerate registered synthetic component; no redraw.')
    return (values-center)/scale, center, scale


def smooth_field(x, seed, name, feature_count, lengthscale):
    rng = stream(seed, name)
    frequencies = rng.normal(size=(x.shape[1], feature_count))/lengthscale
    phases = rng.uniform(0, 2*np.pi, size=feature_count)
    weights = rng.normal(size=feature_count)*np.sqrt(2/feature_count)
    field = np.cos(x@frequencies+phases)@weights
    return field, frequencies, phases, weights


def generate_base(reference, calibration, seed, settings=DEFAULT_SETTINGS):
    x = reference.composition
    cal_ids = calibration['calibration_row_ids']
    donor_x = x[cal_ids]
    d2 = np.sum((x[:, None]-donor_x[None, :])**2, axis=2)
    count = int(settings['donor_neighbors'])
    nearest = np.argsort(d2, axis=1, kind='stable')[:, :count]
    probability = np.exp(-d2[np.arange(len(x))[:, None], nearest]/(2*calibration['donor_bandwidth']**2))
    probability /= probability.sum(axis=1, keepdims=True)
    rng = stream(seed, 'spectral-donors')
    selected = np.array([rng.choice(nearest[i], size=2, replace=False, p=probability[i]) for i in range(len(x))])
    donor_ids = cal_ids[selected]
    weight = settings['dominant_donor_weight']
    unshifted = weight*reference.spectra[donor_ids[:, 0]]+(1-weight)*reference.spectra[donor_ids[:, 1]]
    shifts_bins = stream(seed, 'spectral-shift').uniform(-settings['max_shift_bins'], settings['max_shift_bins'], size=len(x))
    axis = reference.axis
    mean_bin = float(np.mean(np.diff(axis)))
    clean = np.array([np.interp(axis-shift*mean_bin, axis, row, left=row[0], right=row[-1])
                      for row, shift in zip(unshifted, shifts_bins)])
    clean = normalize(clean)
    z = ((clean-calibration['origin'])@calibration['basis'][2:6].T)/calibration['score_scale'][2:6]
    structural_raw = np.sin(z[:, 0])+.5*np.tanh(z[:, 1]*z[:, 2])+.5*np.tanh(z[:, 3])
    structural, structural_center, structural_scale = standardize_truth(structural_raw)
    leading_z = ((clean-calibration['origin'])@calibration['basis'][:2].T)/calibration['score_scale'][:2]
    leading_raw = (np.sin(leading_z[:, 0])+.5*np.tanh(leading_z[:, 1]*leading_z[:, 0])
                   +.5*np.tanh(leading_z[:, 1]))
    leading, leading_center, leading_scale = standardize_truth(leading_raw)
    composition_raw, cf, cp, cw = smooth_field(x, seed, 'composition-target', settings['composition_rff_features'], settings['composition_lengthscale'])
    hidden_raw, hf, hp, hw = smooth_field(x, seed, 'hidden-target', settings['hidden_rff_features'], settings['hidden_lengthscale'])
    composition, composition_center, composition_scale = standardize_truth(composition_raw)
    hidden, hidden_center, hidden_scale = standardize_truth(hidden_raw)
    nuisance_ids = stream(seed, 'nuisance-donor').choice(cal_ids, size=len(x), replace=True)
    spectral_noise_draw = stream(seed, 'spectral-noise').normal(size=clean.shape)
    target_noise_draw = stream(seed, 'target-noise').normal(size=len(x))
    anchor = composition+structural+settings['hidden_target_coefficient']*hidden
    return {
        'clean_spectra': clean, 'unshifted_spectra': unshifted,
        'donor_row_ids': donor_ids, 'donor_weights': np.array([weight, 1-weight]),
        'spectral_shifts_bins': shifts_bins, 'structural_coordinates': z,
        'structural_signal': structural, 'composition_signal': composition,
        'leading_structural_signal': leading, 'leading_structural_coordinates': leading_z,
        'hidden_signal': hidden, 'nuisance_donor_row_ids': nuisance_ids,
        'nuisance_templates': reference.spectra[nuisance_ids],
        'spectral_noise_draw': spectral_noise_draw, 'target_noise_draw': target_noise_draw,
        'anchor_target_std': np.array(anchor.std()),
        'component_centers': np.array([structural_center, composition_center, hidden_center]),
        'component_scales': np.array([structural_scale, composition_scale, hidden_scale]),
        'leading_component_center_scale': np.array([leading_center, leading_scale]),
        'composition_frequencies': cf, 'composition_phases': cp, 'composition_weights': cw,
        'hidden_frequencies': hf, 'hidden_phases': hp, 'hidden_weights': hw,
    }


def materialize_condition(base, name, settings=DEFAULT_SETTINGS):
    if name not in CONDITIONS:
        raise ValueError('Unregistered condition.')
    parameters = CONDITIONS[name]
    eta = parameters['nuisance_fraction']
    shape = (1-eta)*base['clean_spectra']+eta*base['nuisance_templates']
    # Heteroscedastic synthetic sensitivity perturbation, NOT inferred shot noise.
    amplitude = np.sqrt(shape/shape.shape[1])
    perturbed = shape+parameters['spectral_noise']*amplitude*base['spectral_noise_draw']
    observed_spectra = normalize(np.maximum(perturbed, 0.))
    structural_signal = base['leading_structural_signal'] if name == 'leading_signal' else base['structural_signal']
    y_true = (base['composition_signal']+parameters['alpha']*structural_signal
              +settings['hidden_target_coefficient']*base['hidden_signal'])
    noise = parameters['target_noise']*float(base['anchor_target_std'])*base['target_noise_draw']
    return {'xrd_observed': observed_spectra, 'y_observed': y_true+noise,
            'y_true': y_true, 'target_noise_realization': noise,
            'pre_noise_spectra': shape,
            'spectral_clipped_fraction': np.array(np.mean(perturbed < 0.))}


def spectral_summary(scans, axis):
    scans = normalize(scans)
    centered = scans-scans.mean(axis=0)
    singular = np.linalg.svd(centered, compute_uv=False)
    energy = singular**2
    total = float(energy.sum())
    if total <= 0:
        raise ValueError('Degenerate diagnostic spectra.')
    fraction = energy/total
    cumulative = np.cumsum(fraction)
    positive = fraction[fraction > 0]
    entropy = -np.sum(scans*np.log(np.maximum(scans, 1e-300)), axis=1)
    center = scans@axis
    distance_squared = np.maximum(np.sum(scans**2, axis=1)[:, None]+np.sum(scans**2, axis=1)[None, :]-2*scans@scans.T, 0.)
    pairwise = np.sqrt(distance_squared[np.triu_indices(len(scans), k=1)])
    return {
        'rows': len(scans), 'channels': scans.shape[1],
        'centered_rank_relative_1e_10': int(np.count_nonzero(singular > singular[0]*1e-10)),
        'pc2_energy_fraction': float(cumulative[min(1, len(cumulative)-1)]),
        'pc6_energy_fraction': float(cumulative[min(5, len(cumulative)-1)]),
        'singular_energy_fractions': fraction.tolist(),
        'singular_energy_cumulative': cumulative.tolist(),
        'components_for_90pct_energy': int(np.searchsorted(cumulative, .9)+1),
        'components_for_99pct_energy': int(np.searchsorted(cumulative, .99)+1),
        'spectral_effective_rank': float(np.exp(-np.sum(positive*np.log(positive)))),
        'mean_row_entropy': float(entropy.mean()),
        'mean_row_maximum': float(scans.max(axis=1).mean()),
        'mean_absolute_channel_difference': float(np.abs(np.diff(scans, axis=1)).mean()),
        'mean_spectral_centroid': float(center.mean()),
        'std_spectral_centroid': float(center.std()),
        'mean_row_l2_norm': float(np.linalg.norm(scans, axis=1).mean()),
        'pairwise_spectral_l2_quantiles_10_50_90': np.quantile(pairwise, [.1, .5, .9]).tolist(),
    }


def small_initial_energy(scans, diagnostic_seed=39011, draws=32):
    if len(scans) < 6:
        raise ValueError('Need at least six diagnostic rows.')
    rng = stream(diagnostic_seed, 'six-initial-pca')
    values = []
    for _ in range(draws):
        rows = scans[rng.choice(len(scans), 6, replace=False)]
        singular = np.linalg.svd(rows-rows.mean(axis=0), compute_uv=False)
        energy = singular**2
        values.append(float(energy[:2].sum()/energy.sum()))
    return {'draws': draws, 'initial_count': 6, 'seed': diagnostic_seed,
            'mean': float(np.mean(values)), 'minimum': float(np.min(values)),
            'maximum': float(np.max(values)), 'values': values,
            'scope': 'Within-six-row descriptive retained energy, not predictive usefulness'}


def composition_neighbor_roughness(x, scans):
    d2 = np.sum((x[:, None]-x[None, :])**2, axis=2)
    np.fill_diagonal(d2, np.inf)
    neighbor = np.argmin(d2, axis=1)
    return float(np.mean(np.linalg.norm(scans-scans[neighbor], axis=1)))


def composition_neighbor_roughness_median(x, scans):
    d2 = np.sum((x[:, None]-x[None, :])**2, axis=2)
    np.fill_diagonal(d2, np.inf)
    neighbor = np.argmin(d2, axis=1)
    return float(np.median(np.linalg.norm(scans-scans[neighbor], axis=1)))


def morphology_diagnostics(reference, calibration, spectra):
    ids = calibration['holdout_row_ids']
    measured = reference.spectra[ids]
    synthetic = normalize(spectra[ids])
    real_summary = spectral_summary(measured, reference.axis)
    syn_summary = spectral_summary(synthetic, reference.axis)
    def retained_calibration_energy(rows, count):
        centered = rows-rows.mean(axis=0)
        return float(np.sum((centered@calibration['basis'][:count].T)**2)/np.sum(centered**2))
    for rows, summary in [(measured, real_summary), (synthetic, syn_summary)]:
        summary['calibration_basis_pc2_retained_energy'] = retained_calibration_energy(rows, 2)
        summary['calibration_basis_pc6_retained_energy'] = retained_calibration_energy(rows, 6)
    x = reference.composition[ids]
    real_summary['composition_neighbor_l2_roughness'] = composition_neighbor_roughness(x, measured)
    syn_summary['composition_neighbor_l2_roughness'] = composition_neighbor_roughness(x, synthetic)
    real_summary['composition_neighbor_median_l2_roughness'] = composition_neighbor_roughness_median(x, measured)
    syn_summary['composition_neighbor_median_l2_roughness'] = composition_neighbor_roughness_median(x, synthetic)
    # Descriptive distances only; rows share one archive geometry and are dependent.
    nearest = np.sqrt(np.maximum(np.sum(synthetic**2, axis=1)[:, None]
                      +np.sum(measured**2, axis=1)[None, :]-2*synthetic@measured.T, 0.)).min(axis=1)
    effective_ratio = syn_summary['spectral_effective_rank']/real_summary['spectral_effective_rank']
    real_roughness = real_summary['composition_neighbor_median_l2_roughness']
    roughness_ratio = (syn_summary['composition_neighbor_median_l2_roughness']/real_roughness
                       if real_roughness > 0 else None)
    gates = {
        'pc2_energy_absolute_difference_at_most_0_10': abs(syn_summary['pc2_energy_fraction']-real_summary['pc2_energy_fraction']) <= .10,
        'effective_rank_ratio_in_0_5_to_2': .5 <= effective_ratio <= 2.,
        'median_local_roughness_ratio_in_0_5_to_2': roughness_ratio is not None and .5 <= roughness_ratio <= 2.,
    }
    return {
        'reference_holdout': real_summary, 'synthetic_same_geometry_rows': syn_summary,
        'absolute_metric_differences': {key: float(syn_summary[key]-real_summary[key]) for key in (
            'pc2_energy_fraction', 'pc6_energy_fraction', 'spectral_effective_rank',
            'mean_row_entropy', 'mean_row_maximum', 'mean_absolute_channel_difference',
            'mean_spectral_centroid', 'std_spectral_centroid', 'mean_row_l2_norm',
            'composition_neighbor_l2_roughness')},
        'mean_nearest_heldout_spectral_l2': float(nearest.mean()),
        'engineering_morphology_gates': gates, 'all_engineering_morphology_gates_pass': all(gates.values()),
        'effective_rank_ratio': effective_ratio, 'median_local_roughness_ratio': roughness_ratio,
        'reference_initial_six_pc2_energy': small_initial_energy(measured),
        'synthetic_initial_six_pc2_energy': small_initial_energy(synthetic),
        'status': 'Descriptive holdout morphology checks; no tuning/redraw or physical-realism acceptance claim',
    }


class AssayStore:
    """Evaluator-owned observed arrays; callers request committed row subsets.

    This is a future integration helper, not an in-process security sandbox.
    A policy must receive query results, never the store or source NPZ path.
    """
    def __init__(self, path):
        with np.load(path, allow_pickle=False) as archive:
            if set(archive.files) != {'xrd_observed', 'y_observed'}:
                raise ValueError('Assay-store schema differs.')
            self._spectra = normalize(archive['xrd_observed'])
            self._target = numeric(archive['y_observed'], 'Observed synthetic target')
        if self._target.shape != (len(self._spectra),):
            raise ValueError('Assay arrays are not aligned.')

    def observe(self, indices, mode='paired'):
        ids = np.asarray(indices)
        if (ids.ndim != 1 or ids.dtype.kind not in 'iu' or np.any(ids < 0)
                or np.any(ids >= len(self._target)) or len(np.unique(ids)) != len(ids)):
            raise ValueError('Assay requests require unique valid integer row indices.')
        if mode == 'paired':
            return {'indices': ids.copy(), 'xrd': self._spectra[ids].copy(), 'y': self._target[ids].copy()}
        if mode == 'xrd':
            return {'indices': ids.copy(), 'xrd': self._spectra[ids].copy()}
        if mode == 'property':
            return {'indices': ids.copy(), 'y': self._target[ids].copy()}
        raise ValueError('Unknown assay mode.')
