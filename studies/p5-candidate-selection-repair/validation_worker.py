"""All-pool coarse64/fine2048 admission, ten-state validation and rehearsal."""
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
FIDELITIES = (2048,)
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
        world_ids = data['world_ids']; full = next(row for row in result['blocks'] if row['block_id'] == block_id)
        witness = {key: data[key] for key in ['candidates', 'world_ids', 'conditional_worlds', 'conditional_worlds_sha256']}
        witness.update(witness_paths=data['paths'][:, world_ids, :],
            witness_terminal_utility=data['terminal_utility'][:, world_ids],
            audit_scope=np.array('two_predeclared_world_rows_only'),
            full_paths_sha256=np.array(full['paths_sha256']),
            full_terminal_returns_sha256=np.array(full['terminal_returns_sha256']),
            full_worlds_sha256=np.array(full['worlds_sha256']))
        path = folder/f'{phase}-audit-block-{block_id}.npz'; np.savez_compressed(path, **witness)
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
    available = np.setdiff1d(np.arange(context.target_count), context.observed_candidates)
    state = {'library_seed': library_seed, 'model': model_name, 'observed_count': count,
        'observed_candidates': context.observed_candidates.tolist(),
        'observed_outputs': context.observed_outputs.tolist(), 'observed_values': context.observed_values.tolist(),
        'prior_sha256': prior.fingerprint, 'development': development,
        'family_size': 10, 'look_fantasies': list(LOOKS), 'production_policy': ctl.PRODUCTION_POLICY,
        'completed': False}
    common.write_json(folder/'state_commitment.json', state)
    with rollout.StreamEvaluator(context, workers) as evaluator:
        production_f = 2048
        if chosen_fantasies not in [None, 2048]:
            raise ValueError('This prospective study has exactly one fixed production fidelity.')
        nominee, production_meta, production_audits, tables = ctl.plan(context, prior.region_ids,
            production_f, library_seed, model_name, workers=workers)
        table_path = folder/'production-tables.npz'; np.savez_compressed(table_path, **tables)
        production_meta['numerical_tables'] = {'path': table_path.name, 'sha256': common.digest(table_path)}
        production_meta['audit_files'] = []
        for key, data in production_audits.items():
            path = folder/f'production-audit-{key}.npz'; np.savez_compressed(path, **data)
            production_meta['audit_files'].append({'id': key, 'path': path.name, 'sha256': common.digest(path)})
        common.write_json(folder/'production.json', production_meta)
        fidelities = [2048]
        nominees = {2048: nominee}
        broad = evaluator.evaluate(512, rollout.fantasy_seed(library_seed, model_name, count, 'broad'),
            available, 20-count, audited_blocks=(0, 7))
        save_phase(folder, 'broad', broad)
        ranked = available[np.lexsort((available, -broad['moments']['mean']))]
        fine_candidates = np.array(sorted(set(ranked[:16].tolist())|set(tables['fine_candidates'].tolist())), int)
        fine = evaluator.evaluate(4096, rollout.fantasy_seed(library_seed, model_name, count, 'fine'),
            fine_candidates, 20-count, audited_blocks=(0, 63))
        save_phase(folder, 'fine', fine)
        reference = selected(fine_candidates, fine['moments'])
        reference_seal = {'production_nominees': nominees, 'fine_reference_nominee': reference,
            'fine_candidates': fine_candidates.tolist(), 'return_semantics': 'RB_final_expected_confirmed_best',
            'production_coarse_stream_seed': production_meta['coarse_stream_seed'],
            'production_fine_stream_seed': production_meta['fine_stream_seed'], 'production_policy': ctl.PRODUCTION_POLICY,
            'production_fine_candidates': tables['fine_candidates'].tolist(), 'broad_stream_seed': broad['stream_seed'],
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
            chosen, metadata, audits, tables = ctl.plan(context, model.prior.region_ids, fantasies, library_seed,
                'near' if model.paired else 'composition')
            table_path = evidence_folder/f'count-{len(ids)}-tables.npz'; np.savez_compressed(table_path, **tables)
            metadata['numerical_tables'] = {'path': table_path.name, 'sha256': common.digest(table_path)}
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


def projection_seconds(profile, libraries):
    row = profile['by_fidelity'].get('2048', profile['by_fidelity'].get(2048))
    values = row['projected_science_seconds']
    return float(values.get(libraries, values.get(str(libraries))))


def admit_cohort(profile, elapsed_seconds, numerical_bound_seconds):
    row = profile['by_fidelity'].get('2048', profile['by_fidelity'].get(2048))
    decisions = {}
    complete = row['full_four_arm_measurement_complete'] and not row['unrun_arms']
    for libraries in [64, 32]:
        predicted = projection_seconds(profile, libraries)
        combined = elapsed_seconds+numerical_bound_seconds+predicted
        io_ok = libraries <= 32
        decisions[libraries] = {'projected_rehearsal_seconds': predicted, 'io_admissible': io_ok,
            'combined_worst_case_seconds': combined,
            'exclusion_reason': None if io_ok else 'prospective_combined_IO_bound',
            'eligible': bool(io_ok and complete and predicted <= 6600 and combined <= 12000)}
    chosen = next((libraries for libraries in [64, 32] if decisions[libraries]['eligible']), None)
    return chosen, decisions


def run_validation(output, prospective):
    from resource_fixture import profile_production, full_rehearsal, MemoryMonitor
    root = Path(output); root.mkdir(parents=True, exist_ok=False)
    before = common.source_pins(); began = perf_counter()
    numerical_bound = float(prospective['fixed_remaining_numerical_bound_seconds'])
    summary = {'completed': False, 'phase1_status': 'running', 'all_phase1_checks_pass': False,
        'all_numerical_checks_pass': False, 'full_rehearsal_all_resource_checks_pass': False,
        'full_fake_rehearsal_passed': False, 'science_authorized': False,
        'chosen_fantasies': 2048, 'fixed_production_fantasies': 2048,
        'chosen_library_count': None, 'development': [], 'heldout': [],
        'full_rehearsal_file': None, 'full_rehearsal_sha256': None,
        'scientific_fields_generated': 0, 'implementation_sha256_before': before,
        'resource_admission_mode': 'target_only_all_pool_coarse_refine', 'production_policy': ctl.PRODUCTION_POLICY,
        'max_science_libraries_by_io': 32,
        'fixed_remaining_numerical_bound_seconds': numerical_bound}
    def save():
        if common.source_pins() != before:
            raise ValueError('Implementation changed during the registered combined stage.')
        summary.update(elapsed_seconds=perf_counter()-began, implementation_sha256_after=before)
        common.write_json(root/'validation_summary.json', summary)
    with MemoryMonitor() as memory:
        profile = profile_production(root/'resource_profile', remaining_numerical_seconds=numerical_bound,
            stage_started=began)
        summary['resource_profile_file'] = 'resource_profile/production_profile.json'
        summary['resource_profile_sha256'] = common.digest(root/summary['resource_profile_file'])
        summary['target_profile_unique_raw_bytes'] = profile['output_bytes']
        if profile['output_bytes'] > prospective['cohort_io_bounds']['32']['target_profile_unique_raw_upper']:
            summary.update(completed=True, phase1_status='resource_rejected_before_development',
                stop_reason='target_profile_unique_evidence_exceeds_prospective_IO_bound')
            save(); return summary, memory.evidence()
        libraries, decisions = admit_cohort(profile, perf_counter()-began, numerical_bound)
        summary['target_cohort_admission'] = decisions
        if libraries is None:
            summary.update(completed=True, phase1_status='resource_rejected_before_development',
                stop_reason='no_target_cohort_fits_rehearsal_and_combined_stage_before_DEV')
            save(); return summary, memory.evidence()
        summary['chosen_library_count'] = libraries
        seal = {'chosen_fantasies': 2048, 'chosen_library_count': libraries, 'production_policy': ctl.PRODUCTION_POLICY,
            'max_science_libraries_by_io': 32,
            'resource_admission_mode': 'target_only_all_pool_coarse_refine', 'target_cohort_admission': decisions,
            'fixed_remaining_numerical_bound_seconds': numerical_bound,
            'resource_profile_file': summary['resource_profile_file'],
            'resource_profile_sha256': summary['resource_profile_sha256'],
            'implementation_sha256': before, 'DEV_or_HELDOUT_fields_generated_or_opened': False}
        common.write_json(root/'cohort_seal_before_development.json', seal)
        seal_sha = common.digest(root/'cohort_seal_before_development.json')
        summary.update(cohort_seal_file='cohort_seal_before_development.json', cohort_seal_sha256=seal_sha)
        save()
        base = gp.ternary_grid(); priors, factors = gp.build_priors(base); prior = priors['near']
        initial = common.initial_sets(base)
        models = {name: rollout.GaussianModel(prior, name == 'near') for name in ['composition', 'near']}
        np.savez_compressed(root/'known_priors.npz', base_composition=base, region_ids=prior.region_ids,
            y_mean=prior.y_mean, ky=prior.ky, ks=prior.ks, kys=prior.kys,
            factor_target=models['composition'].factor, factor_joint=models['near'].factor, **factors)
        folder = root/'evaluator_only'; folder.mkdir(); fields_by_offset = {}
        def fields_for(offset):
            if offset not in fields_by_offset:
                seed = gen.FIXTURE_LIBRARY_BASE+offset
                fields = gen.generate_library(factors, seed, purpose='fabricated_fixture', master_seed=gen.FIXTURE_MASTER_SEED)
                np.savez_compressed(folder/f'library-{seed}.npz', **fields)
                fields_by_offset[offset] = (seed, fields)
            return fields_by_offset[offset]
        descriptions = [(0, 'development', name, 6, False) for name in ['composition', 'near']]
        descriptions += [(1, 'heldout', name, count, False) for count in [6, 12, 18] for name in ['composition', 'near']]
        descriptions += [(2, 'heldout', name, 12, True) for name in ['composition', 'near']]
        for offset, group, model_name, count, rollout_history in descriptions:
            if common.digest(root/'cohort_seal_before_development.json') != seal_sha:
                raise ValueError('The pre-DEV cohort seal changed.')
            seed, fields = fields_for(offset)
            history_args = ({'fantasies': 2048, 'library_seed': seed,
                'evidence_folder': root/f'heldout-rollout-history-{model_name}'} if rollout_history else {})
            context = history_context(models[model_name], fields, initial, count, **history_args)
            label = (f'development-{model_name}-{count}' if group == 'development' else
                f'heldout-{"rollout" if rollout_history else "EI"}-{model_name}-{count}')
            state_folder = root/label
            result = screen_state(context, prior, seed, model_name, count, state_folder,
                development=group == 'development', chosen_fantasies=2048)
            summary[group].append({'path': label+'/state_result.json',
                'sha256': common.digest(state_folder/'state_result.json'),
                'certified_fidelities': result['certified_fidelities']})
            save()
            if result['certified_fidelities'] != [2048]:
                summary.update(completed=True, phase1_status='numerical_nonpass',
                    stop_reason='fixed_repaired_policy_final_numerical_nonpass_no_replacement_or_retuning')
                save(); return summary, memory.evidence()
        if len(summary['development']) != 2 or len(summary['heldout']) != 8:
            raise ValueError('Exactly ten fixed numerical contexts are required.')
        summary['all_numerical_checks_pass'] = True; save()
        common.write_json(root/'numerical_pass_before_rehearsal.json', summary)
        summary.update(numerical_pass_seal_file='numerical_pass_before_rehearsal.json',
            numerical_pass_seal_sha256=common.digest(root/'numerical_pass_before_rehearsal.json'))
        predicted = projection_seconds(profile, libraries)
        admission_elapsed = perf_counter()-began
        remaining = 12600-admission_elapsed
        summary.update(full_rehearsal_admission_elapsed_seconds=admission_elapsed,
            full_rehearsal_admission_remaining_seconds=remaining,
            full_rehearsal_admission_projected_seconds=predicted, full_rehearsal_projected_seconds=predicted)
        if remaining < predicted+600:
            summary.update(completed=True, phase1_status='rehearsal_not_started_time_budget',
                stop_reason='all_ten_passed_but_live_remaining_budget_cannot_cover_sealed_cohort_plus600')
            save(); return summary, memory.evidence()
        deadline = min(6600., remaining-600.)
        summary.update(full_rehearsal_started=True, full_rehearsal_acceptance_elapsed_limit_seconds=deadline,
            full_rehearsal_elapsed_limit_enforcement='post_run_acceptance; global12600process_group_hardcap'); save()
        proof = full_rehearsal(root/'full_rehearsal', root/'numerical_pass_before_rehearsal.json', libraries,
            maximum_elapsed_seconds=deadline)
        proof_path = root/'full_rehearsal/resource_fixture_result.json'
        summary.update(full_rehearsal_file='full_rehearsal/resource_fixture_result.json',
            full_rehearsal_sha256=common.digest(proof_path),
            full_rehearsal_all_resource_checks_pass=bool(proof['all_resource_checks_pass']),
            full_fake_rehearsal_passed=bool(proof['all_resource_checks_pass']))
        passed = (proof['all_resource_checks_pass'] and perf_counter()-began <= 12600
            and common.digest(root/'cohort_seal_before_development.json') == seal_sha)
        summary.update(completed=True, all_phase1_checks_pass=bool(passed),
            phase1_status='pass' if passed else 'rehearsal_resource_nonpass',
            stop_reason='all_ten_and_same_cohort_rehearsal_passed' if passed else
                'numerical_pass_but_sealed_cohort_rehearsal_or_combined_time_failed')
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
            or prospective['implementation_sha256_before'] != common.source_pins()
            or prospective['implementation_sha256_after'] != common.source_pins()
            or prospective['resource_admission_mode'] != 'target_only_all_pool_coarse_refine'
            or prospective['fixed_production_fantasies'] != 2048
            or prospective['production_policy'] != ctl.PRODUCTION_POLICY
            or prospective['max_science_libraries_by_io'] != 32
            or prospective['all_resource_checks_pass'] is not True
            or prospective['conservative_runtime_seconds'] > 12000
            or prospective['aggregate_peak_rss_bytes'] > 12*1024**3
            or prospective['output_upper_bound_bytes'] > 256*1024**2
            or prospective['zip_upper_bound_bytes'] > 128*1024**2):
        raise ValueError('Validation preflight resource bounds do not fit the registered allocation.')
    for name, expected in prospective['bootstrap_source_sha256'].items():
        path = (root/name).resolve()
        if not path.is_relative_to(root) or common.digest(path) != expected:
            raise ValueError('Historical target-hardware bootstrap packet changed.')
    diagnostic_path = (root/prospective['diagnostic_summary_path']).resolve()
    if (not diagnostic_path.is_relative_to(root)
            or common.digest(diagnostic_path) != prospective['diagnostic_summary_sha256']):
        raise ValueError('The independently audited saved-state diagnostic binding changed.')
    diagnostic = json.loads(diagnostic_path.read_text())
    if (not diagnostic['completed'] or not diagnostic['all_fixed_looks_completed']
            or diagnostic['new_scientific_fields_generated'] != 0
            or diagnostic['production_policy_frozen_before_diagnostic'] != ctl.PRODUCTION_POLICY
            or diagnostic['implementation_sha256_before'] != common.source_pins()
            or diagnostic['implementation_sha256_after'] != common.source_pins()):
        raise ValueError('The source-identical diagnostic is incomplete or changed policy.')
    began = perf_counter(); summary, environment = run_validation(args.output, prospective)
    if environment['aggregate_peak_rss_bytes'] > 12*1024**3:
        raise ValueError('Validation process-tree memory exceeded the reviewed safety bound.')
    common.write_json(Path(args.output)/'diagnostics.json', {
        'all_structural_checks_pass': True, 'all_numerical_checks_pass': summary['all_numerical_checks_pass'],
        'all_phase1_checks_pass': summary['all_phase1_checks_pass'], 'phase1_status': summary['phase1_status'],
        'full_rehearsal_all_resource_checks_pass': summary['full_rehearsal_all_resource_checks_pass'],
        'completed_episodes': 0, 'complete_validation_stage': summary['completed'],
        'stop_reason': summary['stop_reason'], 'scientific_fields_generated': 0})
    common.seal_artifacts(args.output, config, common.digest(config_path), began, 0, environment)


if __name__ == '__main__':
    for variable in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']:
        os.environ[variable] = '1'
    with threadpool_limits(limits=1):
        main()
