"""One reviewed full-budget repeated-KG study block on pinned existing inputs."""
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
from scipy.spatial.distance import cdist
from threadpoolctl import threadpool_limits

import controller as ctl
from common import initial_set, seed


SCHEMA = 'p5_repeated_kg_closed_loop_v1'
SEEDS = [61001, 61002, 61003]
PRICES = [.01, .25]
BUDGET = 20.5
START_SEED = 2026120402
SHUFFLE_SEED = 2026120403
MASTER_SEED = 2026120404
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
    keys = {'schema_version', 'inputs_sha256', 'implementation_sha256', 'pool_size', 'starts',
            'start_seed', 'shuffle_seed', 'master_seed', 'derangement_max_proposals',
            'total_budget', 'prices', 'settings', 'expected_episodes'}
    if set(config) != keys:
        raise ValueError('Unexpected repeated-KG configuration fields.')
    if (config['schema_version'] != SCHEMA or (config['pool_size'], config['starts']) not in [(49, 2), (25, 2), (25, 1)]
            or config['start_seed'] != START_SEED or config['shuffle_seed'] != SHUFFLE_SEED
            or config['master_seed'] != MASTER_SEED or config['derangement_max_proposals'] != DERANGEMENT_MAX_PROPOSALS
            or config['total_budget'] != BUDGET or config['prices'] != PRICES
            or config['settings'] != ctl.DEFAULT_SETTINGS
            or config['expected_episodes'] != 7*config['starts']*len(PRICES)*len(ctl.ARMS)):
        raise ValueError('Configuration differs from the finite registered full-budget study.')
    if set(config['implementation_sha256']) != set(MODEL_SOURCES+['controller.py', 'worker.py']):
        raise ValueError('Scientific dependency pin set differs.')
    for name, expected in config['implementation_sha256'].items():
        if digest(Path(__file__).parent/name) != expected:
            raise ValueError('Scientific implementation changed before numeric input loading.')
    expected_inputs = {'data/candidates.npz', 'data/artifact_manifest.json', 'data/FeCoNi_coercivity_921.npz'}
    expected_inputs.update(f'data/seed-{library_seed}/{condition}/assay_store.npz'
                           for library_seed in SEEDS for condition in ['clean', 'leading_signal'])
    if set(config['inputs_sha256']) != expected_inputs or config['inputs_sha256']['data/FeCoNi_coercivity_921.npz'] != SOURCE_SHA:
        raise ValueError('Unexpected source input scope or measured archive hash.')


def validate_dataset(data, expected_shape=(921, 89)):
    n, channels = expected_shape
    x = np.asarray(data.composition); raw = np.asarray(data.raw_spectra)
    y = np.asarray(data.target); axis = np.asarray(data.axis)
    if (x.shape != (n, 3) or raw.shape != (n, channels) or y.shape != (n,) or axis.shape != (channels,)
            or any(array.dtype.kind not in 'iuf' or not np.isfinite(array).all() for array in [x, raw, y, axis])
            or np.any(x < 0) or not np.allclose(x.sum(axis=1), 1., rtol=0, atol=1e-10)
            or len(np.unique(x, axis=0)) != n or np.any(raw < 0) or np.any(raw.sum(axis=1) <= 0)
            or not np.all(np.diff(axis) > 0)):
        raise ValueError('Source schema, composition geometry, spectra or row alignment invalid.')
    # Preserve original raw spectral dtype/values for source receipt hashing.
    return Dataset(data.identifier, x, raw, y, axis, data.units, data.condition, data.library_seed)


