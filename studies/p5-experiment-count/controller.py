"""Matched synthesis/property-count closed-loop EI and paired KG.

Each initial or adaptive action is one synthesized material with a property
measurement. Structured arms receive characterization only with that action.
There are no standalone scans, economic ratios, reserves or closing extras.
"""
from hashlib import sha256
import json

import numpy as np
from scipy.special import ndtr

from common import seed
from cost_aware_kg import Action
from kg_materials import fit_initial_encoder
from nonlinear import composition_model
from parent_known_network import ParentKnownNetwork


ARMS = ('composition_ei', 'paired_ei_intact', 'paired_ei_shuffled', 'paired_kg_intact', 'paired_kg_shuffled')
EXPERIMENT_BUDGET = 20
INITIAL_EXPERIMENTS = 6
DEFAULT_SETTINGS = {'fantasies': 64, 'audit_fantasies': 128, 'audit_first_kg_decision_only': True,
                    'ei_order': 32, 'source_covariance_ridge': 1e-8,
                    'terminal_rule': 'integrated_paired_ei_at_experiment20'}


def array_digest(values):
    values = np.ascontiguousarray(values)
    shape = json.dumps({'shape': list(values.shape), 'dtype': str(values.dtype)}, sort_keys=True).encode()
    return sha256(shape+values.tobytes()).hexdigest()


def state_fingerprint(model, composition_only):
    arrays = ([model.mean, model.covariance] if composition_only else
              [model.initial, model.y, model.g, model.g_mean, *model.g_cov,
               model.class_log_weights, model.h_noise, model.c_noise])
    return sha256('|'.join(array_digest(value) for value in arrays).encode()).hexdigest()


def normalize_observed_row(raw):
    raw = np.asarray(raw, dtype=float)
    if raw.ndim != 1 or not np.isfinite(raw).all() or np.any(raw < 0) or not raw.sum() > 0:
        raise ValueError('Invalid newly characterized spectral row.')
    return raw/raw.sum()


def make_network(x, initial, observed_y, observed_g, ridge):
    model = ParentKnownNetwork(x, initial, observed_y, observed_g)
    unknown = sorted(set(range(len(x)))-set(map(int, initial)))
    if ridge:
        for covariance in model.g_cov:
            covariance[unknown, unknown] += ridge
    return model


def posterior_mean(model, composition_only, count):
    return np.asarray(model.mean[:count] if composition_only else model.analytic_mean(), float)


def composition_ei(model, candidates, incumbent):
    means = model.mean[candidates]
    sd = np.sqrt(np.maximum(np.diag(model.covariance)[candidates], 0.))
    delta = means-incumbent
    z = np.divide(delta, sd, out=np.zeros_like(delta), where=sd > 0)
    return np.maximum(np.where(sd > 0, delta*ndtr(z)+sd*np.exp(-.5*z*z)/np.sqrt(2*np.pi), np.maximum(delta, 0.)), 0.)


def paired_actions(model):
    return [Action(index, 'paired', 1., (0., 0., 0.)) for index in range(len(model.x))
            if index not in set(map(int, model.initial))]


def kg_rows(ranked):
    return [{'candidate': int(row.action.candidate), 'mode': 'paired', 'experiment_count': 1,
             'gain': float(row.expected_property_gain), 'selection_score': float(row.gain_per_cost)}
            for row in ranked]


