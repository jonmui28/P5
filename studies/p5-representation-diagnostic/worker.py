"""Globally sealed one-step observed-spectrum representation diagnostic.

One reviewed worker call; no BO trajectories, adaptive history or missing-XRD
forecasting. Full held-out property vectors remain evaluator-only.
"""
import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import platform
import sys
from time import perf_counter

import numpy as np
from scipy.special import ndtr
from scipy.stats import spearmanr
from threadpoolctl import threadpool_limits

import predictor as pred


SCHEMA = 'p5_representation_diagnostic_v1'
SOURCE_SHA = '868eb94a5e7a55be736e30076217c8b0d06a455068a95c2233860d9a8131cf16'
SCHEDULE_SHA = '32058d7922c1feef843d1e71df6ffad8b9f81e97a46fe120cedf067af41a667f'
SEEDS = [61001, 61002, 61003]
TRAINING_COUNTS = [6, 10]
GATE = {'training_count': 10, 'normalized_selection_gap_delta_at_most': -.01,
        'mean_realized_improvement_gain_strictly_above': 0., 'clean_seed_direction_minimum': 2,
        'automatic_bo_escalation': False}


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def array_digest(values):
    values = np.ascontiguousarray(values)
    prefix = json.dumps({'shape': list(values.shape), 'dtype': str(values.dtype)}, sort_keys=True).encode()
    return sha256(prefix+values.tobytes()).hexdigest()


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf-8')


@dataclass
class Dataset:
    identifier: str
    composition: np.ndarray
    spectra: np.ndarray
    target: np.ndarray
    axis: np.ndarray
    units: str
    condition: str
    seed: object


def validate_config(config):
    required = {'schema_version', 'inputs_sha256', 'schedule_path', 'training_counts',
                'models', 'grid', 'decision_gate', 'implementation_sha256'}
    if set(config) != required:
        raise ValueError('Diagnostic config schema differs.')
    if (config['schema_version'] != SCHEMA or config['training_counts'] != TRAINING_COUNTS
            or config['models'] != list(pred.MODELS) or config['grid'] != pred.GRID
            or config['decision_gate'] != GATE
            or config['schedule_path'] != 'data/e52_geometry_and_pairing_plan.json'):
        raise ValueError('Diagnostic settings differ from the reviewed finite scope.')
    if set(config['implementation_sha256']) != {'predictor.py', 'worker.py'}:
        raise ValueError('Unexpected implementation pin set.')
    for name, expected in config['implementation_sha256'].items():
        if digest(Path(__file__).parent/name) != expected:
            raise ValueError('Implementation pin changed before scientific work.')
    expected_inputs = {'data/candidates.npz', 'data/artifact_manifest.json',
                       'data/FeCoNi_coercivity_921.npz', config['schedule_path']}
    expected_inputs.update(f'data/seed-{seed}/{condition}/assay_store.npz'
                           for seed in SEEDS for condition in ['clean', 'leading_signal'])
    if set(config['inputs_sha256']) != expected_inputs:
        raise ValueError('Unexpected numeric input or schedule scope.')
    if (config['inputs_sha256']['data/FeCoNi_coercivity_921.npz'] != SOURCE_SHA
            or config['inputs_sha256'][config['schedule_path']] != SCHEDULE_SHA):
        raise ValueError('Historical measured source or schedule pin differs.')


def validate_dataset(dataset, expected_shape):
    n, channels = expected_shape
    x = pred.numeric(dataset.composition, 'Composition')
    y = pred.numeric(dataset.target, 'Evaluator property')
    spectra = pred.normalize_spectra(dataset.spectra)
    axis = pred.numeric(dataset.axis, 'Spectral axis')
    if (x.shape != (n, 3) or y.shape != (n,) or spectra.shape != (n, channels)
            or axis.shape != (channels,) or not np.all(np.diff(axis) > 0)
            or np.any(x < 0) or not np.allclose(x.sum(axis=1), 1., rtol=0, atol=1e-10)
            or len(np.unique(x, axis=0)) != n):
        raise ValueError('Dataset alignment, geometry or units schema differs.')
    return Dataset(dataset.identifier, x, spectra, y, axis, dataset.units, dataset.condition, dataset.seed)


