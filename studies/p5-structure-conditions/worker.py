"""Known-Gaussian bridge: conditional structural information and full EI episodes."""
from argparse import ArgumentParser
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import sys
from time import perf_counter

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.spatial.distance import cdist
from threadpoolctl import threadpool_limits

import controller as ctl
import generator as gen
import joint_gp as gp


SCHEMA = 'p5_known_gaussian_structure_conditions_v1'
START_SEED = 2026120502
BOOTSTRAP_SEED = 2026120507
BOOTSTRAP_REPLICATES = 20000
SETTINGS = {'geometry_denominator': 25, 'kernel': gp.KERNEL_SETTINGS,
    'regimes': list(gp.REGIMES), 'rhos': list(gp.RHOS), 'experiment_budget': 20,
    'initial_experiments': 6, 'scientific_master_seed': gen.SCIENCE_MASTER_SEED,
    'scientific_library_seed_base': gen.SCIENCE_LIBRARY_BASE,
    'start_seed': START_SEED, 'bootstrap_seed': BOOTSTRAP_SEED,
    'bootstrap_replicates': BOOTSTRAP_REPLICATES,
    'primary_interval_quantiles': [.0125, .9875],
    'rng_bit_generator': 'PCG64', 'bootstrap_resample_dtype': 'int64', 'quantile_method': 'linear',
    'forecast_storage': 'content_addressed_float64_exact_prequery_row_hashes'}
SOURCE_FILES = ('generator.py', 'joint_gp.py', 'controller.py', 'worker.py')


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def validate_config(config):
    if set(config) != {'schema_version', 'inputs_sha256', 'implementation_sha256', 'pool_size', 'starts',
                       'library_count', 'expected_episodes', 'settings'}:
        raise ValueError('Unexpected structural-conditions config fields.')
    if (config['schema_version'] != SCHEMA or config['inputs_sha256'] != {}
            or config['pool_size'] != 351 or (config['library_count'], config['starts']) not in [(32, 2), (32, 1), (16, 1)]
            or config['settings'] != SETTINGS
            or config['expected_episodes'] != config['library_count']*config['starts']*len(gp.REGIMES)*len(gp.RHOS)*len(ctl.ARMS)):
        raise ValueError('Config differs from registered source-free known-Gaussian study.')
    if set(config['implementation_sha256']) != set(SOURCE_FILES):
        raise ValueError('Scientific source pin set differs.')
    for name, expected in config['implementation_sha256'].items():
        if digest(Path(__file__).parent/name) != expected:
            raise ValueError('Scientific source changed before geometry or Gaussian field generation.')


def initial_sets(composition, starts):
    rng = np.random.Generator(np.random.PCG64(START_SEED))
    anchors = rng.permutation(len(composition))[:starts]
    distance = cdist(composition, composition)
    result = []
    for anchor in anchors:
        chosen = [int(anchor)]
        while len(chosen) < 6:
            eligible = np.array(sorted(set(range(len(composition)))-set(chosen)), int)
            chosen.append(int(eligible[np.argmax(distance[np.ix_(eligible, chosen)].min(axis=1))]))
        result.append(chosen)
    return anchors.tolist(), result


def stack_digest(stacks):
    return sha256('|'.join(key+':'+gp.array_digest(stacks[key]) for key in ctl.VECTOR_KEYS).encode()).hexdigest()


def store_vectors(root, stacks):
    key = stack_digest(stacks)
    folder = root/'vector_store'; folder.mkdir(exist_ok=True)
    path = folder/(key+'.npz')
    if path.exists():
        with np.load(path, allow_pickle=False) as archive:
            if set(archive.files) != set(ctl.VECTOR_KEYS) or stack_digest({name: archive[name] for name in ctl.VECTOR_KEYS}) != key:
                raise ValueError('Existing shared forecast object differs from its exact content hash.')
    else:
        np.savez_compressed(path, **stacks)
    return path.relative_to(root).as_posix(), digest(path), key


