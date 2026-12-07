"""Reviewed source-bound four-arm planning comparison; generation only on Locust."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import multiprocessing
import os
from pathlib import Path
import platform
from time import perf_counter

import numpy as np
from scipy.spatial.distance import cdist
from threadpoolctl import threadpool_limits

import controller as ctl
import generator as gen
import joint_gp as gp
import rollout


SCHEMA = 'p5_candidate_selection_repair_v1'
SOURCE_FILES = ('generator.py', 'joint_gp.py', 'rollout.py', 'controller.py', 'worker.py',
                'validation_worker.py', 'resource_fixture.py', 'diagnostic_worker.py')
START_SEED = 2026120509
BOOTSTRAP_SEED = 2026120703
SETTINGS = {'pool_size': 702, 'initial_experiments': 6, 'experiment_budget': 20,
    'arms': list(ctl.ARMS), 'kernel': gp.KERNEL_SETTINGS, 'mean_A': gp.MEAN_A, 'mean_B': gp.MEAN_B,
    'start_seed': START_SEED, 'planner_seed': rollout.PLANNER_MASTER, 'bootstrap_seed': BOOTSTRAP_SEED,
    'science_master_seed': gen.SCIENCE_MASTER_SEED, 'science_library_base': gen.SCIENCE_LIBRARY_BASE,
    'fixture_master_seed': gen.FIXTURE_MASTER_SEED, 'fixture_library_base': gen.FIXTURE_LIBRARY_BASE,
    'fixed_production_fantasies': 2048, 'production_policy': ctl.PRODUCTION_POLICY,
    'resource_admission_mode': 'target_only_all_pool_coarse_refine',
    'numerical_validation_family_size': 10, 'shortlist': 16, 'pairs_per_block': 32,
    'fantasy_terminal_estimator': 'RB_final_expected_confirmed_best', 'workers': 8, 'BLAS_threads': 1,
    'maximum_computational_blocks_per_bundle': 4, 'actual_final_experiment': 'analytic_EI_then_observe',
    'json_output_encoding': 'compact_utf8_lossless_float64',
    'decision_payload_storage': 'canonical_prequery_jsonl_with_lossless_history_references',
    'max_science_libraries_by_io': 32,
    'primary_contrasts': ['joint_near_rollout-minus-composition_rollout', 'joint_near_rollout-minus-joint_near_ei',
        'policy_information_interaction'],
    'practical_delta': .05, 'bootstrap_replicates': 20000, 'bootstrap_quantiles': [1/120, 119/120]}


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value):
    Path(path).write_text(json.dumps(ctl.plain(value), separators=(',', ':'), allow_nan=False)+'\n', encoding='utf-8')


def source_pins():
    root = Path(__file__).parent
    return {name: digest(root/name) for name in SOURCE_FILES}


def validate_config(config, phase):
    required = {'schema_version', 'phase', 'inputs_sha256', 'implementation_sha256', 'pool_size',
        'starts', 'library_count', 'expected_episodes', 'settings', 'stage_binding'}
    if set(config) != required or config['schema_version'] != SCHEMA or config['phase'] != phase:
        raise ValueError('Unexpected stage configuration schema.')
    if config['pool_size'] != 702 or config['starts'] != 1 or config['settings'] != SETTINGS:
        raise ValueError('Scientific settings differ from source-bound protocol.')
    if config['implementation_sha256'] != source_pins():
        raise ValueError('Runtime implementation changed before field generation.')
    for name, expected in config['inputs_sha256'].items():
        root = Path(__file__).resolve().parent; path = (root/name).resolve()
        if not path.is_relative_to(root):
            raise ValueError('Input path leaves frozen bundle.')
        if digest(path) != expected:
            raise ValueError('Bound input changed before numerical generation.')
    if phase == 'science' and (config['library_count'] != 32
            or config['expected_episodes'] != 4*config['library_count']):
        raise ValueError('Scientific cohort must remain32 complete four-arm libraries under the prospective IO bound.')
    if phase in ['validation', 'diagnostic'] and (config['library_count'] != 0 or config['expected_episodes'] != 0):
        raise ValueError('Numerical validation is not an efficacy cohort.')


def initial_sets(base):
    rng = np.random.Generator(np.random.PCG64(START_SEED))
    chosen = [int(rng.permutation(len(base))[0])]; distances = cdist(base, base)
    while len(chosen) < 3:
        available = np.setdiff1d(np.arange(len(base)), chosen)
        chosen.append(int(available[np.argmax(distances[np.ix_(available, chosen)].min(axis=1))]))
    return [index for row in chosen for index in [row, len(base)+row]]


class ObservationService:
    def __init__(self, fields, field_sha, region_ids):
        self.fields = fields; self.field_sha = field_sha; self.region_ids = region_ids; self.observed = set()

    def query(self, candidate, paired):
        if candidate in self.observed or not 0 <= candidate < len(self.fields['y']):
            raise ValueError('Duplicate or invalid counted experiment.')
        self.observed.add(candidate); y = float(self.fields['y'][candidate])
        output = {'y': y, 'receipt': {'candidate': candidate, 'region': int(self.region_ids[candidate]),
            'source_fields_sha256': self.field_sha, 'y_value_sha256': gp.array_digest(np.array([y]))}}
        if paired:
            s = float(self.fields['s_near'][candidate]); output['s'] = s
            output['receipt']['s_value_sha256'] = gp.array_digest(np.array([s]))
        return output


def reference_history_decisions(history, commitment_file):
    """Remove duplicate payloads only; every committed byte stays in its JSONL."""
    path = Path(commitment_file); lines = path.read_text(encoding='utf-8').splitlines()
    if len(lines) != len(history['decisions']):
        raise ValueError('Canonical commitment count differs from complete history.')
    references = []
    for index, (line, decision) in enumerate(zip(lines, history['decisions'])):
        expected = dict(decision); expected.pop('decision_sha256')
        if json.loads(line) != expected or sha256(line.encode()).hexdigest() != decision['decision_sha256']:
            raise ValueError('Canonical line does not round-trip the complete decision.')
        reference = {key: decision[key] for key in ['step', 'next_experiment_index', 'candidate',
            'state_before_sha256', 'vectors_sha256', 'decision_sha256']}
        references.append(reference | {'evidence_line_1based': index+1})
    return history | {'decisions': references, 'decision_payload_storage': {
        'format': 'canonical_prequery_jsonl_v1', 'path': path.name, 'sha256': digest(path),
        'line_count': len(lines), 'line_indexing': '1-based',
        'line_digest': 'SHA256 UTF8 complete line excluding newline'}}


def resolve_history_decisions(history, history_file):
    """Saved-only lossless resolver; no posterior fitting or field generation."""
    storage = history['decision_payload_storage']; root = Path(history_file).resolve().parent
    path = (root/storage['path']).resolve()
    if not path.is_relative_to(root) or digest(path) != storage['sha256']:
        raise ValueError('Canonical decision file changed or leaves its episode.')
    lines = path.read_text(encoding='utf-8').splitlines()
    if len(lines) != storage['line_count'] or len(lines) != len(history['decisions']):
        raise ValueError('Canonical decision line count changed.')
    complete = []
    for index, reference in enumerate(history['decisions']):
        if reference['evidence_line_1based'] != index+1:
            raise ValueError('Canonical decision reference order changed.')
        line = lines[index]; row = json.loads(line); line_sha = sha256(line.encode()).hexdigest()
        if line_sha != reference['decision_sha256']:
            raise ValueError('Canonical decision line hash changed.')
        row['decision_sha256'] = line_sha
        if any(row[key] != value for key, value in reference.items() if key != 'evidence_line_1based'):
            raise ValueError('Canonical decision reference headers changed.')
        complete.append(row)
    return complete


_CACHE = None
_THREAD_LIMIT = None


def initialize_episode_worker(base):
    global _CACHE, _THREAD_LIMIT
    _THREAD_LIMIT = threadpool_limits(limits=1)
    priors, factors = gp.build_priors(base); prior = priors['near']
    models = {name: rollout.GaussianModel(prior, name == 'near') for name in ['composition', 'near']}
    _CACHE = (prior, models, initial_sets(base))


def episode_task(task):
    prior, models, initial = _CACHE
    field_path, output_root, library_seed, arm, fantasies = task
    field_path = Path(field_path); root = Path(output_root)
    folder = root/'episodes'/f'{library_seed}-{arm}'; folder.mkdir(parents=True, exist_ok=False)
    with np.load(field_path, allow_pickle=False) as archive:
        fields = {name: archive[name] for name in archive.files}
    observer = ObservationService(fields, digest(field_path), prior.region_ids)
    paired = arm.startswith('joint_near'); model = models['near' if paired else 'composition']
    def audit_sink(count, audits):
        bindings = []
        for block, data in audits.items():
            path = folder/f'planning-audit-{count}-{block}.npz'; np.savez_compressed(path, **data)
            bindings.append({'block_id': block, 'path': path.relative_to(root).as_posix(), 'sha256': digest(path)})
        return bindings
    def table_sink(count, tables):
        path = folder/f'policy-tables-{count}.npz'; np.savez_compressed(path, **tables)
        return {'path': path.relative_to(root).as_posix(), 'sha256': digest(path),
            'format': 'candidate_policy_tables_v1', 'arrays': {key: {'dtype': str(value.dtype),
                'shape': list(value.shape), 'sha256': gp.array_digest(value)} for key, value in tables.items()}}
    def heartbeat(count):
        path = os.environ.get('P5_PROGRESS_PATH')
        if path:
            record = json.dumps({'library_seed': library_seed, 'arm': arm, 'experiment_count': count})+'\n'
            handle = os.open(path, os.O_WRONLY|os.O_CREAT|os.O_APPEND, 0o600)
            try:
                os.write(handle, record.encode())
            finally:
                os.close(handle)
    began = perf_counter()
    with (folder/'prequery_decisions.jsonl').open('w', encoding='utf-8') as commits:
        history, vectors = ctl.run_episode(prior, model, initial, observer, arm, fantasies,
            library_seed, commits, audit_sink, heartbeat, table_sink)
    history = reference_history_decisions(history, folder/'prequery_decisions.jsonl')
    write_json(folder/'history.json', history)  # Seal before evaluator reads pool maximum.
    np.savez_compressed(folder/'forecasts.npz', **vectors)
    record = {'library_seed': library_seed, 'case_index': 0, 'arm': arm,
        'production_policy': ctl.PRODUCTION_POLICY,
        'terminal_best_observed': history['terminal_best_observed'], 'experiments_used': 20,
        'property_count': history['property_count'], 'characterization_count': history['characterization_count'],
        'history_file': (folder/'history.json').relative_to(root).as_posix(),
        'history_sha256': digest(folder/'history.json'), 'sourcefieldhash': digest(field_path),
        'snapshot_file': (folder/'forecasts.npz').relative_to(root).as_posix(),
        'evaluator_field_file': field_path.relative_to(root).as_posix(),
        'experiments_A': int(np.sum(prior.region_ids[history['observed_candidates']] == 0)),
        'elapsed_seconds': perf_counter()-began}
    write_json(folder/'sealed_episode_summary.json', record)
    return record


def score_saved_episodes(records, output):
    """Evaluator runs only after ALL complete controller histories are sealed."""
    root = Path(output)
    for record in records:
        if digest(root/record['history_file']) != record['history_sha256']:
            raise ValueError('An episode history changed before global evaluator phase.')
    scored = []
    for record in records:
        with np.load(root/record['evaluator_field_file'], allow_pickle=False) as archive:
            target = archive['y']
        target_max = float(target.max()); target_min = float(target.min())
        history_path = root/record['history_file']; history = json.loads(history_path.read_text())
        trajectory = [{'experiment_count': event['experiment_index'],
            'confirmed_best_observed': event['confirmed_best_observed'],
            'confirmed_simple_regret': target_max-event['confirmed_best_observed']} for event in history['events']]
        trajectory_path = history_path.parent/'trajectory.json'; write_json(trajectory_path, trajectory)
        row = record | {'terminal_confirmed_simple_regret': target_max-record['terminal_best_observed'],
            'pool_maximum_evaluator_only': target_max, 'pool_minimum_evaluator_only': target_min,
            'trajectory_file': trajectory_path.relative_to(root).as_posix()}
        write_json(history_path.parent/'record.json', row); scored.append(row)
    return scored


def seal_artifacts(output, config, config_sha, began, completed_episodes, environment=None):
    output = Path(output)
    artifacts = {path.relative_to(output).as_posix(): {'sha256': digest(path), 'bytes': path.stat().st_size}
        for path in output.rglob('*') if path.is_file()
            and path not in {output/'artifact_manifest.json', output/'execution_environment.json'}}
    manifest = {'config_sha256': config_sha, 'implementation_sha256': config['implementation_sha256'],
        'input_sha256': config['inputs_sha256'], 'artifacts': artifacts, 'completed_episodes': completed_episodes,
        'new_physical_measurements': 0}
    write_json(output/'artifact_manifest.json', manifest)
    native = {}
    if os.name != 'nt':
        import resource
        native = {'peak_rss_native': int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),
                  'peak_rss_native_units': 'LinuxKiB_parent_only; aggregate tree reported separately'}
    write_json(output/'execution_environment.json', {'artifact_manifest_sha256': digest(output/'artifact_manifest.json'),
        'elapsed_seconds': perf_counter()-began, 'platform': platform.platform(), 'worker_processes_maximum': 8,
        'BLAS_threads_per_process': 1, **native, **(environment or {})})


def run_study(library_count, fantasies, output, *, purpose, library_seed_base, master_seed):
    root = Path(output); root.mkdir(parents=True, exist_ok=False)
    base = gp.ternary_grid(); priors, factors = gp.build_priors(base); prior = priors['near']
    initial = initial_sets(base)
    common_models = {name: rollout.GaussianModel(prior, name == 'near') for name in ['composition', 'near']}
    write_json(root/'geometry_and_initial_sets.json', {'base_composition': base, 'region_ids': prior.region_ids,
        'initial_by_case': [initial], 'start_seed': START_SEED, 'pool_size': 702})
    np.savez_compressed(root/'known_priors.npz', composition=prior.composition, region_ids=prior.region_ids,
        y_mean=prior.y_mean, ky=prior.ky, ks=prior.ks, kys=prior.kys,
        factor_target=common_models['composition'].factor, factor_joint=common_models['near'].factor, **factors)
    folder = root/'evaluator_only'; folder.mkdir()
    tasks = []; seeds = list(range(library_seed_base, library_seed_base+library_count))
    for seed in seeds:
        fields = gen.generate_library(factors, seed, purpose=purpose, master_seed=master_seed)
        path = folder/f'library-{seed}.npz'; np.savez_compressed(path, **fields)
        for arm in ctl.ARMS:
            tasks.append((str(path), str(root), seed, arm, fantasies))
    write_json(root/'source_fields_seal_before_episodes.json', {
        path.name: {'sha256': digest(path), 'bytes': path.stat().st_size} for path in folder.glob('*.npz')})
    with ProcessPoolExecutor(max_workers=8, mp_context=multiprocessing.get_context('spawn'),
            initializer=initialize_episode_worker, initargs=(base,)) as pool:
        records = list(pool.map(episode_task, tasks, chunksize=1))
    write_json(root/'all_histories_sealed_before_evaluation.json', [
        {'history_file': row['history_file'], 'history_sha256': row['history_sha256']} for row in records])
    records = score_saved_episodes(records, root)
    write_json(root/'records.json', records)
    summary, primary = summarize(records, seeds)
    write_json(root/'summary.json', summary); write_json(root/'primary_contrasts.json', primary)
    checks = {'complete_cohort': len(records) == 4*library_count,
        'exact_twenty_counted_experiments': all(row['property_count'] == 20 for row in records),
        'structure_observed_after_counted_choice_only': all(row['characterization_count'] ==
            (20 if row['arm'].startswith('joint_near') else 0) for row in records)}
    write_json(root/'diagnostics.json', {'all_structural_checks_pass': all(checks.values()), 'checks': checks,
        'completed_episodes': len(records), 'production_fantasies': fantasies,
        'new_physical_measurements': 0, 'evaluator_scoring_after_all_histories_sealed': True})
    if not all(checks.values()):
        raise ValueError('Structural cohort failure; no retry.')
    return records


def summarize(records, seeds):
    arms = {arm: {'mean_terminal_confirmed_simple_regret': float(np.mean([
        row['terminal_confirmed_simple_regret'] for row in records if row['arm'] == arm])),
        'episodes': sum(row['arm'] == arm for row in records)} for arm in ctl.ARMS}
    rng = np.random.Generator(np.random.PCG64(BOOTSTRAP_SEED))
    resamples = rng.integers(0, len(seeds), size=(20000, len(seeds)), dtype=np.int64)
    primary = {'endpoint': 'terminal_confirmed_simple_regret_after20', 'library_seeds': seeds,
        'bootstrap_seed': BOOTSTRAP_SEED, 'resample_indices_sha256': gp.array_digest(resamples),
        'approximate_simultaneous_quantiles': [1/120, 119/120], 'primary_family_size': 3,
        'practical_delta': .05, 'contrasts': {}}
    definitions = [
        ('joint_near_rollout-minus-composition_rollout', -.05),
        ('joint_near_rollout-minus-joint_near_ei', -.05),
        ('policy_information_interaction', 0.)]
    for key, threshold in definitions:
        deltas = []
        for seed in seeds:
            rows = {row['arm']: row for row in records if row['library_seed'] == seed}
            values = {arm: rows[arm]['terminal_confirmed_simple_regret'] for arm in ctl.ARMS}
            if key == 'policy_information_interaction':
                delta = ((values['joint_near_rollout']-values['composition_rollout'])-
                         (values['joint_near_ei']-values['composition_ei']))
            else:
                reference = key.split('-minus-')[1]
                delta = values['joint_near_rollout']-values[reference]
            deltas.append(delta)
        values = np.asarray(deltas)
        bounds = np.quantile(values[resamples].mean(axis=1), [1/120, 119/120], method='linear')
        row = {'mean': float(values.mean()), 'registered_threshold': threshold,
            'seed_level_deltas': deltas, 'approximate_simultaneous_interval': bounds.tolist(),
            'registered_effect_supported': bool(bounds[1] < threshold)}
        if key != 'policy_information_interaction':
            row.update(registered_worthwhile_effect_supported=bool(bounds[1] < -.05),
                registered_worthwhile_effect_excluded_at_approximate_precision=bool(bounds[0] > -.05))
        else:
            row.update(negative_interaction_supported=bool(bounds[1] < 0.))
        primary['contrasts'][key] = row
    primary['both_registered_worthwhile_effects_supported'] = all(
        primary['contrasts'][key]['registered_effect_supported'] for key, _ in definitions[:2])
    primary['policy_information_interaction_supported'] = primary['contrasts']['policy_information_interaction']['registered_effect_supported']
    primary['ei_specific_interaction_supported'] = (primary['both_registered_worthwhile_effects_supported']
        and primary['policy_information_interaction_supported'])
    primary['EI_specific_structural_increment_supported'] = primary['ei_specific_interaction_supported']
    return {'arms': arms, 'independent_gp_libraries': len(seeds),
        'production_policy': ctl.PRODUCTION_POLICY,
        'scope': 'Known-prior scalar-structure synthetic mechanism; no universal or physical-transfer claim'}, primary


def main():
    parser = ArgumentParser(); parser.add_argument('--config', required=True); parser.add_argument('--output', required=True)
    args = parser.parse_args(); config_path = Path(args.config); config = json.loads(config_path.read_text())
    validate_config(config, 'science')
    binding = config['stage_binding']; root = Path(__file__).resolve().parent
    for name in ['validation_summary', 'validation_certificate', 'full_rehearsal']:
        path = (root/binding[name+'_path']).resolve()
        if not path.is_relative_to(root) or digest(path) != binding[name+'_sha256']:
            raise ValueError('Scientific prerequisite certificate changed.')
    validation = json.loads((root/binding['validation_summary_path']).read_text())
    certificate = json.loads((root/binding['validation_certificate_path']).read_text())
    rehearsal = json.loads((root/binding['full_rehearsal_path']).read_text())
    algorithms = {name: source_pins()[name] for name in ['generator.py', 'joint_gp.py', 'rollout.py', 'controller.py']}
    if (certificate.get('status') != 'pass' or not certificate.get('all_independent_checks_pass')
            or not certificate.get('all_numerical_checks_pass') or certificate.get('source_algorithm_hashes') != algorithms
            or certificate.get('validated_algorithm_sha256') != algorithms
            or certificate.get('chosen_fantasies') != binding['chosen_fantasies']
            or certificate.get('chosen_fantasies') != 2048
            or certificate.get('production_policy') != ctl.PRODUCTION_POLICY
            or certificate.get('full_rehearsal_sha256') != binding['full_rehearsal_sha256']
            or certificate.get('library_count') != validation['chosen_library_count']):
        raise ValueError('Independent validation certificate did not approve this algorithm/fidelity.')
    if (not validation['all_numerical_checks_pass'] or not validation['full_rehearsal_all_resource_checks_pass']
            or validation['phase1_status'] != 'pass' or config['library_count'] != validation['chosen_library_count']
            or validation['chosen_fantasies'] != 2048 or binding['chosen_fantasies'] != 2048
            or validation['production_policy'] != ctl.PRODUCTION_POLICY
            or validation['full_rehearsal_sha256'] != binding['full_rehearsal_sha256']):
        raise ValueError('Scientific fidelity/cohort are not those independently validated.')
    if (not rehearsal.get('all_resource_checks_pass') or rehearsal['fantasies'] != binding['chosen_fantasies']
            or rehearsal['chosen_shape'] != {'pool_size': 702, 'library_count': config['library_count'], 'starts': 1}
            or rehearsal['implementation_sha256_before'] != source_pins()
            or rehearsal['implementation_sha256_after'] != source_pins()
            or rehearsal['expected_episodes'] != config['expected_episodes']):
        raise ValueError('Complete source-bound resource rehearsal did not pass for this cohort.')
    began = perf_counter()
    from resource_fixture import MemoryMonitor
    with MemoryMonitor() as memory:
        records = run_study(config['library_count'], binding['chosen_fantasies'], args.output,
            purpose='scientific', library_seed_base=gen.SCIENCE_LIBRARY_BASE, master_seed=gen.SCIENCE_MASTER_SEED)
    if memory.peak > 12*1024**3:
        raise ValueError('Scientific process-tree memory exceeded the reviewed safety bound.')
    seal_artifacts(args.output, config, digest(config_path), began, len(records), memory.evidence())


if __name__ == '__main__':
    for variable in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']:
        os.environ[variable] = '1'
    with threadpool_limits(limits=1):
        main()
