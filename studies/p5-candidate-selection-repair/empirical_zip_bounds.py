"""Source-identical diagnostic packet sizes and high-entropy format ZIP proof."""
from pathlib import Path
import io
import json
import zlib
import numpy as np
import controller
import worker
from io_shape_bounds import block, episode_bytes


def entropy(value, rng):
    if isinstance(value, dict):
        return {k: entropy(v, rng) for k, v in value.items()}
    if isinstance(value, (list, tuple, np.ndarray)):
        return [entropy(v, rng) for v in value]
    if isinstance(value, (float, np.floating)):
        return float(rng.uniform(-1., 1.)*1e-123)
    if isinstance(value, str) and len(value) == 64 and set(value) <= set('0123456789abcdef'):
        return rng.bytes(32).hex()
    return value


def zipped_json(value, rng):
    raw = (json.dumps(entropy(controller.plain(value), rng), separators=(',', ':'), allow_nan=False)+'\n').encode()
    return len(zlib.compress(raw, 6))+512


def npz_bytes(arrays):
    buffer = io.BytesIO(); np.savez_compressed(buffer, **arrays)
    return len(buffer.getvalue())+512


def audit_zip(k, h, rng):
    hashes = {key: np.array(rng.bytes(32).hex()) for key in ['conditional_worlds_sha256', 'full_paths_sha256', 'full_terminal_returns_sha256', 'full_worlds_sha256']}
    return npz_bytes({'witness_paths': rng.integers(0, 702, (k, 2, h), dtype=np.uint16),
        'witness_terminal_utility': rng.uniform(-100., 100., (k, 2)), 'candidates': np.arange(k),
        'world_ids': np.array([0, 32]), 'conditional_worlds': rng.uniform(-100., 100., (2, 1404)),
        'audit_scope': np.array('two_predeclared_world_rows_only')} | hashes)


def estimate(libraries, diagnostic_output):
    if libraries != 32:
        raise ValueError('Only the prospectively registered32-library IO cohort is eligible.')
    output = Path(diagnostic_output).resolve(); summary_path = output/'diagnostic_summary.json'
    if not summary_path.is_file():
        raise FileNotFoundError('Collected diagnostic required, no placeholder admission.')
    summary = json.loads(summary_path.read_text()); pins = worker.source_pins()
    if (not summary['completed'] or not summary['all_fixed_looks_completed'] or summary['implementation_sha256_before'] != pins
            or summary['implementation_sha256_after'] != pins or summary['production_policy_frozen_before_diagnostic'] != controller.PRODUCTION_POLICY):
        raise ValueError('Diagnostic incomplete or not source-identical.')
    coupled = {}
    for model in ['composition', 'near']:
        for kind in ['tables', 'audit-coarse-0', 'audit-fine-0', 'audit-fine-31']:
            path = output/f'H14-{model}-{kind}.npz'
            coupled[path.name] = {'sha256': worker.digest(path), 'bytes': path.stat().st_size}
    table = int(np.ceil(1.25*max(coupled[f'H14-{m}-tables.npz']['bytes'] for m in ['composition', 'near'])))+512
    coarse = int(np.ceil(1.25*max(coupled[f'H14-{m}-audit-coarse-0.npz']['bytes'] for m in ['composition', 'near'])))+512
    rng = np.random.Generator(np.random.PCG64(9026120715))
    forecast = npz_bytes({k: rng.uniform(-100., 100., (14, 702)) for k in ['mean', 'variance', 'ei']} |
        {'eligible': rng.integers(0, 2, (14, 702), dtype=np.uint8).astype(bool)})
    episodes = {}
    for planning in [False, True]:
        history, rows = episode_bytes(planning, packets=True)
        hist = zipped_json(history, rng)
        raw_rows = '\n'.join(json.dumps(entropy(controller.plain(row), rng), sort_keys=True) for row in rows).encode()
        commits = len(zlib.compress(raw_rows, 6))+512
        audits = sum(coarse+2*audit_zip(7, h, rng) for h in [14, 8, 2]) if planning else 0
        tables = 13*table if planning else 0
        episodes[str(planning)] = {'history_zip': hist, 'commitment_zip': commits, 'forecast_npz': forecast,
            'audit_npz': audits, 'policy_table_npz': tables, 'record_trajectory_reserve': 16384,
            'total': hist+commits+forecast+audits+tables+16384}
    validation_metadata = zipped_json({'blocks': [block(2, 1) for _ in range(1024)]}, rng)*4*10
    nominations = 10*(zipped_json({'blocks': [block(696, 0) for _ in range(8)]}, rng)+
        zipped_json({'blocks': [block(32, 0) for _ in range(64)]}, rng)+table+32768)
    audits = sum(2*audit_zip(696, h, rng)+2*audit_zip(32, h, rng)+coarse+
        2*audit_zip(7, h, rng)+4*audit_zip(2, h, rng) for h in [14]*4+[8]*4+[2]*2)
    prefix_commit = zipped_json({'planning': {'coarse_blocks': [block(1, 0)], 'fine_blocks': [block(1, 0)]*32}, 'production_policy': controller.PRODUCTION_POLICY}, rng)
    prefixes = 2*6*(prefix_commit+table+coarse+2*audit_zip(7, 14, rng))
    components = {'all_fake_and_profile_episodes': 2*(libraries+1)*(episodes['True']['total']+episodes['False']['total']),
        'validation_block_metadata': validation_metadata, 'nomination_metadata_and_production_tables': nominations,
        'validation_audits': audits, 'rollout_history_prefixes': prefixes,
        'loss_tapes_no_compression_credit': 10*131072*8,
        'two_fixed_prior_archives_25percent_cushion': 2*5424146*1.25,
        'field_archives_no_compression_credit': (libraries+1+3)*65536,
        'remaining_summaries_aliases_manifests_log_reserve': 8*1024**2}
    total = sum(components.values())
    return {'fixture_seed': 9026120715, 'libraries': libraries, 'diagnostic_summary_sha256': worker.digest(summary_path),
        'source_identical_coupled_packets': coupled, 'coupled_table_upper_bytes': table, 'coupled_coarse_witness_upper_bytes': coarse,
        'coupled_packet_padding_factor': 1.25, 'randomized_hashes_and_full_precision_mantissas': True,
        'high_entropy_finite_binary_arrays': True, 'episode_samples': episodes, 'components': components,
        'empirical_sum_bytes': total, 'padded_zip_upper_bytes': int(np.ceil(1.10*total)), 'empirical_padding_factor': 1.10,
        'padding_interpretation': 'Empirical cushion on source-identical coupled NPZ size samples and randomized high-entropy format fixtures, not a formal compression guarantee; actual wrapper hardcap remains mandatory.',
        'source_of_prior_size': 'Unchanged-law E64 known_priors measured5424146B; two archives plus25percent'}


if __name__ == '__main__':
    from argparse import ArgumentParser
    parser = ArgumentParser(); parser.add_argument('--diagnostic-output', required=True)
    args = parser.parse_args()
    print(json.dumps(estimate(32, args.diagnostic_output), indent=2))