def load_inputs(root, config):
    root = Path(root)
    for relative, expected in config['inputs_sha256'].items():
        if digest(root/relative) != expected:
            raise ValueError('Input checksum differs before any scientific NPZ decode: '+relative)
    manifest = json.loads((root/'data/artifact_manifest.json').read_text())
    for relative, expected in config['inputs_sha256'].items():
        if relative in ['data/artifact_manifest.json', 'data/FeCoNi_coercivity_921.npz']:
            continue
        if manifest['artifacts'][relative.removeprefix('data/')]['sha256'] != expected:
            raise ValueError('Semisynthetic input manifest binding differs.')
    with np.load(root/'data/candidates.npz', allow_pickle=False) as archive:
        if set(archive.files) != {'composition', 'spectral_axis', 'row_ids', 'calibration_row_ids', 'holdout_row_ids'}:
            raise ValueError('Synthetic public geometry schema differs.')
        x = archive['composition']; axis = archive['spectral_axis']
        if not np.array_equal(archive['row_ids'], np.arange(921)):
            raise ValueError('Original global candidate IDs differ.')
    datasets = []
    for library_seed in SEEDS:
        for condition in ['clean', 'leading_signal']:
            with np.load(root/f'data/seed-{library_seed}/{condition}/assay_store.npz', allow_pickle=False) as archive:
                if set(archive.files) != {'xrd_observed', 'y_observed'}:
                    raise ValueError('Synthetic assay store schema differs.')
                datasets.append(validate_dataset(Dataset(f'synthetic-{library_seed}-{condition}', x,
                    archive['xrd_observed'], archive['y_observed'], axis, 'dimensionless synthetic units', condition, library_seed)))
    with np.load(root/'data/FeCoNi_coercivity_921.npz', allow_pickle=False) as archive:
        if (str(archive['y_name'].item()) != 'Coercivity' or str(archive['y_units'].item()) != 'mT'
                or archive['x2_columns'].tolist() != ['Fe', 'Co', 'Ni']):
            raise ValueError('Measured property units or element columns differ.')
        datasets.append(validate_dataset(Dataset('measured-feco-coercivity', archive['x2'], archive['x1'],
            archive['y'], archive['q'], 'mT', 'measured', None)))
    if not all(np.array_equal(data.composition, datasets[0].composition) and np.array_equal(data.axis, datasets[0].axis) for data in datasets):
        raise ValueError('Dataset candidate geometry/spectral axes are not identical.')
    return datasets


def geometric_pool(x, size):
    x = np.asarray(x, float)
    if size > len(x) or size < 6:
        raise ValueError('Invalid geometric pool size.')
    distances = cdist(x, x)
    chosen = [int(np.argmin(np.linalg.norm(x-x.mean(axis=0), axis=1)))]
    while len(chosen) < size:
        available = np.array(sorted(set(range(len(x)))-set(chosen)), int)
        chosen.append(int(available[np.argmax(distances[np.ix_(available, chosen)].min(axis=1))]))
    return np.array(sorted(chosen), dtype=int)


def pool_schedule(x, size, starts):
    pool = geometric_pool(x, size)
    anchors = np.random.default_rng(START_SEED).permutation(size)[:starts]
    initial = [initial_set(x[pool], int(anchor), 6).tolist() for anchor in anchors]
    rng = np.random.default_rng(SHUFFLE_SEED)
    permutation = None
    for proposal in range(DERANGEMENT_MAX_PROPOSALS):
        candidate = rng.permutation(size)
        if not np.any(candidate == np.arange(size)):
            permutation = candidate; break
    if permutation is None:
        raise ValueError('No derangement found in the registered target-free proposal limit; no retry.')
    return {'pool_global_ids': pool.tolist(), 'anchors_local': anchors.tolist(),
            'initial_local_ids_by_case': initial, 'shuffle_source_local_ids': permutation.tolist(),
            'shuffle_source_global_ids_per_candidate': pool[permutation].tolist(),
            'derangement_proposals_consumed': proposal+1,
            'pool_rule': 'Public composition centroid then greedy maximin; exact ties lowest global row; sorted final IDs',
            'start_seed': START_SEED, 'shuffle_seed': SHUFFLE_SEED,
            'shuffle_scope': 'Within-pool fixed bijective derangement; exact pool spectrum multiset retained'}