def load_inputs(root, config):
    """Verify EVERY registered input byte pin before decoding any numeric file."""
    root = Path(root)
    for relative, expected in config['inputs_sha256'].items():
        if digest(root/relative) != expected:
            raise ValueError('Input checksum differs before any NPZ decode: '+relative)
    manifest = json.loads((root/'data/artifact_manifest.json').read_text())
    for relative, expected in config['inputs_sha256'].items():
        if relative in ['data/artifact_manifest.json', 'data/FeCoNi_coercivity_921.npz', config['schedule_path']]:
            continue
        if manifest['artifacts'][relative.removeprefix('data/')]['sha256'] != expected:
            raise ValueError('Synthetic dataset manifest/input binding differs.')
    with np.load(root/'data/candidates.npz', allow_pickle=False) as archive:
        if set(archive.files) != {'composition', 'spectral_axis', 'row_ids', 'calibration_row_ids', 'holdout_row_ids'}:
            raise ValueError('Synthetic public geometry schema differs.')
        x = archive['composition']; axis = archive['spectral_axis']; ids = archive['row_ids']
    if not np.array_equal(ids, np.arange(921)):
        raise ValueError('Synthetic candidate row identities differ.')
    datasets = []
    for seed in SEEDS:
        for condition in ['clean', 'leading_signal']:
            path = root/f'data/seed-{seed}/{condition}/assay_store.npz'
            with np.load(path, allow_pickle=False) as archive:
                if set(archive.files) != {'xrd_observed', 'y_observed'}:
                    raise ValueError('Synthetic assay-store schema differs.')
                spectra = archive['xrd_observed']; y = archive['y_observed']
            datasets.append(validate_dataset(Dataset(f'synthetic-{seed}-{condition}', x, spectra, y, axis,
                'dimensionless synthetic units', condition, seed), (921, 89)))
    with np.load(root/'data/FeCoNi_coercivity_921.npz', allow_pickle=False) as archive:
        if (str(archive['y_name'].item()) != 'Coercivity' or str(archive['y_units'].item()) != 'mT'
                or archive['x2_columns'].tolist() != ['Fe', 'Co', 'Ni']):
            raise ValueError('Measured target units or composition column order differ.')
        datasets.append(validate_dataset(Dataset('measured-feco-coercivity', archive['x2'], archive['x1'],
            archive['y'], archive['q'], 'mT', 'measured', None), (921, 89)))
    if not all(np.array_equal(data.composition, datasets[0].composition) and np.array_equal(data.axis, datasets[0].axis) for data in datasets):
        raise ValueError('Synthetic/measured candidate geometry or spectral axis differs.')
    schedule = json.loads((root/config['schedule_path']).read_text())
    if schedule['archive_metadata']['source_sha256'] != SOURCE_SHA:
        raise ValueError('Case-schedule source binding differs.')
    return datasets, schedule


def extend_schedule(x, schedule, final_count=10):
    initial = schedule['initial_by_start']
    anchors = schedule['anchors']
    if len(initial) != len(anchors) or len(set(anchors)) != len(anchors):
        raise ValueError('Case schedule anchors differ.')
    distance = np.sum((x[:, None]-x[None, :])**2, axis=2)
    result = []
    for anchor, first in zip(anchors, initial):
        chosen = list(map(int, first))
        if (len(chosen) != 6 or chosen[0] != anchor or len(set(chosen)) != 6
                or min(chosen) < 0 or max(chosen) >= len(x)):
            raise ValueError('Initial six-row schedule invalid.')
        while len(chosen) < final_count:
            available = np.array(sorted(set(range(len(x)))-set(chosen)), dtype=int)
            nearest = distance[np.ix_(available, chosen)].min(axis=1)
            chosen.append(int(available[np.argmax(nearest)]))
        result.append(chosen)
    return result


