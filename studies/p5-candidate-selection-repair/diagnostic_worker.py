"""E65 saved-state diagnostic; public prior and acquired labels only."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import os
from pathlib import Path
from time import perf_counter
from types import SimpleNamespace

import numpy as np
from scipy.stats import t
from threadpoolctl import threadpool_limits

import controller as ctl
import rollout
import worker as common
from validation_worker import save_phase
from resource_fixture import MemoryMonitor


NOMINATION_MASTER = 2026120704
VALIDATION_MASTER = 2026120705
LOOKS = (16384, 65536, 262144)
CONTRASTS = ('refined24_minus_572', '416_minus_refined24', '416_minus_572')


def seed(master, state_sha, phase):
    text = f'E65-diagnostic|{master}|{state_sha}|{phase}'
    return int.from_bytes(sha256(text.encode()).digest()[:8], 'little')


def saved_contexts(root):
    root = Path(root)
    allowed = {'base_composition', 'region_ids', 'y_mean', 'ky', 'ks', 'kys', 'factor_target',
        'factor_joint', 'kz_base', 'ku_base', 'factor_z', 'factor_u'}
    with np.load(root/'data/E64_known_priors.npz', allow_pickle=False) as archive:
        if set(archive.files) != allowed:
            raise ValueError('Diagnostic prior archive contains unregistered arrays.')
        arrays = {key: archive[key] for key in archive.files}
    if any(not np.isfinite(value).all() for value in arrays.values()):
        raise ValueError('Diagnostic prior arrays are nonfinite.')
    prior = SimpleNamespace(**{key: arrays[key] for key in ['y_mean', 'ky', 'ks', 'kys', 'region_ids']})
    if len(prior.y_mean) != 702 or prior.ky.shape != (702, 702):
        raise ValueError('Saved public geometry differs from E64.')
    comp = json.loads((root/'data/E64_comp12_state.json').read_text())
    near = json.loads((root/'data/E64_near6_state.json').read_text())
    comp_model = rollout.GaussianModel(prior, False); comp_model.factor = arrays['factor_target']
    near_model = rollout.GaussianModel(prior, True); near_model.factor = arrays['factor_joint']
    ids = np.asarray(comp['observed_candidates'], int); y = np.asarray(comp['observed_values'], float)
    near_ids = np.asarray(near['observed_candidates'], int); near_values = np.asarray(near['observed_values'], float)
    if (len(ids) != 12 or y.shape != (12,) or comp['observed_outputs'] != ids.tolist()
            or len(near_ids) != 6 or near_values.shape != (12,)
            or near['observed_outputs'] != np.r_[near_ids, 702+near_ids].tolist()):
        raise ValueError('Saved acquired-label roles do not match the registered contexts.')
    return prior, comp_model.condition(ids, y), {
        'composition': comp_model.condition(ids[:6], y[:6]),
        'near': near_model.condition(near_ids, near_values[:6], near_values[6:])}


def interval(values):
    values = np.asarray(values, float); n = len(values)
    se = float(values.std(ddof=1)/np.sqrt(n)); critical = float(t.ppf(1-.05/(2*3*3), n-1))
    return {'independent_pairs': n, 'fantasies': 2*n, 'mean': float(values.mean()), 'SE': se,
        'student_t_df': n-1, 'critical': critical,
        'approximate_simultaneous_interval': [float(values.mean()-critical*se), float(values.mean()+critical*se)]}


def run_diagnostic(output, root, config):
    output = Path(output); output.mkdir(parents=True, exist_ok=False); root = Path(root)
    before = common.source_pins(); began = perf_counter()
    state_sha = common.digest(root/'data/E64_comp12_state.json')
    prior, context, micro = saved_contexts(root)
    old = json.loads((root/'data/E64_comp12_production.json').read_text())
    candidates = np.asarray(old['candidates'], int)
    if (len(candidates) != 24 or len(set(candidates.tolist())) != 24
            or candidates.tolist() != sorted(candidates.tolist()) or 572 not in candidates
            or any(row in context.observed_candidates for row in candidates)):
        raise ValueError('Saved old24 table differs or includes already acquired material.')
    summary = {'completed': False, 'new_scientific_fields_generated': 0, 'new_GP_fields_generated': 0,
        'saved_state_sha256': state_sha, 'production_policy_frozen_before_diagnostic': ctl.PRODUCTION_POLICY,
        'contrasts': list(CONTRASTS), 'family': 'two-sided3contrastsx3fixedlooks', 'looks': [],
        'implementation_sha256_before': before, 'interpretation':
            'Independently refined old24 nominee, not the true best old24 action; no favorable diagnosis required'}
    with MemoryMonitor() as memory:
        with rollout.StreamEvaluator(context, 8) as evaluator:
            nomination = evaluator.evaluate(16384, seed(NOMINATION_MASTER, state_sha, 'refine_all_saved24'),
                candidates, 8, audited_blocks=(0, 255))
            save_phase(output, 'nomination', nomination)
            chosen = int(candidates[np.argmax(nomination['moments']['mean'])])
            actions = np.array(sorted(set([chosen, 572, 416])), int)
            position = {int(candidate): index for index, candidate in enumerate(actions)}
            comparisons = [(position[chosen], position[572]), (position[416], position[chosen]),
                           (position[416], position[572])]
            seal = {'independently_refined_old24_nominee': chosen, 'old_production_nominee': 572,
                'historical_reference_nominee': 416, 'nomination_stream_seed': nomination['stream_seed'],
                'validation_stream_seed': seed(VALIDATION_MASTER, state_sha, 'validate_fixed_three'),
                'validation_actions': actions.tolist(), 'new_validation_not_opened': True}
            common.write_json(output/'nominees_before_validation.json', seal)
            summary.update(seal, nomination_commitment_sha256=common.digest(output/'nominees_before_validation.json'))
            losses = []; previous = 0
            for look in LOOKS:
                result = evaluator.evaluate(look, seal['validation_stream_seed'], actions, 8,
                    comparisons=comparisons, audited_blocks=(0, 255, 1023, 4095), start_pair=previous)
                save_phase(output, 'validation', result, append=previous > 0)
                losses.append(result['pair_losses']); tape = np.concatenate(losses, axis=1)
                if tape.shape != (3, look//2) or not np.allclose(tape[0]+tape[1], tape[2], atol=1e-12, rtol=1e-12):
                    raise ValueError('Diagnostic fixed comparison tape or algebraic closure failed.')
                np.savez_compressed(output/'paired_validation_tape.npz', pair_differences=tape,
                    candidates=actions, contrasts=np.asarray(CONTRASTS))
                summary['looks'].append({'fantasies': look, 'completed_block_prefix': look//64,
                    'contrasts': {key: interval(tape[index]) for index, key in enumerate(CONTRASTS)}})
                common.write_json(output/'diagnostic_summary.json', summary)
                previous = look//2
        # Resource-only H14 measurements use actual already-acquired E64 labels, never new fields.
        summary['H14_policy_microbenchmarks'] = {}
        for name, micro_context in micro.items():
            start = perf_counter()
            candidate, metadata, audits, tables = ctl.plan(micro_context, prior.region_ids, 2048,
                902612075001, name, workers=1)
            elapsed = perf_counter()-start
            path = output/f'H14-{name}-tables.npz'; np.savez_compressed(path, **tables)
            metadata['numerical_tables'] = {'path': path.name, 'sha256': common.digest(path)}
            metadata['audit_files'] = []
            for key, data in audits.items():
                path = output/f'H14-{name}-audit-{key}.npz'; np.savez_compressed(path, **data)
                metadata['audit_files'].append({'id': key, 'path': path.name, 'sha256': common.digest(path)})
            common.write_json(output/f'H14-{name}-policy.json', metadata)
            summary['H14_policy_microbenchmarks'][name] = {'elapsed_seconds': elapsed,
                'candidate': candidate, 'history_acquired_count': 6, 'full_remaining_horizon': 14,
                'policy_workers': 1, 'planner_workers': 1, 'BLAS_threads': 1,
                'implementation_sha256_before': before, 'implementation_sha256_after': common.source_pins(),
                'timing_scope': 'single_process_service_sameas_each_outer_parallel_episode',
                'context_source': 'E64 already acquired first6 composition or actualNear6Y/S',
                'metadata_file': f'H14-{name}-policy.json'}
        summary.update(completed=True, all_fixed_looks_completed=len(summary['looks']) == 3,
            all_structural_checks_pass=True, elapsed_seconds=perf_counter()-began,
            implementation_sha256_after=common.source_pins(), **memory.evidence())
    if before != summary['implementation_sha256_after']:
        raise ValueError('Frozen diagnostic implementation changed.')
    common.write_json(output/'diagnostic_summary.json', summary)
    common.write_json(output/'diagnostics.json', {'all_structural_checks_pass': True,
        'all_fixed_looks_completed': True, 'new_scientific_fields_generated': 0, 'completed_episodes': 0})
    return summary


def main():
    parser = ArgumentParser(); parser.add_argument('--config', required=True); parser.add_argument('--output', required=True)
    args = parser.parse_args(); config_path = Path(args.config); config = json.loads(config_path.read_text())
    common.validate_config(config, 'diagnostic')
    job = os.environ.get('SLURM_JOB_ID', '')
    if not job.isdigit() or int(job) <= 0:
        raise ValueError('Reviewed diagnostic runs only in its bounded Locust allocation.')
    root = Path(__file__).resolve().parent; binding = config['stage_binding']
    profile_path = (root/binding['resource_profile_path']).resolve()
    if not profile_path.is_relative_to(root) or common.digest(profile_path) != binding['resource_profile_sha256']:
        raise ValueError('Diagnostic resource proof changed.')
    profile = json.loads(profile_path.read_text())
    if (profile['implementation_sha256'] != common.source_pins() or not profile['all_resource_checks_pass']
            or profile['conservative_runtime_seconds'] > 2100 or profile['new_scientific_fields_generated'] != 0):
        raise ValueError('Diagnostic prospective resource proof is invalid.')
    began = perf_counter(); summary = run_diagnostic(args.output, root, config)
    if summary['aggregate_peak_rss_bytes'] > 12*1024**3:
        raise ValueError('Diagnostic actual group memory exceeds the reviewed bound.')
    common.seal_artifacts(args.output, config, common.digest(config_path), began, 0,
        {'aggregate_peak_rss_bytes': summary['aggregate_peak_rss_bytes']})


if __name__ == '__main__':
    for key in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']:
        os.environ[key] = '1'
    with threadpool_limits(limits=1):
        main()
