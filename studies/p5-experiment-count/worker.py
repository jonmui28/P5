"""Matched expensive-experiment-count sequential optimization study.

Scientific data are pinned existing inputs. Every prospective observation is
served only after a counted synthesis/property experiment has been selected.
"""
import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import sys
from time import perf_counter

import numpy as np
from scipy.spatial.distance import cdist
from threadpoolctl import threadpool_limits

import controller as ctl
from common import initial_set, seed


SCHEMA = 'p5_matched_expensive_experiment_count_v1'
SEEDS = [61001, 61002, 61003]
START_SEED = 2026120502
SHUFFLE_SEED = 2026120503
MASTER_SEED = 2026120504
DERANGEMENT_MAX_PROPOSALS = 1000
SOURCE_SHA = '868eb94a5e7a55be736e30076217c8b0d06a455068a95c2233860d9a8131cf16'
MODEL_SOURCES = ['parent_known_network.py', 'conditional_network.py', 'nonlinear.py', 'diagnostic.py',
                 'common.py', 'kg_materials.py', 'transfer_models.py', 'kg_precision.py',
                 'cost_aware_kg.py', 'kg_mixture.py']


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf-8')


@dataclass
class Dataset:
    identifier: str
    composition: np.ndarray
    raw_spectra: np.ndarray
    target: np.ndarray
    axis: np.ndarray
    units: str
    condition: str
    library_seed: object


def validate_config(config):
    required = {'schema_version', 'inputs_sha256', 'implementation_sha256', 'pool_size', 'starts',
        'start_seed', 'shuffle_seed', 'master_seed', 'derangement_max_proposals',
        'experiment_budget', 'initial_experiments', 'settings', 'expected_episodes'}
    if set(config) != required:
        raise ValueError('Unexpected experiment-count config fields.')
    if (config['schema_version'] != SCHEMA or (config['pool_size'], config['starts']) not in [(177, 2), (177, 1), (121, 1)]
            or config['start_seed'] != START_SEED or config['shuffle_seed'] != SHUFFLE_SEED
            or config['master_seed'] != MASTER_SEED or config['derangement_max_proposals'] != DERANGEMENT_MAX_PROPOSALS
            or config['experiment_budget'] != ctl.EXPERIMENT_BUDGET or config['initial_experiments'] != ctl.INITIAL_EXPERIMENTS
            or config['settings'] != ctl.DEFAULT_SETTINGS or config['expected_episodes'] != 7*config['starts']*len(ctl.ARMS)):
        raise ValueError('Config differs from the prospectively registered count-matched study.')
    if set(config['implementation_sha256']) != set(MODEL_SOURCES+['controller.py', 'worker.py']):
        raise ValueError('Scientific dependency pin set differs.')
    for name, expected in config['implementation_sha256'].items():
        if digest(Path(__file__).parent/name) != expected:
            raise ValueError('Scientific source changed before any numeric inputs were decoded.')
    inputs = {'data/candidates.npz', 'data/artifact_manifest.json', 'data/FeCoNi_coercivity_921.npz'}
    inputs.update(f'data/seed-{library_seed}/{condition}/assay_store.npz'
                  for library_seed in SEEDS for condition in ['clean', 'leading_signal'])
    if set(config['inputs_sha256']) != inputs or config['inputs_sha256']['data/FeCoNi_coercivity_921.npz'] != SOURCE_SHA:
        raise ValueError('Unexpected source data scope or measured source hash.')


def validate_dataset(data, expected_shape=(921, 89)):
    n, channels = expected_shape
    x, raw, target, axis = map(np.asarray, [data.composition, data.raw_spectra, data.target, data.axis])
    if (x.shape != (n, 3) or raw.shape != (n, channels) or target.shape != (n,) or axis.shape != (channels,)
            or any(array.dtype.kind not in 'iuf' or not np.isfinite(array).all() for array in [x, raw, target, axis])
            or np.any(x < 0) or not np.allclose(x.sum(axis=1), 1., rtol=0, atol=1e-10)
            or len(np.unique(x, axis=0)) != n or np.any(raw < 0) or np.any(raw.sum(axis=1) <= 0)
            or not np.all(np.diff(axis) > 0)):
        raise ValueError('Source geometry, spectra or property alignment invalid.')
    return Dataset(data.identifier, x, raw, target, axis, data.units, data.condition, data.library_seed)


