"""Independent saved paid-trajectory audit. No GP/PCA fitting or policy reruns."""
from hashlib import sha256
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def close(actual, expected, message):
    require(np.allclose(actual, expected, rtol=1e-10, atol=1e-11), message)


def canonical_pin(value):
    return sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def row_hash(value):
    return sha256(np.ascontiguousarray(value).tobytes()).hexdigest()


def normalized_row(value):
    value = np.array(value, dtype=float, copy=True)
    require(value.ndim == 1 and np.isfinite(value).all() and np.all(value >= 0) and value.sum() > 0,
            'Invalid purchased spectral row')
    return value/value.sum()


def cost_ticks(mode, price_ticks):
    return {'property': 100, 'xrd': price_ticks, 'paired': 100+price_ticks}[mode]


def legal_actions(count, properties, scanned, remaining, price, composition=False, reserve=0, scans=True):
    result = {}
    for index in range(count):
        if index in properties:
            continue
        modes = ['property'] if composition or index in scanned else ['paired']+(['xrd'] if scans else [])
        for mode in modes:
            cost = cost_ticks(mode, price)
            if cost+reserve <= remaining:
                result[(index, mode)] = cost
    return result


def verify_episode(history, pool_global_ids, shuffle_source_global_ids, source_raw, source_y):
    """Verify one saved controller history against unchanged evaluator arrays."""
    pool = np.asarray(pool_global_ids, int)
    shuffle = np.asarray(shuffle_source_global_ids, int)
    require(len(set(pool.tolist())) == len(pool) and np.array_equal(np.sort(shuffle), np.sort(pool))
            and np.all(shuffle != pool), 'Pool shuffle must preserve the exact spectral multiset')
    count = len(pool)
    arm = history['arm']; composition = arm == 'composition_ei'; kg = arm.startswith('repeated_kg')
    require(arm in {'composition_ei', 'paired_ei_intact', 'paired_ei_shuffled', 'repeated_kg_intact', 'repeated_kg_shuffled'}, 'Unknown arm')
    price = int(round(history['xrd_price']*100)) if 'xrd_price' in history else int(history['price_ticks'])
    budget = int(round(history['total_budget']*100))
    require(price in (1, 25) and budget == 2050, 'Registered price/budget differs')
    initial = list(history['initial'])
    require(len(initial) == len(set(initial)) == 6, 'Initial schedule differs')
    mapping = shuffle if arm.endswith('shuffled') else pool
    initialization = history['initialization']
    encoder = initialization['encoder']
    origin = basis = scale = None
    if composition:
        require(encoder is None, 'Composition arm received a spectral encoder')
    else:
        origin = np.asarray(encoder['origin'], float)
        basis = np.asarray(encoder['basis'], float)
        scale = np.asarray(encoder['scale'], float)
        require(basis.shape == (2, source_raw.shape[1]) and scale.shape == (2,) and np.all(scale > 0), 'Encoder shape/scale differs')
        close(basis@basis.T, np.eye(2), 'Encoder basis is not orthonormal')
        rows = np.array([normalized_row(source_raw[mapping[i]]) for i in initial])
        close(origin, rows.mean(axis=0), 'Encoder uses noninitial spectral mean')
        close(scale, np.maximum(((rows-origin)@basis.T).std(axis=0), 1e-12), 'Encoder scale uses noninitial spectra')
        packed = np.concatenate([origin, basis.ravel(), scale])
        require(encoder['summary']['fit_indices'] == initial and encoder['summary']['sha256'] == row_hash(packed), 'Encoder source/hash differs')
        require(encoder['summary']['uses_unmeasured_spectra'] is False and encoder['summary']['frozen_after_initial_pairs'] is True, 'Encoder information scope differs')
    props = {}; scanned = set(); spent = 0; decision_index = 0
    kg_numerics = {'decisions': 0, 'all_action_gains_exact_zero': 0, 'selected_score_exact_ties': 0,
                   'first_larger_fantasy_audit_agreement': None}
    state = initialization['initial_state_sha256']
    require(len(history['events']) >= 6, 'Incomplete initialization receipts')
    for event_index, event in enumerate(history['events']):
        index, mode = int(event['candidate']), event['mode']
        require(0 <= index < count and mode in ('property', 'paired', 'xrd'), 'Invalid candidate/output')
        expected_cost = cost_ticks(mode, price)
        require(event['event_id'] == event_index and index not in props, 'Duplicate property or event identity')
        require(not (mode in ('xrd', 'paired') and index in scanned), 'Duplicate purchased spectrum')
        require(not (mode == 'property' and not composition and index not in scanned), 'Property-only action lacks known parent')
        close(event['cost'], expected_cost/100, 'Receipt action cost differs')
        require(spent+expected_cost <= budget, 'Unaffordable paid observation')
        if event_index < 6:
            require(index == initial[event_index] and mode == ('property' if composition else 'paired')
                    and event['phase'] == 'initialization' and event['decision_sha256'] is None, 'Initial receipt differs')
        else:
            require(decision_index < len(history['decisions']), 'Missing decision before receipt')
            decision = history['decisions'][decision_index]
            pin = decision['decision_sha256']
            require(pin == canonical_pin({key: value for key, value in decision.items() if key != 'decision_sha256'}), 'Decision commitment hash differs')
            require(pin == event['decision_sha256'] and decision['step'] == decision_index
                    and decision['phase'] == event['phase'], 'Decision/receipt identity differs')
            require(decision['state_before_sha256'] == event['state_before_sha256'] == state, 'Posterior state chain differs')
            close(decision['remaining_budget'], (budget-spent)/100, 'Decision remaining budget differs')
            selected = decision['selected']
            require((selected['candidate'], selected['mode']) == (index, mode), 'Selected action differs from receipt')
            close(selected['cost'], expected_cost/100, 'Selected action price differs')
            means = np.asarray(decision['posterior_mean'], float)
            require(means.shape == (count,) and np.isfinite(means).all(), 'Posterior mean scope differs')
            reserve = 0
            phase = decision['phase']
            if kg and phase == 'repeated_kg':
                reserve = 100+price if any(i not in props and i not in scanned for i in range(count)) else 100
                expected = legal_actions(count, props, scanned, budget-spent, price, reserve=reserve)
                criterion = 'knowledge_gradient_per_cost'
            elif kg and phase == 'terminal_closing_assay':
                protected = 100+price if any(i not in props and i not in scanned for i in range(count)) else 100
                require(not legal_actions(count, props, scanned, budget-spent, price, reserve=protected), 'Closing before KG reserve rule exhausted')
                expected = legal_actions(count, props, scanned, budget-spent, price, scans=False)
                criterion = 'posterior_mean_among_affordable_unassayed'
                require(event_index == len(history['events'])-1, 'KG continued after registered closing assay')
            else:
                require(not kg and phase == ('composition_ei' if composition else 'paired_ei'), 'Unregistered fallback phase')
                expected = legal_actions(count, props, scanned, budget-spent, price, composition=composition, scans=False)
                criterion = 'expected_improvement_per_cost'
            require(decision['criterion'] == criterion, 'Acquisition criterion changed')
            close(decision['confirmation_reserve'], reserve/100, 'Confirmation reserve differs')
            rows = decision['action_scores']
            require(len(rows) == len(expected) and {(r['candidate'], r['mode']) for r in rows} == set(expected), 'Incomplete legal action table')
            for row in rows:
                key = row['candidate'], row['mode']
                close(row['cost'], expected[key]/100, 'Action table cost differs')
                require(np.isfinite(row['gain']) and np.isfinite(row['score_per_cost']), 'Nonfinite action score')
                if phase == 'terminal_closing_assay':
                    close(row['gain'], means[row['candidate']], 'Closing score is not current posterior mean')
                    close(row['score_per_cost'], row['gain'], 'Closing criterion changed')
                else:
                    close(row['score_per_cost'], row['gain']/row['cost'], 'Cost-normalized action score differs')
            if phase == 'repeated_kg':
                ranked = sorted(rows, key=lambda r: (-r['score_per_cost'], r['cost'], r['candidate'], r['mode']))
                kg_numerics['all_action_gains_exact_zero'] += all(row['gain'] == 0. for row in rows)
                kg_numerics['selected_score_exact_ties'] += sum(row['score_per_cost'] == ranked[0]['score_per_cost'] for row in rows) > 1
                audit = decision['mc_audit']
                if kg_numerics['decisions'] == 0:
                    require(audit is not None and audit['used_for_selection'] is False, 'Missing/nonadvisory first KG numerical audit')
                    require({(r['candidate'], r['mode']) for r in audit['action_scores']} == set(expected), 'Numerical audit action scope differs')
                    alternate = sorted(audit['action_scores'], key=lambda r: (-r['score_per_cost'], r['cost'], r['candidate'], r['mode']))
                    agreement = (ranked[0]['candidate'], ranked[0]['mode']) == (alternate[0]['candidate'], alternate[0]['mode'])
                    require(audit['selected_agreement'] == agreement, 'Numerical audit agreement flag differs')
                    kg_numerics['first_larger_fantasy_audit_agreement'] = bool(agreement)
                else:
                    require(audit is None, 'Unregistered later KG numerical audit')
                kg_numerics['decisions'] += 1
            else:
                ranked = sorted(rows, key=lambda r: (-r['score_per_cost'], r['candidate']))
            require((index, mode) == (ranked[0]['candidate'], ranked[0]['mode']), 'Registered argmax/tie rule differs')
            require(event['state_after_sha256'] != state, 'Paid observation did not update posterior state')
            state = event['state_after_sha256']; decision_index += 1
        receipt = event['observation_receipt']
        require(receipt['candidate_global_id'] == int(pool[index]), 'Property candidate source differs')
        if mode in ('xrd', 'paired'):
            source_id = int(mapping[index])
            raw = np.array(source_raw[source_id], copy=True)
            require(receipt['raw_source_global_id'] == source_id and np.dtype(receipt['raw_xrd_dtype']) == raw.dtype,
                    'Spectral source identity/dtype differs')
            require(receipt['raw_xrd_sha256'] == row_hash(raw), 'Raw source spectral hash differs')
            close(event['raw_xrd'], raw, 'Purchased spectral values differ')
            normalized = normalized_row(raw)
            require(receipt['normalized_xrd_sha256'] == row_hash(normalized), 'Per-row normalized spectral hash differs')
            close(event['encoded_scores'], ((normalized-origin)@basis.T)/scale, 'Purchased spectral encoding differs')
            scanned.add(index)
        else:
            require('raw_xrd' not in event and 'encoded_scores' not in event, 'Property-only action received free spectral data')
        if mode in ('property', 'paired'):
            value = float(source_y[pool[index]])
            require(event['observed_y'] == value, 'Purchased property value differs')
            props[index] = value
        else:
            require('observed_y' not in event, 'XRD-only action received free property')
        spent += expected_cost
        close(event['cumulative_cost'], spent/100, 'Cumulative receipt cost differs')
        require(event['cumulative_cost_ticks'] == spent, 'Cent ledger differs')
        close(event['confirmed_best_observed'], max(props.values()), 'Best-so-far includes an unpurchased property')
    require(decision_index == len(history['decisions']), 'Unexecuted adaptive decision in saved history')
    require(history['property_measured'] == sorted(props) and history['xrd_measured'] == sorted(scanned), 'Observed output sets differ')
    require(history['spent_ticks'] == spent and history['unused_ticks'] == budget-spent, 'Terminal tick accounting differs')
    close(history['spent'], spent/100, 'Terminal spend differs')
    close(history['unused'], (budget-spent)/100, 'Terminal unused cost differs')
    require(not legal_actions(count, props, scanned, budget-spent, price, composition=composition, scans=False), 'Stopped while a legal property action remained affordable')
    best = min(props, key=lambda i: (-props[i], i))
    require(history['confirmed_recommendation'] == best and history['confirmed_best_observed'] == props[best], 'Terminal confirmed result differs')
    require(history['final_state_sha256'] == state, 'Final posterior state commitment differs')
    require(history['kg_recomputations'] == sum(row['phase'] == 'repeated_kg' for row in history['decisions']), 'Repeated KG count differs')
    if kg:
        require(history['no_ei_remainder'] is True, 'KG used an unregistered EI remainder')
    recommended = history['final_posterior_recommendation']
    require(0 <= recommended < count and history['final_posterior_recommendation_confirmed'] == (recommended in props), 'Recommendation confirmation status differs')
    if 'final_posterior_mean' in history:
        require(recommended == int(np.argmax(history['final_posterior_mean'])), 'Terminal model recommendation differs')
    require(bool(history['stop_reason']), 'Missing terminal reason')
    ceiling = float(np.max(source_y[pool]))
    return {'event_count': len(history['events']), 'adaptive_decisions': decision_index,
            'paid_property_count': len(props), 'paid_xrd_count': len(scanned),
            'terminal_confirmed_regret': ceiling-props[best], 'spent_ticks': spent,
            'kg_numerical_diagnostics': kg_numerics,
            'recommendation_regret_separate': ceiling-float(source_y[pool[recommended]]),
            'verified_cost_curve': [{'cost': event['cumulative_cost'], 'confirmed_best': event['confirmed_best_observed'],
                                    'regret': ceiling-event['confirmed_best_observed']} for event in history['events']]}


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def expected_schedule(x, config):
    """Recheck public geometric recipes only; no target/spectrum-based selection."""
    distance = cdist(x, x)
    selected = [int(np.argmin(np.linalg.norm(x-x.mean(axis=0), axis=1)))]
    while len(selected) < config['pool_size']:
        available = np.array(sorted(set(range(len(x)))-set(selected)), int)
        selected.append(int(available[np.argmax(distance[np.ix_(available, selected)].min(axis=1))]))
    pool = np.array(sorted(selected), int)
    anchors = np.random.default_rng(config['start_seed']).permutation(len(pool))[:config['starts']]
    local_distance = cdist(x[pool], x[pool])
    initial = []
    for anchor in anchors:
        chosen = [int(anchor)]
        while len(chosen) < 6:
            available = np.array(sorted(set(range(len(pool)))-set(chosen)), int)
            chosen.append(int(available[np.argmax(local_distance[np.ix_(available, chosen)].min(axis=1))]))
        initial.append(chosen)
    rng = np.random.default_rng(config['shuffle_seed'])
    for proposal in range(config['derangement_max_proposals']):
        shuffle = rng.permutation(len(pool))
        if np.all(shuffle != np.arange(len(pool))):
            return pool, anchors, initial, shuffle, proposal+1
    raise ValueError('Registered shuffle proposal limit exhausted')


