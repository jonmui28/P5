"""Independent saved bridge audit: algebra/receipts only, no GP draws or fitting."""
from hashlib import sha256
import json
from pathlib import Path
from itertools import product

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
    return sha256(prefix + values.tobytes()).hexdigest()


def close(actual, expected, label):
    require(np.isfinite(actual).all() and np.isfinite(expected).all(), label + ': nonfinite')
    require(np.allclose(actual, expected, atol=ATOL, rtol=RTOL), label + ': numerical mismatch')


def known_kernels(x, regime):
    """Independent construction; fixed latent diagonal is part of each component."""
    x = np.asarray(x, float)
    d = np.sqrt(np.maximum(np.sum((x[:, None] - x[None, :])**2, axis=2), 0.))

    def kernel(length):
        r = np.sqrt(5.) * d / length
        return (1. + r + r*r/3.) * np.exp(-r) + 1e-10*np.eye(len(x))

    require(regime in ('proportional', 'distinct_scales'), 'Unregistered covariance regime')
    kz = kernel(.12)
    ku = kernel(.12 if regime == 'proportional' else .45)
    return kz, ku, kz + ku


def block_posterior(kz, ky, ids, y, s=None, rho=0.):
    """Direct full-block Gaussian solve; no registered identity shortcut."""
    ids = np.asarray(ids, int)
    y = np.asarray(y, float)
    covariance = ky[np.ix_(ids, ids)]
    cross = ky[:, ids]
    values = y
    if s is not None:
        yz = rho*kz[np.ix_(ids, ids)]
        covariance = np.block([[covariance, yz], [yz.T, kz[np.ix_(ids, ids)]]])
        cross = np.concatenate((cross, rho*kz[:, ids]), axis=1)
        values = np.r_[y, np.asarray(s, float)]
    factor = cho_factor(covariance, lower=True)
    mean = cross @ cho_solve(factor, values)
    variance = np.diag(ky).copy() - np.sum(cross * cho_solve(factor, cross.T).T, axis=1)
    require(variance.min() >= -ATOL, 'Invalid reconstructed posterior variance')
    variance = np.maximum(variance, 0.)
    mean[ids] = y
    variance[ids] = 0.
    return mean, variance


def improvement(mean, variance, incumbent):
    sd = np.sqrt(np.maximum(variance, 0.))
    delta = mean - incumbent
    z = np.divide(delta, sd, out=np.zeros_like(delta), where=sd > 0)
    return np.maximum(np.where(sd > 0, delta*ndtr(z) + sd*np.exp(-z*z/2)/np.sqrt(2*np.pi), np.maximum(delta, 0.)), 0.)


def conditional_information(kz, ky, ids, rho):
    ids = np.asarray(ids, int)
    factor = cho_factor(ky[np.ix_(ids, ids)], lower=True)
    cross = rho*kz[:, ids] - ky[:, ids] @ cho_solve(factor, rho*kz[np.ix_(ids, ids)])
    residual = kz[np.ix_(ids, ids)] - (rho*kz[np.ix_(ids, ids)]).T @ cho_solve(factor, rho*kz[np.ix_(ids, ids)])
    reduction = np.sum(cross * cho_solve(cho_factor(residual, lower=True), cross.T).T, axis=1)
    return cross, reduction


