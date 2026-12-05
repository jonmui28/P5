"""Independent planning audit: saved scientific sources, algorithmic replay only."""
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
    ids = np.asarray(ids, int); y = np.asarray(y, float); prior_mean = np.asarray(prior_mean, float)
    covariance = ky[np.ix_(ids, ids)]; cross = ky[:, ids]; values = y-prior_mean[ids]
    if s is not None:
        ys = kys[np.ix_(ids, ids)]
        covariance = np.block([[covariance, ys], [ys.T, ks[np.ix_(ids, ids)]]])
        cross = np.concatenate((cross, kys[:, ids]), axis=1); values = np.r_[values, np.asarray(s, float)]
    factor = cho_factor(covariance, lower=True)
    mean = prior_mean+cross@cho_solve(factor, values)
    variance = np.diag(ky).copy()-np.sum(cross*cho_solve(factor, cross.T).T, axis=1)
    require(variance.min() >= -ATOL, 'Invalid independent posterior variance')
    variance = np.maximum(variance, 0.); mean[ids] = y; variance[ids] = 0.
    return mean, variance


def improvement(mean, variance, incumbent):
    sd = np.sqrt(np.maximum(variance, 0.)); delta = mean-incumbent
    z = np.divide(delta, sd, out=np.zeros_like(delta), where=sd > 0)
    return np.maximum(np.where(sd > 0, delta*ndtr(z)+sd*np.exp(-z*z/2)/np.sqrt(2*np.pi), np.maximum(delta, 0.)), 0.)


def replay_completion(prior, actual_ids, actual_y, actual_s, world, first_candidate, horizon, paired):
    """Independent direct-block EI tail: no planner low-rank update imported."""
    ids = list(map(int, actual_ids)); y = list(map(float, actual_y)); s = list(map(float, actual_s)) if paired else []
    n = len(prior.y_mean); path = []
    for step in range(horizon):
        if step == 0:
            candidate = int(first_candidate)
        else:
            mean, variance = block_posterior(prior.ky, prior.ks, prior.kys, prior.y_mean, ids, y, s if paired else None)
            ei = improvement(mean, variance, max(y)); ei[ids] = -np.inf; candidate = int(np.argmax(ei))
        require(candidate not in ids, 'Hypothetical repeated synthesis')
        path.append(candidate); ids.append(candidate); y.append(float(world[candidate]))
        if paired:
            s.append(float(world[n+candidate]))
    return np.asarray(path, np.uint16), float(max(y))


def load_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def independent_context(matrices, ids, y, s, paired):
    n = len(matrices['y_mean'])
    covariance = (np.block([[matrices['ky'], matrices['kys']], [matrices['kys'].T, matrices['ks']]])
                  if paired else matrices['ky'].copy())
    prior_mean = np.r_[matrices['y_mean'], np.zeros(n)] if paired else matrices['y_mean'].copy()
    outputs = np.r_[ids, n+np.asarray(ids)] if paired else np.asarray(ids, int)
    values = np.r_[y, s] if paired else np.asarray(y, float)
    factor = cho_factor(covariance[np.ix_(outputs, outputs)], lower=True)
    cross = covariance[:, outputs]
    mean = prior_mean+cross@cho_solve(factor, values-prior_mean[outputs])
    posterior_covariance = covariance-cross@cho_solve(factor, cross.T)
    posterior_covariance = (posterior_covariance+posterior_covariance.T)/2
    mean[outputs] = values; posterior_covariance[outputs, :] = 0.; posterior_covariance[:, outputs] = 0.
    return {'prior_covariance': covariance, 'prior_mean': prior_mean, 'mean': mean,
            'covariance': posterior_covariance, 'outputs': outputs, 'values': values,
            'factor': factor, 'cross': cross, 'ids': np.asarray(ids, int), 'paired': paired,
            'n': n, 'incumbent': float(np.max(y))}


