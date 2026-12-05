"""Independent saved experiment-count audit: no GP/PCA fitting or policy rerun."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist

ARMS = ('composition_ei', 'paired_ei_intact', 'paired_ei_shuffled', 'paired_kg_intact', 'paired_kg_shuffled')


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def close(actual, expected, message):
    require(np.allclose(actual, expected, rtol=1e-10, atol=1e-11), message)


def canonical_pin(row):
    return sha256(json.dumps(row, sort_keys=True, allow_nan=False).encode()).hexdigest()


def row_pin(row):
    return sha256(np.ascontiguousarray(row).tobytes()).hexdigest()


def normalize_row(row):
    row = np.array(row, dtype=float, copy=True)
    require(row.ndim == 1 and np.isfinite(row).all() and np.all(row >= 0) and row.sum() > 0, 'Invalid acquired spectrum')
    return row/row.sum()


def verify_episode(history, pool, shuffled_sources, raw_source, labels):
    pool, shuffled_sources = np.asarray(pool, int), np.asarray(shuffled_sources, int)
    require(np.array_equal(np.sort(pool), np.sort(shuffled_sources)) and np.all(pool != shuffled_sources), 'Within-pool shuffle differs')
    arm = history['arm']; composition = arm == 'composition_ei'; kg = arm.startswith('paired_kg')
    require(arm in ARMS, 'Unknown policy')
    require(history['experiment_budget'] == history['experiments_used'] == len(history['events']) == 20, 'Full twenty-experiment horizon differs')
    require(len(history['decisions']) == 14, 'Adaptive experiment count differs')
    initial = history['initial']; require(len(initial) == len(set(initial)) == 6, 'Initialization count differs')
    mode = 'property' if composition else 'paired'
    mapping = shuffled_sources if arm.endswith('shuffled') else pool
    init = history['initialization']; encoder = init['encoder']
    require(init['initial_expensive_experiments'] == 6, 'Initial experiments uncounted')
    origin = basis = scale = None
    if composition:
        require(encoder is None, 'Composition model received spectral transform')
    else:
        origin, basis, scale = [np.asarray(encoder[key], float) for key in ('origin', 'basis', 'scale')]
        require(basis.shape == (2, raw_source.shape[1]) and scale.shape == (2,) and np.all(scale > 0), 'Encoder schema differs')
        initial_rows = np.array([normalize_row(raw_source[mapping[i]]) for i in initial])
        close(origin, initial_rows.mean(axis=0), 'Encoder used noninitial spectral mean')
        close(basis@basis.T, np.eye(2), 'Encoder basis is not orthonormal')
        close(scale, np.maximum(((initial_rows-origin)@basis.T).std(axis=0), 1e-12), 'Encoder used noninitial scaling')
        require(encoder['summary']['fit_indices'] == initial and encoder['summary']['sha256'] == row_pin(np.concatenate([origin, basis.ravel(), scale])), 'Frozen encoder provenance differs')
        require(encoder['summary']['uses_unmeasured_spectra'] is False and encoder['summary']['frozen_after_initial_pairs'] is True, 'Encoder availability scope differs')
    state = init['initial_state_sha256']; props = {}; scanned = set()
    numerics = {'kg_decisions': 0, 'all_gains_exact_zero': 0, 'leading_exact_ties': 0, 'first_64_128_agreement': None}
    for i, event in enumerate(history['events']):
        candidate = event['candidate']
        require(0 <= candidate < len(pool) and candidate not in props, 'Duplicate or invalid synthesized candidate')
        require(event['event_id'] == i and event['experiment_index'] == i+1 and event['expensive_experiments'] == 1,
                'Experiment ledger differs')
        require(event['mode'] == mode, 'Standalone characterization or unsupported observation mode')
        if i < 6:
            require(candidate == initial[i] and event['phase'] == 'initialization' and event['decision_sha256'] is None, 'Initialization receipt differs')
        else:
            decision = history['decisions'][i-6]
            require(decision['decision_sha256'] == canonical_pin({k: v for k, v in decision.items() if k != 'decision_sha256'})
                    == event['decision_sha256'], 'Pre-observation commitment differs')
            require(decision['step'] == i-6 and decision['next_experiment_index'] == i+1
                    and decision['remaining_expensive_experiments'] == 20-i, 'Pre-selection count differs')
            require(decision['state_before_sha256'] == event['state_before_sha256'] == state, 'Posterior state chain differs')
            require(decision['selected'] == {'candidate': candidate, 'mode': mode, 'experiment_count': 1}, 'Selected experiment differs')
            expected_phase = ('composition_ei' if composition else 'paired_kg' if kg and i < 19
                              else 'terminal_ei_boundary' if kg else 'paired_ei')
            expected_criterion = ('expected_improvement' if composition else 'paired_knowledge_gradient_per_one_expensive_experiment'
                                  if expected_phase == 'paired_kg' else 'marginal_expected_improvement_integrating_unobserved_parent')
            require(decision['phase'] == event['phase'] == expected_phase and decision['criterion'] == expected_criterion, 'Repeated KG/terminal boundary rule differs')
            means = np.asarray(decision['posterior_mean'], float)
            require(means.shape == (len(pool),) and np.isfinite(means).all(), 'Predictive mean scope differs')
            eligible = sorted(set(range(len(pool)))-set(props))
            rows = decision['action_scores']
            require(len(rows) == len(eligible) and sorted(r['candidate'] for r in rows) == eligible, 'Incomplete unsynthesized experiment ranking')
            for row in rows:
                require(row['mode'] == mode and row['experiment_count'] == 1 and np.isfinite(row['gain'])
                        and np.isfinite(row['selection_score']) and row['gain'] >= -1e-12, 'Illegal count/score in acquisition table')
                close(row['selection_score'], row['gain'], 'Experiment-count ranking changed to another denominator')
            ranked = sorted(rows, key=lambda r: (-r['selection_score'], r['candidate']))
            require(candidate == ranked[0]['candidate'], 'Stable acquisition argmax differs')
            if expected_phase == 'paired_kg':
                n = decision['numerical_diagnostics']; values = np.array([r['selection_score'] for r in rows])
                zero = bool(np.all(values == 0)); ties = int(np.sum(values == values.max()))
                require(n['all_estimated_gains_exactly_zero'] == zero and n['exact_leading_score_tie_count'] == ties, 'KG numerical flags differ')
                require(n['near_leading_score_tie_count_relative_1e_12'] == int(np.sum(np.abs(values-values.max()) <= 1e-12*max(1., float(np.max(np.abs(values)))))), 'KG numerical near-tie flag differs')
                if numerics['kg_decisions'] == 0:
                    audit = decision['mc_audit']
                    require(audit is not None and audit['used_for_selection'] is False, 'First independent fantasy audit missing')
                    require(sorted(r['candidate'] for r in audit['action_scores']) == eligible
                            and all(r['mode'] == 'paired' and r['experiment_count'] == 1 for r in audit['action_scores']), 'Fantasy audit availability scope differs')
                    alternative = min(audit['action_scores'], key=lambda r: (-r['selection_score'], r['candidate']))['candidate']
                    require(audit['selected_agreement'] == (alternative == candidate), 'Fantasy audit agreement differs')
                    numerics['first_64_128_agreement'] = bool(alternative == candidate)
                else:
                    require(decision['mc_audit'] is None, 'Unregistered later fantasy audit')
                numerics['kg_decisions'] += 1; numerics['all_gains_exact_zero'] += zero; numerics['leading_exact_ties'] += ties > 1
            else:
                require(decision['mc_audit'] is None and decision['numerical_diagnostics'] is None, 'EI phase mislabeled as KG')
            require(event['state_after_sha256'] != state, 'Actual experiment did not update posterior state')
            state = event['state_after_sha256']
        receipt = event['observation_receipt']; global_id = int(pool[candidate])
        require(receipt['candidate_global_id'] == receipt['synthesized_candidate_global_id'] == global_id, 'Synthesized/property source identity differs')
        require(event['observed_y'] == float(labels[global_id]), 'Counted property observation differs')
        props[candidate] = float(labels[global_id])
        if composition:
            require('raw_xrd' not in event and 'encoded_scores' not in event and 'raw_source_global_id' not in receipt, 'Composition received unrequested characterization')
        else:
            source_id = int(mapping[candidate]); raw = np.array(raw_source[source_id], copy=True); normalized = normalize_row(raw)
            require(receipt['raw_source_global_id'] == source_id and np.dtype(receipt['raw_xrd_dtype']) == raw.dtype
                    and receipt['raw_xrd_sha256'] == row_pin(raw) and receipt['normalized_xrd_sha256'] == row_pin(normalized), 'Characterization source/dtype/hash differs')
            close(event['raw_xrd'], raw, 'Actual acquired spectral row differs')
            close(event['encoded_scores'], (normalized-origin)@basis.T/scale, 'Frozen observed spectral encoding differs')
            scanned.add(candidate)
        close(event['confirmed_best_observed'], max(props.values()), 'Best-so-far includes an unsynthesized property')
    require(history['property_measured'] == sorted(props) and len(props) == 20
            and history['xrd_measured'] == sorted(scanned) and len(scanned) == (0 if composition else 20), 'Synthesis/property/characterization histories differ')
    best = min(props, key=lambda j: (-props[j], j))
    require(history['confirmed_recommendation'] == best and history['confirmed_best_observed'] == props[best], 'Confirmed terminal endpoint differs')
    require(history['final_state_sha256'] == state and history['kg_recomputations'] == (13 if kg else 0), 'Full updated policy history differs')
    require(history['terminal_ei_boundary_experiment'] == (20 if kg else None), 'Terminal EI count differs')
    require(history['zero_gain_kg_decisions'] == numerics['all_gains_exact_zero']
            and history['exact_leading_tie_kg_decisions'] == numerics['leading_exact_ties'], 'KG diagnostic totals differ')
    recommendation = int(np.argmax(history['final_posterior_mean']))
    require(history['final_posterior_recommendation'] == recommendation
            and history['final_posterior_recommendation_confirmed'] == (recommendation in props), 'Unconfirmed recommendation scope differs')
    require(history['stop_reason'] == 'exact_predeclared_twenty_expensive_experiments_completed', 'Unregistered early stop')
    ceiling, floor = float(labels[pool].max()), float(labels[pool].min()); span = ceiling-floor
    require(span > 0, 'Source pool range differs from completed study')
    return {'terminal_confirmed_simple_regret': ceiling-props[best], 'normalized_terminal_confirmed_regret': (ceiling-props[best])/span,
            'terminal_best_observed': props[best], 'property_count': 20, 'xrd_count': len(scanned),
            'posterior_recommendation_regret_separate': ceiling-float(labels[pool[recommendation]]),
            'initial_pool_optimum_present': max(e['observed_y'] for e in history['events'][:6]) == ceiling,
            'numerical_diagnostics': numerics,
            'curve': [{'experiment_count': e['experiment_index'], 'confirmed_best_observed': e['confirmed_best_observed'],
                       'simple_regret': ceiling-e['confirmed_best_observed'], 'normalized_simple_regret': (ceiling-e['confirmed_best_observed'])/span,
                       'mode': e['mode']} for e in history['events']]}


def expected_schedule(x, config):
    distance = cdist(x, x); chosen = [int(np.argmin(np.linalg.norm(x-x.mean(axis=0), axis=1)))]
    while len(chosen) < config['pool_size']:
        available = np.array(sorted(set(range(len(x)))-set(chosen)), int)
        chosen.append(int(available[np.argmax(distance[np.ix_(available, chosen)].min(axis=1))]))
    pool = np.array(sorted(chosen), int); local_distance = cdist(x[pool], x[pool])
    anchors = np.random.default_rng(config['start_seed']).permutation(len(pool))[:config['starts']]
    initial = []
    for anchor in anchors:
        selected = [int(anchor)]
        while len(selected) < 6:
            available = np.array(sorted(set(range(len(pool)))-set(selected)), int)
            selected.append(int(available[np.argmax(local_distance[np.ix_(available, selected)].min(axis=1))]))
        initial.append(selected)
    rng = np.random.default_rng(config['shuffle_seed'])
    for proposal in range(config['derangement_max_proposals']):
        permutation = rng.permutation(len(pool))
        if np.all(permutation != np.arange(len(pool))):
            return pool, anchors, initial, permutation, proposal+1
    raise ValueError('Registered derangement proposal bound exhausted')


def verify_study(output, frozen, inputs, certificate):
    output, frozen, certificate = Path(output).resolve(), Path(frozen), Path(certificate)
    require(not certificate.exists() and not certificate.resolve().is_relative_to(output), 'Preserve immutable output/existing certificate')
    config = read(frozen/'config.json')
    for name, expected in config['inputs_sha256'].items():
        require(name in inputs and digest(inputs[name]) == expected, 'Input pin differs: '+name)
    manifest = read(output/'artifact_manifest.json')
    require(manifest['config_sha256'] == digest(frozen/'config.json') and manifest['input_sha256'] == config['inputs_sha256']
            and manifest['implementation_sha256'] == config['implementation_sha256'], 'Manifest binding differs')
    for name, item in manifest['artifacts'].items():
        path = (output/name).resolve()
        require(path.is_relative_to(output) and digest(path) == item['sha256'] and path.stat().st_size == item['bytes'], 'Artifact hash/size differs: '+name)
    require({p.relative_to(output).as_posix() for p in output.rglob('*') if p.is_file()}
            == set(manifest['artifacts']) | {'artifact_manifest.json', 'execution_environment.json'}, 'Output inventory differs')
    def arrays(path, keys):
        with np.load(path, allow_pickle=False) as data:
            return {key: data[key] for key in keys}
    x = arrays(inputs['data/candidates.npz'], ['composition'])['composition']; sources = {}
    for seed in (61001, 61002, 61003):
        for condition in ('clean', 'leading_signal'):
            values = arrays(inputs[f'data/seed-{seed}/{condition}/assay_store.npz'], ['xrd_observed', 'y_observed'])
            sources[f'synthetic-{seed}-{condition}'] = values['xrd_observed'], values['y_observed']
    measured = arrays(inputs['data/FeCoNi_coercivity_921.npz'], ['x2', 'x1', 'y'])
    require(np.array_equal(measured['x2'], x), 'Source geometry differs')
    sources['measured-feco-coercivity'] = measured['x1'], measured['y']
    pool, anchors, initials, permutation, proposals = expected_schedule(x, config)
    schedule = read(output/'pool_and_schedule.json')
    require(schedule['pool_global_ids'] == pool.tolist() and schedule['anchors_local'] == anchors.tolist()
            and schedule['initial_local_ids_by_case'] == initials and schedule['shuffle_source_local_ids'] == permutation.tolist()
            and schedule['shuffle_source_global_ids_per_candidate'] == pool[permutation].tolist()
            and schedule['derangement_proposals_consumed'] == proposals, 'Target-free pool/schedule/shuffle differs')
    records = read(output/'records.json'); by_id = {r['episode_id']: r for r in records}; commits = read(output/'episode_commit_index.json')
    expected = {f'{dataset}--case-{case:02d}--{arm}' for dataset in sources for case in range(config['starts']) for arm in ARMS}
    require(set(by_id) == set(commits) == expected and len(records) == config['expected_episodes'], 'Complete episode cohort differs')
    verified = {}; matching_initials = {}
    for label in sorted(expected):
        record = by_id[label]; folder = output/'episodes'/label; commit = commits[label]
        paths = {'history': folder/'history_before_scoring.json', 'decisions': folder/'decisions_before_observations.jsonl',
                 'initial_model': folder/'initial_model.json', 'trajectory': folder/'experiment_count_trajectory_after_history_seal.json'}
        for kind, path in paths.items():
            require(digest(path) == commit[kind+'_sha256'], 'Episode commit differs: '+kind)
        history = read(paths['history'])
        require(history['dataset'] == record['dataset'] and history['case_index'] == record['case_index']
                and history['arm'] == record['arm'] and history['initial'] == initials[record['case_index']], 'Episode identity/init differs')
        require(history['decision_file_sha256'] == digest(paths['decisions']) and history['initial_model_file_sha256'] == digest(paths['initial_model'])
                and read(paths['initial_model']) == history['initialization'], 'Before-observation file/source bindings differ')
        decisions = [json.loads(line) for line in paths['decisions'].read_text().splitlines() if line.strip()]
        require(len(decisions) == history['decisions_count'] == 14, 'Counted adaptive decisions differ')
        history['decisions'] = [d | {'decision_sha256': canonical_pin(d)} for d in decisions]
        raw, y = sources[record['dataset']]; result = verify_episode(history, pool, pool[permutation], raw, y)
        require(record['history_sha256'] == digest(paths['history']) and record['experiment_budget'] == record['experiments_used'] == 20, 'Scored count/history differs')
        for metric in ('terminal_confirmed_simple_regret', 'normalized_terminal_confirmed_regret', 'terminal_best_observed',
                       'property_count', 'xrd_count', 'posterior_recommendation_regret_separate'):
            close(record[metric], result[metric], 'Terminal confirmed/separate endpoint differs: '+metric)
        trajectory = read(paths['trajectory'])
        require(trajectory['history_sha256'] == digest(paths['history']) and len(trajectory['points']) == 20, 'Count trajectory seal differs')
        for point, expected_point in zip(trajectory['points'], result['curve']):
            for key, value in expected_point.items():
                require(point[key] == value if isinstance(value, str) else np.isclose(point[key], value, rtol=1e-10, atol=1e-11), 'Count curve differs: '+key)
        if record['arm'] != 'composition_ei':
            key = record['dataset'], record['case_index'], record['arm'].endswith('shuffled')
            initial = history['initialization']; signature = initial['initial_state_sha256'], initial['encoder'], initial['fit_parameters']
            require(key not in matching_initials or matching_initials[key] == signature, 'Paired EI/KG initial model differs')
            matching_initials[key] = signature
            close(initial['fit_parameters']['source_covariance_ridge'], 1e-8, 'Initial latent residual differs')
        verified[label] = result
    summary = read(output/'summary.json')
    for dataset in sources:
        groups = {arm: sorted([r for r in records if r['dataset'] == dataset and r['arm'] == arm], key=lambda r: r['case_index']) for arm in ARMS}
        for arm, rows in groups.items():
            close(summary[dataset]['means'][arm]['terminal_confirmed_simple_regret'], np.mean([r['terminal_confirmed_simple_regret'] for r in rows]), 'Terminal summary mean differs')
        for name, value in summary[dataset]['contrasts'].items():
            first, second = name.split('-minus-')
            delta = np.array([a['terminal_confirmed_simple_regret']-b['terminal_confirmed_simple_regret'] for a, b in zip(groups[first], groups[second])])
            normalized = np.array([a['normalized_terminal_confirmed_regret']-b['normalized_terminal_confirmed_regret'] for a, b in zip(groups[first], groups[second])])
            close(value['mean_terminal_confirmed_regret_delta'], delta.mean(), 'Native terminal contrast differs')
            close(value['mean_normalized_terminal_regret_delta'], normalized.mean(), 'Normalized terminal contrast differs')
            require(value['negative'] == int(np.sum(delta < -1e-12)) and value['ties'] == int(np.sum(np.abs(delta) <= 1e-12))
                    and value['positive'] == int(np.sum(delta > 1e-12)), 'Terminal contrast signs differ')
    result = {'status': 'pass', 'checked_at_utc': datetime.now(timezone.utc).isoformat(), 'verifier_sha256': digest(__file__),
              'config_sha256': digest(frozen/'config.json'), 'episode_index_sha256': digest(output/'episode_commit_index.json'),
              'verified_full_episodes': len(verified), 'verified_expensive_experiments': len(verified)*20,
              'verified_adaptive_decisions': len(verified)*14, 'model_refits': 0, 'pca_refits': 0,
              'primary_endpoint': 'Terminal confirmed finite-pool simple regret after exactly20 synthesis/property experiments',
              'economic_advantage_studied': False, 'evaluator_pool_ranges': {name: {'minimum': float(y[pool].min()),
                  'maximum': float(y[pool].max()), 'range': float(np.ptp(y[pool]))} for name, (_, y) in sources.items()},
              'initial_pool_optimum_by_episode': {name: value['initial_pool_optimum_present'] for name, value in verified.items()},
              'numerical_kg_diagnostics_by_episode': {name: value['numerical_diagnostics'] for name, value in verified.items() if value['numerical_diagnostics']['kg_decisions']},
              'limits': 'No GP/PCA or KG re-integration. Verifies saved source/encoder algebra, full count/availability/action/state commitments, terminal outcomes and curves; no one-step performance gate or independent physical-population claim.'}
    certificate.write_text(json.dumps(result, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True); parser.add_argument('--frozen', required=True)
    parser.add_argument('--synthetic-root', required=True); parser.add_argument('--measured-source', required=True)
    parser.add_argument('--certificate', required=True)
    args = parser.parse_args(); config = read(Path(args.frozen)/'config.json')
    locations = {name: Path(args.measured_source) if name == 'data/FeCoNi_coercivity_921.npz'
                 else Path(args.synthetic_root)/name.removeprefix('data/') for name in config['inputs_sha256']}
    result = verify_study(args.output, args.frozen, locations, args.certificate)
    print(json.dumps({'status': result['status'], 'verified_full_episodes': result['verified_full_episodes']}))
