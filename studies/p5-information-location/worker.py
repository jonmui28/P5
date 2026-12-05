"""Information location under matched target and characterization marginal laws."""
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


SCHEMA = 'p5_information_location_v1'
START_SEED = 2026120509
BOOTSTRAP_SEED = 2026120510
SETTINGS = {'geometry_denominator': 25, 'independent_identical_regions': 2, 'kernel': gp.KERNEL_SETTINGS,
    'known_mean_A': gp.MEAN_A, 'known_mean_B': gp.MEAN_B, 'arms': list(ctl.ARMS),
    'experiment_budget': 20, 'initial_experiments': 6,
    'scientific_master_seed': gen.SCIENCE_MASTER_SEED, 'scientific_library_seed_base': gen.SCIENCE_LIBRARY_BASE,
    'start_seed': START_SEED, 'bootstrap_seed': BOOTSTRAP_SEED, 'bootstrap_replicates': 20000,
    'primary_interval_quantiles': [.0125, .9875], 'rng_bit_generator': 'PCG64',
    'bootstrap_resample_dtype': 'int64', 'quantile_method': 'linear',
    'forecast_storage': 'content_addressed_float64_exact_prequery_row_hashes'}
SOURCE_FILES = ('generator.py', 'joint_gp.py', 'controller.py', 'worker.py')


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def validate_config(config):
    if set(config) != {'schema_version', 'inputs_sha256', 'implementation_sha256', 'pool_size', 'starts',
                       'library_count', 'expected_episodes', 'settings'}:
        raise ValueError('Unexpected information-location config fields.')
    if (config['schema_version'] != SCHEMA or config['inputs_sha256'] != {} or config['pool_size'] != 702
            or (config['library_count'], config['starts']) not in [(64, 2), (64, 1), (32, 1)]
            or config['settings'] != SETTINGS or config['expected_episodes'] != config['library_count']*config['starts']*len(ctl.ARMS)):
        raise ValueError('Configuration differs from the registered information-location study.')
    if set(config['implementation_sha256']) != set(SOURCE_FILES):
        raise ValueError('Scientific source pin set differs.')
    for name, expected in config['implementation_sha256'].items():
        if digest(Path(__file__).parent/name) != expected:
            raise ValueError('Scientific source changed before public geometry or field generation.')


def initial_sets(base_composition, starts):
    rng = np.random.Generator(np.random.PCG64(START_SEED))
    anchors = rng.permutation(len(base_composition))[:starts]
    distance = cdist(base_composition, base_composition)
    result = []
    for anchor in anchors:
        base = [int(anchor)]
        while len(base) < 3:
            eligible = np.array(sorted(set(range(len(base_composition)))-set(base)), int)
            base.append(int(eligible[np.argmax(distance[np.ix_(eligible, base)].min(axis=1))]))
        result.append([index for pair in [(row, len(base_composition)+row) for row in base] for index in pair])
    return anchors.tolist(), result


def stack_digest(stacks):
    return sha256('|'.join(key+':'+gp.array_digest(stacks[key]) for key in ctl.VECTOR_KEYS).encode()).hexdigest()


def store_vectors(root, stacks):
    content = stack_digest(stacks)
    folder = root/'vector_store'; folder.mkdir(exist_ok=True)
    path = folder/(content+'.npz')
    if path.exists():
        with np.load(path, allow_pickle=False) as archive:
            if set(archive.files) != set(ctl.VECTOR_KEYS) or stack_digest({key: archive[key] for key in ctl.VECTOR_KEYS}) != content:
                raise ValueError('Shared forecast object changed from its exact content address.')
    else:
        np.savez_compressed(path, **stacks)
    return path.relative_to(root).as_posix(), digest(path), content


class ObservationService:
    def __init__(self, target, structure, source_fields_sha256, region_ids):
        self.target = np.asarray(target); self.structure = np.asarray(structure)
        self.source_fields_sha256 = source_fields_sha256; self.region_ids = np.asarray(region_ids)
        self.property_observed = set(); self.structure_observed = set()

    def query(self, index, receive_structure):
        if not isinstance(index, (int, np.integer)) or not 0 <= index < len(self.target) or index in self.property_observed:
            raise ValueError('Invalid or duplicate synthesized material.')
        index = int(index); self.property_observed.add(index); y = float(self.target[index])
        result = {'y': y, 'receipt': {'candidate': index, 'region': int(self.region_ids[index]),
            'source_fields_sha256': self.source_fields_sha256, 'y_value_sha256': gp.array_digest(np.array([y], float))}}
        if receive_structure:
            self.structure_observed.add(index); s = float(self.structure[index]); result['s'] = s
            result['receipt']['s_value_sha256'] = gp.array_digest(np.array([s], float))
        return result