class ObservationService:
    """Evaluator-owned source; controller receives only requested observations."""
    def __init__(self, dataset, pool_global_ids, source_local_ids):
        self.dataset = dataset
        self.pool = np.asarray(pool_global_ids, int)
        self.source_local = np.asarray(source_local_ids, int)
        self.property_bought = set(); self.spectrum_bought = set()

    def query(self, index, mode):
        if not isinstance(index, (int, np.integer)) or not 0 <= index < len(self.pool) or mode not in {'property', 'xrd', 'paired'}:
            raise ValueError('Observation request outside fixed candidate/action scope.')
        index = int(index); global_id = int(self.pool[index])
        result = {'receipt': {'candidate_global_id': global_id}}
        if mode in {'property', 'paired'}:
            if index in self.property_bought:
                raise ValueError('Property was already bought.')
            self.property_bought.add(index)
            result['y'] = float(self.dataset.target[global_id])
        if mode in {'xrd', 'paired'}:
            if index in self.spectrum_bought:
                raise ValueError('Spectrum was already bought.')
            self.spectrum_bought.add(index)
            source_id = int(self.pool[self.source_local[index]])
            raw = self.dataset.raw_spectra[source_id].copy()
            normalized = ctl.normalize_observed_row(raw)
            result['raw_xrd'] = raw
            result['receipt'].update(raw_source_global_id=source_id, raw_xrd_dtype=str(raw.dtype),
                raw_xrd_sha256=sha256(np.ascontiguousarray(raw).tobytes()).hexdigest(),
                normalized_xrd_sha256=sha256(normalized.tobytes()).hexdigest())
        return result


def summarize(records):
    result = {}
    metrics = ['terminal_confirmed_simple_regret', 'terminal_best_observed', 'spent', 'unused',
               'property_count', 'xrd_count', 'unmeasured_recommendation_regret', 'kg_recomputations']
    for dataset in sorted({row['dataset'] for row in records}):
        result[dataset] = {}
        for price in PRICES:
            rows = [row for row in records if row['dataset'] == dataset and row['xrd_price'] == price]
            if not rows:
                continue
            groups = {arm: sorted([row for row in rows if row['arm'] == arm], key=lambda row: row['case_index']) for arm in ctl.ARMS}
            means = {arm: {metric: float(np.mean([row[metric] for row in group])) for metric in metrics} for arm, group in groups.items()}
            contrasts = {}
            for first, second in [('repeated_kg_intact', 'composition_ei'), ('repeated_kg_intact', 'paired_ei_intact'),
                                  ('repeated_kg_intact', 'repeated_kg_shuffled'), ('paired_ei_intact', 'paired_ei_shuffled'),
                                  ('paired_ei_intact', 'composition_ei'), ('repeated_kg_shuffled', 'composition_ei')]:
                difference = np.array([a['terminal_confirmed_simple_regret']-b['terminal_confirmed_simple_regret'] for a, b in zip(groups[first], groups[second])])
                contrasts[first+'-minus-'+second] = {'mean_terminal_confirmed_regret_delta': float(difference.mean()),
                    'negative': int(np.sum(difference < -1e-12)), 'ties': int(np.sum(np.abs(difference) <= 1e-12)),
                    'positive': int(np.sum(difference > 1e-12)), 'dependent_cases': len(difference)}
            result[dataset][str(price)] = {'means': means, 'contrasts': contrasts,
                'scope': 'Descriptive full-budget episodes on fixed target-free pool; no independent-physical-library intervals'}
    return result