def primary_family(records, bootstrap_seed=2026120507, replicates=20000):
    """Records already independently scored; starts never count as independent."""
    libraries = sorted({row['library_seed'] for row in records})
    starts = sorted({row['start'] for row in records})
    lookup = {(row['library_seed'], row['start'], row['regime'], float(row['rho']), row['arm']):
              row['terminal_regret'] for row in records}
    require(len(lookup) == len(records), 'Duplicate analysis cells')
    deltas = []
    for rho in (.5, 1.):
        per_library = []
        for library in libraries:
            effects = [lookup[library, start, 'distinct_scales', rho, 'joint_ei'] -
                       lookup[library, start, 'distinct_scales', rho, 'composition_ei'] for start in starts]
            per_library.append(float(np.mean(effects)))
        deltas.append(per_library)
    deltas = np.asarray(deltas, float).T
    indices = np.random.default_rng(bootstrap_seed).integers(0, len(libraries), size=(replicates, len(libraries)))
    sampled = deltas[indices].mean(axis=1)
    result = []
    for j, rho in enumerate((.5, 1.)):
        lo, hi = np.quantile(sampled[:, j], [.0125, .9875], method='linear')
        result.append({'rho': rho, 'mean_joint_minus_composition': float(deltas[:, j].mean()),
                       'adjusted_interval': [float(lo), float(hi)],
                       'per_library_deltas': deltas[:, j].tolist(),
                       'better_libraries': int(np.sum(deltas[:, j] < -1e-12)),
                       'tied_libraries': int(np.sum(np.abs(deltas[:, j]) <= 1e-12)),
                       'worse_libraries': int(np.sum(deltas[:, j] > 1e-12)),
                       'direction_count_tolerance': 1e-12})
    return {'libraries': libraries, 'starts_averaged_within_library': starts,
            'bootstrap_seed': bootstrap_seed, 'replicates': replicates,
            'quantile_method': 'linear', 'primary_family': result}


def load_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def safe_path(root, name):
    path = (root/name).resolve()
    require(path.is_relative_to(root.resolve()), 'Artifact path escapes output')
    return path


def vectors_digest(vectors):
    return sha256('|'.join(key+':'+array_digest(vectors[key]) for key in ('mean', 'variance', 'ei', 'eligible')).encode()).hexdigest()


def state_digest(prior_fingerprint, ids, y, s, rho, structured):
    state = {'prior': prior_fingerprint, 'indices': list(map(int, ids)),
             'y_sha256': array_digest(np.asarray(y, float)), 'use_structure': bool(structured)}
    if structured:
        state.update(rho=float(rho), s_sha256=array_digest(np.asarray(s, float)))
    return sha256(json.dumps(state, sort_keys=True).encode()).hexdigest()


def expected_initial_sets(x, starts):
    anchors = np.random.Generator(np.random.PCG64(2026120502)).permutation(len(x))[:starts]
    distances = np.sqrt(np.sum((x[:, None]-x[None, :])**2, axis=2))
    initial = []
    for anchor in anchors:
        ids = [int(anchor)]
        while len(ids) < 6:
            eligible = np.array(sorted(set(range(len(x)))-set(ids)))
            ids.append(int(eligible[np.argmax(distances[np.ix_(eligible, ids)].min(axis=1))]))
        initial.append(ids)
    return anchors.tolist(), initial