def run_episode(x, initial, observer, arm, settings, episode_seed, decision_file=None, initialization_file=None):
    """Only the evaluator-owned observer can reveal new labels/spectral rows."""
    if arm not in ARMS:
        raise ValueError('Unregistered experiment-count arm.')
    x = np.asarray(x, float); n = len(x); initial = list(map(int, initial))
    if (n < EXPERIMENT_BUDGET or len(initial) != INITIAL_EXPERIMENTS or len(set(initial)) != INITIAL_EXPERIMENTS
            or min(initial) < 0 or max(initial) >= n):
        raise ValueError('Invalid count-study pool or six-experiment initialization.')
    composition_only = arm == 'composition_ei'; use_kg = arm.startswith('paired_kg')
    events = []; decisions = []; props = {}; initial_scans = []
    mode = 'property' if composition_only else 'paired'
    for index in initial:
        observation = observer.query(index, mode)
        value = float(observation['y']); props[index] = value
        event = {'event_id': len(events), 'experiment_index': len(events)+1, 'phase': 'initialization',
                 'candidate': index, 'mode': mode, 'expensive_experiments': 1,
                 'observed_y': value, 'observation_receipt': observation['receipt'],
                 'decision_sha256': None, 'state_before_sha256': None, 'state_after_sha256': None,
                 'confirmed_best_observed': max(props.values())}
        if not composition_only:
            raw = np.asarray(observation['raw_xrd'], float)
            event['raw_xrd'] = raw.tolist(); initial_scans.append(normalize_observed_row(raw))
        events.append(event)
    y = np.array([props[index] for index in initial])
    encoder = None
    if composition_only:
        model, parameters = composition_model(x, initial, y)
        encoder_record = None
    else:
        initial_scans = np.asarray(initial_scans)
        encoder = fit_initial_encoder(initial, initial_scans)
        if encoder.rank_deficient:
            raise ValueError('Initial observed-only encoder degenerate; no redraw.')
        g = encoder.transform(initial_scans)
        model = make_network(x, initial, y, g, settings['source_covariance_ridge'])
        parameters = dict(model.parameters)
        parameters['historical_helper_scope_text'] = parameters['reference_scope']
        parameters['reference_scope'] = 'Repeated paired experiments; actual spectra become available only after synthesis/measurement; frozen initial encoder and empirical hyperparameters'
        parameters['source_covariance_ridge'] = settings['source_covariance_ridge']
        encoder_record = {'summary': encoder.summary(), 'origin': encoder.origin.tolist(),
                          'basis': encoder.basis.tolist(), 'scale': encoder.scale.tolist()}
        for event, scores in zip(events, g):
            event['encoded_scores'] = scores.tolist()
    initialization = {'initial': initial, 'fit_parameters': parameters, 'encoder': encoder_record,
        'initial_state_sha256': state_fingerprint(model, composition_only),
        'initial_expensive_experiments': INITIAL_EXPERIMENTS, 'training_property_sha256': array_digest(y),
        'scope': 'Conditional fitted two-score approximation; frozen initial transforms/hyperparameters, not fully Bayesian encoder/model inference'}
    if initialization_file is not None:
        initialization_file.write(json.dumps(initialization, indent=2, allow_nan=False)+'\n'); initialization_file.flush()
    while len(events) < EXPERIMENT_BUDGET:
        candidates = np.array(sorted(set(range(n))-set(props)), dtype=int)
        before = state_fingerprint(model, composition_only)
        audit = None; numerical = None
        if composition_only:
            scores = composition_ei(model, candidates, max(props.values()))
            target = int(candidates[np.argmax(scores)])
            rows = [{'candidate': int(index), 'mode': 'property', 'experiment_count': 1,
                     'gain': float(value), 'selection_score': float(value)} for index, value in zip(candidates, scores)]
            criterion = 'expected_improvement'; phase = 'composition_ei'
        elif not use_kg or len(events) == EXPERIMENT_BUDGET-1:
            scores = np.maximum(model.expected_improvement(candidates, settings['ei_order']), 0.)
            target = int(candidates[np.argmax(scores)])
            rows = [{'candidate': int(index), 'mode': 'paired', 'experiment_count': 1,
                     'gain': float(value), 'selection_score': float(value)} for index, value in zip(candidates, scores)]
            criterion = 'marginal_expected_improvement_integrating_unobserved_parent'
            phase = 'terminal_ei_boundary' if use_kg else 'paired_ei'
        else:
            iteration = len(decisions)
            actions = paired_actions(model)
            # Every action consumes one expensive experiment. Internal legacy cost=1
            # is a constant denominator, not an economic modality allocation.
            ranked = model.rank_actions(actions, EXPERIMENT_BUDGET-len(events), 0., settings['fantasies'], seed(episode_seed, 'kg', iteration))
            if len(ranked) != len(candidates):
                raise ValueError('KG must rank every unassayed paired experiment.')
            target = int(ranked[0].action.candidate); rows = kg_rows(ranked)
            if iteration == 0:
                independent = model.rank_actions(actions, EXPERIMENT_BUDGET-len(events), 0., settings['audit_fantasies'], seed(episode_seed, 'kg-audit', iteration))
                audit = {'fantasies': settings['audit_fantasies'], 'used_for_selection': False,
                         'selected_agreement': target == int(independent[0].action.candidate),
                         'action_scores': kg_rows(independent)}
            values = np.array([row['selection_score'] for row in rows])
            numerical = {'all_estimated_gains_exactly_zero': bool(np.all(values == 0.)),
                'exact_leading_score_tie_count': int(np.sum(values == values.max())),
                'near_leading_score_tie_count_relative_1e_12': int(np.sum(np.abs(values-values.max()) <= 1e-12*max(1., float(np.max(np.abs(values))))))}
            criterion = 'paired_knowledge_gradient_per_one_expensive_experiment'; phase = 'paired_kg'
        row = {'step': len(decisions), 'next_experiment_index': len(events)+1,
               'remaining_expensive_experiments': EXPERIMENT_BUDGET-len(events), 'phase': phase,
               'state_before_sha256': before, 'posterior_mean': posterior_mean(model, composition_only, n).tolist(),
               'action_scores': rows, 'criterion': criterion,
               'selected': {'candidate': target, 'mode': mode, 'experiment_count': 1},
               'mc_audit': audit, 'numerical_diagnostics': numerical}
        serialized = json.dumps(row, sort_keys=True, allow_nan=False)
        decision_pin = sha256(serialized.encode()).hexdigest()
        if decision_file is not None:
            decision_file.write(serialized+'\n'); decision_file.flush()
        decisions.append(row | {'decision_sha256': decision_pin})
        if target in props or state_fingerprint(model, composition_only) != before:
            raise ValueError('Duplicate synthesis or state changed before committed experiment.')
        observation = observer.query(target, mode)
        value = float(observation['y']); props[target] = value
        event = {'event_id': len(events), 'experiment_index': len(events)+1, 'phase': phase,
                 'candidate': target, 'mode': mode, 'expensive_experiments': 1,
                 'observed_y': value, 'observation_receipt': observation['receipt'],
                 'decision_sha256': decision_pin, 'state_before_sha256': before}
        if composition_only:
            model = model.condition(Action(target, 'property', 1., (0.,)), [value])
        else:
            raw = np.asarray(observation['raw_xrd'], float)
            scores = encoder.transform(normalize_observed_row(raw)[None, :])[0]
            event['raw_xrd'] = raw.tolist(); event['encoded_scores'] = scores.tolist()
            model = model.with_paired(target, scores, value)
        event['state_after_sha256'] = state_fingerprint(model, composition_only)
        event['confirmed_best_observed'] = max(props.values()); events.append(event)
    if len(props) != EXPERIMENT_BUDGET or len(observer.property_bought) != EXPERIMENT_BUDGET:
        raise ValueError('Every arm must synthesize and assay exactly20 unique materials.')
    best = min(props, key=lambda index: (-props[index], index))
    means = posterior_mean(model, composition_only, n); recommendation = int(np.argmax(means))
    kg_decisions = [row for row in decisions if row['phase'] == 'paired_kg']
    return {'arm': arm, 'initial': initial, 'initialization': initialization, 'events': events, 'decisions': decisions,
        'experiment_budget': EXPERIMENT_BUDGET, 'experiments_used': len(events),
        'property_measured': sorted(props), 'xrd_measured': [] if composition_only else sorted(props),
        'confirmed_recommendation': int(best), 'confirmed_best_observed': float(props[best]),
        'final_posterior_mean': means.tolist(), 'final_posterior_recommendation': recommendation,
        'final_posterior_recommendation_confirmed': recommendation in props,
        'final_state_sha256': state_fingerprint(model, composition_only),
        'final_class_mass': None if composition_only else model.independence_mass,
        'kg_recomputations': len(kg_decisions),
        'terminal_ei_boundary_experiment': EXPERIMENT_BUDGET if use_kg else None,
        'policy_label': 'Repeated paired KG with terminal EI boundary' if use_kg else arm,
        'zero_gain_kg_decisions': sum(row['numerical_diagnostics']['all_estimated_gains_exactly_zero'] for row in kg_decisions),
        'exact_leading_tie_kg_decisions': sum(row['numerical_diagnostics']['exact_leading_score_tie_count'] > 1 for row in kg_decisions),
        'stop_reason': 'exact_predeclared_twenty_expensive_experiments_completed'}
