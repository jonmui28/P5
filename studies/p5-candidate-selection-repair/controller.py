"""Twenty counted experiments; current-data EI or full-horizon EI-base rollout."""
from hashlib import sha256
import json

import numpy as np

import joint_gp as gp
import rollout


ARMS = ('composition_ei', 'joint_near_ei', 'composition_rollout', 'joint_near_rollout')
VECTOR_KEYS = ('mean', 'variance', 'ei', 'eligible')
INITIAL_EXPERIMENTS = 6
EXPERIMENT_BUDGET = 20
PRODUCTION_POLICY = {'id': 'allpool64-k16-fine2048', 'coarse_fantasies': 64,
    'refinement_candidates': 16, 'fine_fantasies': 2048, 'mean_slots': 8,
    'optimistic_slots': 6, 'paired_SE_multiplier': 2., 'SE_reference': 'coarse_mean_leader',
    'anchors': ['current_EI_max', 'global_legitimate_receipt_IVR_max'],
    'tie_policy': 'lowest_global_ID', 'fill': 'coarse_mean_order',
    'terminal_boundary': 'exact_all_eligible_EI', 'tail': 'all_eligible_full_remaining_to20',
    'return_semantics': 'RB_final_expected_confirmed_best'}


def plain(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, dict):
        return {str(key): plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(item) for item in value]
    if isinstance(value, np.generic):
        return value.item()
    return value


def fingerprint(prior, indices, y, s, paired):
    payload = {'prior': prior.fingerprint if paired else prior.target_fingerprint,
        'indices': list(map(int, indices)), 'y': gp.array_digest(np.asarray(y, float)), 'paired': paired}
    if paired:
        payload['s'] = gp.array_digest(np.asarray(s, float))
    return sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def vector_digest(values):
    return sha256('|'.join(key+':'+gp.array_digest(values[key]) for key in VECTOR_KEYS).encode()).hexdigest()


def refine_membership(candidates, pair_values, ei_choice, ivr_choice):
    candidates = np.asarray(candidates, int); pair_values = np.asarray(pair_values, float)
    means = pair_values.mean(axis=1)
    ranking = np.lexsort((candidates, -means)); leader_pos = int(ranking[0])
    differences = pair_values-pair_values[leader_pos][None, :]
    mean_difference = differences.mean(axis=1)
    se = differences.std(axis=1, ddof=1)/np.sqrt(pair_values.shape[1])
    optimistic = mean_difference+2*se
    optimistic_order = np.lexsort((candidates, -optimistic))
    chosen = list(candidates[ranking[:8]])+list(candidates[optimistic_order[:6]])+[ei_choice, ivr_choice]
    unique = list(dict.fromkeys(map(int, chosen)))
    for candidate in candidates[ranking]:
        if len(unique) >= min(16, len(candidates)):
            break
        if int(candidate) not in unique:
            unique.append(int(candidate))
    return np.array(sorted(unique[:16]), int), {'coarse_mean': means, 'paired_difference_mean': mean_difference,
        'paired_difference_SE': se, 'optimistic_score': optimistic,
        'coarse_leader': int(candidates[leader_pos])}


def _lean_blocks(result):
    return [{key: value for key, value in block.items() if key not in ['moments', 'loss_moments']}
            for block in result['blocks']]


def _pair_witness(data, ids, full_block, keep_pair_means=False):
    positions = [int(np.flatnonzero(data['candidates'] == candidate)[0]) for candidate in ids if candidate in data['candidates']]
    world_ids = data['world_ids']
    witness = {key: data[key] for key in ['world_ids', 'conditional_worlds', 'conditional_worlds_sha256']}
    witness.update(candidates=data['candidates'][positions], witness_paths=data['paths'][positions][:, world_ids, :],
        witness_terminal_utility=data['terminal_utility'][positions][:, world_ids],
        audit_scope=np.array('two_predeclared_world_rows_only'),
        full_paths_sha256=np.array(full_block['paths_sha256']),
        full_terminal_returns_sha256=np.array(full_block['terminal_returns_sha256']),
        full_worlds_sha256=np.array(full_block['worlds_sha256']))
    if keep_pair_means:
        values = data['terminal_utility']; half = values.shape[1]//2
        witness.update(all_candidates=data['candidates'], all_antithetic_pair_mean_utilities=(values[:, :half]+values[:, half:])/2)
    return witness


