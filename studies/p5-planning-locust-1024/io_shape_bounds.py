"""Literal serialized-shape accounting, never a scientific data generator."""
import json

import numpy as np

import controller
import rollout


MIB = 1024**2
V = -1.2345678901234567e-123  # 24-character finite representation, not a simulated observation.
H = 'f'*64
MAX_SEED = 2**64-1


def size(value, compact=True):
    args = {'separators': (',', ':')} if compact else {}
    return len(json.dumps(controller.plain(value), allow_nan=False, **args).encode())+1


def block(candidates, comparisons):
    record = rollout.block_payload((4095, 32, 123, np.arange(candidates), 14,
        tuple((0, min(i+1, candidates-1)) for i in range(comparisons)), False),
        np.zeros((64, 1404)), {'paths': np.zeros((candidates, 64, 14), dtype=np.uint16),
                              'terminal_utility': np.zeros((candidates, 64))})
    record.pop('losses'); record['seed'] = MAX_SEED
    record['moments'] = {'count': 32, 'mean': [V]*candidates, 'm2': [-V]*candidates}
    if comparisons:
        record['loss_moments'] = {'count': 32, 'mean': [V]*comparisons, 'm2': [-V]*comparisons}
    return record


def audit_bytes(k, horizon, dimension=1404):
    return (k*64*horizon*2 + k*64*8 + k*8 + 2*dimension*8 + 16+256 +8192)


def episode_bytes(planning, packets=False):
    receipt = {'candidate': 701, 'region': 1, 'source_fields_sha256': H,
               'y_value_sha256': H, 's_value_sha256': H}
    event = {'experiment_index': 20, 'candidate': 701, 'phase': 'full_remaining_horizon_EI_base_rollout',
        'observed_y': V, 'observed_s': V, 'characterization_observed': True, 'observation_receipt': receipt,
        'decision_sha256': H, 'state_before_sha256': H, 'state_after_sha256': H, 'confirmed_best_observed': V}
    plan = {'criterion': 'full_remaining_horizon_EI_base_rollout', 'ei_candidate': 701,
        'first_action_shortlist': list(range(678, 702)), 'fantasies': 1024, 'stream_seed': MAX_SEED,
        'mean_terminal_utility': [V]*24, 'return_semantics': 'RB_final_expected_confirmed_best',
        'moments': {'count': 512, 'mean': [V]*24, 'm2': [-V]*24}, 'pairs_per_block': 32,
        'blocks': [block(24, 0)]*16, 'exact_argmax_tie_count': 24}
    base = {'step': 13, 'next_experiment_index': 20, 'candidate': 701, 'state_before_sha256': H,
        'vectors_sha256': H, 'selected_ei': V, 'incumbent': V, 'paired': True,
        'candidate_characterization_available_before_choice': False}
    rows = []
    for count in range(14):
        row = base | {'planning': plan if planning and count < 13 else {'criterion': 'exact_terminal_EI'}}
        if planning and count < 13:
            row['planning_audit'] = [{'block_id': 0, 'path': 'x'*200, 'sha256': H}]
        rows.append(row)
    jsonl = sum(size(row, compact=False) for row in rows)
    history = {'arm': 'joint_near_rollout', 'events': [event]*20,
        'decisions': [row | {'decision_sha256': H} for row in rows], 'property_count': 20,
        'characterization_count': 20, 'observed_candidates': [701]*20, 'final_mean': [V]*702,
        'final_posterior_recommendation': 701, 'terminal_best_observed': V,
        'stop_reason': 'exactly20_counted_experiments', 'candidate_characterization_available_before_choice': False}
    history['decisions'] = [{key: decision[key] for key in ['step', 'next_experiment_index', 'candidate',
        'state_before_sha256', 'vectors_sha256', 'decision_sha256']} | {'evidence_line_1based': i+1}
        for i, decision in enumerate(history['decisions'])]
    history['decision_payload_storage'] = {'format': 'canonical_prequery_jsonl_v1', 'path': 'prequery_decisions.jsonl',
        'sha256': H, 'line_count': 14, 'line_indexing': '1-based',
        'line_digest': 'SHA256 UTF8 complete line excluding newline'}
    if packets:
        return history, rows
    forecast_npz = 3*14*702*8+14*702+8192
    audits = sum(audit_bytes(24, h) for h in [14, 8, 2]) if planning else 0
    return {'history_json': size(history), 'commitments_jsonl': jsonl, 'forecasts_npz_upper': forecast_npz,
        'audit_npz_upper': audits, 'records_trajectory_misc_upper': 16384,
        'total': size(history)+jsonl+forecast_npz+audits+16384}


def combined_bounds(libraries):
    rollout_ep = episode_bytes(True); ei_ep = episode_bytes(False)
    # Eight timing copies retain only equal-byte canonical numerical files; all unique
    # elapsed summaries and the one-hop logical-alias map fit the4MiB reserve.
    profile = 2*rollout_ep['total']+2*ei_ep['total']+65536+4*MIB
    fake = 2*libraries*(rollout_ep['total']+ei_ep['total'])+libraries*65536+8*MIB+8*MIB
    numerical = (10*4096*(size(block(2, 1))+1)+10*131072*8+
        10*(8*(size(block(696, 0))+1)+64*(size(block(17, 0))+1)+16*(size(block(24, 0))+1))+
        sum(2*audit_bytes(696, h)+2*audit_bytes(17, h)+2*audit_bytes(24, h)+4*audit_bytes(2, h)
            for h in [14]*4+[8]*4+[2]*2)+
        2*6*(size({'planning': {'blocks': [block(24, 0)]*16}})+audit_bytes(24, 14))+
        8*MIB+8*MIB)
    raw = profile+fake+numerical+8*MIB
    return {'libraries': libraries, 'rollout_episode_literal_bound': rollout_ep,
        'EI_episode_literal_bound': ei_ep, 'target_profile_unique_raw_upper': profile,
        'full_fake_unique_raw_upper': fake, 'ten_context_unique_raw_upper': numerical,
        'outer_manifest_log_reserve': 8*MIB, 'combined_raw_output_upper': raw}


if __name__ == '__main__':
    print(json.dumps({str(n): combined_bounds(n) for n in [32, 64]}, indent=2))