class ObservationService:
    """Private field vectors; scalar Y/S values are revealed only after selection."""
    def __init__(self, target, source, source_fields_sha256):
        self.target = np.asarray(target); self.source = np.asarray(source)
        self.source_fields_sha256 = source_fields_sha256
        self.property_observed = set(); self.structure_observed = set()

    def query(self, index, receive_structure):
        if not isinstance(index, (int, np.integer)) or not 0 <= index < len(self.target) or index in self.property_observed:
            raise ValueError('Invalid or duplicate synthesized candidate.')
        index = int(index); self.property_observed.add(index)
        value = float(self.target[index])
        result = {'y': value, 'receipt': {'candidate': index, 'source_fields_sha256': self.source_fields_sha256,
                  'y_value_sha256': gp.array_digest(np.array([value], dtype=float))}}
        if receive_structure:
            self.structure_observed.add(index); structure = float(self.source[index]); result['s'] = structure
            result['receipt']['s_value_sha256'] = gp.array_digest(np.array([structure], dtype=float))
        return result


def mechanistic_diagnostics(priors, initial):
    records = []
    for regime, prior in priors.items():
        for case_index, observed in enumerate(initial):
            baseline = gp.posterior(prior, observed, np.zeros(len(observed)), use_structure=False)
            unknown = np.array(sorted(set(range(len(prior.composition)))-set(observed)), int)
            for rho in gp.RHOS:
                cross, residual = gp.source_innovation_covariance(prior, observed, rho)
                cross = cross[unknown]
                factor = cho_factor(residual, lower=True)
                reduction = np.sum(cross*cho_solve(factor, cross.T).T, axis=1)
                records.append({'regime': regime, 'rho': rho, 'case_index': case_index,
                    'conditional_cross_covariance_frobenius_norm': float(np.linalg.norm(cross)),
                    'mean_conditional_variance_reduction': float(reduction.mean()),
                    'relative_mean_variance_reduction': float(reduction.mean()/baseline['variance'][unknown].mean()),
                    'minimum_residual_source_eigenvalue': float(np.linalg.eigvalsh(residual).min()),
                    'minimum_diagonal_variance_reduction': float(reduction.min()),
                    'numerical_psd_tolerance': 1e-8,
                    'analytic_conditional_redundancy': rho == 0. or regime == 'proportional',
                    'scope': 'Known-prior algebra before fields; no optimizer-performance gate'})
    return records


def summarize(records, library_seeds):
    cells = {}; paired = {}
    for regime in gp.REGIMES:
        cells[regime] = {}
        for rho in gp.RHOS:
            rows = [row for row in records if row['regime'] == regime and row['rho'] == rho]
            values = {}
            for arm in ctl.ARMS:
                group = [row for row in rows if row['arm'] == arm]
                values[arm] = {'mean_terminal_confirmed_simple_regret': float(np.mean([row['terminal_confirmed_simple_regret'] for row in group])),
                    'mean_terminal_best_observed': float(np.mean([row['terminal_best_observed'] for row in group])),
                    'optimum_found': sum(row['terminal_confirmed_simple_regret'] == 0. for row in group), 'episodes': len(group)}
            seed_deltas = []
            for library_seed in library_seeds:
                by_arm = {arm: sorted([row for row in rows if row['library_seed'] == library_seed and row['arm'] == arm], key=lambda row: row['case_index']) for arm in ctl.ARMS}
                if [row['case_index'] for row in by_arm['composition_ei']] != [row['case_index'] for row in by_arm['joint_ei']]:
                    raise ValueError('Library-level matched-start identities differ.')
                deltas = [joint['terminal_confirmed_simple_regret']-comp['terminal_confirmed_simple_regret']
                          for joint, comp in zip(by_arm['joint_ei'], by_arm['composition_ei'])]
                seed_deltas.append(float(np.mean(deltas)))
            key = regime+'/'+str(rho)
            paired[key] = np.array(seed_deltas)
            cells[regime][str(rho)] = {'arms': values, 'mean_joint_minus_composition_terminal_regret': float(np.mean(seed_deltas)),
                'seed_level_deltas': seed_deltas, 'independent_gp_libraries': len(library_seeds),
                'library_seeds': list(library_seeds), 'starts_nested_within_library': True}
    rng = np.random.Generator(np.random.PCG64(BOOTSTRAP_SEED))
    resamples = rng.integers(0, len(library_seeds), size=(BOOTSTRAP_REPLICATES, len(library_seeds)), dtype=np.int64)
    primary = {'endpoint': 'Confirmed terminal simple regret after20 counted synthesis/property experiments',
        'family_size': 2, 'interval_method': '20,000 shared whole-library paired percentile resamples; Bonferroni approximate95% simultaneous intervals',
        'quantiles': [.0125, .9875], 'bootstrap_seed': BOOTSTRAP_SEED,
        'resample_indices_sha256': gp.array_digest(resamples), 'contrasts': {}}
    for rho in [.5, 1.]:
        values = paired['distinct_scales/'+str(rho)]
        interval = np.quantile(values[resamples].mean(axis=1), [.0125, .9875], method='linear')
        primary['contrasts']['distinct_scales/rho'+str(rho)+'/joint-minus-composition'] = {
            'mean': float(values.mean()), 'approximate_simultaneous_interval': interval.tolist(),
            'negative_libraries': int(np.sum(values < -1e-12)), 'tied_libraries': int(np.sum(np.abs(values) <= 1e-12)),
            'positive_libraries': int(np.sum(values > 1e-12)), 'seed_level_deltas': values.tolist(),
            'independent_gp_libraries': len(library_seeds)}
    return cells, primary


