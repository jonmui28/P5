"""Build a single reviewed semisynthetic dataset bundle; no BO or network access."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import sys
from time import perf_counter

import numpy as np
from threadpoolctl import threadpool_limits

import generator as gen


CONFIG_SCHEMA = 'p5_realistic_synthetic_build_v1'
SEEDS = [61001, 61002, 61003]
PUBLIC_KEYS = ('composition', 'spectral_axis', 'row_ids', 'calibration_row_ids', 'holdout_row_ids')


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def validate_config(config):
    required = {'schema_version', 'source_path', 'source_sha256', 'settings', 'seeds', 'conditions', 'implementation_sha256'}
    if set(config) != required:
        raise ValueError('Build config fields differ from the reviewed schema.')
    if (config['schema_version'] != CONFIG_SCHEMA or config['source_sha256'] != gen.SOURCE_SHA256
            or config['settings'] != gen.DEFAULT_SETTINGS or config['seeds'] != SEEDS
            or config['conditions'] != list(gen.CONDITIONS)):
        raise ValueError('Build settings differ from the registered finite dataset build.')
    if set(config['implementation_sha256']) != {'generator.py', 'worker.py'}:
        raise ValueError('Implementation pins must name exactly generator.py and worker.py.')
    for filename, expected in config['implementation_sha256'].items():
        if gen.digest(Path(__file__).parent/filename) != expected:
            raise ValueError('Pinned implementation changed before any scientific work.')


def reference_calibration_diagnostic(reference, calibration):
    cal = calibration['calibration_row_ids']; holdout = calibration['holdout_row_ids']
    return {
        'calibration': gen.spectral_summary(reference.spectra[cal], reference.axis),
        'holdout': gen.spectral_summary(reference.spectra[holdout], reference.axis),
        'scope': 'Same-pool morphology split, not independent physical validation',
    }


def export_build(reference, output, seeds, settings, config_fingerprint, implementation_pins):
    """Evaluator build core; dimensions/seeds overrides only for fabricated tests."""
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    calibration = gen.fit_calibration(reference, settings)
    n = len(reference.composition)
    public = {
        'composition': reference.composition, 'spectral_axis': reference.axis,
        'row_ids': np.arange(n, dtype=np.int64),
        'calibration_row_ids': calibration['calibration_row_ids'],
        'holdout_row_ids': calibration['holdout_row_ids'],
    }
    np.savez_compressed(output/'candidates.npz', **public)
    evaluator_dir = output/'evaluator_only'
    evaluator_dir.mkdir()
    np.savez_compressed(evaluator_dir/'calibration.npz', **calibration)
    diagnostics = {'reference_calibration_vs_holdout': reference_calibration_diagnostic(reference, calibration),
                   'libraries': {}, 'structural_checks': {}}
    cal_ids = calibration['calibration_row_ids']; hold_ids = calibration['holdout_row_ids']
    split_checks = {
        'split_disjoint': len(np.intersect1d(cal_ids, hold_ids)) == 0,
        'split_complete': np.array_equal(np.sort(np.concatenate([cal_ids, hold_ids])), np.arange(n)),
    }
    diagnostics['global_structural_checks'] = split_checks
    for seed in seeds:
        library_dir = output/f'seed-{seed}'
        library_dir.mkdir()
        base = gen.generate_base(reference, calibration, seed, settings)
        np.savez_compressed(evaluator_dir/f'seed-{seed}-latent.npz', **base)
        conditions = {}
        materialized = {}
        for name in gen.CONDITIONS:
            values = gen.materialize_condition(base, name, settings)
            materialized[name] = values
            condition_dir = library_dir/name
            condition_dir.mkdir()
            np.savez_compressed(condition_dir/'assay_store.npz',
                                xrd_observed=values['xrd_observed'], y_observed=values['y_observed'])
            np.savez_compressed(evaluator_dir/f'seed-{seed}-{name}-truth.npz',
                                y_true=values['y_true'], target_noise_realization=values['target_noise_realization'],
                                pre_noise_spectra=values['pre_noise_spectra'])
            morphology = gen.morphology_diagnostics(reference, calibration, values['xrd_observed'])
            conditions[name] = {'parameters': gen.CONDITIONS[name], 'morphology': morphology,
                'spectral_clipped_bin_fraction': float(values['spectral_clipped_fraction']),
                'target_summary': {
                    'true_mean': float(values['y_true'].mean()), 'true_std': float(values['y_true'].std()),
                    'observed_mean': float(values['y_observed'].mean()), 'observed_std': float(values['y_observed'].std()),
                    'realized_noise_rmse': float(np.sqrt(np.mean(values['target_noise_realization']**2))),
                }}
        clean = materialized['clean']
        checks = {
            'only_calibration_spectral_donors': bool(np.isin(base['donor_row_ids'], calibration['calibration_row_ids']).all()),
            'only_calibration_nuisance_donors': bool(np.isin(base['nuisance_donor_row_ids'], calibration['calibration_row_ids']).all()),
            'unshifted_clean_centered_rank_exceeds_two': gen.spectral_summary(base['unshifted_spectra'], reference.axis)['centered_rank_relative_1e_10'] > 2,
            'unshifted_residual_energy_beyond_two_exceeds_1e_8': 1-gen.spectral_summary(base['unshifted_spectra'], reference.axis)['pc2_energy_fraction'] > 1e-8,
            'no_added_noise_clean_rank_exceeds_two': gen.spectral_summary(base['clean_spectra'], reference.axis)['centered_rank_relative_1e_10'] > 2,
            'clean_nuisance_noisy_same_target_truth': bool(all(np.array_equal(clean['y_true'], materialized[name]['y_true']) for name in ['nuisance', 'noisy'])),
            'noisy_weak_no_direct_same_observed_spectra': bool(all(np.array_equal(materialized['noisy']['xrd_observed'], materialized[name]['xrd_observed']) for name in ['weak', 'no_direct_spectral_term'])),
            'leading_control_same_clean_observed_spectra': bool(np.array_equal(clean['xrd_observed'], materialized['leading_signal']['xrd_observed'])),
            'noisy_weak_no_direct_same_target_noise': bool(all(np.array_equal(materialized['noisy']['target_noise_realization'], materialized[name]['target_noise_realization']) for name in ['weak', 'no_direct_spectral_term'])),
            'noise_free_target_matches_truth': bool(np.array_equal(clean['y_observed'], clean['y_true'])),
            'positive_spectral_row_sums': bool(all(np.all(v['xrd_observed'].sum(axis=1) > 0) for v in materialized.values())),
            'finite_nonnegative_observed_spectra': bool(all(np.isfinite(v['xrd_observed']).all() and np.all(v['xrd_observed'] >= 0.) for v in materialized.values())),
            'observed_spectral_rows_normalized': bool(all(np.allclose(v['xrd_observed'].sum(axis=1), 1., rtol=0., atol=1e-12) for v in materialized.values())),
            'finite_nondegenerate_true_and_observed_targets': bool(all(np.isfinite(v[key]).all() and np.ptp(v[key]) > 1e-12 for v in materialized.values() for key in ['y_true', 'y_observed'])),
        }
        donor_counts = np.bincount(base['donor_row_ids'].ravel(), minlength=n)[cal_ids]
        diagnostics['libraries'][str(seed)] = {'seed': seed, 'conditions': conditions,
            'component_correlation_labels': ['structural', 'composition', 'hidden', 'leading_structural'],
            'component_correlation_matrix': np.corrcoef(np.array([base['structural_signal'], base['composition_signal'], base['hidden_signal'], base['leading_structural_signal']])).tolist(),
            'donor_usage': {'unique_dominant_donors': int(len(np.unique(base['donor_row_ids'][:, 0]))),
                'unique_all_donors': int(len(np.unique(base['donor_row_ids']))),
                'calibration_donor_count': len(calibration['calibration_row_ids']),
                'dominant_self_donation_count': int(np.sum(base['donor_row_ids'][:, 0] == np.arange(n))),
                'either_self_donation_count': int(np.any(base['donor_row_ids'] == np.arange(n)[:, None], axis=1).sum()),
                'donation_counts_by_calibration_row': donor_counts.tolist(),
                'donation_count_quantiles_0_25_50_75_100': np.quantile(donor_counts, [0., .25, .5, .75, 1.]).tolist(),
                'unique_clean_generated_rows': int(len(np.unique(base['clean_spectra'], axis=0))),
                'exact_clean_matches_to_source_rows': int(sum(np.any(np.all(reference.spectra == row, axis=1)) for row in base['clean_spectra']))},
            'unshifted_clean_spectra': gen.spectral_summary(base['unshifted_spectra'], reference.axis),
            'clean_spectra': gen.spectral_summary(base['clean_spectra'], reference.axis),
            'structural_checks': checks}
        diagnostics['structural_checks'][str(seed)] = checks
        if not all(checks.values()) or not all(split_checks.values()):
            diagnostics['all_structural_checks_pass'] = False
            diagnostics['failure'] = 'Dataset structural validation failed; partial artifacts retained, no redraw/retry'
            write_json(output/'failure_diagnostics.json', diagnostics)
            raise ValueError('Dataset structural validation failed; no redraw or automatic retry.')
    diagnostics['all_structural_checks_pass'] = all(split_checks.values()) and all(all(v.values()) for v in diagnostics['structural_checks'].values())
    write_json(output/'diagnostics.json', diagnostics)
    artifacts = {}
    for path in sorted(output.rglob('*')):
        if not path.is_file():
            continue
        relative = path.relative_to(output).as_posix()
        item = {'sha256': gen.digest(path), 'bytes': path.stat().st_size}
        if path.suffix == '.npz':
            with np.load(path, allow_pickle=False) as archive:
                item['arrays'] = {key: {'shape': list(archive[key].shape), 'dtype': str(archive[key].dtype)} for key in archive.files}
        artifacts[relative] = item
    metadata = {
        'schema_version': gen.SCHEMA_VERSION, 'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'config_sha256': config_fingerprint, 'implementation_sha256': implementation_pins,
        'source': reference.metadata, 'seeds': list(seeds), 'conditions': gen.CONDITIONS,
        'settings': settings, 'candidate_count': n, 'spectral_channels': len(reference.axis),
        'synthetic_libraries': len(seeds), 'condition_count': len(gen.CONDITIONS),
        'archive_measured_targets_used': False, 'new_physical_measurements': 0,
        'new_independent_physical_libraries': 0, 'bo_trajectories': 0,
        'target_units': 'dimensionless synthetic units, not coercivity or mT',
        'target_definition': 'c + alpha*s + .5*h; s uses standardized clean-generated spectral PCs3–6; leading_signal uses PCs1–2; each field standardized once across clean synthetic candidate pool',
        'no_direct_spectral_term_limit': 'alpha=0 removes direct spectral target term; spectra and property may remain associated through composition. This is not a randomized independence null.',
        'leading_signal_limit': 'Target-map control uses two leading coordinates versus four nonleading coordinates; it is not an isolated component-placement intervention.',
        'noise_semantics': 'Registered synthetic heteroscedastic sensitivity perturbations; measurement noise and instrument count scale were not estimated from unreplicated archives.',
        'spectral_noise_formula': 'max(0, shape + sigma*sqrt(shape/channels)*standard_normal), then row-sum normalize',
        'source_dependence': 'Calibration donor spectra contain unknown original measurement variation; generated libraries reuse one source pool and are not independent experimental replication.',
        'morphology_gates': 'Descriptive engineering similarity flags only; failures preserved without redraw or tuning. No BO-performance-based validation.',
        'policy_interface': {'public_file': 'candidates.npz', 'public_keys': list(PUBLIC_KEYS),
            'evaluator_assay_store': 'seed-*/condition/assay_store.npz',
            'evaluator_truth_directory': 'evaluator_only',
            'restriction': 'Future policies receive public candidates plus requested observations only. Do not give policies assay-store paths, full observed arrays, latent files, calibration basis or source archives.'},
        'artifacts': artifacts,
    }
    write_json(output/'artifact_manifest.json', metadata)
    return metadata


def run(config_path, output):
    begin = perf_counter()
    config_path = Path(config_path).resolve()
    config = json.loads(config_path.read_text(encoding='utf-8'))
    validate_config(config)
    source = Path(config['source_path'])
    if not source.is_absolute():
        source = config_path.parent/source
    reference = gen.load_reference(source)
    with threadpool_limits(limits=1):
        result = export_build(reference, output, config['seeds'], config['settings'],
                              gen.digest(config_path), config['implementation_sha256'])
    peak_rss = None
    try:
        import resource
        peak_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    except ImportError:
        pass
    environment = {'python': sys.version, 'numpy': np.__version__, 'platform': platform.platform(),
                   'hostname': platform.node(), 'pid': os.getpid(),
                   'elapsed_seconds': perf_counter()-begin, 'peak_rss_native': peak_rss,
                   'peak_rss_native_units': 'KiB on Linux; bytes on macOS',
                   'artifact_manifest_sha256': gen.digest(Path(output)/'artifact_manifest.json')}
    write_json(Path(output)/'execution_environment.json', environment)
    return result, environment


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    _, environment = run(args.config, args.output)
    print(json.dumps(environment, allow_nan=False))