def load_inputs(root, config):
    root = Path(root)
    for relative, expected in config['inputs_sha256'].items():
        if digest(root/relative) != expected:
            raise ValueError('Input checksum differs before any scientific NPZ decode: '+relative)
    manifest = json.loads((root/'data/artifact_manifest.json').read_text())
    for relative, expected in config['inputs_sha256'].items():
        if relative not in ['data/artifact_manifest.json', 'data/FeCoNi_coercivity_921.npz']:
            if manifest['artifacts'][relative.removeprefix('data/')]['sha256'] != expected:
                raise ValueError('Semisynthetic input manifest binding differs.')
    with np.load(root/'data/candidates.npz', allow_pickle=False) as archive:
        if set(archive.files) != {'composition', 'spectral_axis', 'row_ids', 'calibration_row_ids', 'holdout_row_ids'}:
            raise ValueError('Synthetic public geometry schema differs.')
        x = archive['composition']; axis = archive['spectral_axis']
        if not np.array_equal(archive['row_ids'], np.arange(921)):
            raise ValueError('Global candidate row identities differ.')
    datasets = []
    for library_seed in SEEDS:
        for condition in ['clean', 'leading_signal']:
            with np.load(root/f'data/seed-{library_seed}/{condition}/assay_store.npz', allow_pickle=False) as archive:
                if set(archive.files) != {'xrd_observed', 'y_observed'}:
                    raise ValueError('Synthetic evaluator-store schema differs.')
                datasets.append(validate_dataset(Dataset(f'synthetic-{library_seed}-{condition}', x,
                    archive['xrd_observed'], archive['y_observed'], axis,
                    'dimensionless synthetic units', condition, library_seed)))
    with np.load(root/'data/FeCoNi_coercivity_921.npz', allow_pickle=False) as archive:
        if (str(archive['y_name'].item()) != 'Coercivity' or str(archive['y_units'].item()) != 'mT'
                or archive['x2_columns'].tolist() != ['Fe', 'Co', 'Ni']):
            raise ValueError('Measured target units or composition columns differ.')
        datasets.append(validate_dataset(Dataset('measured-feco-coercivity', archive['x2'], archive['x1'],
            archive['y'], archive['q'], 'mT', 'measured', None)))
    if not all(np.array_equal(data.composition, datasets[0].composition) and np.array_equal(data.axis, datasets[0].axis) for data in datasets):
        raise ValueError('All studies must use the same known composition geometry and spectral axes.')
    return datasets


def geometric_pool(x, size):
    x = np.asarray(x, float)
    if size < ctl.EXPERIMENT_BUDGET or size > len(x):
        raise ValueError('Invalid count-study candidate subset size.')
    distance = cdist(x, x)
    chosen = [int(np.argmin(np.linalg.norm(x-x.mean(axis=0), axis=1)))]
    while len(chosen) < size:
        available = np.array(sorted(set(range(len(x)))-set(chosen)), int)
        chosen.append(int(available[np.argmax(distance[np.ix_(available, chosen)].min(axis=1))]))
    return np.array(sorted(chosen), int)


def pool_schedule(x, size, starts):
    pool = geometric_pool(x, size)
    anchors = np.random.default_rng(START_SEED).permutation(size)[:starts]
    initial = [initial_set(x[pool], int(anchor), ctl.INITIAL_EXPERIMENTS).tolist() for anchor in anchors]
    rng = np.random.default_rng(SHUFFLE_SEED)
    for proposal in range(DERANGEMENT_MAX_PROPOSALS):
        permutation = rng.permutation(size)
        if not np.any(permutation == np.arange(size)):
            break
    else:
        raise ValueError('Registered target-free derangement construction failed; no retry.')
    return {'pool_global_ids': pool.tolist(), 'anchors_local': anchors.tolist(),
        'initial_local_ids_by_case': initial, 'shuffle_source_local_ids': permutation.tolist(),
        'shuffle_source_global_ids_per_candidate': pool[permutation].tolist(),
        'derangement_proposals_consumed': proposal+1, 'start_seed': START_SEED, 'shuffle_seed': SHUFFLE_SEED,
        'pool_rule': 'Public composition centroid then greedy maximin; exact ties lowest original row; sorted subset',
        'shuffle_scope': 'Artificial within-pool derangement supplied only after selected counted synthesis; not a physical characterization claim'}