def known_covariance_diagnostics(priors, initial):
    records = []
    for case_index, ids in enumerate(initial):
        baseline = gp.posterior(priors['null'], ids, priors['null'].y_mean[ids], use_structure=False)
        unknown = np.array(sorted(set(range(len(priors['null'].y_mean)))-set(ids)), int)
        for variant, prior in priors.items():
            cross, residual = gp.innovation_covariance(prior, ids)
            cross = cross[unknown]
            factor = cho_factor(residual, lower=True)
            reduction = np.sum(cross*cho_solve(factor, cross.T).T, axis=1)
            row = {'case_index': case_index, 'source_variant': variant,
                'conditional_cross_covariance_frobenius_norm': float(np.linalg.norm(cross)),
                'mean_initial_variance_reduction': float(reduction.mean()),
                'total_initial_variance_reduction': float(reduction.sum()),
                'relative_mean_initial_variance_reduction': float(reduction.mean()/baseline['variance'][unknown].mean()),
                'minimum_residual_source_eigenvalue': float(np.linalg.eigvalsh(residual).min()),
                'minimum_diagonal_variance_reduction': float(reduction.min()),
                'scope': 'Known-prior initial covariance algebra only; no later adaptive information-matching or optimization-performance gate'}
            for region, label in [(0, 'A'), (1, 'B')]:
                mask = prior.region_ids[unknown] == region
                row['mean_initial_variance_reduction_'+label] = float(reduction[mask].mean())
                row['relative_mean_initial_variance_reduction_'+label] = float(reduction[mask].mean()/baseline['variance'][unknown[mask]].mean())
            records.append(row)
    return records


def summarize(records, library_seeds):
    means = {}
    for arm in ctl.ARMS:
        group = [row for row in records if row['arm'] == arm]
        means[arm] = {'mean_terminal_confirmed_simple_regret': float(np.mean([row['terminal_confirmed_simple_regret'] for row in group])),
            'mean_terminal_best_observed': float(np.mean([row['terminal_best_observed'] for row in group])),
            'optimum_found': sum(row['terminal_confirmed_simple_regret'] == 0. for row in group),
            'episodes': len(group), 'mean_A_experiments': float(np.mean([row['experiments_A'] for row in group]))}
    rng = np.random.Generator(np.random.PCG64(BOOTSTRAP_SEED))
    resamples = rng.integers(0, len(library_seeds), size=(20000, len(library_seeds)), dtype=np.int64)
    primary = {'endpoint': 'Confirmed terminal simple regret after20 synthesis/property experiments', 'family_size': 2,
        'interval_method': '20,000 shared whole-library paired percentile resamples; Bonferroni approximate95% simultaneous intervals',
        'quantiles': [.0125, .9875], 'bootstrap_seed': BOOTSTRAP_SEED,
        'resample_indices_sha256': gp.array_digest(resamples), 'library_seeds': list(library_seeds), 'contrasts': {}}
    for comparator in ['composition_ei', 'joint_far']:
        deltas = []
        for library_seed in library_seeds:
            first = sorted([row for row in records if row['library_seed'] == library_seed and row['arm'] == 'joint_near'], key=lambda row: row['case_index'])
            second = sorted([row for row in records if row['library_seed'] == library_seed and row['arm'] == comparator], key=lambda row: row['case_index'])
            if [row['case_index'] for row in first] != [row['case_index'] for row in second]:
                raise ValueError('Matched-start identities differ within a library.')
            deltas.append(float(np.mean([a['terminal_confirmed_simple_regret']-b['terminal_confirmed_simple_regret'] for a, b in zip(first, second)])))
        values = np.array(deltas)
        primary['contrasts']['joint_near-minus-'+comparator] = {'mean': float(values.mean()),
            'approximate_simultaneous_interval': np.quantile(values[resamples].mean(axis=1), [.0125, .9875], method='linear').tolist(),
            'seed_level_deltas': deltas, 'independent_gp_libraries': len(library_seeds),
            'negative_libraries': int(np.sum(values < -1e-12)), 'tied_libraries': int(np.sum(np.abs(values) <= 1e-12)),
            'positive_libraries': int(np.sum(values > 1e-12))}
    return {'arms': means, 'independent_gp_libraries': len(library_seeds),
            'scope': 'Synthetic known-prior model inference conditional on fixed geometry and mirrored initialization'}, primary


