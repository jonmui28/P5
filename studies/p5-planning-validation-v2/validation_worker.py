"""Development-selected fidelity followed by one untouched numerical screen."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import os
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.stats import t
from threadpoolctl import threadpool_limits

import controller as ctl
import generator as gen
import joint_gp as gp
import rollout
import worker as common


LOOKS = (16384, 65536, 262144)
FIDELITIES = (64, 256, 1024)
TOLERANCE = .01
VALIDATION_AUDIT_BLOCKS = (0, 255, 1023, 4095)


def prefix_moments(result, fantasies):
    target = fantasies//2; moments = None
    for block in result['blocks']:
        if block['pair_start'] >= target:
            break
        moments = rollout.merge_summaries(moments, block['moments'])
    if moments is None or moments['count'] != target:
        raise ValueError('Production prefix does not contain exactly F/2 independent pairs.')
    return moments


def selected(candidates, moments):
    return int(candidates[np.argmax(moments['mean'])])


def loss_interval(losses, family_size):
    losses = np.asarray(losses, float)
    if losses.ndim != 1 or len(losses) < 2 or not np.isfinite(losses).all():
        raise ValueError('A complete finite independent-pair loss prefix is required.')
    se = float(losses.std(ddof=1)/np.sqrt(len(losses)))
    critical = float(t.ppf(1-.05/(family_size*len(LOOKS)), len(losses)-1))
    return {'independent_pairs': len(losses), 'fantasies': 2*len(losses),
        'mean_reference_minus_production': float(losses.mean()), 'standard_error': se,
        'student_t_df': len(losses)-1, 'student_t_critical': critical,
        'upper': float(losses.mean()+critical*se), 'passed': bool(losses.mean()+critical*se <= TOLERANCE)}


def save_phase(folder, phase, result, *, append=False):
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True)
    audit_records = []
    for block_id, data in result['audits'].items():
        path = folder/f'{phase}-audit-block-{block_id}.npz'; np.savez_compressed(path, **data)
        audit_records.append({'block_id': block_id, 'path': path.name, 'sha256': common.digest(path)})
    metadata = {key: value for key, value in result.items() if key not in ['audits', 'pair_losses']}
    metadata['audit_files'] = audit_records
    path = folder/(phase+'.json')
    if append and path.exists():
        previous = json.loads(path.read_text()); metadata['blocks'] = previous['blocks']+metadata['blocks']
        metadata['audit_files'] = previous['audit_files']+audit_records
        metadata['moments'] = rollout.merge_summaries(
            {key: np.asarray(value) if key in ['mean', 'm2'] else value for key, value in previous['moments'].items()},
            result['moments'])
        metadata['start_pair'] = 0
    common.write_json(path, metadata)
    return {'path': path.name, 'sha256': common.digest(path)}


def screen_state(context, prior, library_seed, model_name, count, folder, *, development,
                 chosen_fantasies=None, workers=8):
    """All nominations are fixed and sealed before independent loss validation."""
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=False)
    candidates = rollout.shortlist(context, prior.region_ids)
    available = np.setdiff1d(np.arange(context.target_count), context.observed_candidates)
    state = {'library_seed': library_seed, 'model': model_name, 'observed_count': count,
        'observed_candidates': context.observed_candidates.tolist(),
        'observed_outputs': context.observed_outputs.tolist(), 'observed_values': context.observed_values.tolist(),
        'prior_sha256': prior.fingerprint, 'development': development,
        'family_size': 6 if development else 8, 'look_fantasies': list(LOOKS), 'completed': False}
    common.write_json(folder/'state_commitment.json', state)
    with rollout.StreamEvaluator(context, workers) as evaluator:
        production_f = 1024 if development else chosen_fantasies
        production = evaluator.evaluate(production_f,
            rollout.fantasy_seed(library_seed, model_name, count, 'production'), candidates, 20-count,
            audited_blocks=(0, production_f//64-1))
        save_phase(folder, 'production', production)
        fidelities = list(FIDELITIES) if development else [chosen_fantasies]
        nominees = {fidelity: selected(candidates, prefix_moments(production, fidelity)) for fidelity in fidelities}
        broad = evaluator.evaluate(512, rollout.fantasy_seed(library_seed, model_name, count, 'broad'),
            available, 20-count, audited_blocks=(0, 7))
        save_phase(folder, 'broad', broad)
        ranked = available[np.lexsort((available, -broad['moments']['mean']))]
        fine_candidates = np.array(sorted(set(ranked[:16].tolist())|set(nominees.values())), int)
        fine = evaluator.evaluate(4096, rollout.fantasy_seed(library_seed, model_name, count, 'fine'),
            fine_candidates, 20-count, audited_blocks=(0, 63))
        save_phase(folder, 'fine', fine)
        reference = selected(fine_candidates, fine['moments'])
        reference_seal = {'production_nominees': nominees, 'fine_reference_nominee': reference,
            'fine_candidates': fine_candidates.tolist(), 'return_semantics': 'RB_final_expected_confirmed_best',
            'production_stream_seed': production['stream_seed'], 'broad_stream_seed': broad['stream_seed'],
            'fine_stream_seed': fine['stream_seed'], 'validation_not_opened': True}
        common.write_json(folder/'nominees_before_validation.json', reference_seal)
        state['nomination_commitment_sha256'] = common.digest(folder/'nominees_before_validation.json')
        state['production_nominees'] = nominees; state['reference_nominee'] = reference
        actions = np.array(sorted(set(nominees.values())|{reference}), int)
        reference_position = int(np.flatnonzero(actions == reference)[0])
        comparisons = [(reference_position, int(np.flatnonzero(actions == nominees[fidelity])[0])) for fidelity in fidelities]
        loss_chunks = []; certifications = {}; looks = []; previous_pairs = 0
        for look in LOOKS:
            result = evaluator.evaluate(look,
                rollout.fantasy_seed(library_seed, model_name, count, 'validation'), actions, 20-count,
                comparisons=comparisons, audited_blocks=VALIDATION_AUDIT_BLOCKS, start_pair=previous_pairs)
            if result['moments']['count'] != look//2-previous_pairs:
                raise ValueError('A partial or duplicated validation prefix cannot certify accuracy.')
            save_phase(folder, 'validation', result, append=previous_pairs > 0)
            loss_chunks.append(result['pair_losses']); losses = np.concatenate(loss_chunks, axis=1)
            if losses.shape != (len(fidelities), look//2):
                raise ValueError('Validation pair-loss tape is incomplete.')
            np.savez_compressed(folder/'validation_pair_losses.npz', fidelity=np.asarray(fidelities),
                pair_losses=losses, validation_candidates=actions)
            rows = {}
            for position, fidelity in enumerate(fidelities):
                interval = loss_interval(losses[position], state['family_size'])
                interval['pair_loss_prefix_sha256'] = gp.array_digest(losses[position])
                rows[fidelity] = interval
                if fidelity not in certifications and interval['passed']:
                    certifications[fidelity] = interval | {'certified_block_prefix': look//64}
            looks.append({'fantasies': look, 'completed_block_prefix': look//64, 'comparisons': rows})
            state.update(looks=looks, certifications=certifications,
                actual_validation_fantasies=look, actual_validation_independent_pairs=look//2)
            common.write_json(folder/'state_result.json', state)
            if len(certifications) == len(fidelities):
                break
            previous_pairs = look//2
    state.update(completed=True, all_comparisons_certified=len(certifications) == len(fidelities),
        certified_fidelities=sorted(certifications), unpassed_fidelities=[f for f in fidelities if f not in certifications])
    common.write_json(folder/'state_result.json', state)
    return state


def history_context(model, fields, initial, count, *, fantasies=None, library_seed=None, evidence_folder=None):
    ids = list(initial); commitments = []
    if fantasies is not None and evidence_folder is None:
        raise ValueError('A rollout-history context must retain its prequery planning evidence.')
    if evidence_folder is not None:
        evidence_folder = Path(evidence_folder); evidence_folder.mkdir(parents=True, exist_ok=False)
    while len(ids) < count:
        context = model.condition(ids, fields['y'][ids], fields['s_near'][ids] if model.paired else None)
        if fantasies is None:
            available = np.setdiff1d(np.arange(model.n), ids)
            ei = gp.expected_improvement(context.mean[:model.n], np.diag(context.covariance)[:model.n], context.incumbent)
            chosen = int(available[np.argmax(ei[available])])
        else:
            chosen, metadata, audits = ctl.plan(context, model.prior.region_ids, fantasies, library_seed,
                'near' if model.paired else 'composition')
            files = []
            for block, data in audits.items():
                path = evidence_folder/f'count-{len(ids)}-audit-{block}.npz'
                np.savez_compressed(path, **data)
                files.append({'block': block, 'path': path.name, 'sha256': common.digest(path)})
            row = {'observed_candidates': ids.copy(), 'observed_y': fields['y'][ids].tolist(),
                'observed_s': fields['s_near'][ids].tolist() if model.paired else None,
                'selected_candidate': chosen, 'planning': metadata, 'audit_files': files,
                'unselected_actual_characterization_available': False}
            common.write_json(evidence_folder/f'count-{len(ids)}-before-query.json', row)
            commitments.append({'path': f'count-{len(ids)}-before-query.json',
                'sha256': common.digest(evidence_folder/f'count-{len(ids)}-before-query.json')})
        ids.append(chosen)
    if evidence_folder is not None:
        common.write_json(evidence_folder/'history_prefix_seal.json', commitments)
    return model.condition(ids, fields['y'][ids], fields['s_near'][ids] if model.paired else None)


def projection_seconds(profile, fidelity, libraries):
    by_fidelity = profile['by_fidelity']
    row = by_fidelity.get(fidelity, by_fidelity.get(str(fidelity)))
    if row is None:
        if fidelity in profile.get('local_excluded_target_fidelities', []):
            return float('inf')
        raise ValueError('Resource profile is missing an unexcluded fidelity.')
    projected = row['projected_science_seconds']
    return float(projected.get(libraries, projected.get(str(libraries))))


def run_validation(output, local_profile):
    from resource_fixture import profile_production, MemoryMonitor
    root = Path(output); root.mkdir(parents=True, exist_ok=False)
    before = common.source_pins(); began = perf_counter()
    if (local_profile['implementation_sha256_before'] != before
            or local_profile['implementation_sha256_after'] != before or not local_profile['completed']):
        raise ValueError('Local resource profile is incomplete or binds different runtime sources.')
    local_sha = sha256(json.dumps(local_profile, sort_keys=True, allow_nan=False).encode()).hexdigest()
    summary = {'completed': False, 'all_numerical_checks_pass': False, 'science_authorized': False,
        'chosen_fantasies': None, 'chosen_library_count': None, 'development': [], 'heldout': [],
        'scientific_fields_generated': 0, 'implementation_sha256_before': before,
        'local_profile_canonical_sha256': local_sha}
    def save():
        if common.source_pins() != before:
            raise ValueError('Validation implementation changed during the registered stage.')
        summary.update(elapsed_seconds=perf_counter()-began, implementation_sha256_after=before)
        common.write_json(root/'validation_summary.json', summary)
    with MemoryMonitor() as memory:
        local_mask = [f for f in FIDELITIES if projection_seconds(local_profile, f, 32) <= 2000]
        profile = profile_production(root/'resource_profile', fidelities=local_mask)
        summary['resource_profile_file'] = 'resource_profile/production_profile.json'
        summary['resource_profile_sha256'] = common.digest(root/summary['resource_profile_file'])
        target_mask = [f for f in FIDELITIES if projection_seconds(profile, f, 32) <= 2000]
        feasible = {f: profile['by_fidelity'].get(f, profile['by_fidelity'].get(str(f)))
                    for f in set(local_mask)&set(target_mask)}
        summary['local_resource_feasible_fidelities_at32'] = local_mask
        summary['target_resource_feasible_fidelities_at32'] = target_mask
        summary['resource_feasible_fidelities_at32'] = sorted(feasible)
        if not feasible:
            summary.update(completed=True, stop_reason='no_production_fidelity_resource_feasible_at32_libraries')
            save(); return summary, memory.evidence()
        base = gp.ternary_grid(); priors, factors = gp.build_priors(base); prior = priors['near']
        initial = common.initial_sets(base)
        models = {name: rollout.GaussianModel(prior, name == 'near') for name in ['composition', 'near']}
        np.savez_compressed(root/'known_priors.npz', base_composition=base, region_ids=prior.region_ids,
            y_mean=prior.y_mean, ky=prior.ky, ks=prior.ks, kys=prior.kys,
            factor_target=models['composition'].factor, factor_joint=models['near'].factor, **factors)
        folder = root/'evaluator_only'; folder.mkdir()
        def fields_for(offset):
            seed = gen.FIXTURE_LIBRARY_BASE+offset
            fields = gen.generate_library(factors, seed, purpose='fabricated_fixture', master_seed=gen.FIXTURE_MASTER_SEED)
            np.savez_compressed(folder/f'library-{seed}.npz', **fields)
            return seed, fields
        seed, fields = fields_for(0)
        for model_name in ['composition', 'near']:
            context = history_context(models[model_name], fields, initial, 6)
            state_folder = root/f'development-{model_name}-6'
            result = screen_state(context, prior, seed, model_name, 6, state_folder, development=True)
            summary['development'].append({'path': state_folder.name+'/state_result.json',
                'sha256': common.digest(state_folder/'state_result.json'),
                'certified_fidelities': result['certified_fidelities']})
            save()
        candidates = set(feasible)
        for state in summary['development']:
            candidates &= set(state['certified_fidelities'])
        if not candidates:
            summary.update(completed=True, stop_reason='no_resource_feasible_fidelity_certified_in_both_development_states')
            save(); return summary, memory.evidence()
        chosen = max(candidates)
        libraries = 64 if (projection_seconds(profile, chosen, 64) <= 2000
            and projection_seconds(local_profile, chosen, 64) <= 2000) else 32
        summary.update(chosen_fantasies=chosen, chosen_library_count=libraries)
        common.write_json(root/'selection_seal_before_heldout.json', {'chosen_fantasies': chosen,
            'chosen_library_count': libraries, 'development': summary['development'],
            'resource_profile_sha256': summary['resource_profile_sha256'],
            'local_profile_canonical_sha256': local_sha, 'local_resource_feasible_fidelities_at32': local_mask,
            'target_resource_feasible_fidelities_at32': target_mask,
            'heldout_fields_generated_or_opened': False, 'implementation_sha256': before})
        selection_sha = common.digest(root/'selection_seal_before_heldout.json')
        summary['selection_seal_sha256'] = selection_sha; save()
        seed, fields = fields_for(1)  # First heldout field access follows the frozen selection seal.
        for count in [6, 12, 18]:
            for model_name in ['composition', 'near']:
                context = history_context(models[model_name], fields, initial, count)
                state_folder = root/f'heldout-EI-{model_name}-{count}'
                result = screen_state(context, prior, seed, model_name, count, state_folder,
                    development=False, chosen_fantasies=chosen)
                summary['heldout'].append({'path': state_folder.name+'/state_result.json',
                    'sha256': common.digest(state_folder/'state_result.json'),
                    'certified_fidelities': result['certified_fidelities']})
                save()
                if chosen not in result['certified_fidelities']:
                    summary.update(completed=True, stop_reason='heldout_final_nonpass_no_fidelity_fallback')
                    save(); return summary, memory.evidence()
        seed, fields = fields_for(2)
        for model_name in ['composition', 'near']:
            context = history_context(models[model_name], fields, initial, 12, fantasies=chosen, library_seed=seed,
                evidence_folder=root/f'heldout-rollout-history-{model_name}')
            state_folder = root/f'heldout-rollout-{model_name}-12'
            result = screen_state(context, prior, seed, model_name, 12, state_folder,
                development=False, chosen_fantasies=chosen)
            summary['heldout'].append({'path': state_folder.name+'/state_result.json',
                'sha256': common.digest(state_folder/'state_result.json'),
                'certified_fidelities': result['certified_fidelities']})
            save()
            if chosen not in result['certified_fidelities']:
                summary.update(completed=True, stop_reason='heldout_final_nonpass_no_fidelity_fallback')
                save(); return summary, memory.evidence()
        if (len(summary['heldout']) != 8 or common.digest(root/'selection_seal_before_heldout.json') != selection_sha):
            raise ValueError('Heldout screen or frozen fidelity/cohort seal changed.')
        summary.update(completed=True, all_numerical_checks_pass=True,
            stop_reason='all_eight_heldout_states_certified_at_frozen_fidelity')
        save()
    return summary, memory.evidence()


def main():
    parser = ArgumentParser(); parser.add_argument('--config', required=True); parser.add_argument('--output', required=True)
    args = parser.parse_args(); config_path = Path(args.config); config = json.loads(config_path.read_text())
    common.validate_config(config, 'validation')
    job = os.environ.get('SLURM_JOB_ID', '')
    if not job.isdigit() or int(job) <= 0:
        raise ValueError('The reviewed complete validation stage runs only in its Locust allocation.')
    binding = config['stage_binding']; root = Path(__file__).resolve().parent
    profile_path = (root/binding['resource_profile_path']).resolve()
    if not profile_path.is_relative_to(root) or common.digest(profile_path) != binding['resource_profile_sha256']:
        raise ValueError('Prospective validation resource profile changed.')
    prospective = json.loads(profile_path.read_text())
    if (prospective['implementation_sha256'] != common.source_pins()
            or prospective['conservative_runtime_seconds'] > 6600
            or prospective['aggregate_peak_rss_bytes'] > 12*1024**3
            or prospective['output_upper_bound_bytes'] > 256*1024**2
            or prospective['zip_upper_bound_bytes'] > 128*1024**2):
        raise ValueError('Validation preflight resource bounds do not fit the registered allocation.')
    began = perf_counter(); summary, environment = run_validation(args.output, prospective['local_production_profile'])
    if environment['aggregate_peak_rss_bytes'] > 12*1024**3:
        raise ValueError('Validation process-tree memory exceeded the reviewed safety bound.')
    common.write_json(Path(args.output)/'diagnostics.json', {
        'all_structural_checks_pass': True, 'all_numerical_checks_pass': summary['all_numerical_checks_pass'],
        'completed_episodes': 0, 'complete_validation_stage': summary['completed'],
        'stop_reason': summary['stop_reason'], 'scientific_fields_generated': 0})
    common.seal_artifacts(args.output, config, common.digest(config_path), began, 0, environment)


if __name__ == '__main__':
    for variable in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']:
        os.environ[variable] = '1'
    with threadpool_limits(limits=1):
        main()
