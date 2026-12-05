"""Fixed fabricated-only integration screen; failure stops scientific preparation."""
import hashlib
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.stats import t
from threadpoolctl import threadpool_info, threadpool_limits

import generator as gen
import joint_gp as gp
import rollout
from prototype import initial_sets, peak_rss_bytes


ROOT = Path(__file__).parent
PLAN = {
    'fixture_library_seed': gen.FIXTURE_LIBRARY_BASE,
    'fixture_master_seed': gen.FIXTURE_MASTER_SEED,
    'state_order': [{'observed_count': count, 'model': model} for count in [6, 12, 18] for model in ['composition', 'near']],
    'production_fantasies': 64, 'nomination_fantasies': 512, 'validation_fantasies': 4096,
    'production_shortlist': '8globalEI+4variance/region+4totalYreceiptIVR/region;dedup;fillglobalEI;sortedIDs',
    'totalYreceiptIVR_scope': 'all702Y;observedYhavezerocovariance',
    'production_choice': 'maximumF64meanterminalobservedbest;exacttieslowestID;noEItestorfallback',
    'phase_keys': ['production', 'nomination', 'validation'],
    'planner_master_seed': rollout.PLANNER_MASTER,
    'seed_derivation': 'little-endian uint64 of first8 SHA256 bytes of UTF8 planning|master|library|model|observed_count|phase',
    'antithetic_order': 'F/2 independent standardnormal vectors then their negatives;pairjwithj+F/2',
    'validation_uncertainty': 'mean over F/2 independent antitheticPAIRaverages;Studentt one-sided1-.05/6',
    'maximum_reference_minus_production_loss_upper': .01,
    'completion': 'firstcandidate plus all-domainEI through totalcount20',
    'reference_candidates': 'ALLcurrentlyunobserved702domaincandidates',
    'chunk_size': 128, 'stop_on_first_failure': True,
    'scope': 'finite-state numerical fidelity;notuniformbound;F512referenceisapproximate;notoptimizerperformance'
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def choose(result):
    return int(result['candidates'][np.argmax(result['mean_terminal_best_observed'])])


def histories(model, fields, initial):
    selected = list(initial); output = {}
    while len(selected) <= 18:
        context = model.condition(selected, fields['y'][selected], fields['s_near'][selected] if model.paired else None)
        if len(selected) in [6, 12, 18]:
            output[len(selected)] = (selected.copy(), context)
        if len(selected) == 18:
            break
        eligible = np.setdiff1d(np.arange(model.n), selected)
        ei = gp.expected_improvement(context.mean[:model.n], np.diag(context.covariance)[:model.n], context.incumbent)
        selected.append(int(eligible[np.argmax(ei[eligible])]))
    return output


def main():
    out = ROOT/'accuracy_output'; out.mkdir(exist_ok=True)
    plan_path = ROOT/'NUMERICAL_SCREEN.json'
    frozen = json.dumps(PLAN, indent=2, sort_keys=True)+'\n'
    if plan_path.exists() and plan_path.read_text() != frozen:
        raise ValueError('Existing screen plan differs; never silently change a prospective gate.')
    plan_path.write_text(frozen)
    source_names = ['generator.py', 'joint_gp.py', 'rollout.py', 'prototype.py', 'accuracy.py', 'test_planning.py']
    before = {name: sha(ROOT/name) for name in source_names}; began = perf_counter()
    base = gp.ternary_grid(); priors, factors = gp.build_priors(base); prior = priors['near']
    fields = gen.generate_library(factors, gen.FIXTURE_LIBRARY_BASE, purpose='fabricated_fixture', master_seed=gen.FIXTURE_MASTER_SEED)
    np.savez_compressed(out/'fixture_fields.npz', **fields)
    np.savez_compressed(out/'known_prior.npz', y_mean=prior.y_mean, ky=prior.ky, ks=prior.ks, kys=prior.kys, **factors)
    models = {name: rollout.GaussianModel(prior, name == 'near') for name in ['composition', 'near']}
    history = {name: histories(model, fields, initial_sets(base)) for name, model in models.items()}
    payload = {'plan_sha256': sha(plan_path), 'plan': PLAN, 'implementation_sha256_before': before,
        'states': [], 'all_numerical_checks_pass': False, 'completed': False,
        'threadpool_info': threadpool_info(), 'scientific_fields_generated': 0}
    def save():
        after = {name: sha(ROOT/name) for name in source_names}
        if before != after:
            raise ValueError('Source changed during integration screen.')
        payload.update(implementation_sha256_after=after, all_source_pins_unchanged=True,
            elapsed_seconds=perf_counter()-began, peak_rss_bytes=peak_rss_bytes(),
            output_artifacts={str(path.relative_to(out)): {'sha256': sha(path), 'bytes': path.stat().st_size}
                              for path in out.glob('*.npz')})
        (ROOT/'accuracy_result.json').write_text(json.dumps(payload, indent=2, allow_nan=False)+'\n')
    save()
    for state in PLAN['state_order']:
        count = state['observed_count']; name = state['model']; ids, context = history[name][count]
        record = state | {'selected_initial_and_EI_history': ids,
                         'observed_y': fields['y'][ids].tolist(),
                         'observed_s': fields['s_near'][ids].tolist() if name == 'near' else None,
                         'status': 'running', 'phases': {}}
        payload['states'].append(record); save()
        results = {}; streams = {}
        candidates = rollout.shortlist(context, prior.region_ids)
        for phase, fantasies, actions in [('production', 64, candidates),
                ('nomination', 512, np.setdiff1d(np.arange(models[name].n), ids))]:
            seed = rollout.fantasy_seed(gen.FIXTURE_LIBRARY_BASE, name, count, phase); streams[phase] = seed
            worlds = rollout.sample_worlds(context, fantasies, seed); started = perf_counter()
            print(json.dumps(state | {'phase': phase, 'status': 'started', 'actions': len(actions), 'F': fantasies}), flush=True)
            result = rollout.evaluate_actions_chunked(context, worlds, actions, 20-count, 128)
            results[phase] = result; candidate = choose(result)
            record['phases'][phase] = {'fantasy_seed': seed, 'selected_candidate': candidate,
                'action_count': len(actions), 'F': fantasies, 'seconds': perf_counter()-started,
                'hypothetical_experiments': int(result['paths'].size), 'worlds_sha256': gp.array_digest(worlds)}
            np.savez_compressed(out/f'{count}-{name}-{phase}.npz', **result)
            save(); print(json.dumps(state | {'phase': phase, **record['phases'][phase]}), flush=True)
        production = choose(results['production']); nominee = choose(results['nomination'])
        seed = rollout.fantasy_seed(gen.FIXTURE_LIBRARY_BASE, name, count, 'validation')
        worlds = rollout.sample_worlds(context, 4096, seed)
        actions = np.array([production, nominee]); started = perf_counter()
        validation = rollout.evaluate_actions_chunked(context, worlds, actions, 20-count, 128)
        np.savez_compressed(out/f'{count}-{name}-validation.npz', **validation)
        difference = validation['terminal_best_observed'][1]-validation['terminal_best_observed'][0]
        pairs = (difference[:2048]+difference[2048:])/2
        se = float(np.std(pairs, ddof=1)/np.sqrt(len(pairs)))
        mean = float(pairs.mean()); critical = float(t.ppf(1-.05/6, len(pairs)-1)); upper = mean+critical*se
        record.update(status='passed' if upper <= .01 else 'failed',
            validation={'production_candidate': production, 'reference_candidate': nominee, 'fantasy_seed': seed,
                'F': 4096, 'independent_antithetic_pairs': len(pairs), 'reference_minus_production_mean': mean,
                'standard_error_across_pair_averages': se, 'student_t_critical': critical,
                'one_sided_simultaneous_loss_upper': upper, 'seconds': perf_counter()-started})
        save(); print(json.dumps(state | record['validation'] | {'status': record['status']}), flush=True)
        if upper > .01:
            payload.update(completed=True, stopped_on_first_failure=True,
                unrun_states=PLAN['state_order'][len(payload['states']):], scientific_start_permitted=False)
            save(); return
    payload.update(completed=True, all_numerical_checks_pass=True, stopped_on_first_failure=False)
    save()


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        main()