def compact_metadata(metadata):
    result = dict(metadata)
    transforms = result.pop('fold_spectral_transforms')
    result['fold_spectral_transform_sha256'] = [None if item is None else
        sha256(json.dumps(item, sort_keys=True, allow_nan=False).encode()).hexdigest() for item in transforms]
    return result


def seal_case(dataset, case_index, planned, count, folder):
    """Only training properties are dereferenced in this pre-evaluation function."""
    training = np.asarray(planned[:count], dtype=int)
    eligible = np.array(sorted(set(range(len(dataset.composition)))-set(planned)), dtype=int)
    train_x = dataset.composition[training].copy()
    train_spectra = dataset.spectra[training].copy()
    train_y = dataset.target[training].copy()
    incumbent = float(train_y.max())
    arrays = {'eligible_indices': eligible, 'training_indices': training,
              'planned_training_union': np.asarray(planned, dtype=int)}
    metadata = {'dataset': dataset.identifier, 'case_index': case_index, 'training_count': count,
                'training_indices': training.tolist(), 'planned_training_union': list(planned),
                'eligible_indices_sha256': array_digest(eligible), 'incumbent': incumbent,
                'training_target_sha256': array_digest(train_y),
                'training_spectra_sha256': array_digest(train_spectra),
                'oracle_candidate_spectra_sha256': array_digest(dataset.spectra[eligible]),
                'oracle_spectra_unpaid': True, 'models': {}}
    for model in pred.MODELS:
        fitted = pred.fit_predictor(train_x, None if model == 'composition' else train_spectra, train_y, model)
        predictions = fitted.predict(dataset.composition[eligible],
                                      None if model == 'composition' else dataset.spectra[eligible])
        ei = pred.normal_ei(predictions['mean'], predictions['latent_variance'], incumbent)
        selected = pred.choose_ei(eligible, ei)
        arrays[model+'_mean'] = predictions['mean']
        arrays[model+'_latent_variance'] = predictions['latent_variance']
        arrays[model+'_observation_variance'] = predictions['observation_variance']
        arrays[model+'_ei'] = ei
        metadata['models'][model] = compact_metadata(fitted.metadata) | {'selected_candidate': selected}
        if model != 'composition' and fitted.parameters['spectral_weight'] == 0.:
            if fitted.parameters != metadata['models']['composition']['parameters']:
                raise ValueError('Weight-zero spectral model did not reproduce shared composition fit.')
            if not all(np.array_equal(arrays[model+'_'+key], arrays['composition_'+key])
                       for key in ['mean', 'latent_variance', 'observation_variance', 'ei']):
                raise ValueError('Weight-zero spectral prediction differs from shared composition baseline.')
    packet = folder/'predictions_before_truth.npz'
    np.savez_compressed(packet, **arrays)
    metadata_path = folder/'models_and_choices_before_truth.json'
    write_json(metadata_path, metadata)
    return {'dataset': dataset.identifier, 'case_index': case_index, 'training_count': count,
            'packet': str(packet), 'packet_sha256': digest(packet),
            'metadata': str(metadata_path), 'metadata_sha256': digest(metadata_path)}


def finite_spearman(first, second):
    if np.ptp(first) == 0 or np.ptp(second) == 0:
        return None
    value = float(spearmanr(first, second).statistic)
    return value if np.isfinite(value) else None


def top_weights(values, count):
    values = pred.numeric(values, 'Ranking')
    if values.ndim != 1 or not 1 <= count <= len(values):
        raise ValueError('Invalid top-k ranking.')
    cutoff = np.sort(values)[-count]
    above = values > cutoff; tied = values == cutoff
    result = above.astype(float)
    result[tied] = (count-int(above.sum()))/int(tied.sum())
    return result


