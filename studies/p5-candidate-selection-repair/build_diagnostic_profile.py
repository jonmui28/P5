"""Saved-evidence diagnostic admission; no scientific draw or model fit."""
from pathlib import Path
import json

import worker
import controller
from io_shape_bounds import audit_bytes, block, coarse_witness_bytes, policy_table_bytes, size, combined_bounds


def main():
    root = Path(__file__).resolve().parent
    before = worker.source_pins()
    historical = root.parent/'p5-planning-locust-1024/validation_result/output/execution_environment.json'
    envelope = json.loads(historical.read_text())
    # Twice a complete prior target validation allocation (including its 32-episode
    # profile and five completed screens), plus 500s for the two single-process H14
    # repaired-policy probes and 200s setup/serialization reserve. This is a
    # conservative empirical projection, not a hard runtime theorem; global 2400s
    # process-group termination and actual memory/output caps remain mandatory.
    arithmetic = {'two_historical_complete_stage_envelopes': 2*envelope['elapsed_seconds'],
        'two_single_process_repaired_H14_probes_reserve': 500., 'setup_serialization_reserve': 200.}
    runtime = sum(arithmetic.values())
    nomination = 256*(size(block(24, 0))+1)+2*audit_bytes(24, 8)
    validation = 4096*(size(block(3, 3))+1)+4*audit_bytes(3, 8)+3*131072*8
    micros = 2*(policy_table_bytes()+coarse_witness_bytes(14)+2*audit_bytes(7, 14)+65536)
    raw = nomination+validation+micros+8*1024**2
    # ZIP is bounded by uncompressed payload plus central/local records here;
    # unlike the large future stage, this small diagnostic needs no entropy guess.
    zip_upper = raw+1024**2
    future = {str(n): combined_bounds(n) for n in [32, 64]}
    inventory = {
        'diagnostic': {'completed_output_files': 24, 'nomination_blocks': 256,
            'validation_blocks': 4096, 'validation_pair_loss_shape': [3, 131072],
            'nomination_audit_files': 2, 'validation_audit_files': 4,
            'H14_models': 2, 'H14_planner_workers': 1, 'H14_BLAS_threads': 1,
            'H14_tables_per_model': 1, 'H14_witnesses_per_model': 3,
            'nomination_raw_upper_bytes': nomination, 'validation_raw_upper_bytes': validation,
            'H14_raw_upper_bytes': micros, 'wrapper_metadata_log_reserve_bytes': 8*1024**2},
        'future_encoding_is_frozen_not_yet_admitted': True,
        'future_stage': {'full_fake_global_files': 10, 'field_npz_files': 32,
            'episodes': 128, 'base_files_per_episode': 6, 'rollout_episodes': 64,
            'policy_tables_per_rollout': 13, 'witness_npz_per_rollout': 9,
            'full_fake_files_before_wrapper': 2218,
            'timing_profile_logical_files': 514, 'timing_copies_per_arm': 8,
            'numerical_contexts': 10, 'files_per_context_max': 20,
            'validation_blocks_per_context_max': 4096,
            'reference_broad_candidates_max': 696, 'reference_broad_blocks': 8,
            'reference_fine_candidates_max': 32, 'reference_fine_blocks': 64,
            'validation_pair_losses_per_context': 131072,
            'heldout_rollout_prefix_trees': 2, 'files_per_prefix_tree': 31,
            'production_score_tables': 'lossless NPZ; all eleven arrays each nonterminal planning decision',
            'reference_diagnostic_blocks': 'compact JSON full aggregate and per-block moments',
            'coarse_pair_mean_retention': 'all32 pairs x all candidates at counts6/12/18 only',
            'raw_world_replay': 'two fixed rows [0,32] per retained witness; full producing-host hashes retained',
            'raw_literal_bounds_by_library_count': future,
            'ZIP_admission': 'PENDING source-identical diagnostic H14 coupled table/witness byte evidence plus conservative padding; fail closed if raw256MiB orZIP128MiB admission fails',
            'temporary_inner_ZIP': 'created outside combined output, hash/size retained and temporary file removed before outer archive',
            'canonical_decisions': 'single prequery JSONL with lossless line/hash history refs',
            'profile_aliases': 'one-hop exact-byte aliases; all eight timing receipts retained'},
    }
    payload = {'schema_version': 'p5_candidate_selection_repair_diagnostic_resource_v1',
        'phase': 'diagnostic', 'production_policy': controller.PRODUCTION_POLICY,
        'implementation_sha256': before, 'implementation_sha256_before': before,
        'implementation_sha256_after': worker.source_pins(), 'settings': worker.SETTINGS,
        'new_scientific_fields_generated': 0, 'new_GP_fields_generated': 0,
        'conservative_runtime_seconds': runtime, 'budget_arithmetic_seconds': arithmetic,
        'historical_resource_basis': {'path': str(historical), 'sha256': worker.digest(historical),
            'elapsed_seconds': envelope['elapsed_seconds'],
            'aggregate_peak_rss_bytes': envelope['aggregate_peak_rss_bytes'],
            'interpretation': 'Historical target8CPU full validation envelope, not a new measured E65 timing'},
        'aggregate_peak_rss_bytes': 8*1024**3,
        'memory_basis': 'Same1404dimensional conditional model; eight BLAS1 workers, max256world bundles; validation pair tapes only, never262144-world bank; twice historical2637828096B plus parent/headroom',
        'output_upper_bound_bytes': raw, 'zip_upper_bound_bytes': zip_upper,
        'literal_output_inventory': inventory,
        'literal_shape_auxiliary_sha256': worker.digest(root/'io_shape_bounds.py'),
        'builder_sha256': worker.digest(__file__),
        'future_stage_resource_authorized_by_this_proof': False,
        'diagnostic_outcome_gate': 'Complete/structurally valid only; no favorable sign required',
    }
    checks = {'source8_equal_before_after_current': before == payload['implementation_sha256_after'] == worker.source_pins(),
        'runtime_within2100': runtime <= 2100, 'RSS_within12GiB': payload['aggregate_peak_rss_bytes'] <= 12*1024**3,
        'raw_within256MiB': raw <= 256*1024**2, 'ZIP_within128MiB': zip_upper <= 128*1024**2,
        'no_new_scientific_fields': payload['new_scientific_fields_generated'] == 0}
    payload.update(resource_checks=checks, all_resource_checks_pass=all(checks.values()))
    if not payload['all_resource_checks_pass']:
        raise ValueError(checks)
    worker.write_json(root/'diagnostic_resource_profile.json', payload)
    print(json.dumps({'resource_sha256': worker.digest(root/'diagnostic_resource_profile.json'),
        'conservative_runtime_seconds': runtime, 'raw_upper': raw, 'ZIP_upper': zip_upper,
        'future_L32_literal_raw': future['32']['combined_raw_output_upper'], 'checks': checks}, indent=2))


if __name__ == '__main__':
    main()