def run_study(library_count, starts, output, *, purpose, library_seed_base, master_seed, composition=None):
    output = Path(output); output.mkdir(parents=True, exist_ok=False)
    if composition is not None and purpose != 'fabricated_fixture':
        raise ValueError('Scientific study must use the exact registered full ternary grid.')
    x = gp.ternary_grid() if composition is None else np.asarray(composition, float)
    priors = gp.build_priors(x); factors = gen.sampling_factors(priors)
    anchors, initial = initial_sets(x, starts)
    write_json(output/'geometry_and_initial_sets.json', {'composition': x.tolist(), 'pool_size': len(x),
        'anchors': anchors, 'initial_by_case': initial, 'start_seed': START_SEED,
        'geometry_scope': 'Full procedural abstract ternary grid; no physical archive or target-based pool selection'})
    np.savez_compressed(output/'known_priors.npz', composition=x,
        kz=priors['proportional'].kz, ku_proportional=priors['proportional'].ku,
        ku_distinct_scales=priors['distinct_scales'].ku, ky_proportional=priors['proportional'].ky,
        ky_distinct_scales=priors['distinct_scales'].ky,
        factor_z=factors['z'], factor_u_proportional=factors['u_proportional'], factor_u_distinct=factors['u_distinct'])
    write_json(output/'prior_metadata.json', {regime: prior.metadata | {'fingerprint': prior.fingerprint} for regime, prior in priors.items()})
    write_json(output/'mechanistic_known_covariance_diagnostics.json', mechanistic_diagnostics(priors, initial))
    fields_dir = output/'evaluator_only'; fields_dir.mkdir()
    records = []; commits = {}; controls = []; baseline_paths = {}; source_pins = {}
    library_seeds = [library_seed_base+offset for offset in range(library_count)]
    for library_seed in library_seeds:
        fields = gen.generate_library(priors, factors, library_seed, purpose=purpose, master_seed=master_seed)
        fields_path = fields_dir/f'library-{library_seed}.npz'
        np.savez_compressed(fields_path, **fields); fields_pin = digest(fields_path)
        source_pins[str(library_seed)] = {'file': fields_path.relative_to(output).as_posix(), 'sha256': fields_pin}
    source_index_path = output/'source_fields_index_before_episodes.json'
    write_json(source_index_path, {'library_seeds': library_seeds, 'purpose': purpose,
        'master_seed': master_seed, 'source_pins': source_pins,
        'scope': 'All latent field libraries sealed before any optimizer episode; source couplings are deterministic functions of these fields'})
    source_cohort_pin = digest(source_index_path)
    for library_seed in library_seeds:
        fields_path = output/source_pins[str(library_seed)]['file']
        fields_pin = source_pins[str(library_seed)]['sha256']
        if digest(fields_path) != fields_pin:
            raise ValueError('Globally sealed source field changed before optimizer use.')
        with np.load(fields_path, allow_pickle=False) as archive:
            fields = {key: archive[key] for key in archive.files}
        for regime, prior in priors.items():
            target = fields['y_'+regime]
            for rho in gp.RHOS:
                source = gen.source_field(fields, rho)
                for case_index, chosen_initial in enumerate(initial):
                    for arm in ctl.ARMS:
                        label = f'lib-{library_seed}--{regime}--rho-{rho}--case-{case_index:02d}--{arm}'
                        folder = output/'episodes'/label; folder.mkdir(parents=True)
                        observer = ObservationService(target, source, fields_pin)
                        decision_path = folder/'decisions_before_observations.jsonl'
                        with decision_path.open('x', encoding='utf-8') as decision_file:
                            episode = ctl.run_episode(prior, chosen_initial, observer, arm, rho, decision_file)
                        stacks = episode.pop('vectors')
                        decisions = episode.pop('decisions')
                        vector_file, vector_pin, content_hash = store_vectors(output, stacks)
                        for step, decision in enumerate(decisions):
                            if ctl.vector_digest({key: stacks[key][step] for key in ctl.VECTOR_KEYS}) != decision['vectors_sha256']:
                                raise ValueError('Saved forecast vectors differ from a pre-query row commitment.')
                        episode.update(library_seed=library_seed, case_index=case_index,
                            source_field_file=fields_path.relative_to(output).as_posix(), source_field_sha256=fields_pin,
                            decision_file_sha256=digest(decision_path), snapshot_file=vector_file,
                            snapshot_file_sha256=vector_pin, snapshot_content_sha256=content_hash,
                            prior_fingerprint=prior.fingerprint)
                        episode['source_cohort_before_episodes_sha256'] = source_cohort_pin
                        history_path = folder/'history_before_scoring.json'; write_json(history_path, episode)
                        history_pin = digest(history_path)
                        # Evaluator-only source target extrema after all20 observations are committed.
                        maximum = float(target.max()); actual = float(max(event['observed_y'] for event in episode['events']))
                        curve_path = folder/'experiment_count_trajectory_after_history_seal.json'
                        points = [{'experiment_count': event['experiment_index'], 'confirmed_best_observed': event['confirmed_best_observed'],
                                   'simple_regret': maximum-event['confirmed_best_observed']} for event in episode['events']]
                        write_json(curve_path, {'history_sha256': history_pin, 'points': points, 'pool_max_evaluator_only': maximum})
                        path_ids = [event['candidate'] for event in episode['events']]
                        path_key = (library_seed, regime, case_index)
                        if arm == 'composition_ei':
                            if path_key in baseline_paths and baseline_paths[path_key] != path_ids:
                                raise ValueError('Composition-only trajectory changed across coupling with exactly fixedY.')
                            baseline_paths[path_key] = path_ids
                        if arm == 'joint_ei' and (rho == 0. or regime == 'proportional'):
                            if path_ids != baseline_paths[path_key]:
                                raise ValueError('Analytically redundant source changed the exact full optimizer trajectory.')
                            controls.append({'library_seed': library_seed, 'regime': regime, 'rho': rho,
                                'case_index': case_index, 'exact_trajectory_identity': True})
                        recommendation = episode['final_posterior_recommendation']
                        records.append({'episode_id': label, 'library_seed': library_seed, 'regime': regime, 'rho': rho,
                            'case_index': case_index, 'arm': arm, 'terminal_confirmed_simple_regret': maximum-actual,
                            'terminal_best_observed': actual, 'experiments_used': episode['experiments_used'],
                            'property_count': len(episode['property_measured']), 'characterization_count': len(episode['characterization_measured']),
                            'history_file': history_path.relative_to(output).as_posix(), 'history_sha256': history_pin,
                            'trajectory_file': curve_path.relative_to(output).as_posix(), 'sourcefieldhash': fields_pin,
                            'source_field_file': fields_path.relative_to(output).as_posix(), 'snapshot_file': vector_file,
                            'snapshot_sha256': vector_pin, 'snapshot_content_sha256': content_hash,
                            'posterior_recommendation_regret_separate': maximum-float(target[recommendation]),
                            'posterior_recommendation_confirmed': episode['final_recommendation_confirmed'],
                            'pool_max_evaluator_only': maximum, 'units': 'dimensionless known-Gaussian property units'})
                        if digest(history_path) != history_pin or digest(fields_path) != fields_pin:
                            raise ValueError('Committed source/history changed during evaluator scoring.')
                        commits[label] = {'history_sha256': history_pin, 'decisions_sha256': digest(decision_path),
                            'snapshot_sha256': vector_pin, 'trajectory_sha256': digest(curve_path)}
    summary, primary = summarize(records, library_seeds)
    write_json(output/'records.json', records); write_json(output/'summary.json', summary)
    write_json(output/'primary_contrasts.json', primary)
    write_json(output/'episode_commit_index.json', commits); write_json(output/'source_fields_index.json', source_pins)
    if digest(source_index_path) != source_cohort_pin:
        raise ValueError('Global source cohort seal changed during optimization/scoring.')
    expected = library_count*starts*len(gp.REGIMES)*len(gp.RHOS)*len(ctl.ARMS)
    checks = {'all_registered_episodes_complete': len(records) == expected,
        'all_exactly20_unique_property_experiments': all(row['property_count'] == row['experiments_used'] == 20 for row in records),
        'structure_only_after_synthesis': all(row['characterization_count'] == (20 if row['arm'] == 'joint_ei' else 0) for row in records),
        'all_registered_redundant_control_paths_identical': len(controls) == library_count*starts*4,
        'source_fields_not_empirically_normalized': True, 'no_external_data_or_physical_assays': True}
    diagnostics = {'all_structural_checks_pass': all(checks.values()), 'structural_checks': checks,
        'completed_episodes': len(records), 'independent_gp_libraries': library_count, 'starts_per_library': starts,
        'control_trajectory_identities': controls, 'unique_forecast_objects': len(list((output/'vector_store').glob('*.npz'))),
        'primary_endpoint': 'Confirmed terminal simple regret at20 expensive synthesis/property experiments',
        'primary_family': 'Two distinct-scale pairedjoint-minus-composition contrasts at rho.5 and1',
        'scalar_structure_scope': 'Abstract co-located Gaussian characterization variable; not measured/simulated physicalXRD',
        'prior_scope': 'Correctly specified known covariance andzero observation noise; model learning/misspecification not tested',
        'no_empirical_field_scaling': True, 'isolated_next_action_performance_gate': False,
        'automatic_further_scientific_start': False, 'new_physical_measurements': 0}
    write_json(output/'diagnostics.json', diagnostics)
    return diagnostics