def score_case(dataset, index, output, global_seal_sha256):
    packet = output/index['packet']; metadata_path = output/index['metadata']
    if digest(packet) != index['packet_sha256'] or digest(metadata_path) != index['metadata_sha256']:
        raise ValueError('Sealed prediction packet changed before truth scoring.')
    metadata = json.loads(metadata_path.read_text())
    with np.load(packet, allow_pickle=False) as archive:
        arrays = {key: archive[key] for key in archive.files}
    eligible = arrays['eligible_indices']; training = arrays['training_indices']
    actual = dataset.target[eligible]
    incumbent = metadata['incumbent']
    best_eligible = float(actual.max()); best_all = float(dataset.target.max())
    target_range = float(np.ptp(dataset.target))
    if target_range <= 0:
        raise ValueError('Evaluator target is globally degenerate; no redraw.')
    top_count = max(1, int(np.ceil(.1*len(eligible))))
    actual_top = top_weights(actual, top_count)
    records = []
    for model in pred.MODELS:
        mean = arrays[model+'_mean']; variance = arrays[model+'_observation_variance']
        ei = arrays[model+'_ei']; chosen = metadata['models'][model]['selected_candidate']
        if pred.choose_ei(eligible, ei) != chosen:
            raise ValueError('Sealed EI selector is not the registered argmax.')
        position = int(np.flatnonzero(eligible == chosen)[0]); value = float(actual[position])
        improvement = max(value-incumbent, 0.)
        opportunity_regret = max(best_eligible-incumbent, 0.)-improvement
        gap = best_eligible-value
        predicted_top = top_weights(mean, top_count)
        ei_top = top_weights(ei, top_count)
        scale = metadata['models'][model]['target_scale']
        floor = 1e-12*scale**2
        safe = np.maximum(variance, floor)
        error = actual-mean
        sd = np.sqrt(safe)
        z = (incumbent-mean)/sd
        records.append({'dataset': dataset.identifier, 'condition': dataset.condition, 'seed': dataset.seed,
            'case_index': index['case_index'], 'training_count': index['training_count'], 'model': model,
            'units': dataset.units, 'selected_candidate': chosen, 'selected_property': value,
            'incumbent': incumbent, 'selected_candidate_gap': gap,
            'normalized_selected_candidate_gap': gap/target_range,
            'realized_improvement': improvement, 'opportunity_regret': opportunity_regret,
            'normalized_realized_improvement': improvement/target_range,
            'normalized_opportunity_regret': opportunity_regret/target_range,
            'post_assay_best_observed_regret': best_all-max(incumbent, value),
            'selected_target_descending_midrank': float(1+np.sum(actual > value)+.5*(np.sum(actual == value)-1)),
            'selected_mean_error': float(mean[position]-value),
            'selected_standardized_error': float((mean[position]-value)/sd[position]),
            'selected_predicted_ei': float(ei[position]),
            'selected_ei_minus_realized_improvement': float(ei[position]-improvement),
            'selected_predictive_observation_sd': float(sd[position]),
            'exact_ei_argmax_tie_count': int(np.sum(ei == np.max(ei))),
            'near_ei_argmax_count_relative_1e_12': int(np.sum(np.abs(ei-np.max(ei)) <= 1e-12*max(1., float(np.max(np.abs(ei)))))),
            'selected_predicted_improvement_probability_observation_normal': float(1-ndtr(z[position])),
            'heldout_rmse': float(np.sqrt(np.mean(error**2))),
            'heldout_observation_normal_nlpd': float(.5*np.mean(np.log(2*np.pi*safe)+error**2/safe)),
            'heldout_observation_normal_90pct_coverage': float(np.mean(np.abs(error) <= 1.6448536269514722*sd)),
            'mean_rank_spearman': finite_spearman(mean, actual),
            'ei_property_spearman': finite_spearman(ei, actual),
            'mean_improvement_spearman': finite_spearman(mean, np.maximum(actual-incumbent, 0.)),
            'ei_improvement_spearman': finite_spearman(ei, np.maximum(actual-incumbent, 0.)),
            'mean_top_decile_overlap_fraction': float(np.dot(predicted_top, actual_top)/top_count),
            'ei_top_decile_overlap_fraction': float(np.dot(ei_top, actual_top)/top_count),
            'top_count': top_count, 'target_range_evaluator_only': target_range,
            'diagnostic_variance_floor_count': int(np.sum(variance < floor)),
            'spectral_weight_zero_selected': metadata['models'][model]['parameters']['spectral_weight'] == 0.,
            'chosen_hyperparameter_grid_index': metadata['models'][model]['selected_grid_index'],
            'chosen_hyperparameters': metadata['models'][model]['parameters'],
            'target_scale_floor_bound': metadata['models'][model]['target_scale_floor_bound'],
            'all_zero_target_scale_fallback': metadata['models'][model]['all_zero_target_scale_fallback'],
            'spectral_distance_scale_degenerate': False if metadata['models'][model]['spectral_transform'] is None else metadata['models'][model]['spectral_transform']['distance_scale_degenerate'],
            'fold_target_scale_floor_count': sum(item['target_scale_floor_bound'] for item in metadata['models'][model]['fold_target_scaling_flags']),
            'fold_all_zero_target_scale_fallback_count': sum(item['all_zero_target_scale_fallback'] for item in metadata['models'][model]['fold_target_scaling_flags']),
            'fold_spectral_distance_scale_degenerate_count': sum(metadata['models'][model]['fold_spectral_distance_degenerate']),
            'global_pretruth_seal_sha256': global_seal_sha256})
    return records