class ObservationService:
    """Evaluator-only arrays; each request creates one counted synthesized row."""
    def __init__(self, dataset, pool_global_ids, source_local_ids):
        self.dataset = dataset; self.pool = np.asarray(pool_global_ids, int)
        self.source_local = np.asarray(source_local_ids, int)
        self.property_bought = set(); self.spectrum_bought = set()

    def query(self, index, mode):
        if (not isinstance(index, (int, np.integer)) or not 0 <= index < len(self.pool)
                or mode not in {'property', 'paired'}):
            raise ValueError('Only one property or paired observation after a new synthesis is legal; no standalone scans.')
        index = int(index)
        if index in self.property_bought or index in self.spectrum_bought:
            raise ValueError('Material already synthesized/observed in this episode.')
        self.property_bought.add(index)
        global_id = int(self.pool[index])
        result = {'y': float(self.dataset.target[global_id]),
                  'receipt': {'candidate_global_id': global_id, 'synthesized_candidate_global_id': global_id}}
        if mode == 'paired':
            self.spectrum_bought.add(index)
            source = int(self.pool[self.source_local[index]])
            raw = self.dataset.raw_spectra[source].copy()
            result['raw_xrd'] = raw
            result['receipt'].update(raw_source_global_id=source, raw_xrd_dtype=str(raw.dtype),
                raw_xrd_sha256=sha256(np.ascontiguousarray(raw).tobytes()).hexdigest(),
                normalized_xrd_sha256=sha256(ctl.normalize_observed_row(raw).tobytes()).hexdigest())
        return result


def summarize(records):
    result = {}
    metrics = ['terminal_confirmed_simple_regret', 'terminal_best_observed', 'normalized_terminal_confirmed_regret',
               'property_count', 'xrd_count', 'kg_recomputations', 'zero_gain_kg_decisions', 'exact_leading_tie_kg_decisions']
    for dataset in sorted({row['dataset'] for row in records}):
        selected = [row for row in records if row['dataset'] == dataset]
        groups = {arm: sorted([row for row in selected if row['arm'] == arm], key=lambda row: row['case_index']) for arm in ctl.ARMS}
        means = {arm: {metric: float(np.mean([row[metric] for row in group])) for metric in metrics} for arm, group in groups.items()}
        contrasts = {}
        for first, second in [('paired_kg_intact', 'composition_ei'), ('paired_kg_intact', 'paired_ei_intact'),
                              ('paired_kg_intact', 'paired_kg_shuffled'), ('paired_ei_intact', 'paired_ei_shuffled'),
                              ('paired_ei_intact', 'composition_ei'), ('paired_kg_shuffled', 'composition_ei')]:
            if [row['case_index'] for row in groups[first]] != [row['case_index'] for row in groups[second]]:
                raise ValueError('Matched count-study case identities differ.')
            delta = np.array([a['terminal_confirmed_simple_regret']-b['terminal_confirmed_simple_regret'] for a, b in zip(groups[first], groups[second])])
            normalized = np.array([a['normalized_terminal_confirmed_regret']-b['normalized_terminal_confirmed_regret'] for a, b in zip(groups[first], groups[second])])
            contrasts[first+'-minus-'+second] = {'mean_terminal_confirmed_regret_delta': float(delta.mean()),
                'mean_normalized_terminal_regret_delta': float(normalized.mean()),
                'negative': int(np.sum(delta < -1e-12)), 'ties': int(np.sum(np.abs(delta) <= 1e-12)),
                'positive': int(np.sum(delta > 1e-12)), 'dependent_cases': len(delta)}
        result[dataset] = {'means': means, 'contrasts': contrasts,
            'scope': 'Descriptive matched20-expensive-experiment episodes on target-free subset; no independent physical-library inference'}
    return result