def run_study(datasets, pool_size, starts, settings, output):
    output = Path(output); output.mkdir(parents=True, exist_ok=False)
    schedule = pool_schedule(datasets[0].composition, pool_size, starts)
    write_json(output/'pool_and_schedule.json', schedule)
    pool = np.asarray(schedule['pool_global_ids'], int)
    identity = np.arange(len(pool)); shuffle = np.asarray(schedule['shuffle_source_local_ids'], int)
    records = []; episode_commits = {}; structural_rows = []
    for dataset in datasets:
        for case_index, initial in enumerate(schedule['initial_local_ids_by_case']):
            for price in PRICES:
                for arm in ctl.ARMS:
                    label = f'{dataset.identifier}--case-{case_index:02d}--price-{ctl.ticks(price):02d}--{arm}'
                    folder = output/'episodes'/label; folder.mkdir(parents=True)
                    source = shuffle if arm.endswith('shuffled') else identity
                    observer = ObservationService(dataset, pool, source)
                    decision_path = folder/'decisions_before_observations.jsonl'
                    initial_path = folder/'initial_model.json'
                    with decision_path.open('x', encoding='utf-8') as decision_file, initial_path.open('x', encoding='utf-8') as initialization_file:
                        # Matched intact/shuffled arms share QMC stream by dataset/case/price.
                        episode_seed = seed(MASTER_SEED, dataset.identifier, case_index, price)
                        episode = ctl.run_episode(dataset.composition[pool], initial, observer, arm, price, BUDGET,
                                                  settings, episode_seed, decision_file, initialization_file)
                    decisions = episode.pop('decisions')
                    episode.update(dataset=dataset.identifier, condition=dataset.condition, library_seed=dataset.library_seed,
                                   case_index=case_index, xrd_price=price, episode_seed=episode_seed,
                                   decisions_count=len(decisions), decision_file_sha256=digest(decision_path),
                                   initial_model_file_sha256=digest(initial_path))
                    history_path = folder/'history_before_scoring.json'
                    write_json(history_path, episode)
                    history_pin = digest(history_path)
                    # Evaluator scoring occurs only after this complete episode is sealed.
                    pool_max = float(dataset.target[pool].max())
                    full_max = float(dataset.target.max())
                    actual = float(max(dataset.target[pool[episode['property_measured']]]))
                    if actual != episode['confirmed_best_observed']:
                        raise ValueError('Episode confirmed endpoint disagrees with paid source rows.')
                    curve = [{'cumulative_cost': event['cumulative_cost'], 'cumulative_cost_ticks': event['cumulative_cost_ticks'],
                              'confirmed_best_observed': event['confirmed_best_observed'],
                              'simple_regret': pool_max-event['confirmed_best_observed'], 'mode': event['mode']}
                             for event in episode['events']]
                    curve.append({'cumulative_cost': BUDGET, 'cumulative_cost_ticks': ctl.ticks(BUDGET),
                                  'confirmed_best_observed': actual, 'simple_regret': pool_max-actual, 'mode': 'unused_budget_flat_extension'})
                    curve_path = folder/'cost_trajectory_after_history_seal.json'
                    write_json(curve_path, {'piecewise_constant_between_receipts': True, 'points': curve,
                        'pool_max_evaluator_only': pool_max, 'history_sha256': history_pin})
                    recommendation = int(episode['final_posterior_recommendation'])
                    record = {'episode_id': label, 'dataset': dataset.identifier, 'condition': dataset.condition,
                        'library_seed': dataset.library_seed, 'case_index': case_index, 'xrd_price': price,
                        'arm': arm, 'units': dataset.units, 'total_budget': BUDGET,
                        'spent': episode['spent'], 'unused': episode['unused'], 'property_count': len(episode['property_measured']),
                        'xrd_count': len(episode['xrd_measured']), 'terminal_best_observed': actual,
                        'terminal_confirmed_simple_regret': pool_max-actual,
                        'full_source_ceiling_regret_context_only': full_max-actual,
                        'pool_to_full_source_ceiling_gap_context_only': full_max-pool_max,
                        'final_recommendation_local': recommendation,
                        'final_recommendation_confirmed': episode['final_posterior_recommendation_confirmed'],
                        'unmeasured_recommendation_regret': pool_max-float(dataset.target[pool[recommendation]]),
                        'kg_recomputations': episode['kg_recomputations'], 'stop_reason': episode['stop_reason'],
                        'initial_cost': episode['initialization']['initial_cost'],
                        'trajectory_file': curve_path.relative_to(output).as_posix(),
                        'history_file': history_path.relative_to(output).as_posix(), 'history_sha256': history_pin}
                    records.append(record)
                    if digest(history_path) != history_pin:
                        raise ValueError('Episode history changed during terminal scoring.')
                    episode_commits[label] = {'history_sha256': history_pin, 'decisions_sha256': digest(decision_path),
                        'initial_model_sha256': digest(initial_path), 'trajectory_sha256': digest(curve_path)}
                    structural_rows.append({'episode_id': label,
                        'integer_costs_reconcile': episode['spent_ticks']+episode['unused_ticks'] == 2050,
                        'property_source_matches_confirmed_endpoint': True,
                        'all_purchased_property_rows_recorded': observer.property_bought == set(episode['property_measured']),
                        'all_purchased_spectral_rows_recorded': observer.spectrum_bought == set(episode['xrd_measured']),
                        'kg_full_loop_no_ei_remainder': episode['no_ei_remainder'] if arm.startswith('repeated_kg') else True,
                        'all_actual_updates_change_model_state': all(event['state_before_sha256'] != event['state_after_sha256'] for event in episode['events'][6:])})
    write_json(output/'records.json', records)
    write_json(output/'summary.json', summarize(records))
    write_json(output/'episode_commit_index.json', episode_commits)
    structural = {'all_episode_structural_checks_pass': all(all(value for key, value in row.items() if key != 'episode_id') for row in structural_rows),
                  'within_pool_derangement': len(set(shuffle.tolist())) == len(pool) and not np.any(shuffle == identity),
                  'all_pool_rows_retained_in_study': len(pool) == pool_size}
    diagnostics = {'all_structural_checks_pass': all(structural.values()), 'structural_checks': structural,
        'episode_structural_checks': structural_rows, 'completed_episodes': len(records),
        'primary_endpoint': 'Terminal confirmed best-observed simple regret at total cost20.5; all initialization and confirmation charged',
        'secondary_endpoint': 'Confirmed regret versus cumulative total cost; unmeasured recommendation quality separate',
        'one_additional_measurement_performance_metric': False, 'automatic_next_run': False,
        'scope': 'Repeated conditional-fitted two-PC KG approximation; not unrestricted property-only missing-parent or fully Bayesian network KG',
        'source_covariance_regularization': 'Fixed1e-8 added once to initially unobserved standardized-score covariance diagonals in pairedEI/KG; latent residual model regularization, not measured physical noise',
        'dependency_scope': 'Three semisynthetic seeds and one measured archive share FeCoNi source; two starts/conditions are dependent descriptive cases',
        'candidate_pool_scope': 'Primary reference is fixed target-free subset optimum, full921 ceiling is context only'}
    write_json(output/'diagnostics.json', diagnostics)
    return diagnostics


def run(config_path, output):
    begin = perf_counter(); config_path = Path(config_path).resolve()
    config = json.loads(config_path.read_text()); validate_config(config)
    with threadpool_limits(limits=1):
        datasets = load_inputs(config_path.parent, config)
        diagnostics = run_study(datasets, config['pool_size'], config['starts'], config['settings'], output)
    if not diagnostics['all_structural_checks_pass'] or diagnostics['completed_episodes'] != config['expected_episodes']:
        raise ValueError('Full-budget study structural/count check failed; preserve, no retry.')
    output = Path(output)
    artifacts = {path.relative_to(output).as_posix(): {'sha256': digest(path), 'bytes': path.stat().st_size}
                 for path in sorted(output.rglob('*')) if path.is_file()}
    write_json(output/'artifact_manifest.json', {'schema_version': SCHEMA,
        'created_at_utc': datetime.now(timezone.utc).isoformat(), 'config_sha256': digest(config_path),
        'implementation_sha256': config['implementation_sha256'], 'input_sha256': config['inputs_sha256'],
        'artifacts': artifacts, 'completed_episodes': diagnostics['completed_episodes'],
        'new_physical_measurements': 0, 'new_independent_physical_libraries': 0})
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