def summarize(records):
    metrics = ['selected_candidate_gap', 'normalized_selected_candidate_gap', 'opportunity_regret',
        'normalized_opportunity_regret', 'realized_improvement', 'normalized_realized_improvement', 'post_assay_best_observed_regret',
        'heldout_rmse', 'heldout_observation_normal_nlpd', 'heldout_observation_normal_90pct_coverage',
        'selected_mean_error', 'selected_standardized_error', 'mean_top_decile_overlap_fraction',
        'ei_top_decile_overlap_fraction', 'selected_ei_minus_realized_improvement',
        'selected_predictive_observation_sd', 'exact_ei_argmax_tie_count', 'near_ei_argmax_count_relative_1e_12',
        'fold_target_scale_floor_count', 'fold_all_zero_target_scale_fallback_count', 'fold_spectral_distance_scale_degenerate_count']
    datasets = sorted({row['dataset'] for row in records})
    result = {}
    for dataset in datasets:
        result[dataset] = {}
        for count in TRAINING_COUNTS:
            rows = [row for row in records if row['dataset'] == dataset and row['training_count'] == count]
            if not rows:
                continue
            models = {model: sorted([row for row in rows if row['model'] == model], key=lambda row: row['case_index']) for model in pred.MODELS}
            means = {model: {metric: float(np.mean([row[metric] for row in group])) for metric in metrics}
                     | {'spectral_weight_zero_fraction': float(np.mean([row['spectral_weight_zero_selected'] for row in group])),
                        'target_scale_floor_count': sum(row['target_scale_floor_bound'] for row in group),
                        'all_zero_target_scale_fallback_count': sum(row['all_zero_target_scale_fallback'] for row in group),
                        'spectral_distance_scale_degenerate_count': sum(row['spectral_distance_scale_degenerate'] for row in group)}
                     for model, group in models.items()}
            for model, group in models.items():
                frequencies = {}
                for row in group:
                    label = json.dumps(row['chosen_hyperparameters'], sort_keys=True)
                    frequencies[label] = frequencies.get(label, 0)+1
                means[model]['chosen_hyperparameter_counts'] = frequencies
            contrasts = {}
            for first, second in [('full_spectrum', 'pca2'), ('full_spectrum', 'composition'), ('pca2', 'composition')]:
                if [r['case_index'] for r in models[first]] != [r['case_index'] for r in models[second]]:
                    raise ValueError('Paired case identities differ during summary.')
                contrasts[first+'-minus-'+second] = {}
                for metric in metrics:
                    delta = np.array([a[metric]-b[metric] for a, b in zip(models[first], models[second])])
                    contrasts[first+'-minus-'+second][metric] = {'mean': float(delta.mean()), 'median': float(np.median(delta)),
                        'negative': int(np.sum(delta < -1e-12)), 'tied': int(np.sum(np.abs(delta) <= 1e-12)),
                        'positive': int(np.sum(delta > 1e-12)), 'dependent_cases': len(delta)}
            result[dataset][str(count)] = {'means': means, 'contrasts': contrasts,
                'scope': 'Descriptive same-source dependent cases; no population CI or hypothesis-test claim'}
    return result