def run_study(datasets, pool_size, starts, settings, output):
    output = Path(output); output.mkdir(parents=True, exist_ok=False)
    schedule = pool_schedule(datasets[0].composition, pool_size, starts)
    write_json(output/'pool_and_schedule.json', schedule)
    pool = np.asarray(schedule['pool_global_ids'], int)
    identity = np.arange(len(pool)); shuffled = np.asarray(schedule['shuffle_source_local_ids'], int)
    records = []; commits = {}; checks = []
    for dataset in datasets:
        for case_index, initial in enumerate(schedule['initial_local_ids_by_case']):
            for arm in ctl.ARMS:
                label = f'{dataset.identifier}--case-{case_index:02d}--{arm}'
                folder = output/'episodes'/label; folder.mkdir(parents=True)
                observer = ObservationService(dataset, pool, shuffled if arm.endswith('shuffled') else identity)
                decision_path = folder/'decisions_before_observations.jsonl'; initial_path = folder/'initial_model.json'
                with decision_path.open('x', encoding='utf-8') as decisions, initial_path.open('x', encoding='utf-8') as initial_file:
                    episode_seed = seed(MASTER_SEED, dataset.identifier, case_index)
                    episode = ctl.run_episode(dataset.composition[pool], initial, observer, arm, settings, episode_seed, decisions, initial_file)
                episode.pop('decisions')
                episode.update(dataset=dataset.identifier, condition=dataset.condition, library_seed=dataset.library_seed,
                    case_index=case_index, episode_seed=episode_seed, decisions_count=ctl.EXPERIMENT_BUDGET-ctl.INITIAL_EXPERIMENTS,
                    decision_file_sha256=digest(decision_path), initial_model_file_sha256=digest(initial_path))
                history_path = folder/'history_before_scoring.json'; write_json(history_path, episode)
                history_pin = digest(history_path)
                # Full target extrema/ranges are evaluator-only after complete-history seal.
                pool_max = float(dataset.target[pool].max()); pool_min = float(dataset.target[pool].min())
                pool_range = pool_max-pool_min
                if pool_range <= 0:
                    raise ValueError('Evaluator candidate-pool target range degenerate; no redraw.')
                actual = float(np.max(dataset.target[pool[episode['property_measured']]]))
                if actual != episode['confirmed_best_observed']:
                    raise ValueError('Confirmed endpoint differs from synthesized-property receipts.')
                curve_path = folder/'experiment_count_trajectory_after_history_seal.json'
                points = [{'experiment_count': event['experiment_index'], 'confirmed_best_observed': event['confirmed_best_observed'],
                           'simple_regret': pool_max-event['confirmed_best_observed'],
                           'normalized_simple_regret': (pool_max-event['confirmed_best_observed'])/pool_range,
                           'mode': event['mode']} for event in episode['events']]
                write_json(curve_path, {'points': points, 'history_sha256': history_pin,
                    'pool_max_evaluator_only': pool_max, 'pool_min_evaluator_only': pool_min,
                    'pool_target_range_evaluator_only': pool_range})
                recommendation = int(episode['final_posterior_recommendation'])
                record = {'episode_id': label, 'dataset': dataset.identifier, 'condition': dataset.condition,
                    'library_seed': dataset.library_seed, 'case_index': case_index, 'arm': arm, 'policy_label': episode['policy_label'],
                    'units': dataset.units, 'experiment_budget': ctl.EXPERIMENT_BUDGET, 'experiments_used': episode['experiments_used'],
                    'property_count': len(episode['property_measured']), 'xrd_count': len(episode['xrd_measured']),
                    'terminal_best_observed': actual, 'terminal_confirmed_simple_regret': pool_max-actual,
                    'normalized_terminal_confirmed_regret': (pool_max-actual)/pool_range,
                    'pool_max_evaluator_only': pool_max, 'pool_min_evaluator_only': pool_min,
                    'pool_target_range_evaluator_only': pool_range,
                    'full_source_ceiling_regret_context_only': float(dataset.target.max())-actual,
                    'pool_to_full_source_ceiling_gap_context_only': float(dataset.target.max())-pool_max,
                    'final_recommendation_local': recommendation,
                    'final_recommendation_confirmed': episode['final_posterior_recommendation_confirmed'],
                    'posterior_recommendation_regret_separate': pool_max-float(dataset.target[pool[recommendation]]),
                    'kg_recomputations': episode['kg_recomputations'],
                    'terminal_ei_boundary_experiment': episode['terminal_ei_boundary_experiment'],
                    'zero_gain_kg_decisions': episode['zero_gain_kg_decisions'],
                    'exact_leading_tie_kg_decisions': episode['exact_leading_tie_kg_decisions'],
                    'stop_reason': episode['stop_reason'], 'trajectory_file': curve_path.relative_to(output).as_posix(),
                    'history_file': history_path.relative_to(output).as_posix(), 'history_sha256': history_pin}
                records.append(record)
                if digest(history_path) != history_pin:
                    raise ValueError('History changed during full-episode evaluator scoring.')
                commits[label] = {'history_sha256': history_pin, 'decisions_sha256': digest(decision_path),
                    'initial_model_sha256': digest(initial_path), 'trajectory_sha256': digest(curve_path)}
                structured = arm != 'composition_ei'; kg = arm.startswith('paired_kg')
                checks.append({'episode_id': label,
                    'exactly20_counted_unique_experiments': len(episode['events']) == len(observer.property_bought) == 20,
                    'exactly20_properties_each_arm': len(episode['property_measured']) == 20,
                    'characterization_only_after_synthesis': len(episode['xrd_measured']) == (20 if structured else 0),
                    'all_actual_characterizations_recorded': observer.spectrum_bought == set(episode['xrd_measured']),
                    'no_standalone_scans': all(event['mode'] == ('paired' if structured else 'property') for event in episode['events']),
                    'kg13_plus_terminal_ei_at20': episode['kg_recomputations'] == (13 if kg else 0) and (episode['terminal_ei_boundary_experiment'] == 20 if kg else True),
                    'all_actual_updates_change_state': all(event['state_before_sha256'] != event['state_after_sha256'] for event in episode['events'][6:]),
                    'property_source_matches_confirmed_endpoint': True})
    write_json(output/'records.json', records); write_json(output/'summary.json', summarize(records))
    write_json(output/'episode_commit_index.json', commits)
    all_checks = all(all(value for key, value in row.items() if key != 'episode_id') for row in checks)
    diagnostics = {'all_structural_checks_pass': all_checks, 'episode_structural_checks': checks,
        'completed_episodes': len(records), 'experiment_budget': 20, 'initial_experiments': 6,
        'primary_endpoint': 'Terminal confirmed best-observed simple regret after exactly20 expensive synthesis/property experiments',
        'trajectory_axis': 'Cumulative expensive experiment count, initialization included',
        'economic_advantage_studied': False, 'standalone_characterization_actions': False,
        'unsynthesized_candidate_spectra_available_to_policy': False,
        'kg_policy': 'Repeated paired KG at counts7–19 with one integrated pairedEI boundary at count20',
        'isolated_next_action_performance_gate': False, 'automatic_follow_on_run': False,
        'source_covariance_regularization': 'Fixed1e-8 added once to initially unobserved standardized-score covariance diagonals; not a measured physical noise estimate',
        'scope': 'Conditional fitted two-score approximation with frozen initial encoder/hyperparameters; not fully Bayesian model/encoder inference',
        'dependency_scope': 'Three source-conditioned synthetic seeds and one reused measured archive; starts/conditions are dependent, not independent physical libraries',
        'pool_scope': 'Primary endpoint relative to fixed target-free subset optimum; full921 ceiling is context only'}
    write_json(output/'diagnostics.json', diagnostics)
    return diagnostics