def algorithmic_worlds(context, fantasies, seed):
    """Deterministic replay of algorithm normals, never scientific-library RNG."""
    rng = np.random.Generator(np.random.PCG64(seed))
    normals = rng.normal(size=(fantasies//2, len(context['prior_mean'])))
    normals = np.vstack([normals, -normals])
    factor = np.linalg.cholesky(context['prior_covariance'])
    worlds = context['prior_mean']+normals@factor.T
    residual = context['values'][None, :]-worlds[:, context['outputs']]
    worlds += cho_solve(context['factor'], residual.T).T@context['cross'].T
    worlds[:, context['outputs']] = context['values']
    return worlds


def independent_shortlist(context, region_ids):
    n = context['n']; covariance = context['covariance']; variance = np.diag(covariance)[:n]
    eligible = np.setdiff1d(np.arange(n), context['ids'])
    ei = improvement(context['mean'][:n], variance, context['incumbent'])
    tiny = np.finfo(float).tiny; cross_y = covariance[:n, :n]
    reduction = np.sum(cross_y**2, axis=0)/np.maximum(variance, tiny)
    if context['paired']:
        same_cross = np.diag(covariance[:n, n:])
        residual_cov = covariance[:n, n:]-cross_y*(same_cross/np.maximum(variance, tiny))[None, :]
        residual_var = np.diag(covariance)[n:]-same_cross**2/np.maximum(variance, tiny)
        reduction += np.sum(residual_cov**2, axis=0)/np.maximum(residual_var, tiny)
    def ranked(ids, score):
        return ids[np.lexsort((ids, -score[ids]))]
    values = list(ranked(eligible, ei)[:8])
    for score in (variance, reduction):
        for region in (0, 1):
            values.extend(ranked(eligible[region_ids[eligible] == region], score)[:4])
    unique = list(dict.fromkeys(map(int, values)))
    for candidate in ranked(eligible, ei):
        if len(unique) >= min(24, len(eligible)):
            break
        if int(candidate) not in unique:
            unique.append(int(candidate))
    return np.asarray(sorted(unique[:24]), int)


def verify_saved_table(context, worlds, table, horizon, batch_size=32, check_ei=True):
    """Audit every hypothetical choice using batched FULL covariance solves."""
    paths = table['paths']; returns = table['terminal_best_observed']; candidates = table['candidates']
    n = context['n']; f = len(worlds); actual = context['ids']; prior_cov = context['prior_covariance']
    prior_mean = context['prior_mean']; checked = 0; maximum_gap = 0.
    require(paths.shape == (len(candidates), f, horizon) and paths.dtype == np.uint16 and
            returns.shape == (len(candidates), f), 'Complete hypothetical path/return shapes')
    require(np.array_equal(paths[:, :, 0], np.broadcast_to(candidates[:, None], (len(candidates), f))), 'Committed hypothetical first actions')
    require(np.all(paths < n) and np.isfinite(returns).all(), 'Hypothetical path/return validity')
    for action_position, _ in enumerate(candidates):
        for begin in range(0, f, batch_size):
            end = min(f, begin+batch_size); world = worlds[begin:end]; path = paths[action_position, begin:end]
            rows = np.arange(end-begin)
            all_ids = np.concatenate((np.broadcast_to(actual, (len(rows), len(actual))), path), axis=1)
            require(np.all(np.diff(np.sort(all_ids, axis=1), axis=1) != 0), 'Repeated hypothetical synthesis')
            terminal = np.maximum(context['incumbent'], world[rows[:, None], path].max(axis=1))
            require(np.array_equal(terminal, returns[action_position, begin:end]), 'Terminal fantasy return from entire remaining horizon')
            if not check_ei:
                continue
            for step in range(1, horizon):
                ids = all_ids[:, :len(actual)+step]
                outputs = np.concatenate((ids, n+ids), axis=1) if context['paired'] else ids
                observations = world[rows[:, None], outputs]
                train_cov = prior_cov[outputs[:, :, None], outputs[:, None, :]]
                cross = prior_cov[:n, outputs].transpose(1, 0, 2)
                rhs = np.concatenate((cross.transpose(0, 2, 1), (observations-prior_mean[outputs])[:, :, None]), axis=2)
                solved = np.linalg.solve(train_cov, rhs)
                mean = prior_mean[:n]+np.einsum('fnm,fm->fn', cross, solved[:, :, -1])
                variance = np.diag(prior_cov)[:n]-np.einsum('fnm,fmn->fn', cross, solved[:, :, :n])
                require(variance.min() >= -ATOL, 'Independent hypothetical variance')
                best = np.maximum(context['incumbent'], world[rows[:, None], path[:, :step]].max(axis=1))
                sd = np.sqrt(np.maximum(variance, 0.)); delta = mean-best[:, None]
                z = np.divide(delta, sd, out=np.zeros_like(delta), where=sd > 0)
                ei = np.maximum(np.where(sd > 0, delta*ndtr(z)+sd*np.exp(-z*z/2)/np.sqrt(2*np.pi), np.maximum(delta, 0.)), 0.)
                ei[rows[:, None], ids] = -np.inf
                selected = path[:, step]
                gap = ei.max(axis=1)-ei[rows, selected]
                require(np.all(gap <= ATOL+RTOL*np.abs(ei.max(axis=1))), 'Independent full-block hypothetical EI choice')
                maximum_gap = max(maximum_gap, float(gap.max())); checked += len(rows)
    require(np.array_equal(returns.mean(axis=1), table['mean_terminal_best_observed']), 'Mean rollout value over all committed worlds')
    return {'hypothetical_EI_choices_checked': checked, 'hypothetical_experiments_checked': int(paths.size),
            'maximum_reconstructed_EI_choice_gap': maximum_gap}


def paired_loss_upper(values, alpha=.05/6):
    from scipy.stats import t
    difference = np.asarray(values[1]-values[0], float)
    half = len(difference)//2
    require(2*half == len(difference) and half >= 2, 'Antithetic validation sample count')
    pairs = (difference[:half]+difference[half:])/2
    se = float(pairs.std(ddof=1)/np.sqrt(half)); mean = float(pairs.mean())
    critical = float(t.ppf(1-alpha, half-1))
    return {'mean': mean, 'standard_error': se, 'critical': critical, 'upper': mean+critical*se, 'pairs': half}


def audit_accuracy(root, *, bounded_closure=True):
    """Preflight-only audit; bounded mode states exactly how much GP replay ran."""
    root = Path(root).resolve(); result = load_json(root/'accuracy_result.json'); plan = load_json(root/'NUMERICAL_SCREEN.json')
    require(result['completed'] is True, 'Numerical screen has not stopped')
    require(result['plan'] == plan and result['plan_sha256'] == digest(root/'NUMERICAL_SCREEN.json'), 'Prospectively pinned screen plan')
    require(plan['fixture_library_seed'] == 902612050300 and plan['fixture_master_seed'] == 9026120511 and
            plan['production_fantasies'] == 64 and plan['nomination_fantasies'] == 512 and plan['validation_fantasies'] == 4096 and
            plan['maximum_reference_minus_production_loss_upper'] == .01 and plan['planner_master_seed'] == 2026120512,
            'Fixed accuracy counts/tolerance/seed namespaces')
    expected_order = [{'observed_count': count, 'model': model} for count in (6, 12, 18) for model in ('composition', 'near')]
    require(plan['state_order'] == expected_order and plan['stop_on_first_failure'] is True, 'Fixed state order/stopping')
    require(result['implementation_sha256_before'] == result['implementation_sha256_after'], 'Source unchanged during screen')
    for name, expected in result['implementation_sha256_before'].items():
        require(digest(root/name) == expected, 'Current numerical-screen source pin '+name)
    out = root/'accuracy_output'
    for name, item in result['output_artifacts'].items():
        path = (out/name).resolve(); require(path.is_relative_to(out.resolve()), 'Accuracy artifact path')
        require(digest(path) == item['sha256'] and path.stat().st_size == item['bytes'], 'Accuracy artifact hash '+name)
    with np.load(out/'known_prior.npz', allow_pickle=False) as archive:
        m = {key: archive[key] for key in archive.files}
    with np.load(out/'fixture_fields.npz', allow_pickle=False) as archive:
        fields = {key: archive[key] for key in archive.files}
    n = len(m['y_mean']); require(n == 702 and np.array_equal(m['y_mean'], np.r_[np.ones(351), np.zeros(351)]), 'Unchanged location domain/known mean')
    base = np.array([[i/25, j/25, (25-i-j)/25] for i in range(26) for j in range(26-i)], float)
    def kernel(length):
        d = np.sqrt(np.sum((base[:, None]-base[None, :])**2, axis=2)); r = np.sqrt(5)*d/length
        return (1+r+r*r/3)*np.exp(-r)+1e-10*np.eye(351)
    kz, ku = kernel(.12), kernel(.45); zero = np.zeros_like(kz)
    close(m['ky'], np.block([[kz+ku, zero], [zero, kz+ku]]), 'Known target covariance')
    close(m['ks'], np.block([[kz, zero], [zero, kz]]), 'Known structure covariance')
    close(m['kys'], np.block([[kz, zero], [zero, zero]]), 'Known near cross covariance')
    close(m['factor_z']@m['factor_z'].T, kz, 'Declared latent z factor')
    close(m['factor_u']@m['factor_u'].T, ku, 'Declared latent u factor')
    for region in ('A', 'B'):
        for component in ('z', 'u', 'v'):
            close(fields[component+'_'+region], m['factor_u' if component == 'u' else 'factor_z']@fields['xi_'+component+'_'+region], 'Saved toy-field construction')
    require(np.array_equal(fields['y'], np.r_[1.+fields['z_A']+fields['u_A'], fields['z_B']+fields['u_B']]) and
            np.array_equal(fields['s_near'], np.r_[fields['z_A'], fields['v_B']]), 'Unchanged toy target and near source law')
    anchor = int(np.random.Generator(np.random.PCG64(2026120509)).permutation(351)[0]); local = [anchor]
    distance = np.sqrt(np.sum((base[:, None]-base[None, :])**2, axis=2))
    while len(local) < 3:
        available = np.setdiff1d(np.arange(351), local)
        local.append(int(available[np.argmax(distance[np.ix_(available, local)].min(axis=1))]))
    initial = [candidate for row in local for candidate in (row, 351+row)]
    states = []; full_steps = 0; sampled_ei_choices = 0
    for position, state in enumerate(result['states']):
        require({key: state[key] for key in ('observed_count', 'model')} == expected_order[position], 'Checked state prefix')
        count, name = state['observed_count'], state['model']; paired = name == 'near'
        ids = list(initial)
        while len(ids) < count:
            mean, variance = block_posterior(m['ky'], m['ks'], m['kys'], m['y_mean'], ids, fields['y'][ids], fields['s_near'][ids] if paired else None)
            ei = improvement(mean, variance, float(fields['y'][ids].max())); ei[ids] = -np.inf; ids.append(int(np.argmax(ei)))
        require(state['selected_initial_and_EI_history'] == ids and state['observed_y'] == fields['y'][ids].tolist() and
                state['observed_s'] == (fields['s_near'][ids].tolist() if paired else None), 'Fixed legitimate EI state history')
        context = independent_context(m, ids, fields['y'][ids], fields['s_near'][ids] if paired else None, paired)
        selections = {}; tables = {}; phase_audits = {}
        for phase, fantasies in (('production', 64), ('nomination', 512), ('validation', 4096)):
            seed_text = f'planning|2026120512|902612050300|{name}|{count}|{phase}'
            seed = int.from_bytes(sha256(seed_text.encode()).digest()[:8], 'little')
            worlds = algorithmic_worlds(context, fantasies, seed)
            with np.load(out/f'{count}-{name}-{phase}.npz', allow_pickle=False) as archive:
                table = {key: archive[key] for key in archive.files}
            require(set(table) == {'candidates', 'terminal_best_observed', 'paths', 'mean_terminal_best_observed'}, 'Complete accuracy table schema')
            expected_candidates = (independent_shortlist(context, np.r_[np.zeros(351, int), np.ones(351, int)]) if phase == 'production' else
                                   np.setdiff1d(np.arange(n), ids) if phase == 'nomination' else np.array([selections['production'], selections['nomination']]))
            require(np.array_equal(table['candidates'], expected_candidates), 'Fixed candidate arguments '+phase)
            if phase != 'validation':
                metadata = state['phases'][phase]
                require(metadata['fantasy_seed'] == seed and metadata['F'] == fantasies and metadata['worlds_sha256'] == array_digest(worlds) and
                        metadata['action_count'] == len(expected_candidates), 'Committed conditional-world seed/count/hash')
                selected = int(table['candidates'][np.argmax(table['mean_terminal_best_observed'])]); selections[phase] = selected
                require(metadata['selected_candidate'] == selected and metadata['hypothetical_experiments'] == int(table['paths'].size), 'Saved rollout phase argmax/count')
            else:
                require(state['validation']['fantasy_seed'] == seed and state['validation']['F'] == fantasies and
                        state['validation']['production_candidate'] == selections['production'] and
                        state['validation']['reference_candidate'] == selections['nomination'], 'Independent fixed validation pair')
            audit = verify_saved_table(context, worlds, table, 20-count, check_ei=not bounded_closure)
            if bounded_closure:
                actions = sorted(set([0, len(expected_candidates)//2, len(expected_candidates)-1])); wi = [0, fantasies//2]
                returns = table['terminal_best_observed'][np.ix_(actions, wi)]
                sample = {'candidates': table['candidates'][actions], 'paths': table['paths'][actions][:, wi],
                          'terminal_best_observed': returns, 'mean_terminal_best_observed': returns.mean(axis=1)}
                spot = verify_saved_table(context, worlds[wi], sample, 20-count, check_ei=True)
                audit['independent_full_block_spot_choices'] = spot['hypothetical_EI_choices_checked']
                sampled_ei_choices += spot['hypothetical_EI_choices_checked']
            else:
                sampled_ei_choices += audit['hypothetical_EI_choices_checked']
            full_steps += audit['hypothetical_experiments_checked']; phase_audits[phase] = audit; tables[phase] = table
        loss = paired_loss_upper(tables['validation']['terminal_best_observed'])
        validation = state['validation']
        for key, expected in [('reference_minus_production_mean', loss['mean']), ('standard_error_across_pair_averages', loss['standard_error']),
                              ('student_t_critical', loss['critical']), ('one_sided_simultaneous_loss_upper', loss['upper'])]:
            close(np.asarray(validation[key]), np.asarray(expected), 'Independent antithetic validation '+key)
        require(validation['independent_antithetic_pairs'] == 2048 and state['status'] == ('passed' if loss['upper'] <= .01 else 'failed'), 'Registered fixed gate classification')
        states.append({'observed_count': count, 'model': name, 'loss_recomputed': loss, 'status': state['status'], 'phases': phase_audits})
    passed = len(states) == 6 and all(row['status'] == 'passed' for row in states)
    require(result['all_numerical_checks_pass'] == passed, 'Overall numerical screen outcome')
    if not passed:
        require(states[-1]['status'] == 'failed' and all(row['status'] == 'passed' for row in states[:-1]) and
                result['stopped_on_first_failure'] is True and result['unrun_states'] == expected_order[len(states):] and
                result['scientific_start_permitted'] is False, 'No continuation or scientific bypass after first failed gate')
    return {'status': 'verified', 'screen_passed': passed, 'scientific_start_permitted': passed,
            'completed_states': len(states), 'unrun_states': expected_order[len(states):], 'states': states,
            'all_candidate_paths_and_terminal_returns_verified': True, 'hypothetical_experiments_checked': full_steps,
            'independent_full_block_EI_choices_checked': sampled_ei_choices, 'full_block_every_phantom_step': not bounded_closure,
            'bounded_spot_rule': 'first/middle/last action, world0 andits antithetic mate, everytailstep' if bounded_closure else None,
            'algorithmic_fantasy_replay': True, 'scientific_gp_redraws': 0, 'hyperparameter_fits': 0,
            'plan_sha256': digest(root/'NUMERICAL_SCREEN.json'), 'result_sha256': digest(root/'accuracy_result.json'),
            'verifier_sha256': digest(__file__), 'formal_review_passes': 0,
            'scope': 'Saved preflight arithmetic/construction audit; numerical-screen pass alone is not scientific dispatch approval or optimizer efficacy'}


if __name__ == '__main__':
    from argparse import ArgumentParser
    from threadpoolctl import threadpool_limits
    parser = ArgumentParser(); parser.add_argument('--accuracy-root', required=True); parser.add_argument('--certificate', required=True)
    parser.add_argument('--full-branch-replay', action='store_true'); args = parser.parse_args()
    with threadpool_limits(limits=1):
        certificate = audit_accuracy(args.accuracy_root, bounded_closure=not args.full_branch_replay)
    Path(args.certificate).write_text(json.dumps(certificate, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    print(json.dumps({key: certificate[key] for key in ('status', 'screen_passed', 'completed_states', 'hypothetical_experiments_checked')}))