def decision_gate(summary):
    count = str(GATE['training_count'])
    contrast_keys = ['full_spectrum-minus-composition', 'full_spectrum-minus-pca2']
    def contrasts(name):
        values = summary[name][count]['contrasts']
        return {key: {'mean_normalized_selection_gap_delta': values[key]['normalized_selected_candidate_gap']['mean'],
                      'mean_native_realized_improvement_gain': values[key]['realized_improvement']['mean'],
                      'mean_normalized_realized_improvement_gain': values[key]['normalized_realized_improvement']['mean']}
                for key in contrast_keys}
    def meets_threshold(values):
        return all(values[key]['mean_normalized_selection_gap_delta'] <= GATE['normalized_selection_gap_delta_at_most']
                   and values[key]['mean_native_realized_improvement_gain'] > GATE['mean_realized_improvement_gain_strictly_above']
                   for key in contrast_keys)
    def passes(name):
        return meets_threshold(contrasts(name))
    def improves_direction(name):
        values = contrasts(name)
        return all(values[key]['mean_normalized_selection_gap_delta'] < 0.
                   and values[key]['mean_native_realized_improvement_gain'] > 0.
                   for key in contrast_keys)
    clean = [f'synthetic-{seed}-clean' for seed in SEEDS]
    clean_checks = {name: passes(name) for name in clean if name in summary}
    direction = {name: improves_direction(name) for name in clean if name in summary}
    measured = 'measured-feco-coercivity'
    measured_pass = passes(measured) if measured in summary else None
    aggregate = None
    clean_pass = None
    if all(name in summary for name in clean):
        aggregate = {key: {metric: float(np.mean([contrasts(name)[key][metric] for name in clean]))
                          for metric in ['mean_normalized_selection_gap_delta', 'mean_native_realized_improvement_gain', 'mean_normalized_realized_improvement_gain']}
                     for key in contrast_keys}
        clean_pass = meets_threshold(aggregate) and sum(direction.values()) >= GATE['clean_seed_direction_minimum']
    return {'criteria': GATE, 'clean_per_seed_engineering_gate': clean_checks,
            'clean_direction_per_seed': direction,
            'clean_direction_at_least_two_of_three': sum(direction.values()) >= GATE['clean_seed_direction_minimum'],
            'clean_equal_seed_weight_aggregate_contrasts': aggregate,
            'synthetic_mechanism_gate': clean_pass,
            'measured_single_archive_engineering_gate': measured_pass,
            'recommendation_to_consider_further_design': clean_pass is True and measured_pass is True,
            'automatic_bo_escalation': False,
            'scope': 'Predeclared engineering decision flags only; threshold is not a validated physical practical-significance margin; no acquisition campaign authorized'}