def run(config_path, output):
    begin = perf_counter(); config_path = Path(config_path).resolve()
    config = json.loads(config_path.read_text()); validate_config(config)
    with threadpool_limits(limits=1):
        datasets = load_inputs(config_path.parent, config)
        diagnostics = run_study(datasets, config['pool_size'], config['starts'], config['settings'], output)
    if not diagnostics['all_structural_checks_pass'] or diagnostics['completed_episodes'] != config['expected_episodes']:
        raise ValueError('Count-study structural/count validation failed; preserve without retry.')
    output = Path(output)
    artifacts = {path.relative_to(output).as_posix(): {'sha256': digest(path), 'bytes': path.stat().st_size}
                 for path in sorted(output.rglob('*')) if path.is_file()}
    write_json(output/'artifact_manifest.json', {'schema_version': SCHEMA,
        'created_at_utc': datetime.now(timezone.utc).isoformat(), 'config_sha256': digest(config_path),
        'implementation_sha256': config['implementation_sha256'], 'input_sha256': config['inputs_sha256'],
        'artifacts': artifacts, 'completed_episodes': diagnostics['completed_episodes'],
        'expensive_experiments_per_episode': 20, 'new_physical_measurements': 0, 'new_independent_physical_libraries': 0})
    import resource
    environment = {'python': sys.version, 'numpy': np.__version__, 'platform': platform.platform(),
        'hostname': platform.node(), 'pid': os.getpid(), 'elapsed_seconds': perf_counter()-begin,
        'peak_rss_native': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, 'peak_rss_native_units': 'Linux KiB',
        'artifact_manifest_sha256': digest(output/'artifact_manifest.json')}
    write_json(output/'execution_environment.json', environment)
    return environment


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', required=True); parser.add_argument('--output', required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.config, args.output), allow_nan=False))
