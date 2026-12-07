"""Prospective target-only resource estimate from the preserved E63 packets."""
from pathlib import Path
import json

import worker
from io_shape_bounds import combined_bounds
from empirical_zip_bounds import estimate


def main():
    root = Path(__file__).parent; before = worker.source_pins()
    names = ['E63_TARGET_PROFILE.json', 'E63_VALIDATION_ENVELOPE.json']
    profile = json.loads((root/names[0]).read_text()); envelope = json.loads((root/names[1]).read_text())
    source_sha = {name: worker.digest(root/name) for name in names}
    assert profile['completed'] and profile['workers'] == profile['copies_per_arm'] == 8
    assert envelope['status'] == 'complete' and envelope['returncode'] == 0
    old = profile['by_fidelity']['256']; assert old['full_four_arm_measurement_complete']
    services = old['four_arm_service_wall_seconds']
    historical_numeric_pair = envelope['elapsed_seconds']-profile['elapsed_seconds']
    # E63's two H14 states both reached all262144 fantasies, with2/4 candidate actions.
    # E64 has onlyone nominee and at most2 actions/state; no such work saving is claimed.
    pair_horizon_weight = 2+2*(8/14)+(2/14)
    screens = 1.25*historical_numeric_pair*pair_horizon_weight
    old_rollout_batch = 8*(services['composition_rollout']+services['joint_near_rollout'])
    profile_upper = 1.25*(8*(services['composition_ei']+services['joint_near_ei'])+4*old_rollout_batch)
    history_upper = 1.25*4*old_rollout_batch
    remaining_numeric = screens+history_upper+300.
    extrapolated_services = {arm: value*(4 if arm.endswith('rollout') else 1) for arm, value in services.items()}
    projected = {libraries: 120+1.25*libraries*sum(extrapolated_services.values()) for libraries in [64, 32]}
    combined = {libraries: profile_upper+remaining_numeric+seconds for libraries, seconds in projected.items()}
    raw = {str(libraries): combined_bounds(libraries) for libraries in [32, 64]}
    zip_fixture = estimate(32)
    raw['32'].update(combined_zip_upper=zip_fixture['padded_zip_upper_bytes'], io_admissible=True)
    raw['64'].update(combined_zip_upper=None, io_admissible=False,
        exclusion_reason='prospective_combined_IO_bound')
    admitted_examples = [libraries for libraries in [32] if projected[libraries] <= 4200 and combined[libraries] <= 6600]
    assert admitted_examples
    runtime = max(combined[libraries] for libraries in admitted_examples)
    payload = {'schema_version': 'p5_planning_locust_1024_bootstrap_v1',
        'resource_admission_mode': 'target_only_fixed_f1024', 'fixed_production_fantasies': 1024,
        'max_science_libraries_by_io': 32, 'cohort_io_bounds': raw,
        'implementation_sha256': before, 'implementation_sha256_before': before,
        'implementation_sha256_after': worker.source_pins(), 'settings': worker.SETTINGS,
        'bootstrap_source_sha256': source_sha,
        'measurement_basis': 'Archived Locust8CPU E63 only; no local performance gate and no new DEV/heldout fields',
        'historical_wrapper_elapsed_seconds': envelope['elapsed_seconds'],
        'historical_profile_elapsed_seconds': profile['elapsed_seconds'],
        'historical_two_long_state_max_look_work_seconds': historical_numeric_pair,
        'numeric_screen_horizon_pair_weight': pair_horizon_weight,
        'fixed_remaining_numerical_bound_seconds': remaining_numeric,
        'budget_arithmetic_seconds': {'all10_max_look_screens': screens,
            'two_serial_fixed1024_rollout_histories_upper': history_upper,
            'numeric_setup_IO_reserve': 300., 'target_fixed1024_profile_upper': profile_upper,
            'illustrative_rehearsal_projection_by_L': projected,
            'illustrative_combined_bound_by_L': combined},
        'runtime_method': 'F1024 rollout workload4x archivedF256;1.25factor; shorterH8/H2 linearH/14 plus300constantreserve; no early-pass discount',
        'cohort_is_not_selected_by_this_bootstrap': True,
        'actual_admission_rule': 'BeforeDEV IOmax32 AND actualtargetP32<=4200 AND actualelapsed+fixedNumericalBound+P32<=6600; elseSTOP',
        'actual_rehearsal_rule': 'Afterall10pass remaining>=P(L)+600; sameL; measuredelapsed<=4200 and globalstage<=7200',
        'conservative_runtime_seconds': runtime, 'aggregate_peak_rss_bytes': 6*1024**3,
        'memory_basis': 'SameD1404/max256worldcomputationalbatches asE63; no262144worldbank; historicalgrouppeak '+str(envelope['peak_process_group_rss_bytes']),
        'output_upper_bound_bytes': raw['32']['combined_raw_output_upper'],
        'zip_upper_bound_bytes': zip_fixture['padded_zip_upper_bytes'],
        'literal_IO_bound_auxiliary_sha256': worker.digest(root/'io_shape_bounds.py'),
        'entropy_ZIP_fixture_auxiliary_sha256': worker.digest(root/'empirical_zip_bounds.py'),
        'entropy_ZIP_fixture': zip_fixture,
        'storage_basis': 'Literal full-shape counts; canonicalJSONL lossless refs; one-hop exact-byte profile aliases; randomized entropyZIPfixture with10%empiricalcushion (notformalguarantee); actualwrapperhardcaps mandatory',
        'scientific_fields_generated': 0, 'new_DEV_or_HELDOUT_fields_opened': False,
        'bootstrap_auxiliary_sha256': worker.digest(__file__)}
    checks = {'all7_source_before_after_current': before == payload['implementation_sha256_after'] == worker.source_pins(),
        'historical_target_packets_bound': all(worker.digest(root/name) == value for name, value in source_sha.items()),
        'runtime_within6600': 0 < runtime <= 6600, 'memory_within12GiB': payload['aggregate_peak_rss_bytes'] <= 12*1024**3,
        'raw_within256MiB': payload['output_upper_bound_bytes'] <= 256*1024**2,
        'zip_within128MiB': payload['zip_upper_bound_bytes'] <= 128*1024**2,
        '64_prospectively_IO_excluded': raw['64']['combined_raw_output_upper'] > 256*1024**2}
    payload['resource_checks'] = checks; payload['all_resource_checks_pass'] = all(checks.values())
    assert payload['all_resource_checks_pass']
    worker.write_json(root/'validation_resource_profile.json', payload)
    print(json.dumps({'profile_sha256': worker.digest(root/'validation_resource_profile.json'),
        'conservative_runtime_seconds': runtime, 'fixed_remaining_numerical_bound_seconds': remaining_numeric,
        'budget_arithmetic_seconds': payload['budget_arithmetic_seconds']}, indent=2))


if __name__ == '__main__':
    main()
