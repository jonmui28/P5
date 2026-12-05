"""Saved information-location audit: known Gaussian algebra, never GP draws/fits."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.special import ndtr

ATOL = 1e-8
RTOL = 1e-7


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def array_digest(values):
    values = np.ascontiguousarray(values)
    prefix = json.dumps({'shape': list(values.shape), 'dtype': str(values.dtype)}, sort_keys=True).encode()
    return sha256(prefix+values.tobytes()).hexdigest()


def close(actual, expected, label):
    require(np.isfinite(actual).all() and np.isfinite(expected).all(), label+': nonfinite')
    require(np.allclose(actual, expected, atol=ATOL, rtol=RTOL), label+': numerical mismatch')


def block_posterior(ky, ks, kys, prior_mean, ids, y, s=None):
    """Unsimplified full Gaussian conditioning with nonsymmetric cross covariance."""
    ids = np.asarray(ids, int); y = np.asarray(y, float); prior_mean = np.asarray(prior_mean, float)
    covariance = ky[np.ix_(ids, ids)]
    cross = ky[:, ids]
    values = y-prior_mean[ids]
    if s is not None:
        ys = kys[np.ix_(ids, ids)]
        covariance = np.block([[covariance, ys], [ys.T, ks[np.ix_(ids, ids)]]])
        cross = np.concatenate((cross, kys[:, ids]), axis=1)
        values = np.r_[values, np.asarray(s, float)]
    factor = cho_factor(covariance, lower=True)
    mean = prior_mean + cross@cho_solve(factor, values)
    variance = np.diag(ky).copy()-np.sum(cross*cho_solve(factor, cross.T).T, axis=1)
    require(variance.min() >= -ATOL, 'Invalid independently reconstructed variance')
    variance = np.maximum(variance, 0.); mean[ids] = y; variance[ids] = 0.
    return mean, variance


def improvement(mean, variance, incumbent):
    sd = np.sqrt(np.maximum(variance, 0.)); delta = mean-incumbent
    z = np.divide(delta, sd, out=np.zeros_like(delta), where=sd > 0)
    return np.maximum(np.where(sd > 0, delta*ndtr(z)+sd*np.exp(-z*z/2)/np.sqrt(2*np.pi), np.maximum(delta, 0.)), 0.)


def conditional_information(ky, ks, kys, ids):
    ids = np.asarray(ids, int)
    factor = cho_factor(ky[np.ix_(ids, ids)], lower=True)
    cross = kys[:, ids]-ky[:, ids]@cho_solve(factor, kys[np.ix_(ids, ids)])
    residual = ks[np.ix_(ids, ids)]-kys[np.ix_(ids, ids)].T@cho_solve(factor, kys[np.ix_(ids, ids)])
    reduction = np.sum(cross*cho_solve(cho_factor(residual, lower=True), cross.T).T, axis=1)
    return cross, residual, reduction


def matern52(x, length):
    distance = np.sqrt(np.sum((x[:, None]-x[None, :])**2, axis=2))
    radius = np.sqrt(5.)*distance/length
    return (1.+radius+radius*radius/3.)*np.exp(-radius)+1e-10*np.eye(len(x))


def load_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def safe_path(root, name):
    path = (root/name).resolve()
    require(path.is_relative_to(root.resolve()), 'Artifact path escapes output')
    return path


def vectors_digest(vectors):
    return sha256('|'.join(key+':'+array_digest(vectors[key]) for key in ('mean', 'variance', 'ei', 'eligible')).encode()).hexdigest()


def state_digest(prior_fingerprint, ids, y, s, structured):
    state = {'prior': prior_fingerprint, 'indices': list(map(int, ids)),
             'y_sha256': array_digest(np.asarray(y, float)), 'use_structure': bool(structured)}
    if structured:
        state['s_sha256'] = array_digest(np.asarray(s, float))
    return sha256(json.dumps(state, sort_keys=True).encode()).hexdigest()


def primary_family(records):
    libraries = sorted({row['library_seed'] for row in records})
    starts = sorted({row['start'] for row in records})
    lookup = {(row['library_seed'], row['start'], row['arm']): row['terminal_regret'] for row in records}
    require(len(lookup) == len(records), 'Duplicate analysis cells')
    effects = np.array([[np.mean([lookup[library, start, 'joint_near']-lookup[library, start, comparison]
                                 for start in starts]) for comparison in ('composition_ei', 'joint_far')]
                        for library in libraries])
    indices = np.random.Generator(np.random.PCG64(2026120510)).integers(0, len(libraries), size=(20000, len(libraries)), dtype=np.int64)
    sampled = effects[indices].mean(axis=1)
    result = {}
    for j, comparison in enumerate(('composition_ei', 'joint_far')):
        interval = np.quantile(sampled[:, j], [.0125, .9875], method='linear')
        result['joint_near-minus-'+comparison] = {'mean': float(effects[:, j].mean()),
            'interval': interval.tolist(), 'seed_level_deltas': effects[:, j].tolist(),
            'better_libraries': int(np.sum(effects[:, j] < -1e-12)),
            'tied_libraries': int(np.sum(np.abs(effects[:, j]) <= 1e-12)),
            'worse_libraries': int(np.sum(effects[:, j] > 1e-12))}
    return {'library_seeds': libraries, 'starts_averaged_within_library': starts,
            'bootstrap_seed': 2026120510, 'replicates': 20000, 'quantiles': [.0125, .9875],
            'resample_indices_sha256': array_digest(indices), 'contrasts': result,
            'both_adjusted_upper_bounds_negative': all(row['interval'][1] < 0. for row in result.values())}


def expected_initial_sets(base, starts):
    anchors = np.random.Generator(np.random.PCG64(2026120509)).permutation(len(base))[:starts]
    distance = np.sqrt(np.sum((base[:, None]-base[None, :])**2, axis=2)); result = []
    for anchor in anchors:
        ids = [int(anchor)]
        while len(ids) < 3:
            eligible = np.array(sorted(set(range(len(base)))-set(ids)))
            ids.append(int(eligible[np.argmax(distance[np.ix_(eligible, ids)].min(axis=1))]))
        result.append([value for row in ids for value in (row, len(base)+row)])
    return anchors.tolist(), result


def audit_episode(root, record, context):
    seed, case, arm = record['library_seed'], record['case_index'], record['arm']
    variant = 'null' if arm == 'composition_ei' else arm.removeprefix('joint_')
    structured = arm != 'composition_ei'; m = context['matrices']; n = len(m['y_mean'])
    item = context['source_index'][str(seed)]; fields = context['fields'][seed]
    target, source = fields['y'], fields['s_'+variant]
    history_path = safe_path(root, record['history_file']); history = load_json(history_path)
    commit = context['commits'][record['episode_id']]
    require(digest(history_path) == record['history_sha256'] == commit['history_sha256'], 'History seal')
    require((history['library_seed'], history['case_index'], history['arm'], history['source_variant']) == (seed, case, arm, variant), 'Episode metadata')
    require(record['source_variant'] == variant and history['use_structure'] == structured and
            history['structure_disabled_debug_path'] is False, 'Registered model path')
    require(history['source_field_file'] == record['source_field_file'] == item['file'] and
            history['source_field_sha256'] == record['sourcefieldhash'] == item['sha256'] and
            history['source_cohort_before_episodes_sha256'] == context['cohort_sha256'], 'Exactly fixed source worlds/cohort')
    require(history['prior_fingerprint'] == context['fingerprints'][variant] and
            history['initial'] == context['initial'][case], 'Known prior and initialization')
    snapshots_path = safe_path(root, history['snapshot_file'])
    require(history['snapshot_file'] == record['snapshot_file'] and digest(snapshots_path) ==
            history['snapshot_file_sha256'] == record['snapshot_sha256'] == commit['snapshot_sha256'], 'Forecast file binding')
    cache = context['cache']
    if str(snapshots_path) not in cache:
        with np.load(snapshots_path, allow_pickle=False) as archive:
            vectors = {key: archive[key] for key in archive.files}
        require(set(vectors) == {'mean', 'variance', 'ei', 'eligible'} and
                all(value.shape == (14, n) for value in vectors.values()), 'Full fourteen-step candidate snapshots')
        require(all(vectors[key].dtype == np.float64 and np.isfinite(vectors[key]).all() for key in ('mean', 'variance', 'ei'))
                and vectors['eligible'].dtype == bool, 'Float64 snapshot precision/finiteness')
        require(vectors_digest(vectors) == snapshots_path.stem, 'Content-addressed vector object')
        cache[str(snapshots_path)] = vectors
    vectors = cache[str(snapshots_path)]
    require(vectors_digest(vectors) == record['snapshot_content_sha256'] == history['snapshot_content_sha256'], 'Full vector content seal')
    decisions_path = history_path.parent/'decisions_before_observations.jsonl'
    require(digest(decisions_path) == history['decision_file_sha256'] == commit['decisions_sha256'], 'Decision file seal')
    lines = decisions_path.read_text(encoding='utf-8').splitlines()
    require(len(lines) == 14 and len(history['events']) == 20, 'Twenty experiments/fourteen adaptive choices')
    state_prior = context['fingerprints'][variant] if structured else context['target_fingerprint']
    ids = []; ys = []; ss = []; numerical = context['numerical']
    for index, event in enumerate(history['events']):
        candidate = event['candidate']
        require(isinstance(candidate, int) and 0 <= candidate < n and candidate not in ids, 'Unique valid synthesized candidate')
        require(event['experiment_index'] == index+1 and event['characterization_observed'] == structured and
                event['phase'] == ('initialization' if index < 6 else 'ei_adaptive_experiment'), 'Count/channel/order')
        if index < 6:
            require(candidate == context['initial'][case][index] and event['decision_sha256'] is None and
                    event['state_before_sha256'] is None, 'Target-free initialization commitment')
        else:
            step = index-6; line = lines[step]; decision = json.loads(line)
            row = {key: vectors[key][step] for key in ('mean', 'variance', 'ei', 'eligible')}
            before = state_digest(state_prior, ids, ys, ss, structured)
            require(decision['step'] == step and decision['next_experiment_index'] == index+1 and decision['candidate'] == candidate and
                    decision['use_structure'] == structured and decision['candidate_characterization_available_before_choice'] is False,
                    'Committed adaptive scope')
            require(decision['state_before_sha256'] == event['state_before_sha256'] == before and
                    event['decision_sha256'] == sha256(line.encode()).hexdigest(), 'Decision/state prequery commitment')
            require(decision['vectors_sha256'] == vectors_digest(row), 'Prequery row-precision hash')
            eligible = np.ones(n, bool); eligible[ids] = False
            require(np.array_equal(row['eligible'], eligible) and np.all(row['ei'][~eligible] == 0.) and
                    np.all(row['ei'] >= 0.) and np.all(row['variance'] >= 0.), 'Legal candidate/channel forecasts')
            choices = np.flatnonzero(eligible)
            require(candidate == int(choices[np.argmax(row['ei'][choices])]) and
                    decision['selected_ei'] == row['ei'][candidate] and decision['incumbent'] == max(ys), 'Exact EI argmax/actual incumbent')
            ties = int(np.sum(row['ei'][choices] == row['ei'][candidate]))
            near = int(np.sum(np.abs(row['ei'][choices]-row['ei'][candidate]) <= 1e-12*max(1., abs(row['ei'][candidate]))))
            require(decision['exact_argmax_tie_count'] == ties and decision['near_argmax_count_relative_1e_12'] == near, 'Numerical tie reports')
            numerical['zero_max_ei_decisions'] += int(row['ei'][candidate] == 0.)
            numerical['exact_argmax_tie_decisions'] += int(ties > 1); numerical['near_argmax_tie_decisions'] += int(near > 1)
            mean, variance = block_posterior(m['ky'], m['ks'], m['kys_'+variant], m['y_mean'], ids, ys, ss if structured else None)
            ei = improvement(mean, variance, max(ys)); ei[~eligible] = 0.
            for key, expected in [('mean', mean), ('variance', variance), ('ei', ei)]:
                close(row[key], expected, 'Independent full-block '+key)
                numerical['maximum_full_block_errors'][key] = max(numerical['maximum_full_block_errors'][key], float(np.max(np.abs(row[key]-expected))))
                if arm == 'joint_null':
                    require(np.max(np.abs(row[key]-expected)) <= 1e-9*max(1., float(np.max(np.abs(expected)))), 'Strict null residual')
            expected_identity = ('structure_disabled_same_target_prior' if not structured else
                                 'registered_independent_null_source' if variant == 'null' else None)
            require(decision['analytic_identity'] == expected_identity, 'Registered analytic identity only')
        receipt = event['observation_receipt']
        require(receipt['candidate'] == candidate and receipt['region'] == int(m['region_ids'][candidate]) and
                receipt['source_fields_sha256'] == item['sha256'], 'Receipt material/source/region')
        require(event['observed_y'] == float(target[candidate]) and
                receipt['y_value_sha256'] == array_digest(np.array([target[candidate]], float)), 'Observed Y from sealed source')
        if structured:
            require(event['observed_s'] == float(source[candidate]) and
                    receipt['s_value_sha256'] == array_digest(np.array([source[candidate]], float)), 'Observed assigned S after synthesis')
            ss.append(event['observed_s'])
        else:
            require('observed_s' not in event and 's_value_sha256' not in receipt, 'Composition property-only channel')
        ids.append(candidate); ys.append(event['observed_y'])
        require(event['state_after_sha256'] == state_digest(state_prior, ids, ys, ss, structured) and
                event['confirmed_best_observed'] == max(ys), 'Actual receipt-updated state/confirmed best')
    require(history['experiments_used'] == 20 and history['property_measured'] == sorted(ids) and
            history['characterization_measured'] == (sorted(ids) if structured else []), 'Final measured channels/counts')
    require(record['experiments_used'] == record['property_count'] == 20 and record['characterization_count'] == (20 if structured else 0), 'Record experiment counts')
    require(history['stop_reason'] == 'exactly20_synthesis_property_experiments_completed' and
            history['final_state_sha256'] == state_digest(state_prior, ids, ys, ss, structured), 'Final stop/state')
    best = min(ids, key=lambda candidate: (-target[candidate], candidate))
    require(history['confirmed_recommendation'] == best and history['confirmed_best_observed'] == max(ys), 'Confirmed recommendation')
    mean, _ = block_posterior(m['ky'], m['ks'], m['kys_'+variant], m['y_mean'], ids, ys, ss if structured else None)
    declared = history['final_posterior_recommendation']
    require(0 <= declared < n and np.isclose(mean[declared], mean.max(), atol=ATOL, rtol=RTOL), 'Separate posterior recommendation')
    require(history['final_recommendation_confirmed'] == (declared in ids) == record['posterior_recommendation_confirmed'], 'Recommendation confirmation')
    maximum = float(target.max()); regret = maximum-max(ys); region = int(m['region_ids'][int(np.argmax(target))])
    count_a = sum(m['region_ids'][candidate] == 0 for candidate in ids)
    require(record['terminal_best_observed'] == max(ys) and record['terminal_confirmed_simple_regret'] == regret and
            record['pool_max_evaluator_only'] == maximum and record['posterior_recommendation_regret_separate'] == maximum-float(target[declared]), 'Terminal/separate source outcomes')
    require(record['experiments_A'] == count_a and record['experiments_B'] == 20-count_a and
            record['actual_optimum_region_evaluator_only'] == region, 'Unfiltered optimum region/experiment allocation')
    curve_path = safe_path(root, record['trajectory_file']); curve = load_json(curve_path)
    require(digest(curve_path) == commit['trajectory_sha256'] and curve['history_sha256'] == digest(history_path) and
            curve['pool_max_evaluator_only'] == maximum and len(curve['points']) == 20, 'Sealed full count curve')
    for point, event in zip(curve['points'], history['events']):
        require(point == {'experiment_count': event['experiment_index'], 'confirmed_best_observed': event['confirmed_best_observed'],
                          'simple_regret': maximum-event['confirmed_best_observed']}, 'Every confirmed count-curve point')
    numerical['initial_optimum_episodes'] += int(max(target[context['initial'][case]]) == maximum)
    numerical['terminal_optimum_episodes'] += int(regret == 0.)
    return {'library_seed': seed, 'start': case, 'arm': arm, 'terminal_regret': regret,
            'experiments_A': int(count_a), 'actual_optimum_region': region}, ids, snapshots_path.stem


def audit_output(output, config_path=None, *, fabricated_fixture=False):
    from itertools import product
    root = Path(output).resolve(); config = load_json(config_path) if config_path else None
    require(config is not None or fabricated_fixture, 'Scientific audit needs frozen config')
    if config:
        manifest = load_json(root/'artifact_manifest.json')
        require(manifest['config_sha256'] == digest(config_path) and manifest['implementation_sha256'] == config['implementation_sha256'] and
                manifest['input_sha256'] == config['inputs_sha256'] == {}, 'Source/config/input manifest binding')
        for name, item in manifest['artifacts'].items():
            path = safe_path(root, name)
            require(digest(path) == item['sha256'] and path.stat().st_size == item['bytes'], 'Artifact hash: '+name)
        require({p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()} ==
                set(manifest['artifacts']) | {'artifact_manifest.json', 'execution_environment.json'}, 'Exact output inventory')
        require(load_json(root/'execution_environment.json')['artifact_manifest_sha256'] == digest(root/'artifact_manifest.json'), 'Environment/manifest seal')
    geometry = load_json(root/'geometry_and_initial_sets.json'); base = np.asarray(geometry['base_composition'], float); n = 2*len(base)
    if not fabricated_fixture:
        expected_base = np.array([[i/25, j/25, (25-i-j)/25] for i in range(26) for j in range(26-i)], float)
        require(np.array_equal(base, expected_base), 'Full procedural base geometry')
    starts = len(geometry['initial_by_case']); anchors, initial = expected_initial_sets(base, starts)
    require(geometry['base_anchors'] == anchors and geometry['initial_by_case'] == initial and geometry['start_seed'] == 2026120509 and
            geometry['known_mean_A'] == 1. and geometry['known_mean_B'] == 0. and geometry['pool_size'] == n, 'Mirrored fixed balanced initialization/public means')
    with np.load(root/'known_priors.npz', allow_pickle=False) as archive:
        m = {name: archive[name] for name in archive.files}
    require(set(m) == {'base_composition', 'composition', 'region_ids', 'y_mean', 'ky', 'ks', 'kys_near', 'kys_far', 'kys_null',
                       'kz_base', 'ku_base', 'factor_z', 'factor_u'}, 'Known-prior schema')
    require(np.array_equal(m['base_composition'], base) and np.array_equal(m['composition'], np.vstack([base, base])) and
            np.array_equal(m['region_ids'], np.r_[np.zeros(len(base), int), np.ones(len(base), int)]) and
            np.array_equal(m['y_mean'], np.r_[np.ones(len(base)), np.zeros(len(base))]) and
            geometry['region_ids'] == m['region_ids'].tolist(), 'Common public geometry/regions/mean')
    kz, ku = matern52(base, .12), matern52(base, .45); zero = np.zeros_like(kz)
    expected = {'kz_base': kz, 'ku_base': ku, 'ky': np.block([[kz+ku, zero], [zero, kz+ku]]),
                'ks': np.block([[kz, zero], [zero, kz]]), 'kys_near': np.block([[kz, zero], [zero, zero]]),
                'kys_far': np.block([[zero, zero], [zero, kz]]), 'kys_null': np.zeros((n, n))}
    for name, values in expected.items():
        close(m[name], values, 'Independent known '+name)
    for name, kernel in [('factor_z', 'kz_base'), ('factor_u', 'ku_base')]:
        require(np.array_equal(m[name], np.tril(m[name])) and np.all(np.diag(m[name]) > 0.), 'Lower generation factor')
        close(m[name]@m[name].T, m[kernel], 'Declared latent kernel without hidden jitter')
    target_fingerprint = sha256('|'.join(array_digest(m[key]) for key in ('composition', 'region_ids', 'y_mean', 'ky')).encode()).hexdigest()
    fingerprints = {variant: sha256((target_fingerprint+'|'+array_digest(m['ks'])+'|'+array_digest(m['kys_'+variant])).encode()).hexdigest()
                    for variant in ('near', 'far', 'null')}
    metadata = load_json(root/'prior_metadata.json')
    for variant in fingerprints:
        require(metadata[variant]['fingerprint'] == fingerprints[variant] and metadata[variant]['target_fingerprint'] == target_fingerprint and
                metadata[variant]['empirical_normalization'] is False, 'Exact shared target/specific source fingerprint')
    source_index = load_json(root/'source_fields_index.json'); library_seeds = sorted(map(int, source_index))
    seed_base = 902612050200 if fabricated_fixture else 202612050200
    require(library_seeds == list(range(seed_base, seed_base+len(library_seeds))), 'Predeclared library prefix')
    cohort_path = root/'source_fields_index_before_episodes.json'; cohort = load_json(cohort_path)
    require(cohort['library_seeds'] == library_seeds and cohort['source_pins'] == source_index and
            cohort['purpose'] == ('fabricated_fixture' if fabricated_fixture else 'scientific') and
            cohort['master_seed'] == (9026120508 if fabricated_fixture else 2026120508), 'Entire field cohort sealed before any episode')
    fields_by_library = {}; seen_innovations = set()
    for seed in library_seeds:
        item = source_index[str(seed)]; path = safe_path(root, item['file'])
        require(item['file'] == f'evaluator_only/library-{seed}.npz' and digest(path) == item['sha256'], 'Distinct source file/seed seal')
        with np.load(path, allow_pickle=False) as archive:
            fields = {key: archive[key] for key in archive.files}
        components = [component+'_'+region for region in ('A', 'B') for component in ('z', 'u', 'v')]
        require(set(fields) == set(components+['xi_'+name for name in components]+['y', 's_near', 's_far', 's_null']), 'Complete source/innovation schema')
        for name, value in fields.items():
            require(value.dtype == np.float64 and value.shape == ((n,) if name in ('y', 's_near', 's_far', 's_null') else (len(base),)) and
                    np.isfinite(value).all(), 'Source float64 shape/finiteness')
        for name in components:
            xi = fields['xi_'+name]; key = array_digest(xi)
            require(key not in seen_innovations, 'Regional/library innovations accidentally reused')
            seen_innovations.add(key)
            close(fields[name], m['factor_u' if name.startswith('u_') else 'factor_z']@xi, 'Sealed L@xi construction')
        require(np.array_equal(fields['y'], np.r_[1.+fields['z_A']+fields['u_A'], 0.+fields['z_B']+fields['u_B']]), 'Exact fixed target/known means')
        for variant, source in [('near', np.r_[fields['z_A'], fields['v_B']]), ('far', np.r_[fields['v_A'], fields['z_B']]),
                                ('null', np.r_[fields['v_A'], fields['v_B']])]:
            require(np.array_equal(fields['s_'+variant], source), 'Location-only structural world construction')
        fields_by_library[seed] = fields
    records = load_json(root/'records.json'); commits = load_json(root/'episode_commit_index.json')
    arms = ('composition_ei', 'joint_near', 'joint_far', 'joint_null')
    cells = [(row['library_seed'], row['case_index'], row['arm']) for row in records]
    require(len(cells) == len(library_seeds)*starts*4 and set(cells) == set(product(library_seeds, range(starts), arms)), 'Complete unfiltered registered cohort')
    require(len(set(row['episode_id'] for row in records)) == len(records) and set(commits) == {row['episode_id'] for row in records}, 'Unique exact episode index')
    if config:
        require((n, len(library_seeds), starts, len(records)) == (config['pool_size'], config['library_count'], config['starts'], config['expected_episodes']) and
                manifest['completed_episodes'] == len(records), 'Configured cohort/counts')
    numerical = {'zero_max_ei_decisions': 0, 'exact_argmax_tie_decisions': 0, 'near_argmax_tie_decisions': 0,
                 'initial_optimum_episodes': 0, 'terminal_optimum_episodes': 0, 'maximum_full_block_errors': {'mean': 0., 'variance': 0., 'ei': 0.}}
    context = {'matrices': m, 'fields': fields_by_library, 'source_index': source_index, 'initial': initial, 'commits': commits,
               'cohort_sha256': digest(cohort_path), 'cache': {}, 'target_fingerprint': target_fingerprint,
               'fingerprints': fingerprints, 'numerical': numerical}
    scored = []; paths = {}; snapshots = {}
    for record in records:
        score, path, content = audit_episode(root, record, context)
        scored.append(score); cell = (record['library_seed'], record['case_index'], record['arm'])
        paths[cell] = path; snapshots[cell] = content
    for seed, case in product(library_seeds, range(starts)):
        require(paths[seed, case, 'joint_null'] == paths[seed, case, 'composition_ei'] and
                snapshots[seed, case, 'joint_null'] == snapshots[seed, case, 'composition_ei'], 'Exact full null trajectory/forecast identity')
    mechanics = load_json(root/'initial_known_covariance_diagnostics.json'); diagnostic_verified = []
    require(len(mechanics) == starts*3 and {(row['case_index'], row['source_variant']) for row in mechanics} ==
            set(product(range(starts), ('near', 'far', 'null'))), 'Complete initial information diagnostic')
    reductions = {}
    for row in mechanics:
        case, variant = row['case_index'], row['source_variant']; ids = initial[case]
        cross, residual, reduction = conditional_information(m['ky'], m['ks'], m['kys_'+variant], ids)
        unknown = sorted(set(range(n))-set(ids)); baseline = block_posterior(m['ky'], m['ks'], m['kys_null'], m['y_mean'], ids, m['y_mean'][ids])[1]
        values = {'conditional_cross_covariance_frobenius_norm': np.linalg.norm(cross[unknown]),
            'mean_initial_variance_reduction': reduction[unknown].mean(), 'total_initial_variance_reduction': reduction[unknown].sum(),
            'relative_mean_initial_variance_reduction': reduction[unknown].mean()/baseline[unknown].mean(),
            'minimum_residual_source_eigenvalue': np.linalg.eigvalsh(residual).min(), 'minimum_diagonal_variance_reduction': reduction[unknown].min()}
        for key, value in values.items():
            close(np.asarray(row[key]), np.asarray(value), 'Independent initial diagnostic '+key)
        require(values['minimum_residual_source_eigenvalue'] > 0. and values['minimum_diagonal_variance_reduction'] >= -ATOL, 'Initial information PSD')
        reductions[case, variant] = reduction
        diagnostic_verified.append(dict(row, mean_variance_reduction_A=float(reduction[np.intersect1d(unknown, np.flatnonzero(m['region_ids'] == 0))].mean()),
                                         mean_variance_reduction_B=float(reduction[np.intersect1d(unknown, np.flatnonzero(m['region_ids'] == 1))].mean())))
    for case in range(starts):
        near, far, null = (reductions[case, variant] for variant in ('near', 'far', 'null'))
        swapped = np.r_[far[len(base):], far[:len(base)]]
        require(np.max(np.abs(near-swapped)) <= 1e-9 and np.max(np.abs(null)) <= 1e-9 and
                np.max(np.abs(near[len(base):])) <= 1e-9 and np.max(np.abs(far[:len(base)])) <= 1e-9,
                'Mirrored same global initial information in opposite regions/null')
    family = primary_family(scored); primary = load_json(root/'primary_contrasts.json')
    require(primary['family_size'] == 2 and primary['quantiles'] == [.0125, .9875] and primary['bootstrap_seed'] == 2026120510 and
            primary['library_seeds'] == library_seeds and primary['resample_indices_sha256'] == family['resample_indices_sha256'] and
            set(primary['contrasts']) == set(family['contrasts']), 'Registered shared library bootstrap family')
    for key, expected_row in family['contrasts'].items():
        row = primary['contrasts'][key]
        close(np.asarray(row['mean']), np.asarray(expected_row['mean']), 'Primary library-mean contrast')
        close(np.asarray(row['approximate_simultaneous_interval']), np.asarray(expected_row['interval']), 'Primary whole-library bootstrap interval')
        require(row['seed_level_deltas'] == expected_row['seed_level_deltas'] and row['independent_gp_libraries'] == len(library_seeds) and
                (row['negative_libraries'], row['tied_libraries'], row['positive_libraries']) ==
                (expected_row['better_libraries'], expected_row['tied_libraries'], expected_row['worse_libraries']), 'Paired library effects/direction counts')
    summary = load_json(root/'summary.json')
    require(summary['independent_gp_libraries'] == len(library_seeds) and set(summary['arms']) == set(arms), 'Absolute arm summary scope')
    for arm in arms:
        selected = [row for row in records if row['arm'] == arm]; row = summary['arms'][arm]
        require(row['episodes'] == len(selected) and row['optimum_found'] == sum(item['terminal_confirmed_simple_regret'] == 0. for item in selected), 'Arm episode/ceiling counts')
        for key, column in [('mean_terminal_confirmed_simple_regret', 'terminal_confirmed_simple_regret'),
                            ('mean_terminal_best_observed', 'terminal_best_observed'), ('mean_A_experiments', 'experiments_A')]:
            close(np.asarray(row[key]), np.asarray(np.mean([item[column] for item in selected])), 'Absolute arm mean '+key)
    optimum_regions = {str(seed): int(m['region_ids'][int(np.argmax(fields_by_library[seed]['y']))]) for seed in library_seeds}
    return {'status': 'pass', 'episodes': len(records), 'property_receipts': 20*len(records), 'structural_receipts': 15*len(records),
            'adaptive_decisions': 14*len(records), 'independent_gp_libraries': len(library_seeds), 'starts_per_library': starts,
            **numerical, 'unique_forecast_objects': len(context['cache']), 'actual_optimum_region_by_library': optimum_regions,
            'B_optimum_libraries': sum(value == 1 for value in optimum_regions.values()),
            'initial_information_diagnostics_verified': diagnostic_verified, 'primary_recomputed': family,
            'known_mean_and_asymmetric_block_conditioning_verified': True, 'hyperparameter_fits': 0, 'scientific_gp_redraws': 0,
            'numerical_atol': ATOL, 'numerical_rtol': RTOL, 'config_sha256': digest(config_path) if config_path else None,
            'records_sha256': digest(root/'records.json'), 'verifier_sha256': digest(__file__),
            'scope': 'Saved complete trajectory/source/statistical audit; no scientific field RNG replay, model fitting or new optimizer evaluation'}


if __name__ == '__main__':
    from argparse import ArgumentParser
    from threadpoolctl import threadpool_limits
    parser = ArgumentParser(); parser.add_argument('--output', required=True); parser.add_argument('--config', required=True)
    parser.add_argument('--certificate', required=True); args = parser.parse_args()
    with threadpool_limits(limits=1):
        result = audit_output(args.output, args.config)
    Path(args.certificate).write_text(json.dumps(result, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    print(json.dumps({key: result[key] for key in ('status', 'episodes', 'adaptive_decisions', 'property_receipts')}))