def plan(context, region_ids, fantasies, library_seed, model_name, *, workers=1):
    n = context.target_count; count = len(context.observed_candidates)
    eligible = np.ones(n, bool); eligible[context.observed_candidates] = False
    ei = gp.expected_improvement(context.mean[:n], np.diag(context.covariance)[:n], context.incumbent)
    ei[~eligible] = 0.; available = np.flatnonzero(eligible)
    ei_choice = int(available[np.argmax(ei[available])])
    if count == 19:
        return ei_choice, {'criterion': 'exact_terminal_EI', 'ei_candidate': ei_choice}, None, None
    if fantasies != 2048:
        raise ValueError('The repaired policy has fixed coarse64/fine2048 fidelity.')
    ivr = rollout.receipt_ivr(context)
    ivr_choice = int(available[np.argmax(ivr[available])])
    coarse_seed = rollout.fantasy_seed(library_seed, model_name, count, 'production_coarse')
    fine_seed = rollout.fantasy_seed(library_seed, model_name, count, 'production_fine')
    with rollout.StreamEvaluator(context, workers) as evaluator:
        coarse = evaluator.evaluate(64, coarse_seed, available, 20-count, audited_blocks=(0,))
        values = coarse['audits'][0]['terminal_utility']; pairs = (values[:, :32]+values[:, 32:])/2
        candidates, scores = refine_membership(available, pairs, ei_choice, ivr_choice)
        result = evaluator.evaluate(2048, fine_seed, candidates, 20-count, audited_blocks=(0, 31))
    chosen = int(candidates[np.argmax(result['moments']['mean'])])
    tables = {'coarse_candidates': available, 'coarse_mean': scores['coarse_mean'],
        'coarse_m2': coarse['moments']['m2'], 'paired_difference_mean': scores['paired_difference_mean'],
        'paired_difference_SE': scores['paired_difference_SE'], 'optimistic_score': scores['optimistic_score'],
        'fine_candidates': candidates, 'fine_mean': result['moments']['mean'], 'fine_m2': result['moments']['m2'],
        'fine_block_mean': np.stack([block['moments']['mean'] for block in result['blocks']]),
        'fine_block_m2': np.stack([block['moments']['m2'] for block in result['blocks']])}
    witness_ids = sorted(set([scores['coarse_leader'], chosen, ei_choice, ivr_choice]+available[:3].tolist()))
    audits = {'coarse-0': _pair_witness(coarse['audits'][0], witness_ids, coarse['blocks'][0], True)}
    audits.update({'fine-'+str(block): _pair_witness(data, witness_ids, result['blocks'][block])
                   for block, data in result['audits'].items()})
    metadata = {'criterion': 'full_remaining_horizon_EI_base_rollout', 'ei_candidate': ei_choice,
        'production_policy': PRODUCTION_POLICY, 'IVR_candidate': ivr_choice,
        'coarse_leader': scores['coarse_leader'], 'fine_candidates': candidates.tolist(),
        'coarse_stream_seed': coarse_seed, 'fine_stream_seed': fine_seed, 'fantasies': 2048,
        'return_semantics': 'RB_final_expected_confirmed_best',
        'independent_coarse_pairs': 32, 'independent_fine_pairs': 1024,
        'coarse_blocks': _lean_blocks(coarse), 'fine_blocks': _lean_blocks(result),
        'exact_argmax_tie_count': int(np.sum(result['moments']['mean'] == result['moments']['mean'].max()))}
    return chosen, metadata, audits, tables


