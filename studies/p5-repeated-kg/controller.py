"""Complete repeated cost-aware conditional-network KG and paid EI episodes.

The copied empirical two-score network is a conditional approximation. This
controller recomputes KG after every real observation; it has no EI remainder.
The terminal charged assay is a separately registered closing action.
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


ARMS = ('composition_ei', 'paired_ei_intact', 'paired_ei_shuffled', 'repeated_kg_intact', 'repeated_kg_shuffled')
DEFAULT_SETTINGS = {'fantasies': 64, 'audit_fantasies': 128, 'audit_first_kg_decision_only': True,
                    'ei_order': 32, 'source_covariance_ridge': 1e-8}


def ticks(cost):
    result = int(round(100*float(cost)))
    if abs(result/100-float(cost)) > 1e-10:
        raise ValueError('Costs must be registered integer hundredth-unit ticks.')
    return result


def array_digest(values):
    values = np.ascontiguousarray(values)
    shape = json.dumps({'shape': list(values.shape), 'dtype': str(values.dtype)}, sort_keys=True).encode()
    return sha256(shape+values.tobytes()).hexdigest()


def state_fingerprint(model, composition_only):
    if composition_only:
        arrays = [model.mean, model.covariance]
    else:
        arrays = [model.initial, model.y, model.g, model.g_mean, *model.g_cov,
                  model.class_log_weights, model.h_noise, model.c_noise]
    return sha256('|'.join(array_digest(value) for value in arrays).encode()).hexdigest()


def posterior_mean(model, composition_only, count):
    return np.asarray(model.mean[:count] if composition_only else model.analytic_mean(), float)


def normalize_observed_row(raw):
    raw = np.asarray(raw, dtype=float)
    if raw.ndim != 1 or not np.isfinite(raw).all() or np.any(raw < 0) or not raw.sum() > 0:
        raise ValueError('Invalid purchased XRD row.')
    return raw/raw.sum()


def legal_actions(model, price, remaining, reserve):
    """Only unsampled property rows; property-only needs its observed parent."""
    result = []; remaining_ticks = ticks(remaining); reserve_ticks = ticks(reserve)
    price_ticks = ticks(price)
    measured = set(map(int, model.initial))
    for index in range(len(model.x)):
        if index in measured:
            continue
        if index in model.scanned:
            if 100+reserve_ticks <= remaining_ticks:
                result.append(Action(index, 'property', 1., (0.,)))
        else:
            if price_ticks+reserve_ticks <= remaining_ticks:
                result.append(Action(index, 'xrd', price, (0., 0.)))
            if 100+price_ticks+reserve_ticks <= remaining_ticks:
                result.append(Action(index, 'paired', 1.+price, (0., 0., 0.)))
    return result


def confirmation_reserve(model, price):
    missing = set(range(len(model.x)))-set(map(int, model.initial))
    return 1.+price if any(index not in model.scanned for index in missing) else 1.


def composition_ei_scores(model, candidates, incumbent):
    means = model.mean[candidates]
    sd = np.sqrt(np.maximum(np.diag(model.covariance)[candidates], 0.))
    delta = means-incumbent
    z = np.divide(delta, sd, out=np.zeros_like(delta), where=sd > 0)
    return np.maximum(np.where(sd > 0, delta*ndtr(z)+sd*np.exp(-.5*z*z)/np.sqrt(2*np.pi), np.maximum(delta, 0.)), 0.)


def ranked_rows(ranked):
    return [{'candidate': int(item.action.candidate), 'mode': item.action.mode, 'cost': float(item.action.cost),
             'gain': float(item.expected_property_gain), 'score_per_cost': float(item.gain_per_cost)} for item in ranked]


def make_network(x, initial, observed_y, observed_g, ridge):
    model = ParentKnownNetwork(x, initial, observed_y, observed_g)
    if ridge:
        unknown = sorted(set(range(len(x)))-set(map(int, initial)))
        for covariance in model.g_cov:
            covariance[unknown, unknown] += ridge
    return model


def run_episode(x, initial, observer, arm, price, budget, settings, episode_seed, decision_file=None, initialization_file=None):
    """Observer is evaluator-owned; no full XRD/property array reaches the model."""
    if arm not in ARMS or price <= 0 or budget < 6*(1+price):
        raise ValueError('Invalid episode arm, price or budget.')
    x = np.asarray(x, float); initial = list(map(int, initial)); n = len(x)
    if len(initial) != 6 or len(set(initial)) != 6 or min(initial) < 0 or max(initial) >= n:
        raise ValueError('Six unique initial rows required.')
    composition_only = arm == 'composition_ei'
    repeated_kg = arm.startswith('repeated_kg')
    budget_ticks = ticks(budget); price_ticks = ticks(price)
    events = []; decisions = []; props = {}; scanned = set(); spent = 0.; spent_ticks = 0
    initial_scans = []
    for index in initial:
        mode = 'property' if composition_only else 'paired'
        observation = observer.query(index, mode)
        cost = 1. if composition_only else 1.+price
        value = float(observation['y']); props[index] = value; spent_ticks += ticks(cost); spent = spent_ticks/100
        event = {'event_id': len(events), 'phase': 'initialization', 'candidate': index, 'mode': mode,
                 'cost': cost, 'cumulative_cost': spent, 'observed_y': value,
                 'cost_ticks': ticks(cost), 'cumulative_cost_ticks': spent_ticks,
                 'observation_receipt': observation['receipt'], 'decision_sha256': None,
                 'state_before_sha256': None, 'state_after_sha256': None,
                 'confirmed_best_observed': max(props.values())}
        if not composition_only:
            raw = np.asarray(observation['raw_xrd'], float)
            event['raw_xrd'] = raw.tolist()
            initial_scans.append(normalize_observed_row(raw)); scanned.add(index)
        events.append(event)
    train_y = np.array([props[index] for index in initial])
    encoder = None
    if composition_only:
        model, parameters = composition_model(x, initial, train_y)
        encoder_record = None
    else:
        initial_scans = np.array(initial_scans)
        encoder = fit_initial_encoder(initial, initial_scans)
        if encoder.rank_deficient:
            raise ValueError('Degenerate initial encoder; no redraw.')
        scores = encoder.transform(initial_scans)
        ridge = settings['source_covariance_ridge']
        model = make_network(x, initial, train_y, scores, ridge)
        parameters = dict(model.parameters)
        parameters['historical_helper_scope_text'] = parameters['reference_scope']
        parameters['reference_scope'] = 'Repeated conditional-network updates after every actual paid observation; frozen initial encoder and empirical hyperparameters'
        parameters['source_covariance_ridge'] = ridge
        encoder_record = {'summary': encoder.summary(), 'origin': encoder.origin.tolist(),
                          'basis': encoder.basis.tolist(), 'scale': encoder.scale.tolist()}
        for event, g in zip(events, scores):
            event['encoded_scores'] = g.tolist()
    initial_state = state_fingerprint(model, composition_only)
    initialization = {'initial': initial, 'fit_parameters': parameters, 'encoder': encoder_record,
                      'initial_state_sha256': initial_state, 'initial_cost': spent,
                      'training_property_sha256': array_digest(train_y),
                      'model_scope': 'Copied fitted conditional two-score approximation, not fully Bayesian or unrestricted missing-parent inference'}
    if initialization_file is not None:
        initialization_file.write(json.dumps(initialization, indent=2, allow_nan=False)+'\n')
        initialization_file.flush()

    def save_decision(phase, action, action_rows, criterion, reserve, audit=None):
        before = state_fingerprint(model, composition_only)
        row = {'step': len(decisions), 'phase': phase, 'remaining_budget': budget-spent,
               'remaining_budget_ticks': budget_ticks-spent_ticks, 'confirmation_reserve_ticks': ticks(reserve),
               'confirmation_reserve': reserve, 'state_before_sha256': before,
               'posterior_mean': posterior_mean(model, composition_only, n).tolist(),
               'action_scores': action_rows, 'criterion': criterion,
               'selected': {'candidate': int(action.candidate), 'mode': action.mode, 'cost': float(action.cost)},
               'mc_audit': audit}
        serialized = json.dumps(row, sort_keys=True, allow_nan=False)
        pin = sha256(serialized.encode()).hexdigest()
        if decision_file is not None:
            decision_file.write(serialized+'\n'); decision_file.flush()
        decisions.append(row | {'decision_sha256': pin})
        return before, pin

    def serve(action, phase, before, decision_pin):
        nonlocal spent, spent_ticks, model
        index = int(action.candidate); mode = action.mode
        expected = {'property': 1., 'xrd': price, 'paired': 1.+price}[mode]
        if (abs(action.cost-expected) > 1e-12 or spent_ticks+ticks(expected) > budget_ticks
                or index in props or (mode in {'xrd', 'paired'} and index in scanned)
                or (mode == 'property' and not composition_only and index not in scanned)):
            raise ValueError('Illegal, duplicate or unaffordable purchased action.')
        if state_fingerprint(model, composition_only) != before:
            raise ValueError('Model changed between decision commitment and purchase.')
        observation = observer.query(index, mode)
        event = {'event_id': len(events), 'phase': phase, 'candidate': index, 'mode': mode,
                 'cost': expected, 'decision_sha256': decision_pin, 'state_before_sha256': before,
                 'cost_ticks': ticks(expected),
                 'observation_receipt': observation['receipt']}
        g = None
        if mode in {'xrd', 'paired'}:
            raw = np.asarray(observation['raw_xrd'], float)
            g = encoder.transform(normalize_observed_row(raw)[None, :])[0]
            event['raw_xrd'] = raw.tolist(); event['encoded_scores'] = g.tolist(); scanned.add(index)
        if mode in {'property', 'paired'}:
            value = float(observation['y']); props[index] = value; event['observed_y'] = value
        if composition_only:
            model = model.condition(Action(index, 'property', 1., (0.,)), [value])
        elif mode == 'xrd':
            model = model.with_scan(index, g)
        elif mode == 'paired':
            model = model.with_paired(index, g, value)
        else:
            model = model.with_property(index, value)
        spent_ticks += ticks(expected); spent = spent_ticks/100
        event['state_after_sha256'] = state_fingerprint(model, composition_only)
        event['cumulative_cost'] = spent
        event['cumulative_cost_ticks'] = spent_ticks
        event['confirmed_best_observed'] = max(props.values())
        events.append(event)

    closing_context = None
    while len(props) < n:
        remaining_ticks = budget_ticks-spent_ticks; remaining = remaining_ticks/100
        if composition_only:
            candidates = np.array(sorted(set(range(n))-set(props)), int)
            if remaining_ticks < 100:
                break
            ei = composition_ei_scores(model, candidates, max(props.values()))
            target = int(candidates[np.argmax(ei)])
            action = Action(target, 'property', 1., (0.,))
            rows = [{'candidate': int(i), 'mode': 'property', 'cost': 1., 'gain': float(v), 'score_per_cost': float(v)} for i, v in zip(candidates, ei)]
            before, pin = save_decision('composition_ei', action, rows, 'expected_improvement_per_cost', 0.)
            serve(action, 'composition_ei', before, pin)
            continue
        if not repeated_kg:
            candidates = np.array([i for i in range(n) if i not in props and (100 if i in scanned else 100+price_ticks) <= remaining_ticks], int)
            if not len(candidates):
                break
            costs = np.array([1. if i in scanned else 1.+price for i in candidates])
            ei = np.maximum(model.expected_improvement(candidates, settings['ei_order']), 0.)
            selected = int(np.argmax(ei/costs)); target = int(candidates[selected])
            mode = 'property' if target in scanned else 'paired'
            action = Action(target, mode, float(costs[selected]), (0.,) if mode == 'property' else (0., 0., 0.))
            rows = [{'candidate': int(i), 'mode': 'property' if i in scanned else 'paired', 'cost': float(c), 'gain': float(v), 'score_per_cost': float(v/c)} for i, c, v in zip(candidates, costs, ei)]
            before, pin = save_decision('paired_ei', action, rows, 'expected_improvement_per_cost', 0.)
            serve(action, 'paired_ei', before, pin)
            continue
        reserve = confirmation_reserve(model, price)
        actions = legal_actions(model, price, remaining, reserve)
        if not actions:
            means = posterior_mean(model, False, n)
            overall = int(np.argmax(means))
            candidates = np.array([i for i in range(n) if i not in props and (100 if i in scanned else 100+price_ticks) <= remaining_ticks], int)
            closing_context = {'overall_posterior_recommendation': overall,
                               'overall_recommendation_already_assayed': overall in props}
            if not len(candidates):
                break
            target = int(candidates[np.argmax(means[candidates])])
            mode = 'property' if target in scanned else 'paired'
            cost = 1. if target in scanned else 1.+price
            action = Action(target, mode, cost, (0.,) if mode == 'property' else (0., 0., 0.))
            rows = [{'candidate': int(i), 'mode': 'property' if i in scanned else 'paired', 'cost': 1. if i in scanned else 1.+price,
                     'gain': float(means[i]), 'score_per_cost': float(means[i])} for i in candidates]
            before, pin = save_decision('terminal_closing_assay', action, rows, 'posterior_mean_among_affordable_unassayed', 0.)
            serve(action, 'terminal_closing_assay', before, pin)
            if any(i not in props and (100 if i in scanned else 100+price_ticks) <= budget_ticks-spent_ticks for i in range(n)):
                raise ValueError('A property-producing action remains affordable after registered closing assay.')
            break
        iteration = sum(row['phase'] == 'repeated_kg' for row in decisions)
        ranked = model.rank_actions(actions, remaining, reserve, settings['fantasies'], seed(episode_seed, 'kg', iteration))
        if not ranked:
            raise ValueError('Legal action list lost all KG estimates.')
        audit = None
        if iteration == 0:
            audit_ranked = model.rank_actions(actions, remaining, reserve, settings['audit_fantasies'], seed(episode_seed, 'kg-audit', iteration))
            audit = {'fantasies': settings['audit_fantasies'], 'used_for_selection': False,
                     'selected_agreement': (ranked[0].action.candidate, ranked[0].action.mode) == (audit_ranked[0].action.candidate, audit_ranked[0].action.mode),
                     'action_scores': ranked_rows(audit_ranked)}
        chosen = ranked[0].action
        before, pin = save_decision('repeated_kg', chosen, ranked_rows(ranked), 'knowledge_gradient_per_cost', reserve, audit)
        serve(chosen, 'repeated_kg', before, pin)
    best = min(props, key=lambda index: (-props[index], index))
    final_means = posterior_mean(model, composition_only, n)
    recommendation = int(np.argmax(final_means))
    if any(i not in props and (100 if composition_only or i in scanned else 100+price_ticks) <= budget_ticks-spent_ticks for i in range(n)):
        raise ValueError('Episode stopped while a permitted property-producing action remained affordable.')
    return {'arm': arm, 'initial': initial, 'initialization': initialization, 'events': events,
            'decisions': decisions, 'spent': spent, 'unused': budget-spent, 'total_budget': budget,
            'spent_ticks': spent_ticks, 'unused_ticks': budget_ticks-spent_ticks, 'total_budget_ticks': budget_ticks,
            'property_measured': sorted(props), 'xrd_measured': sorted(scanned),
            'confirmed_recommendation': int(best), 'confirmed_best_observed': float(props[best]),
            'closing_context': closing_context, 'final_posterior_recommendation': recommendation,
            'final_posterior_mean': final_means.tolist(),
            'final_posterior_recommendation_confirmed': recommendation in props,
            'final_state_sha256': state_fingerprint(model, composition_only),
            'final_class_mass': None if composition_only else model.independence_mass,
            'stop_reason': ('all_pool_properties_observed' if len(props) == n else
                            'registered_closing_assay_completed_no_property_action_affordable' if events[-1]['phase'] == 'terminal_closing_assay' else
                            'no_property_producing_action_affordable'),
            'kg_recomputations': sum(row['phase'] == 'repeated_kg' for row in decisions),
            'no_ei_remainder': repeated_kg and all(row['phase'] in {'repeated_kg', 'terminal_closing_assay'} for row in decisions)}