def run_diagnostic(datasets, schedule, output):
    output = Path(output); output.mkdir(parents=True, exist_ok=False)
    planned = extend_schedule(datasets[0].composition, schedule)
    write_json(output/'nested_case_schedule.json', {'planned_by_case': planned,
        'eligible_rule': 'Exclude full planned union10 at both training horizons', 'training_counts': TRAINING_COUNTS})
    packets = []
    for dataset in datasets:
        for case_index, chosen in enumerate(planned):
            for count in TRAINING_COUNTS:
                folder = output/dataset.identifier/f'case-{case_index:03d}-n{count}'
                folder.mkdir(parents=True)
                index = seal_case(dataset, case_index, chosen, count, folder)
                index['packet'] = Path(index['packet']).relative_to(output).as_posix()
                index['metadata'] = Path(index['metadata']).relative_to(output).as_posix()
                packets.append(index)
    index_path = output/'global_predictions_seal_before_truth.json'
    write_json(index_path, {'phase': 'All predictions, hyperparameters and selections sealed before heldout-property scoring',
        'packet_count': len(packets), 'model_predictions': len(packets)*len(pred.MODELS), 'packets': packets})
    global_seal = digest(index_path)
    lookup = {data.identifier: data for data in datasets}
    records = []
    for packet in packets:
        records.extend(score_case(lookup[packet['dataset']], packet, output, global_seal))
    if digest(index_path) != global_seal:
        raise ValueError('Global prediction seal changed during scoring.')
    summary = summarize(records)
    # These are integrity flags, separate from scientific engineering outcomes.
    structural = {'all_predictions_finite': all(np.isfinite(row[metric]) for row in records for metric in ['selected_candidate_gap', 'heldout_rmse', 'heldout_observation_normal_nlpd']),
        'all_sealed_packets_verified_before_scoring': True,
        'all_choices_use_common_eligible_union10_exclusion': True,
        'all_training_horizons_nested': all(len(set(row)) == 10 for row in planned),
        'no_bo_trajectories': True, 'new_physical_measurements_zero': True}
    write_json(output/'records.json', records)
    write_json(output/'summary.json', summary)
    diagnostics = {'all_structural_checks_pass': all(structural.values()), 'structural_checks': structural,
        'preregistered_decision_gate': decision_gate(summary), 'global_pretruth_seal_sha256': global_seal,
        'case_packets': len(packets), 'model_predictions': len(records), 'bo_trajectories': 0,
        'oracle_spectral_access': 'All eligible candidate spectra are granted without charge; no claim of cost-effectiveness or operational policy',
        'model_scope': 'NEW matched common GP family, not ParentKnownNetwork or historical mixture reproduction',
        'dependency_scope': 'Three source-conditioned synthetic seeds plus one reused measured pool; anchors and settings are dependent, not independent physical libraries',
        'gate_scope': 'Scientific flags and descriptive metrics do not automatically authorize another run'}
    write_json(output/'diagnostics.json', diagnostics)
    return diagnostics


def run(config_path, output):
    begin = perf_counter(); config_path = Path(config_path).resolve()
    config = json.loads(config_path.read_text()); validate_config(config)
    with threadpool_limits(limits=1):
        datasets, schedule = load_inputs(config_path.parent, config)
        if len(schedule['anchors']) != 32:
            raise ValueError('Registered case count differs.')
        diagnostics = run_diagnostic(datasets, schedule, output)
    if not diagnostics['all_structural_checks_pass']:
        raise ValueError('Structural diagnostic checks failed; preserve artifacts, no retry.')
    output = Path(output)
    artifacts = {path.relative_to(output).as_posix(): {'sha256': digest(path), 'bytes': path.stat().st_size}
                 for path in sorted(output.rglob('*')) if path.is_file()}
    manifest = {'schema_version': SCHEMA, 'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'config_sha256': digest(config_path), 'implementation_sha256': config['implementation_sha256'],
        'input_sha256': config['inputs_sha256'], 'artifacts': artifacts,
        'bo_trajectories': 0, 'new_physical_measurements': 0,
        'new_independent_physical_libraries': 0, 'oracle_candidate_spectra_unpaid': True}
    write_json(output/'artifact_manifest.json', manifest)
    import resource
    environment = {'python': sys.version, 'numpy': np.__version__, 'platform': platform.platform(),
        'hostname': platform.node(), 'pid': os.getpid(), 'elapsed_seconds': perf_counter()-begin,
        'peak_rss_native': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        'peak_rss_native_units': 'Linux KiB', 'artifact_manifest_sha256': digest(output/'artifact_manifest.json')}
    write_json(output/'execution_environment.json', environment)
    return environment


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', required=True); parser.add_argument('--output', required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.config, args.output), allow_nan=False))