def run(config_path, output):
    begin = perf_counter(); config_path = Path(config_path).resolve()
    config = json.loads(config_path.read_text()); validate_config(config)
    with threadpool_limits(limits=1):
        result = run_study(config['library_count'], config['starts'], output, purpose='scientific',
            library_seed_base=gen.SCIENCE_LIBRARY_BASE, master_seed=gen.SCIENCE_MASTER_SEED)
    if not result['all_structural_checks_pass'] or result['completed_episodes'] != config['expected_episodes']:
        raise ValueError('Known-Gaussian study integrity/count check failed; preserve without retry.')
    output = Path(output)
    artifacts = {path.relative_to(output).as_posix(): {'sha256': digest(path), 'bytes': path.stat().st_size}
                 for path in sorted(output.rglob('*')) if path.is_file()}
    write_json(output/'artifact_manifest.json', {'schema_version': SCHEMA,
        'created_at_utc': datetime.now(timezone.utc).isoformat(), 'config_sha256': digest(config_path),
        'implementation_sha256': config['implementation_sha256'], 'input_sha256': {}, 'artifacts': artifacts,
        'completed_episodes': result['completed_episodes'], 'independent_gp_libraries': config['library_count'],
        'expensive_experiments_per_episode': 20, 'new_physical_measurements': 0})
    import resource
    environment = {'python': sys.version, 'numpy': np.__version__, 'platform': platform.platform(),
        'hostname': platform.node(), 'pid': os.getpid(), 'elapsed_seconds': perf_counter()-begin,
        'peak_rss_native': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, 'peak_rss_native_units': 'Linux KiB',
        'artifact_manifest_sha256': digest(output/'artifact_manifest.json')}
    write_json(output/'execution_environment.json', environment)
    return environment


if __name__ == '__main__':
    parser = ArgumentParser(); parser.add_argument('--config', required=True); parser.add_argument('--output', required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.config, args.output), allow_nan=False))