def run_episode(prior, model, initial, observer, arm, fantasies, library_seed,
                decisions_file=None, audit_sink=None, heartbeat=None, table_sink=None):
    if arm not in ARMS or fantasies != 2048:
        raise ValueError('Unregistered arm or production fidelity.')
    paired = arm.startswith('joint_near'); planning = arm.endswith('rollout')
    if model.paired != paired:
        raise ValueError('Observation channel and model differ.')
    indices = []; y = []; s = []; events = []; decisions = []; vectors = []
    initial = list(map(int, initial)); n = len(prior.y_mean)
    if len(initial) != 6 or len(set(initial)) != 6 or min(initial) < 0 or max(initial) >= n or n < 20:
        raise ValueError('Invalid six-experiment initialization.')
    def observe(candidate, phase, before=None, commitment=None):
        receipt = observer.query(candidate, paired)
        indices.append(int(candidate)); y.append(float(receipt['y']))
        if paired:
            s.append(float(receipt['s']))
        event = {'experiment_index': len(indices), 'candidate': int(candidate), 'phase': phase,
            'observed_y': y[-1], 'characterization_observed': paired,
            'observation_receipt': receipt['receipt'], 'decision_sha256': commitment,
            'state_before_sha256': before, 'state_after_sha256': fingerprint(prior, indices, y, s, paired),
            'confirmed_best_observed': float(max(y))}
        if paired:
            event['observed_s'] = s[-1]
        events.append(event)
        if heartbeat is not None:
            heartbeat(len(indices))
    for index in initial:
        observe(index, 'initialization')
    while len(indices) < 20:
        context = model.condition(indices, y, s if paired else None)
        eligible = np.ones(n, bool); eligible[indices] = False
        ei = gp.expected_improvement(context.mean[:n], np.diag(context.covariance)[:n], max(y)); ei[~eligible] = 0.
        values = {'mean': context.mean[:n].copy(), 'variance': np.diag(context.covariance)[:n].copy(),
            'ei': ei.copy(), 'eligible': eligible.copy()}
        before = fingerprint(prior, indices, y, s, paired)
        audits = None
        if planning:
            candidate, planning_metadata, audits, tables = plan(context, prior.region_ids, fantasies,
                library_seed, 'near' if paired else 'composition')
            if tables is not None:
                if table_sink is None:
                    raise ValueError('Every repaired policy decision must seal its numerical tables.')
                planning_metadata['numerical_tables'] = table_sink(len(indices), tables)
        else:
            available = np.flatnonzero(eligible); candidate = int(available[np.argmax(ei[available])])
            planning_metadata = {'criterion': 'analytic_EI'}
        row = {'step': len(decisions), 'next_experiment_index': len(indices)+1, 'candidate': candidate,
            'state_before_sha256': before, 'vectors_sha256': vector_digest(values),
            'selected_ei': float(ei[candidate]), 'incumbent': float(max(y)), 'paired': paired,
            'candidate_characterization_available_before_choice': False, 'planning': planning_metadata}
        if audits is not None and audit_sink is not None and len(indices) in [6, 12, 18]:
            row['planning_audit'] = audit_sink(len(indices), audits)
        serialized = json.dumps(row, sort_keys=True, allow_nan=False)
        commitment = sha256(serialized.encode()).hexdigest()
        if decisions_file is not None:
            decisions_file.write(serialized+'\n'); decisions_file.flush()
        decisions.append(row | {'decision_sha256': commitment}); vectors.append(values)
        if before != fingerprint(prior, indices, y, s, paired):
            raise ValueError('Policy history changed after commitment.')
        observe(candidate, planning_metadata['criterion'], before, commitment)
    final = model.condition(indices, y, s if paired else None)
    return {'arm': arm, 'events': events, 'decisions': decisions, 'property_count': len(y),
        'characterization_count': len(s), 'observed_candidates': indices,
        'final_mean': final.mean[:n].tolist(), 'final_posterior_recommendation': int(np.argmax(final.mean[:n])),
        'terminal_best_observed': float(max(y)), 'stop_reason': 'exactly20_counted_experiments',
        'candidate_characterization_available_before_choice': False}, {
            key: np.stack([value[key] for value in vectors]) for key in VECTOR_KEYS}