def run_study(library_count, starts, output, *, purpose, library_seed_base, master_seed, base_composition=None):
    output = Path(output); output.mkdir(parents=True, exist_ok=False)
    if base_composition is not None and purpose != 'fabricated_fixture':
        raise ValueError('Scientific run must use the exact registered public grid.')
    base = gp.ternary_grid() if base_composition is None else np.asarray(base_composition, float)
    priors, factors = gp.build_priors(base)
    anchors, initial = initial_sets(base, starts)
    prior = priors['null']
    write_json(output/'geometry_and_initial_sets.json', {'base_composition': base.tolist(),
        'region_ids': prior.region_ids.tolist(), 'pool_size': len(prior.y_mean), 'base_anchors': anchors,
        'initial_by_case': initial, 'start_seed': START_SEED, 'known_mean_A': gp.MEAN_A, 'known_mean_B': gp.MEAN_B,
        'scope': 'Two independent identical procedural ternary regions, mirrored3+3 initialization before all draws'})
    np.savez_compressed(output/'known_priors.npz', base_composition=base, composition=prior.composition,
        region_ids=prior.region_ids, y_mean=prior.y_mean, ky=prior.ky, ks=prior.ks,
        kys_near=priors['near'].kys, kys_far=priors['far'].kys, kys_null=prior.kys, **factors)
    write_json(output/'prior_metadata.json', {variant: item.metadata | {'fingerprint': item.fingerprint,
        'target_fingerprint': item.target_fingerprint} for variant, item in priors.items()})
    mechanics = known_covariance_diagnostics(priors, initial)
    write_json(output/'initial_known_covariance_diagnostics.json', mechanics)
    initial_matches = []
    for case_index in range(starts):
        rows = {row['source_variant']: row for row in mechanics if row['case_index'] == case_index}
        difference = rows['near']['total_initial_variance_reduction']-rows['far']['total_initial_variance_reduction']
        if abs(difference) > 1e-8:
            raise ValueError('Mirrored initialization failed registered initial information matching.')
        initial_matches.append({'case_index': case_index, 'near_minus_far_total_initial_variance_reduction': difference})
    fields_dir = output/'evaluator_only'; fields_dir.mkdir()
    library_seeds = [library_seed_base+index for index in range(library_count)]; source_pins = {}
    for library_seed in library_seeds:
        fields = gen.generate_library(factors, library_seed, purpose=purpose, master_seed=master_seed)
        path = fields_dir/f'library-{library_seed}.npz'; np.savez_compressed(path, **fields)
        source_pins[str(library_seed)] = {'file': path.relative_to(output).as_posix(), 'sha256': digest(path)}
    source_index_path = output/'source_fields_index_before_episodes.json'
    write_json(source_index_path, {'library_seeds': library_seeds, 'purpose': purpose, 'master_seed': master_seed,
        'source_pins': source_pins, 'scope': 'All source worlds sealed before any optimizer episode'})
    source_cohort_pin = digest(source_index_path)
    records = []; commits = {}; null_controls = []
    for library_seed in library_seeds:
        fields_path = output/source_pins[str(library_seed)]['file']; fields_pin = source_pins[str(library_seed)]['sha256']
        if digest(fields_path) != fields_pin:
            raise ValueError('Globally sealed source fields changed before optimizer use.')
        with np.load(fields_path, allow_pickle=False) as archive:
            fields = {key: archive[key] for key in archive.files}
        target = fields['y']
        for case_index, chosen_initial in enumerate(initial):
            baseline_path = None
            for arm in ctl.ARMS:
                variant = 'null' if arm == 'composition_ei' else arm.removeprefix('joint_')
                label = f'lib-{library_seed}--case-{case_index:02d}--{arm}'
                folder = output/'episodes'/label; folder.mkdir(parents=True)
                observer = ObservationService(target, fields['s_'+variant], fields_pin, prior.region_ids)
                decision_path = folder/'decisions_before_observations.jsonl'
                with decision_path.open('x', encoding='utf-8') as decision_file:
                    episode = ctl.run_episode(priors, chosen_initial, observer, arm, decision_file)
                stacks = episode.pop('vectors'); decisions = episode.pop('decisions')
                vector_file, vector_pin, content_hash = store_vectors(output, stacks)
                for step, row in enumerate(decisions):
                    if ctl.vector_digest({key: stacks[key][step] for key in ctl.VECTOR_KEYS}) != row['vectors_sha256']:
                        raise ValueError('Stored vectors differ from their pre-query commitments.')
                episode.update(library_seed=library_seed, case_index=case_index,
                    source_field_file=fields_path.relative_to(output).as_posix(), source_field_sha256=fields_pin,
                    source_cohort_before_episodes_sha256=source_cohort_pin, decision_file_sha256=digest(decision_path),
                    snapshot_file=vector_file, snapshot_file_sha256=vector_pin, snapshot_content_sha256=content_hash,
                    prior_fingerprint=priors[variant].fingerprint)
                history_path = folder/'history_before_scoring.json'; write_json(history_path, episode); history_pin = digest(history_path)
                maximum = float(target.max()); actual = episode['confirmed_best_observed']
                optimum_region = int(prior.region_ids[int(np.argmax(target))])
                path_ids = [event['candidate'] for event in episode['events']]
                if arm == 'composition_ei':
                    baseline_path = path_ids
                if arm == 'joint_null':
                    if path_ids != baseline_path:
                        raise ValueError('Independent null characterization changed the exact full trajectory.')
                    null_controls.append({'library_seed': library_seed, 'case_index': case_index, 'exact_trajectory_identity': True})
                curve_path = folder/'experiment_count_trajectory_after_history_seal.json'
                write_json(curve_path, {'history_sha256': history_pin, 'pool_max_evaluator_only': maximum,
                    'points': [{'experiment_count': event['experiment_index'], 'confirmed_best_observed': event['confirmed_best_observed'],
                                'simple_regret': maximum-event['confirmed_best_observed']} for event in episode['events']]})
                recommendation = episode['final_posterior_recommendation']
                count_a = sum(prior.region_ids[index] == 0 for index in path_ids)
                records.append({'episode_id': label, 'library_seed': library_seed, 'case_index': case_index, 'arm': arm,
                    'source_variant': variant, 'terminal_confirmed_simple_regret': maximum-actual,
                    'terminal_best_observed': actual, 'experiments_used': episode['experiments_used'],
                    'property_count': len(episode['property_measured']), 'characterization_count': len(episode['characterization_measured']),
                    'experiments_A': int(count_a), 'experiments_B': 20-int(count_a),
                    'actual_optimum_region_evaluator_only': optimum_region,
                    'history_file': history_path.relative_to(output).as_posix(), 'history_sha256': history_pin,
                    'trajectory_file': curve_path.relative_to(output).as_posix(), 'sourcefieldhash': fields_pin,
                    'source_field_file': fields_path.relative_to(output).as_posix(), 'snapshot_file': vector_file,
                    'snapshot_sha256': vector_pin, 'snapshot_content_sha256': content_hash,
                    'posterior_recommendation_regret_separate': maximum-float(target[recommendation]),
                    'posterior_recommendation_confirmed': episode['final_recommendation_confirmed'],
                    'pool_max_evaluator_only': maximum, 'units': 'dimensionless known-Gaussian property units'})
                if digest(history_path) != history_pin or digest(fields_path) != fields_pin:
                    raise ValueError('Committed history/source changed during evaluator scoring.')
                commits[label] = {'history_sha256': history_pin, 'decisions_sha256': digest(decision_path),
                    'snapshot_sha256': vector_pin, 'trajectory_sha256': digest(curve_path)}
    summary, primary = summarize(records, library_seeds)
    write_json(output/'records.json', records); write_json(output/'summary.json', summary)
    write_json(output/'primary_contrasts.json', primary); write_json(output/'episode_commit_index.json', commits)
    write_json(output/'source_fields_index.json', source_pins)
    if digest(source_index_path) != source_cohort_pin:
        raise ValueError('Source cohort seal changed during study.')
    checks = {'all_registered_episodes_complete': len(records) == library_count*starts*len(ctl.ARMS),
        'all_exactly20_unique_properties': all(row['property_count'] == row['experiments_used'] == 20 for row in records),
        'characterization_only_after_synthesis': all(row['characterization_count'] == (0 if row['arm'] == 'composition_ei' else 20) for row in records),
        'all_null_trajectory_identities_pass': len(null_controls) == library_count*starts,
        'all_initial_near_far_information_matches_pass': len(initial_matches) == starts,
        'no_empirical_target_source_normalization': True}
    diagnostics = {'all_structural_checks_pass': all(checks.values()), 'structural_checks': checks,
        'completed_episodes': len(records), 'independent_gp_libraries': library_count, 'starts_per_library': starts,
        'null_control_trajectory_identities': null_controls, 'initial_information_matching': initial_matches,
        'unique_forecast_objects': len(list((output/'vector_store').glob('*.npz'))),
        'primary_endpoint': 'Confirmed terminal simple regret after20 counted synthesis/property experiments',
        'primary_family': 'Near-minus-composition and near-minus-far whole-library paired contrasts',
        'matching_scope': 'Same realizedY andsamefullsource marginal law acrossworlds; initialglobalvariance-reduction match only, not adaptive-path matching',
        'field_scope': 'Two independent identical Gaussian regions with a fixedknownAmean advantage; no filtering of B-optimal or ceiling libraries',
        'scalar_structure_scope': 'Abstract Gaussian characterization, not physicalXRD',
        'prior_scope': 'Correctly specified known means/covariances; zero observation noise; no model/hyperparameter learning',
        'isolated_next_action_performance_gate': False, 'automatic_further_scientific_start': False, 'new_physical_measurements': 0}
    write_json(output/'diagnostics.json', diagnostics)
    return diagnostics