def verify_study(output, frozen, input_paths, certificate):
    output, frozen, certificate = Path(output).resolve(), Path(frozen), Path(certificate)
    require(not certificate.exists() and not certificate.resolve().is_relative_to(output), 'Preserve immutable output/existing certificate')
    config = read(frozen/'config.json')
    for name, expected in config['inputs_sha256'].items():
        require(name in input_paths and digest(input_paths[name]) == expected, 'Input hash differs: '+name)
    manifest = read(output/'artifact_manifest.json')
    require(manifest['config_sha256'] == digest(frozen/'config.json')
            and manifest['input_sha256'] == config['inputs_sha256']
            and manifest['implementation_sha256'] == config['implementation_sha256'], 'Manifest source/config binding differs')
    for name, item in manifest['artifacts'].items():
        path = (output/name).resolve()
        require(path.is_relative_to(output) and digest(path) == item['sha256'] and path.stat().st_size == item['bytes'], 'Output hash/inventory differs: '+name)
    require({p.relative_to(output).as_posix() for p in output.rglob('*') if p.is_file()}
            == set(manifest['artifacts']) | {'artifact_manifest.json', 'execution_environment.json'}, 'Output inventory differs')
    def arrays(path, keys):
        with np.load(path, allow_pickle=False) as archive:
            return {key: archive[key] for key in keys}
    x = arrays(input_paths['data/candidates.npz'], ['composition'])['composition']
    sources = {}
    for seed in (61001, 61002, 61003):
        for condition in ('clean', 'leading_signal'):
            values = arrays(input_paths[f'data/seed-{seed}/{condition}/assay_store.npz'], ['xrd_observed', 'y_observed'])
            sources[f'synthetic-{seed}-{condition}'] = values['xrd_observed'], values['y_observed']
    values = arrays(input_paths['data/FeCoNi_coercivity_921.npz'], ['x2', 'x1', 'y'])
    require(np.array_equal(values['x2'], x), 'Source geometry differs')
    sources['measured-feco-coercivity'] = values['x1'], values['y']
    pool, anchors, initials, shuffle, proposals = expected_schedule(x, config)
    plan = read(output/'pool_and_schedule.json')
    require(plan['pool_global_ids'] == pool.tolist() and plan['anchors_local'] == anchors.tolist()
            and plan['initial_local_ids_by_case'] == initials and plan['shuffle_source_local_ids'] == shuffle.tolist()
            and plan['shuffle_source_global_ids_per_candidate'] == pool[shuffle].tolist()
            and plan['derangement_proposals_consumed'] == proposals, 'Public target-free pool/schedule/shuffle recipe differs')
    records = read(output/'records.json'); commits = read(output/'episode_commit_index.json')
    by_id = {r['episode_id']: r for r in records}
    arms = ('composition_ei', 'paired_ei_intact', 'paired_ei_shuffled', 'repeated_kg_intact', 'repeated_kg_shuffled')
    expected_ids = {f'{dataset}--case-{case:02d}--price-{price:02d}--{arm}'
                    for dataset in sources for case in range(config['starts']) for price in (1, 25) for arm in arms}
    require(set(by_id) == set(commits) == expected_ids and len(records) == config['expected_episodes'], 'Full episode cohort differs')
    verified = {}; initial_matches = {}; composition_paths = {}
    for label in sorted(expected_ids):
        record = by_id[label]; folder = output/'episodes'/label; commit = commits[label]
        paths = {'history': folder/'history_before_scoring.json', 'decisions': folder/'decisions_before_observations.jsonl',
                 'initial_model': folder/'initial_model.json', 'trajectory': folder/'cost_trajectory_after_history_seal.json'}
        for kind, path in paths.items():
            require(digest(path) == commit[kind+'_sha256'], 'Episode commit differs: '+kind)
        history = read(paths['history'])
        require(history['dataset'] == record['dataset'] and history['case_index'] == record['case_index']
                and history['arm'] == record['arm'] and history['xrd_price'] == record['xrd_price'], 'Episode context differs')
        require(history['initial'] == initials[record['case_index']], 'Case initial observations differ')
        require(history['initial_model_file_sha256'] == digest(paths['initial_model'])
                and history['decision_file_sha256'] == digest(paths['decisions']), 'Pre-observation file bindings differ')
        require(read(paths['initial_model']) == history['initialization'], 'Initial model changed during episode')
        decisions = [json.loads(line) for line in paths['decisions'].read_text().splitlines() if line.strip()]
        require(len(decisions) == history['decisions_count'], 'Decision count differs')
        history['decisions'] = [row | {'decision_sha256': canonical_pin(row)} for row in decisions]
        raw, y = sources[record['dataset']]
        result = verify_episode(history, pool, pool[shuffle], raw, y)
        require(record['history_sha256'] == digest(paths['history']), 'Scored history binding differs')
        for metric, expected in [('terminal_confirmed_simple_regret', result['terminal_confirmed_regret']),
                                 ('terminal_best_observed', history['confirmed_best_observed']),
                                 ('property_count', result['paid_property_count']), ('xrd_count', result['paid_xrd_count']),
                                 ('spent', result['spent_ticks']/100), ('unused', (2050-result['spent_ticks'])/100),
                                 ('unmeasured_recommendation_regret', result['recommendation_regret_separate'])]:
            close(record[metric], expected, 'Terminal record differs: '+metric)
        trajectory = read(paths['trajectory'])
        require(trajectory['history_sha256'] == digest(paths['history']) and trajectory['piecewise_constant_between_receipts'] is True, 'Cost curve seal/rule differs')
        points = trajectory['points']
        require(len(points) == len(result['verified_cost_curve'])+1, 'Cost curve receipt count differs')
        for point, expected in zip(points[:-1], result['verified_cost_curve']):
            close(point['cumulative_cost'], expected['cost'], 'Cost curve uses future expenditure')
            close(point['confirmed_best_observed'], expected['confirmed_best'], 'Cost curve uses unpurchased property')
            close(point['simple_regret'], expected['regret'], 'Cost curve regret differs')
        close(points[-1]['cumulative_cost'], 20.5, 'Final cost cap extension differs')
        close(points[-1]['confirmed_best_observed'], history['confirmed_best_observed'], 'Unused budget received free value')
        close(points[-1]['simple_regret'], result['terminal_confirmed_regret'], 'Terminal curve differs')
        require(points[-1]['mode'] == 'unused_budget_flat_extension', 'Unspent budget endpoint differs')
        key = record['dataset'], record['case_index']
        if record['arm'] == 'composition_ei':
            path = [(e['candidate'], e['mode'], e['observed_y'], e['cost']) for e in history['events']]
            require(key not in composition_paths or composition_paths[key] == path, 'Composition path depends on unused spectral price')
            composition_paths[key] = path
        else:
            group = key+(record['arm'].endswith('shuffled'),)
            initial = history['initialization']
            signature = initial['initial_state_sha256'], initial['encoder'], initial['fit_parameters']
            require(group not in initial_matches or initial_matches[group] == signature, 'Paired EI/KG initial model/encoder mismatch')
            initial_matches[group] = signature
            close(initial['fit_parameters']['source_covariance_ridge'], 1e-8, 'Registered source covariance residual differs')
        verified[label] = result
    summary = read(output/'summary.json')
    for dataset in sources:
        for price in (.01, .25):
            section = summary[dataset][str(price)]
            groups = {arm: sorted([r for r in records if r['dataset'] == dataset and r['xrd_price'] == price and r['arm'] == arm], key=lambda r: r['case_index']) for arm in arms}
            for arm, rows in groups.items():
                close(section['means'][arm]['terminal_confirmed_simple_regret'], np.mean([r['terminal_confirmed_simple_regret'] for r in rows]), 'Terminal summary mean differs')
            for name, contrast in section['contrasts'].items():
                first, second = name.split('-minus-')
                delta = np.array([a['terminal_confirmed_simple_regret']-b['terminal_confirmed_simple_regret'] for a, b in zip(groups[first], groups[second])])
                close(contrast['mean_terminal_confirmed_regret_delta'], delta.mean(), 'Primary/ablation contrast differs')
                require(contrast['negative'] == int(np.sum(delta < -1e-12)) and contrast['ties'] == int(np.sum(np.abs(delta) <= 1e-12))
                        and contrast['positive'] == int(np.sum(delta > 1e-12)), 'Contrast signs/ties differ')
    result = {'status': 'pass', 'checked_at_utc': datetime.now(timezone.utc).isoformat(),
              'verifier_sha256': digest(__file__), 'verified_full_episodes': len(verified),
              'verified_paid_receipts': sum(v['event_count'] for v in verified.values()),
              'verified_adaptive_decisions': sum(v['adaptive_decisions'] for v in verified.values()),
              'model_refits': 0, 'pca_refits': 0, 'primary_endpoint': 'Terminal confirmed finite-pool simple regret at matched total cost',
              'config_sha256': digest(frozen/'config.json'), 'episode_index_sha256': digest(output/'episode_commit_index.json'),
              'evaluator_pool_ranges': {name: {'minimum': float(y[pool].min()), 'maximum': float(y[pool].max()),
                                              'range': float(np.ptp(y[pool]))} for name, (_, y) in sources.items()},
              'kg_numerical_diagnostics_by_episode': {name: value['kg_numerical_diagnostics'] for name, value in verified.items()
                                                       if value['kg_numerical_diagnostics']['decisions']},
              'checks': ['source/pool/shuffle/schedule', 'paid raw/normalized/encoded receipts', 'integer cost/legal actions/reserve/closing',
                         'complete KG reranking/EI argmax/state chains', 'initial model matching', 'confirmed best/terminal regret/cost curves',
                         'primary and structural/cost contrasts'],
              'limits': 'No GP/PCA refits or independent KG integration; validates saved decisions, receipt/source algebra, state commitments and full-episode outcomes. No isolated-next-action performance metric.'}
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
