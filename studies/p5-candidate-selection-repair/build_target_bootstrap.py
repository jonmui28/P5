"""Source-identical saved diagnostic admission, with explicit negative-proof output.
No scientific fields, fitting, timing experiments, or policy repair occur here.
"""
from argparse import ArgumentParser
from pathlib import Path
import json

import controller
import worker
from io_shape_bounds import combined_bounds
from empirical_zip_bounds import estimate


def build(diagnostic_output):
    root = Path(__file__).resolve().parent; output = Path(diagnostic_output).resolve()
    if not output.is_relative_to(root):
        raise ValueError('Diagnostic output must remain inside this E65 workspace.')
    summary_path = output/'diagnostic_summary.json'; environment_path = output/'execution_environment.json'
    if not summary_path.is_file() or not environment_path.is_file():
        raise FileNotFoundError('Collected complete saved-diagnostic metadata required, no placeholder proof.')
    summary = json.loads(summary_path.read_text()); environment = json.loads(environment_path.read_text())
    before = worker.source_pins()
    if (not summary['completed'] or not summary['all_fixed_looks_completed'] or summary['new_scientific_fields_generated'] != 0
            or summary['implementation_sha256_before'] != before or summary['implementation_sha256_after'] != before
            or summary['production_policy_frozen_before_diagnostic'] != controller.PRODUCTION_POLICY):
        raise ValueError('Diagnostic must be source-identical, complete, and policy-frozen.')
    micros = summary['H14_policy_microbenchmarks']
    for row in micros.values():
        if (row['planner_workers'] != 1 or row['BLAS_threads'] != 1 or row['history_acquired_count'] != 6
                or row['full_remaining_horizon'] != 14 or row['implementation_sha256_before'] != before
                or row['implementation_sha256_after'] != before):
            raise ValueError('H14 probe is not the source-identical single-process episode service model.')
    comp = float(micros['composition']['elapsed_seconds']); near = float(micros['near']['elapsed_seconds'])
    envelope = float(environment['elapsed_seconds'])
    # The residual includes nomination, complete maximum-look validation, process
    # setup, and serialization. No favorable sign or early-pass timing discount.
    bulk = envelope-comp-near
    if min(comp, near, bulk) <= 0:
        raise ValueError('Invalid measured diagnostic service accounting.')
    diagnostic_actions = len(summary['validation_actions'])
    measured_work = 24*16384 + diagnostic_actions*262144
    # Each fresh context includes the complete repaired production search, all
    # reference actions (fine union max32), and two max-look validation branches.
    fresh_work = 696*64+16*2048+696*512+32*4096+2*262144
    horizons = [14]*4+[8]*4+[2]*2
    # Quadratic horizon scaling is deliberately more conservative than H/8,
    # reflecting sequential rank-update feature work; near multiplier covers
    # every fresh state, including composition states. It is an empirical
    # planning envelope, not a theorem; actual preDEV target profile still gates.
    horizon_weight = sum((h/8)**2 for h in horizons)
    near_multiplier = max(3., near/comp)
    screen_bound = 1.25*bulk*(fresh_work/measured_work)*horizon_weight*near_multiplier
    history_bound = 1.25*6*(comp+near)
    numerical_bound = screen_bound+history_bound+300.
    # Thirteen hypothetical H14 costs per full rollout arm is a deliberately
    # pessimistic profiling allowance. Real beforeDEV full20 profiling determines
    # P32; this bootstrap never represents P32 as already measured.
    profile_bound = 120.+1.25*13*(comp+near)
    rehearsal_admission_ceiling = 6600.
    runtime = profile_bound+numerical_bound+rehearsal_admission_ceiling
    raw = {str(n): combined_bounds(n) for n in [32, 64]}
    zip_evidence = estimate(32, output)
    raw['32'].update(combined_zip_upper=zip_evidence['padded_zip_upper_bytes'])
    raw['64'].update(combined_zip_upper=None, io_admissible=False,
        exclusion_reason='prospective_combined_IO_bound')
    paths = [summary_path, environment_path, output/'artifact_manifest.json']
    paths += [output/name for name in zip_evidence['source_identical_coupled_packets']]
    bootstrap = {path.relative_to(root).as_posix(): worker.digest(path) for path in paths}
    payload = {'schema_version': 'p5_candidate_selection_repair_target_bootstrap_v1',
        'resource_admission_mode': 'target_only_all_pool_coarse_refine',
        'fixed_production_fantasies': 2048, 'production_policy': controller.PRODUCTION_POLICY,
        'max_science_libraries_by_io': 32, 'cohort_io_bounds': raw,
        'implementation_sha256': before, 'implementation_sha256_before': before,
        'implementation_sha256_after': worker.source_pins(), 'settings': worker.SETTINGS,
        'bootstrap_source_sha256': bootstrap,
        'diagnostic_summary_path': summary_path.relative_to(root).as_posix(),
        'diagnostic_summary_sha256': worker.digest(summary_path),
        'diagnostic_manifest_sha256': worker.digest(output/'artifact_manifest.json'),
        'measurement_basis': 'Completed source-identical E65 saved-state diagnostic on Locust; no local timing gate, no fresh DEV or HELDOUT field opened',
        'historical_wrapper_elapsed_seconds': envelope,
        'saved_diagnostic_single_process_H14_seconds': {'composition': comp, 'near': near},
        'saved_diagnostic_parallel_nomination_validation_and_setup_seconds': bulk,
        'fixed_remaining_numerical_bound_seconds': numerical_bound,
        'budget_arithmetic_seconds': {'all10_max_look_context_screens': screen_bound,
            'two_serial_count6through11_rollout_histories': history_bound,
            'numeric_setup_IO_reserve': 300., 'full_four_arm_target_profile_upper': profile_bound,
            'registered_actual_rehearsal_admission_ceiling': rehearsal_admission_ceiling},
        'work_accounting': {'measured_nomination_world_actions': 24*16384,
            'measured_validation_world_actions': diagnostic_actions*262144,
            'fresh_per_context_production_world_actions': 696*64+16*2048,
            'fresh_per_context_reference_world_actions': 696*512+32*4096,
            'fresh_per_context_validation_world_actions': 2*262144,
            'fresh_horizons': horizons, 'quadratic_H8_relative_weight_sum': horizon_weight,
            'near_cost_multiplier_all_states': near_multiplier, 'runtime_cushion': 1.25},
        'runtime_method': 'Saved complete max-look work; all10 contexts include full coarse/fine/reference/maxlook; quadraticH/8 scaling, max(3,measuredNear/Comp) multiplier,1.25cushion, explicit serial history+300reserve; profile13xH14+120;6600actualrehearsal ceiling. Empirical planning bound, not formal guarantee.',
        'cohort_is_not_selected_by_this_bootstrap': True,
        'actual_admission_rule': 'BeforeDEV IO32 AND actual fulltargetP32<=6600 AND actualelapsed+fixedNumericBound+P32<=12000; elseSTOP',
        'actual_rehearsal_rule': 'Afterall10pass remaining>=P32+600; unchanged32cohort; actualfakeelapsed<=6600 and totalstage<=12600',
        'conservative_runtime_seconds': runtime, 'aggregate_peak_rss_bytes': 8*1024**3,
        'memory_basis': 'SameD1404/max256worldbundle;8BLAS1workers; diagnosticactualgrouppeak '+str(environment['aggregate_peak_rss_bytes'])+'B; no262144worldbank;128Kpair tapes and sequentialcontexts;8GiB empirical planning envelope vs12GiBgate',
        'output_upper_bound_bytes': raw['32']['combined_raw_output_upper'],
        'zip_upper_bound_bytes': zip_evidence['padded_zip_upper_bytes'],
        'literal_IO_bound_auxiliary_sha256': worker.digest(root/'io_shape_bounds.py'),
        'entropy_ZIP_fixture_auxiliary_sha256': worker.digest(root/'empirical_zip_bounds.py'),
        'entropy_ZIP_fixture': zip_evidence,
        'storage_basis': 'Frozen literal complete component counts; canonicalJSONL lossless refs; one-hop exact-byte profilealiases; actual source-identical H14 GP-coupled table/coarsewitness sizes plus25percent, highentropy JSON/otherbinary fixtures, overall10percent empiricalcushion. No formalcompressionguarantee; actualhardcaps mandatory.',
        'scientific_fields_generated': 0, 'new_DEV_or_HELDOUT_fields_opened': False,
        'bootstrap_auxiliary_sha256': worker.digest(__file__)}
    checks = {'source8_equal_before_after_current': before == payload['implementation_sha256_after'] == worker.source_pins(),
        'saved_diagnostic_packets_bound': all(worker.digest(root/name) == expected for name, expected in bootstrap.items()),
        'runtime_within12000': 0 < runtime <= 12000, 'RSS_within12GiB': payload['aggregate_peak_rss_bytes'] <= 12*1024**3,
        'raw_within256MiB': payload['output_upper_bound_bytes'] <= 256*1024**2,
        'ZIP_within128MiB': payload['zip_upper_bound_bytes'] <= 128*1024**2,
        '64_prospectively_IO_excluded': raw['64']['combined_raw_output_upper'] > 256*1024**2}
    raw['32']['io_admissible'] = checks['raw_within256MiB'] and checks['ZIP_within128MiB']
    payload.update(resource_checks=checks, all_resource_checks_pass=all(checks.values()),
        admission_status='admitted_for_review' if all(checks.values()) else 'resource_nonpass',
        failed_resource_checks=[name for name, passed in checks.items() if not passed])
    return payload


