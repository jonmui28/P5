"""Full twenty-experiment EI policies with characterization revealed after choice."""
from hashlib import sha256
import json

import numpy as np

import joint_gp as gp


ARMS = ('composition_ei', 'joint_near', 'joint_far', 'joint_null')
EXPERIMENT_BUDGET = 20
INITIAL_EXPERIMENTS = 6
VECTOR_KEYS = ('mean', 'variance', 'ei', 'eligible')


def vector_digest(values):
    return sha256('|'.join(key+':'+gp.array_digest(values[key]) for key in VECTOR_KEYS).encode()).hexdigest()


def state_fingerprint(prior, indices, y, s, use_structure):
    state = {'prior': prior.fingerprint if use_structure else prior.target_fingerprint,
             'indices': list(map(int, indices)), 'y_sha256': gp.array_digest(np.asarray(y, float)),
             'use_structure': bool(use_structure)}
    if use_structure:
        state['s_sha256'] = gp.array_digest(np.asarray(s, float))
    return sha256(json.dumps(state, sort_keys=True).encode()).hexdigest()


def run_episode(priors, initial, observer, arm, decisions_file=None, *, structure_disabled=False):
    if arm not in ARMS:
        raise ValueError('Unregistered information-location arm.')
    variant = 'null' if arm == 'composition_ei' else arm.removeprefix('joint_')
    prior = priors[variant]
    initial = list(map(int, initial)); n = len(prior.y_mean)
    if n < 20 or len(initial) != 6 or len(set(initial)) != 6 or min(initial) < 0 or max(initial) >= n:
        raise ValueError('Six unique mirrored initial rows and at least20 candidates required.')
    receive_structure = arm != 'composition_ei'; use_structure = receive_structure and not structure_disabled
    indices = []; y = []; s = []; events = []; decisions = []; vectors = []

    def observe(index, phase, before=None, decision_sha=None):
        observation = observer.query(int(index), receive_structure)
        indices.append(int(index)); y.append(float(observation['y']))
        if receive_structure:
            s.append(float(observation['s']))
        event = {'experiment_index': len(indices), 'candidate': int(index), 'phase': phase,
                 'observed_y': float(observation['y']), 'characterization_observed': receive_structure,
                 'observation_receipt': observation['receipt'], 'decision_sha256': decision_sha,
                 'state_before_sha256': before,
                 'state_after_sha256': state_fingerprint(prior, indices, y, s, use_structure),
                 'confirmed_best_observed': float(max(y))}
        if receive_structure:
            event['observed_s'] = float(observation['s'])
        events.append(event)

    for index in initial:
        observe(index, 'initialization')
    while len(indices) < 20:
        post = gp.posterior(prior, indices, np.asarray(y), np.asarray(s) if use_structure else None, use_structure=use_structure)
        eligible = np.ones(n, bool); eligible[indices] = False
        ei = gp.expected_improvement(post['mean'], post['variance'], max(y)); ei[~eligible] = 0.
        candidates = np.flatnonzero(eligible); selected = int(candidates[np.argmax(ei[candidates])])
        values = {'mean': post['mean'].copy(), 'variance': post['variance'].copy(), 'ei': ei.copy(), 'eligible': eligible.copy()}
        before = state_fingerprint(prior, indices, y, s, use_structure)
        row = {'step': len(decisions), 'next_experiment_index': len(indices)+1, 'candidate': selected,
               'state_before_sha256': before, 'vectors_sha256': vector_digest(values),
               'selected_ei': float(ei[selected]), 'incumbent': float(max(y)),
               'exact_argmax_tie_count': int(np.sum(ei[candidates] == ei[selected])),
               'near_argmax_count_relative_1e_12': int(np.sum(np.abs(ei[candidates]-ei[selected]) <= 1e-12*max(1., abs(float(ei[selected]))))),
               'analytic_identity': post['analytic_identity'], 'use_structure': use_structure,
               'candidate_characterization_available_before_choice': False}
        serialized = json.dumps(row, sort_keys=True, allow_nan=False)
        decision_sha = sha256(serialized.encode()).hexdigest()
        if decisions_file is not None:
            decisions_file.write(serialized+'\n'); decisions_file.flush()
        decisions.append(row | {'decision_sha256': decision_sha}); vectors.append(values)
        if state_fingerprint(prior, indices, y, s, use_structure) != before:
            raise ValueError('Posterior changed between decision commitment and synthesis.')
        observe(selected, 'ei_adaptive_experiment', before, decision_sha)
    final = gp.posterior(prior, indices, np.asarray(y), np.asarray(s) if use_structure else None, use_structure=use_structure)
    recommendation = int(np.argmax(final['mean']))
    best_position = min(range(len(indices)), key=lambda position: (-y[position], indices[position]))
    return {'arm': arm, 'source_variant': variant, 'initial': initial, 'events': events, 'decisions': decisions,
        'vectors': {key: np.stack([value[key] for value in vectors]) for key in VECTOR_KEYS},
        'experiments_used': len(indices), 'property_measured': sorted(indices),
        'characterization_measured': sorted(indices) if receive_structure else [],
        'use_structure': use_structure, 'structure_disabled_debug_path': bool(structure_disabled),
        'confirmed_best_observed': float(y[best_position]), 'confirmed_recommendation': indices[best_position],
        'final_posterior_recommendation': recommendation, 'final_recommendation_confirmed': recommendation in indices,
        'final_state_sha256': state_fingerprint(prior, indices, y, s, use_structure),
        'stop_reason': 'exactly20_synthesis_property_experiments_completed',
        'model_scope': 'Known Gaussian covariance andknown regional target means; no empirical mean/scaling/hyperparameter fitting'}