def audit_output(output, config_path=None, *, fabricated_fixture=False):
    """Read immutable packets. Reconstruct posterior algebra, never draw GP fields."""
    output = Path(output).resolve()
    config = load_json(config_path) if config_path else None
    require(config is not None or fabricated_fixture, 'Scientific audit requires frozen configuration')
    if config is not None:
        manifest = load_json(output/'artifact_manifest.json')
        require(manifest['config_sha256'] == digest(config_path), 'Manifest/config binding')
        require(manifest['implementation_sha256'] == config['implementation_sha256'], 'Manifest/source binding')
        require(manifest['input_sha256'] == config['inputs_sha256'] == {}, 'Unexpected external inputs')
        for name, item in manifest['artifacts'].items():
            path = safe_path(output, name)
            require(digest(path) == item['sha256'] and path.stat().st_size == item['bytes'], 'Artifact hash: '+name)
        require({p.relative_to(output).as_posix() for p in output.rglob('*') if p.is_file()} ==
                set(manifest['artifacts']) | {'artifact_manifest.json', 'execution_environment.json'}, 'Exact output inventory')
        environment = load_json(output/'execution_environment.json')
        require(environment['artifact_manifest_sha256'] == digest(output/'artifact_manifest.json'), 'Environment/manifest binding')
    geometry = load_json(output/'geometry_and_initial_sets.json')
    x = np.asarray(geometry['composition'], float)
    require(x.ndim == 2 and x.shape[1] == 3 and np.isfinite(x).all(), 'Public geometry')
    require(geometry['pool_size'] == len(x), 'Geometry size')
    if not fabricated_fixture:
        expected_x = np.array([[i/25, j/25, (25-i-j)/25] for i in range(26) for j in range(26-i)], float)
        require(np.array_equal(x, expected_x), 'Full registered geometry')
    starts = len(geometry['initial_by_case'])
    anchors, initial = expected_initial_sets(x, starts)
    require(geometry['start_seed'] == 2026120502 and geometry['anchors'] == anchors and
            geometry['initial_by_case'] == initial, 'Target-free fixed start schedule')
    if config:
        require(len(x) == config['pool_size'] and starts == config['starts'], 'Configured pool/starts')
    with np.load(output/'known_priors.npz', allow_pickle=False) as archive:
        matrices = {name: archive[name] for name in archive.files}
    required_matrices = {'composition', 'kz', 'ku_proportional', 'ku_distinct_scales', 'ky_proportional',
                         'ky_distinct_scales', 'factor_z', 'factor_u_proportional', 'factor_u_distinct'}
    require(set(matrices) == required_matrices and np.array_equal(matrices['composition'], x), 'Known-prior schema')
    metadata = load_json(output/'prior_metadata.json')
    fingerprints = {}
    for regime in ('proportional', 'distinct_scales'):
        kz, ku, ky = known_kernels(x, regime)
        for actual, expected, label in [(matrices['kz'], kz, 'Kz'), (matrices['ku_'+regime], ku, 'Ku'),
                                         (matrices['ky_'+regime], ky, 'Ky')]:
            close(actual, expected, 'Independent registered '+label)
        require(np.array_equal(matrices['ky_'+regime], matrices['kz']+matrices['ku_'+regime]), 'Exact additive Y prior')
        fingerprints[regime] = sha256('|'.join(array_digest(value) for value in
            (x, matrices['kz'], matrices['ku_'+regime], matrices['ky_'+regime])).encode()).hexdigest()
        require(metadata[regime]['fingerprint'] == fingerprints[regime], 'Prior fingerprint')
    require(np.array_equal(matrices['kz'], matrices['ku_proportional']), 'Exact proportional kernel')
    for factor_name, kernel_name in [('factor_z', 'kz'), ('factor_u_proportional', 'ku_proportional'),
                                      ('factor_u_distinct', 'ku_distinct_scales')]:
        factor = matrices[factor_name]
        require(np.all(np.diag(factor) > 0) and np.array_equal(factor, np.tril(factor)), 'Lower Cholesky factor')
        close(factor@factor.T, matrices[kernel_name], 'No hidden generation jitter')
    source_index = load_json(output/'source_fields_index.json')
    library_seeds = sorted(map(int, source_index))
    base = 902612050100 if fabricated_fixture else 202612050100
    require(library_seeds == list(range(base, base+len(library_seeds))), 'Registered library prefix')
    cohort_path = output/'source_fields_index_before_episodes.json'
    cohort = load_json(cohort_path)
    require(cohort['library_seeds'] == library_seeds and cohort['source_pins'] == source_index and
            cohort['purpose'] == ('fabricated_fixture' if fabricated_fixture else 'scientific') and
            cohort['master_seed'] == (9026120506 if fabricated_fixture else 2026120506), 'Source cohort sealed before all episodes')
    if config:
        require(len(library_seeds) == config['library_count'], 'Configured independent libraries')
    fields_by_library = {}
    for seed in library_seeds:
        item = source_index[str(seed)]
        path = safe_path(output, item['file'])
        require(digest(path) == item['sha256'], 'Sealed field hash')
        with np.load(path, allow_pickle=False) as archive:
            fields = {name: archive[name] for name in archive.files}
        require(set(fields) == {'z', 'v', 'u_proportional', 'u_distinct', 'y_proportional', 'y_distinct_scales',
                                'xi_z', 'xi_u', 'xi_v'}, 'Sealed field schema/innovations')
        require(all(value.dtype == np.float64 and value.shape == (len(x),) and np.isfinite(value).all()
                    for value in fields.values()), 'Field float64 shape/finiteness')
        for field, factor, innovation in [('z', 'factor_z', 'xi_z'), ('v', 'factor_z', 'xi_v'),
                                          ('u_proportional', 'factor_u_proportional', 'xi_u'),
                                          ('u_distinct', 'factor_u_distinct', 'xi_u')]:
            close(fields[field], matrices[factor]@fields[innovation], 'Sealed L@xi provenance')
        require(np.array_equal(fields['y_proportional'], fields['z']+fields['u_proportional']) and
                np.array_equal(fields['y_distinct_scales'], fields['z']+fields['u_distinct']), 'Exact fixed Y=z+u')
        fields_by_library[seed] = fields
    records = load_json(output/'records.json')
    commits = load_json(output/'episode_commit_index.json')
    expected_cells = set(product(library_seeds, ('proportional', 'distinct_scales'), (0., .5, 1.), range(starts),
                                 ('composition_ei', 'joint_ei')))
    actual_cells = [(row['library_seed'], row['regime'], float(row['rho']), row['case_index'], row['arm']) for row in records]
    require(len(records) == len(expected_cells) and set(actual_cells) == expected_cells, 'Complete independent episode cohort')
    require(set(commits) == {row['episode_id'] for row in records}, 'Exact episode commit index')
    if config:
        require(len(records) == config['expected_episodes'] == manifest['completed_episodes'], 'Configured full episode count')
    cache = {}; scored = []; paths = {}; object_by_cell = {}; numerical_max = {'mean': 0., 'variance': 0., 'ei': 0.}
    zero_vectors = 0; exact_ties = 0; near_ties = 0; initial_ceiling = 0; terminal_ceiling = 0
    for record in records:
        seed, regime, rho, case, arm = (record['library_seed'], record['regime'], float(record['rho']),
                                      record['case_index'], record['arm'])
        cell = (seed, regime, rho, case, arm)
        fields = fields_by_library[seed]; target = fields['y_'+regime]
        source = fields['v'] if rho == 0. else fields['z'] if rho == 1. else .5*fields['z']+np.sqrt(.75)*fields['v']
        structured = arm == 'joint_ei'
        history_path = safe_path(output, record['history_file']); history = load_json(history_path)
        require(digest(history_path) == record['history_sha256'] == commits[record['episode_id']]['history_sha256'], 'Sealed history')
        require((history['library_seed'], history['regime'], float(history['rho']), history['case_index'], history['arm']) == cell,
                'History cell identity')
        require(history['use_structure'] == structured and history['structure_disabled_debug_path'] is False, 'Operational model path')
        item = source_index[str(seed)]
        require(history['source_field_file'] == record['source_field_file'] == item['file'] and
                history['source_field_sha256'] == record['sourcefieldhash'] == item['sha256'], 'Same fixed source per rho/arm')
        require(history['source_cohort_before_episodes_sha256'] == digest(cohort_path), 'History bound to globally sealed source cohort')
        require(history['initial'] == initial[case] and history['prior_fingerprint'] == fingerprints[regime], 'History prior/initial')
        snapshots = safe_path(output, history['snapshot_file'])
        require(history['snapshot_file'] == record['snapshot_file'] and digest(snapshots) ==
                history['snapshot_file_sha256'] == record['snapshot_sha256'] == commits[record['episode_id']]['snapshot_sha256'], 'Saved forecast file binding')
        if str(snapshots) not in cache:
            with np.load(snapshots, allow_pickle=False) as archive:
                vectors = {name: archive[name] for name in archive.files}
            require(set(vectors) == {'mean', 'variance', 'ei', 'eligible'}, 'Forecast key set')
            require(all(value.shape == (14, len(x)) for value in vectors.values()), 'Full-candidate fourteen-step snapshots')
            require(all(vectors[key].dtype == np.float64 and np.isfinite(vectors[key]).all() for key in ('mean', 'variance', 'ei'))
                    and vectors['eligible'].dtype == bool, 'Exact forecast dtype/finiteness')
            require(vectors_digest(vectors) == snapshots.stem, 'Content-addressed stack digest')
            cache[str(snapshots)] = vectors
        vectors = cache[str(snapshots)]
        require(vectors_digest(vectors) == history['snapshot_content_sha256'] == record['snapshot_content_sha256'], 'Full stack content binding')
        object_by_cell[cell] = snapshots.stem
        decision_path = history_path.parent/'decisions_before_observations.jsonl'
        require(digest(decision_path) == history['decision_file_sha256'] == commits[record['episode_id']]['decisions_sha256'], 'Decision file binding')
        lines = decision_path.read_text(encoding='utf-8').splitlines()
        require(len(lines) == 14, 'Fourteen prequery decisions')
        events = history['events']; require(len(events) == 20, 'Twenty counted receipts')
        ids = []; ys = []; ss = []
        for index, event in enumerate(events):
            candidate = event['candidate']; phase = 'initialization' if index < 6 else 'ei_adaptive_experiment'
            require(isinstance(candidate, int) and 0 <= candidate < len(x) and candidate not in ids, 'Unique valid synthesis')
            require(event['experiment_index'] == index+1 and event['phase'] == phase, 'Counted experiment order')
            require(event['characterization_observed'] == structured, 'No unselected characterization')
            if index < 6:
                require(candidate == initial[case][index] and event['decision_sha256'] is None and event['state_before_sha256'] is None,
                        'Initialization matches target-free schedule')
            else:
                step = index-6; line = lines[step]; decision = json.loads(line)
                row = {key: vectors[key][step] for key in ('mean', 'variance', 'ei', 'eligible')}
                before = state_digest(fingerprints[regime], ids, ys, ss, rho, structured)
                require(decision['step'] == step and decision['next_experiment_index'] == index+1 and
                        decision['candidate'] == candidate and decision['use_structure'] == structured and
                        decision['candidate_structure_available_before_choice'] is False, 'Committed decision scope')
                require(decision['state_before_sha256'] == event['state_before_sha256'] == before and
                        event['decision_sha256'] == sha256(line.encode()).hexdigest(), 'Prequery decision/state chain')
                require(decision['vectors_sha256'] == vectors_digest(row), 'Prequery exact forecast row binding')
                eligible = np.ones(len(x), bool); eligible[ids] = False
                require(np.array_equal(row['eligible'], eligible) and np.all(row['ei'][~eligible] == 0.) and
                        np.all(row['variance'] >= 0.) and np.all(row['ei'] >= 0.), 'Legal EI candidates/variance')
                eligible_ids = np.flatnonzero(eligible)
                expected_candidate = int(eligible_ids[np.argmax(row['ei'][eligible_ids])])
                require(candidate == expected_candidate and decision['selected_ei'] == row['ei'][candidate] and
                        decision['incumbent'] == max(ys), 'Exact saved-vector EI argmax')
                ties = int(np.sum(row['ei'][eligible_ids] == row['ei'][candidate]))
                near = int(np.sum(np.abs(row['ei'][eligible_ids]-row['ei'][candidate]) <= 1e-12*max(1., abs(row['ei'][candidate]))))
                require(decision['exact_argmax_tie_count'] == ties and decision['near_argmax_count_relative_1e_12'] == near, 'Tie diagnostics')
                exact_ties += ties > 1; near_ties += near > 1
                zero_vectors += np.max(row['ei'][eligible_ids]) == 0.
                mean, variance = block_posterior(matrices['kz'], matrices['ky_'+regime], ids, ys, ss if structured else None, rho)
                ei = improvement(mean, variance, max(ys)); ei[~eligible] = 0.
                for key, expected in [('mean', mean), ('variance', variance), ('ei', ei)]:
                    close(row[key], expected, 'Independent full-block '+key)
                    if structured and (regime == 'proportional' or rho == 0.):
                        require(np.max(np.abs(row[key]-expected)) <= 1e-9*max(1., float(np.max(np.abs(expected)))),
                                'Strict unsimplified conditional-null residual')
                    numerical_max[key] = max(numerical_max[key], float(np.max(np.abs(row[key]-expected))))
                reason = ('structure_disabled_same_marginal_prior' if not structured else
                          'rho_zero_independent_structure' if rho == 0. else
                          'proportional_component_covariances_noiseless_colocation' if regime == 'proportional' else None)
                require(decision['analytic_identity'] == reason, 'Registered analytic reduction only')
            receipt = event['observation_receipt']
            require(receipt['candidate'] == candidate and receipt['source_fields_sha256'] == item['sha256'], 'Receipt source provenance')
            require(event['observed_y'] == float(target[candidate]) and
                    receipt['y_value_sha256'] == array_digest(np.array([target[candidate]], float)), 'Observed Y from sealed source')
            if structured:
                require(event['observed_s'] == float(source[candidate]) and
                        receipt['s_value_sha256'] == array_digest(np.array([source[candidate]], float)), 'Observed S after candidate commit')
                ss.append(event['observed_s'])
            else:
                require('observed_s' not in event and 's_value_sha256' not in receipt, 'Composition receives property only')
            ids.append(candidate); ys.append(event['observed_y'])
            require(event['state_after_sha256'] == state_digest(fingerprints[regime], ids, ys, ss, rho, structured) and
                    event['confirmed_best_observed'] == max(ys), 'Actual receipt-updated state/confirmed value')
        require(history['experiments_used'] == 20 and history['property_measured'] == sorted(ids) and
                history['characterization_measured'] == (sorted(ids) if structured else []), 'Final full-count channels')
        require(record['experiments_used'] == record['property_count'] == 20 and record['characterization_count'] == (20 if structured else 0),
                'Record experiment counts')
        require(history['stop_reason'] == 'exactly20_synthesis_property_experiments_completed' and
                history['final_state_sha256'] == state_digest(fingerprints[regime], ids, ys, ss, rho, structured), 'Final state/stop')
        best = min(ids, key=lambda candidate: (-target[candidate], candidate))
        require(history['confirmed_recommendation'] == best and history['confirmed_best_observed'] == max(ys), 'Confirmed recommendation')
        mean, _ = block_posterior(matrices['kz'], matrices['ky_'+regime], ids, ys, ss if structured else None, rho)
        recommendation = int(np.argmax(mean))
        # Near-identical floating argmaxes are not policy outcomes; validate selected value as well.
        declared = history['final_posterior_recommendation']
        require(0 <= declared < len(x) and np.isclose(mean[declared], mean[recommendation], atol=ATOL, rtol=RTOL), 'Separate posterior recommendation')
        require(history['final_recommendation_confirmed'] == (declared in ids) == record['posterior_recommendation_confirmed'], 'Recommendation confirmation flag')
        maximum = float(target.max()); regret = maximum-max(ys)
        require(record['terminal_best_observed'] == max(ys) and record['terminal_confirmed_simple_regret'] == regret and
                record['pool_max_evaluator_only'] == maximum and record['posterior_recommendation_regret_separate'] == maximum-float(target[declared]),
                'Evaluator terminal/separate outcomes')
        curve_path = safe_path(output, record['trajectory_file']); curve = load_json(curve_path)
        require(digest(curve_path) == commits[record['episode_id']]['trajectory_sha256'] and
                curve['history_sha256'] == digest(history_path) and curve['pool_max_evaluator_only'] == maximum, 'Scored curve/history binding')
        require(len(curve['points']) == 20, 'Full count curve')
        for point, event in zip(curve['points'], events):
            require(point == {'experiment_count': event['experiment_index'], 'confirmed_best_observed': event['confirmed_best_observed'],
                              'simple_regret': maximum-event['confirmed_best_observed']}, 'Every confirmed count-curve point')
        initial_ceiling += max(target[initial[case]]) == maximum; terminal_ceiling += regret == 0.
        paths[cell] = ids
        scored.append({'library_seed': seed, 'start': case, 'regime': regime, 'rho': rho, 'arm': arm, 'terminal_regret': regret})
    for seed, regime, case in product(library_seeds, ('proportional', 'distinct_scales'), range(starts)):
        baseline = (seed, regime, 0., case, 'composition_ei')
        for rho in (0., .5, 1.):
            comp = (seed, regime, rho, case, 'composition_ei')
            require(paths[comp] == paths[baseline] and object_by_cell[comp] == object_by_cell[baseline], 'Fixed Y composition path/forecasts across rho')
            if regime == 'proportional' or rho == 0.:
                joint = (seed, regime, rho, case, 'joint_ei')
                require(paths[joint] == paths[comp] and object_by_cell[joint] == object_by_cell[comp], 'Exact conditional-null optimizer identity')
    family = primary_family(scored)
    summary = load_json(output/'summary.json')
    for regime, rho in product(('proportional', 'distinct_scales'), (0., .5, 1.)):
        cell_summary = summary[regime][str(rho)]
        per_library = []
        for seed in library_seeds:
            diffs = [next(row['terminal_regret'] for row in scored if row['library_seed'] == seed and row['start'] == case and
                          row['regime'] == regime and row['rho'] == rho and row['arm'] == 'joint_ei') -
                     next(row['terminal_regret'] for row in scored if row['library_seed'] == seed and row['start'] == case and
                          row['regime'] == regime and row['rho'] == rho and row['arm'] == 'composition_ei') for case in range(starts)]
            per_library.append(float(np.mean(diffs)))
        require(cell_summary['seed_level_deltas'] == per_library and cell_summary['library_seeds'] == library_seeds and
                cell_summary['independent_gp_libraries'] == len(library_seeds), 'Every condition library pairing')
        close(np.asarray(cell_summary['mean_joint_minus_composition_terminal_regret']), np.asarray(np.mean(per_library)), 'Every cell contrast')
        for arm in ('composition_ei', 'joint_ei'):
            selected = [row for row in records if row['regime'] == regime and row['rho'] == rho and row['arm'] == arm]
            values = cell_summary['arms'][arm]
            require(values['episodes'] == len(selected) and values['optimum_found'] == sum(row['terminal_confirmed_simple_regret'] == 0. for row in selected),
                    'Absolute condition counts/ceilings')
            close(np.asarray(values['mean_terminal_confirmed_simple_regret']), np.asarray(np.mean([row['terminal_confirmed_simple_regret'] for row in selected])), 'Absolute condition mean regret')
            close(np.asarray(values['mean_terminal_best_observed']), np.asarray(np.mean([row['terminal_best_observed'] for row in selected])), 'Absolute condition best observed')
    primary = load_json(output/'primary_contrasts.json')
    require(primary['family_size'] == 2 and primary['bootstrap_seed'] == 2026120507 and primary['quantiles'] == [.0125, .9875], 'Primary analysis registration')
    indices = np.random.default_rng(2026120507).integers(0, len(library_seeds), size=(20000, len(library_seeds)), dtype=np.int64)
    require(primary['resample_indices_sha256'] == array_digest(indices), 'Shared whole-library bootstrap receipt')
    for row in family['primary_family']:
        actual = primary['contrasts']['distinct_scales/rho'+str(row['rho'])+'/joint-minus-composition']
        close(np.asarray(actual['mean']), np.asarray(row['mean_joint_minus_composition']), 'Primary library-mean contrast')
        close(np.asarray(actual['approximate_simultaneous_interval']), np.asarray(row['adjusted_interval']), 'Primary library bootstrap interval')
        require(actual['seed_level_deltas'] == row['per_library_deltas'] and actual['independent_gp_libraries'] == len(library_seeds),
                'Paired independent-library analysis')
        delta = np.asarray(row['per_library_deltas'])
        require(actual['negative_libraries'] == int(np.sum(delta < -1e-12)) and
                actual['tied_libraries'] == int(np.sum(np.abs(delta) <= 1e-12)) and
                actual['positive_libraries'] == int(np.sum(delta > 1e-12)), 'Reported library direction counts')
    mechanistic = load_json(output/'mechanistic_known_covariance_diagnostics.json')
    require(len(mechanistic) == starts*6, 'Complete initial information diagnostic')
    require({(row['regime'], float(row['rho']), row['case_index']) for row in mechanistic} ==
            set(product(('proportional', 'distinct_scales'), (0., .5, 1.), range(starts))), 'Unique initial diagnostic cells')
    for row in mechanistic:
        regime, rho, case = row['regime'], float(row['rho']), row['case_index']
        kz = matrices['kz']; ky = matrices['ky_'+regime]; ids = initial[case]
        cross, reduction = conditional_information(kz, ky, ids, rho)
        unknown = sorted(set(range(len(x)))-set(ids))
        _, base_variance = block_posterior(kz, ky, ids, np.zeros(6))
        yz = rho*kz[np.ix_(ids, ids)]
        residual = kz[np.ix_(ids, ids)] - yz.T @ cho_solve(cho_factor(ky[np.ix_(ids, ids)], lower=True), yz)
        close(np.asarray(row['conditional_cross_covariance_frobenius_norm']), np.asarray(np.linalg.norm(cross[unknown])), 'Initial conditional cross')
        close(np.asarray(row['mean_conditional_variance_reduction']), np.asarray(reduction[unknown].mean()), 'Initial variance reduction')
        close(np.asarray(row['relative_mean_variance_reduction']), np.asarray(reduction[unknown].mean()/base_variance[unknown].mean()), 'Initial relative variance reduction')
        close(np.asarray(row['minimum_residual_source_eigenvalue']), np.asarray(np.linalg.eigvalsh(residual).min()), 'Residual source PSD diagnostic')
        close(np.asarray(row['minimum_diagonal_variance_reduction']), np.asarray(reduction[unknown].min()), 'Variance reduction PSD diagnostic')
        require(row['minimum_residual_source_eigenvalue'] > 0. and row['minimum_diagonal_variance_reduction'] >= -1e-8 and
                row['numerical_psd_tolerance'] == 1e-8 and row['analytic_conditional_redundancy'] == (rho == 0. or regime == 'proportional'),
                'Registered covariance identity/PSD scope')
        if rho == 0. or regime == 'proportional':
            require(np.max(np.abs(cross)) <= 1e-9 and np.max(np.abs(reduction)) <= 1e-9, 'Initial analytic null covariance')
    return {'status': 'pass', 'episodes': len(records), 'property_receipts': len(records)*20,
            'structural_receipts': len(records)*10, 'adaptive_decisions': len(records)*14,
            'independent_gp_libraries': len(library_seeds), 'starts_per_library': starts,
            'initial_optimum_episodes': int(initial_ceiling), 'terminal_optimum_episodes': int(terminal_ceiling),
            'zero_max_ei_decisions': int(zero_vectors), 'exact_argmax_tie_decisions': int(exact_ties),
            'near_argmax_tie_decisions': int(near_ties), 'maximum_full_block_errors': numerical_max,
            'unique_forecast_objects': len(cache), 'primary_recomputed': family,
            'initial_known_covariance_diagnostics_verified': mechanistic,
            'known_prior_conditioning_reconstructed': True, 'hyperparameter_fits': 0,
            'scientific_gp_redraws': 0, 'numerical_atol': ATOL, 'numerical_rtol': RTOL,
            'config_sha256': digest(config_path) if config_path else None,
            'records_sha256': digest(output/'records.json'), 'verifier_sha256': digest(__file__),
            'scope': 'Saved source/trajectory and known Gaussian algebra audit; no new optimization or scientific field sampling'}


if __name__ == '__main__':
    from argparse import ArgumentParser
    from threadpoolctl import threadpool_limits
    parser = ArgumentParser()
    parser.add_argument('--output', required=True)
    parser.add_argument('--config', required=True)
    parser.add_argument('--certificate', required=True)
    args = parser.parse_args()
    with threadpool_limits(limits=1):
        certificate = audit_output(args.output, args.config)
    Path(args.certificate).write_text(json.dumps(certificate, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    print(json.dumps({key: certificate[key] for key in ('status', 'episodes', 'adaptive_decisions', 'property_receipts')}))
