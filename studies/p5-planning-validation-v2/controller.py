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


def plan(context, region_ids, fantasies, library_seed, model_name, *, workers=1):
    n = context.target_count; count = len(context.observed_candidates)
    eligible = np.ones(n, bool); eligible[context.observed_candidates] = False
    ei = gp.expected_improvement(context.mean[:n], np.diag(context.covariance)[:n], context.incumbent)
    ei[~eligible] = 0.; available = np.flatnonzero(eligible)
    ei_choice = int(available[np.argmax(ei[available])])
    if count == 19:
        return ei_choice, {'criterion': 'exact_terminal_EI', 'ei_candidate': ei_choice}, None
    candidates = rollout.shortlist(context, region_ids)
    seed = rollout.fantasy_seed(library_seed, model_name, count, 'production')
    with rollout.StreamEvaluator(context, workers) as evaluator:
        result = evaluator.evaluate(fantasies, seed, candidates, 20-count)
    chosen = int(candidates[np.argmax(result['moments']['mean'])])
    metadata = {'criterion': 'full_remaining_horizon_EI_base_rollout', 'ei_candidate': ei_choice,
        'first_action_shortlist': candidates.tolist(), 'fantasies': fantasies, 'stream_seed': seed,
        'mean_terminal_utility': result['moments']['mean'].tolist(),
        'return_semantics': 'RB_final_expected_confirmed_best',
        'moments': plain(result['moments']), 'pairs_per_block': rollout.PAIRS_PER_BLOCK,
        'blocks': plain(result['blocks']), 'exact_argmax_tie_count': int(np.sum(result['moments']['mean'] == result['moments']['mean'].max()))}
    return chosen, metadata, result['audits']


def run_episode(prior, model, initial, observer, arm, fantasies, library_seed,
                decisions_file=None, audit_sink=None, heartbeat=None):
    if arm not in ARMS or fantasies not in [64, 256, 1024]:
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
            candidate, planning_metadata, audits = plan(context, prior.region_ids, fantasies,
                library_seed, 'near' if paired else 'composition')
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
