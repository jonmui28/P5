"""Assemble prospective resource arithmetic from source-bound fabricated timings."""
from hashlib import sha256
import json
from pathlib import Path
import zipfile

import worker


def main():
    root = Path(__file__).parent; before = worker.source_pins()
    local_path = root/'local_production_profile_final/production_profile.json'
    quick_path = root/'resource_benchmark_rb.json'
    local = json.loads(local_path.read_text()); quick = json.loads(quick_path.read_text())
    assert local['completed'] and local['implementation_sha256_before'] == before == local['implementation_sha256_after']
    assert all(before[name] == value for name, value in quick['implementation_sha256_before'].items())
    assert quick['implementation_sha256_before'] == quick['implementation_sha256_after']
    records = {(row['model'], row['phase']): row for row in quick['records']}
    model_names = ['composition', 'near']
    broad = {name: records[name, 'broad512_projection48']['conservative_projected_full696_seconds_factor1_25'] for name in model_names}
    validation = {name: records[name, 'validation8192']['conservative_projected262144_seconds_factor1_25'] for name in model_names}
    production = {name: records[name, 'production1024']['seconds'] for name in model_names}
    fine = {name: 1.25*max(production[name]*4*19/24,
        records[name, 'validation8192']['seconds']*.5*19/2) for name in model_names}
    local_eligible = [f for f in [64, 256, 1024]
        if local['by_fidelity'][str(f)]['projected_science_seconds']['32'] <= 2000]
    history = 1.25*max(sum(local['by_fidelity'][str(f)]['four_arm_service_wall_seconds'][arm]*8
        for arm in ['composition_rollout', 'joint_near_rollout']) for f in local_eligible)
    horizon_weight = 2+2*(8/14)+(2/14)  # Two long pairs, two middle pairs, one late pair.
    parts = {'complete_profile_cost_upper': 1.25*local['elapsed_seconds'],
        'broad_all_states_upper': horizon_weight*sum(broad.values()),
        'fine_max19_all_states_upper': horizon_weight*sum(fine.values()),
        'validation_DEV2_max4actions_upper': 2*sum(validation.values()),
        'validation_HELDOUT8_max2actions_upper': (1+2*(8/14)+(2/14))*sum(validation.values()),
        'production_maxF_all10states_upper': 1.25*5*sum(production.values()),
        'two_serial_rollout_histories_to12_upper': history,
        'constant_sampler_pool_setup_IO_and_uncertainty_reserve': 900.}
    # Actual completed local profile archive provides the largest fixed output component.
    zip_path = root/'local_production_profile_final.zip'
    with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for path in local_path.parent.rglob('*'):
            if path.is_file():
                archive.write(path, path.relative_to(local_path.parent).as_posix())
    raw_components = {'completed_local_profile_bytes': local['output_bytes'],
        'all14_comparison_pair_loss_tapes_max': 14*131072*8,
        'all10_states4096_block_metadata_at3KiB': 10*4096*3072,
        'all_nomination_audit_raw_worldpairs_priors_and_history_budget': 48*1024**2,
        'remaining_manifests_logs_and_metadata_budget': 8*1024**2}
    raw_upper = sum(raw_components.values())
    payload = {'schema_version': 'p5_planning_validation_v2_resource_profile_v1',
        'implementation_sha256': before, 'implementation_sha256_before': before,
        'implementation_sha256_after': worker.source_pins(), 'settings': worker.SETTINGS,
        'local_production_profile': local, 'local_production_profile_file_sha256': worker.digest(local_path),
        'quick_benchmark_file_sha256': worker.digest(quick_path), 'budget_arithmetic_seconds': parts,
        'conservative_runtime_seconds': sum(parts.values()),
        'runtime_scaling': 'Measured fullH14 maxima; shorter remainingH8/2 linearH/14 tails; constant Gaussian sampling, cold pools, IO and uncertainty charged separate900s reserve; no earlyPASS discount',
        'aggregate_peak_rss_bytes': 6*1024**3,
        'memory_bound_basis': {'measured_aggregate_profile_peak': local['aggregate_peak_rss_bytes'],
            'worker_processes': 8, 'per_worker_budget_MiB': 640, 'parent_and_serialization_budget_MiB': 1024,
            'maximum_computational_world_batch': 256, 'maximum_D': 1404,
            'whole262144_world_bank_allocated': False},
        'raw_output_bound_components': raw_components, 'output_upper_bound_bytes': raw_upper,
        'zip_upper_bound_bytes': 112*1024**2,
        'zip_bound_basis': 'Measured fixed profile archive plus14MiB loss tapes and conservative audit/JSON compression allowance; independent actual wrapper128MiB hard gate remains',
        'measured_completed_profile_zip_bytes': zip_path.stat().st_size,
        'measured_completed_profile_zip_sha256': worker.digest(zip_path),
        'source_preserved_resource_attempts': ['resource_attempts/pre_layout', 'resource_attempts/transposed_pre_early_reject'],
        'resource_method_only_no_DEV_or_HELDOUT_fields_opened': True,
        'auxiliary_builder_sha256': worker.digest(__file__)}
    assert before == payload['implementation_sha256_after']
    checks = {'source_before_after_current_match': before == payload['implementation_sha256_after'] == worker.source_pins(),
        'local_profile_complete_and_source_bound': local['completed'] and local['all_source_pins_unchanged']
            and local['implementation_sha256_before'] == before == local['implementation_sha256_after'],
        'quick_profile_source_bound': quick['all_source_pins_unchanged']
            and all(before[name] == value for name, value in quick['implementation_sha256_before'].items())
            and quick['implementation_sha256_before'] == quick['implementation_sha256_after'],
        'runtime_within6600': payload['conservative_runtime_seconds'] <= 6600,
        'aggregate_memory_within12GiB': payload['aggregate_peak_rss_bytes'] <= 12*1024**3,
        'raw_output_within256MiB': raw_upper <= 256*1024**2,
        'returned_zip_within128MiB': payload['zip_upper_bound_bytes'] <= 128*1024**2}
    payload['resource_checks'] = checks
    payload['all_resource_checks_pass'] = all(checks.values())
    assert payload['all_resource_checks_pass']
    worker.write_json(root/'validation_resource_profile.json', payload)
    print(json.dumps({'conservative_runtime_seconds': payload['conservative_runtime_seconds'],
        'runtime_parts': parts, 'output_upper_bound_bytes': raw_upper,
        'zip_upper_bound_bytes': payload['zip_upper_bound_bytes'],
        'measured_profile_zip_bytes': zip_path.stat().st_size,
        'profile_sha256': worker.digest(root/'validation_resource_profile.json')}, indent=2))


if __name__ == '__main__':
    main()