def main():
    parser = ArgumentParser(); parser.add_argument('--diagnostic-output', default='diagnostic_result/output')
    args = parser.parse_args(); root = Path(__file__).resolve().parent
    output = Path(args.diagnostic_output)
    if not output.is_absolute(): output = root/output
    payload = build(output)
    path = root/'validation_resource_profile.json'
    if path.exists() and json.loads(path.read_text()) != payload:
        raise ValueError('Preserve existing admission proof before writing a distinct attempt.')
    worker.write_json(path, payload)
    attempt = root/'resource_attempts/post_diagnostic_admission'; attempt.mkdir(parents=True, exist_ok=True)
    worker.write_json(attempt/'empirical_zip_bounds.json', payload['entropy_ZIP_fixture'])
    worker.write_json(attempt/'validation_resource_profile.json', payload)
    print(json.dumps({'admission_status': payload['admission_status'], 'proof_sha256': worker.digest(path),
        'all_resource_checks_pass': payload['all_resource_checks_pass'], 'failed_checks': payload['failed_resource_checks'],
        'runtime_seconds': payload['conservative_runtime_seconds'],
        'numeric_bound_seconds': payload['fixed_remaining_numerical_bound_seconds'],
        'raw_upper': payload['output_upper_bound_bytes'], 'ZIP_upper': payload['zip_upper_bound_bytes'],
        'budget_arithmetic_seconds': payload['budget_arithmetic_seconds']}, indent=2))


if __name__ == '__main__': main()