def seal_artifacts(output, config_sha256, implementation_sha256, result, environment_values):
    output = Path(output)
    artifacts = {path.relative_to(output).as_posix(): {'sha256': digest(path), 'bytes': path.stat().st_size}
                 for path in sorted(output.rglob('*')) if path.is_file()}
    write_json(output/'artifact_manifest.json', {'schema_version': SCHEMA,
        'created_at_utc': datetime.now(timezone.utc).isoformat(), 'config_sha256': config_sha256,
        'implementation_sha256': implementation_sha256, 'input_sha256': {}, 'artifacts': artifacts,
        'completed_episodes': result['completed_episodes'], 'independent_gp_libraries': result['independent_gp_libraries'],
        'expensive_experiments_per_episode': 20, 'new_physical_measurements': 0})
    environment = dict(environment_values, artifact_manifest_sha256=digest(output/'artifact_manifest.json'))
    write_json(output/'execution_environment.json', environment)
    return environment


def run(config_path, output):
    begin = perf_counter(); config_path = Path(config_path).resolve()
    config = json.loads(config_path.read_text()); validate_config(config)
    with threadpool_limits(limits=1):
        result = run_study(config['library_count'], config['starts'], output, purpose='scientific',
            library_seed_base=gen.SCIENCE_LIBRARY_BASE, master_seed=gen.SCIENCE_MASTER_SEED)
    if not result['all_structural_checks_pass'] or result['completed_episodes'] != config['expected_episodes']:
        raise ValueError('Information-location integrity/count check failed; preserve without retry.')
    import resource
    return seal_artifacts(output, digest(config_path), config['implementation_sha256'], result,
        {'python': sys.version, 'numpy': np.__version__, 'platform': platform.platform(), 'hostname': platform.node(),
         'pid': os.getpid(), 'elapsed_seconds': perf_counter()-begin,
         'peak_rss_native': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, 'peak_rss_native_units': 'Linux KiB'})


if __name__ == '__main__':
    parser = ArgumentParser(); parser.add_argument('--config', required=True); parser.add_argument('--output', required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.config, args.output), allow_nan=False))
