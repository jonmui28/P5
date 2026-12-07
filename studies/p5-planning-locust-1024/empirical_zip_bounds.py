"""High-entropy format fixtures only: no GP fields, fitting or BO cases."""
import io
import json
import zlib

import numpy as np

import controller
from io_shape_bounds import audit_bytes, block, episode_bytes


def entropy(value, rng):
    if isinstance(value, dict):
        return {key: entropy(item, rng) for key, item in value.items()}
    if isinstance(value, (list, tuple, np.ndarray)):
        return [entropy(item, rng) for item in value]
    if isinstance(value, (float, np.floating)):
        return float(rng.uniform(-1., 1.)*1e-123)
    if isinstance(value, str) and len(value) == 64 and set(value) <= set('0123456789abcdef'):
        return rng.bytes(32).hex()
    return value


def zipped_json(value, rng, compact=True):
    args = {'separators': (',', ':')} if compact else {'sort_keys': True}
    raw = (json.dumps(entropy(controller.plain(value), rng), allow_nan=False, **args)+'\n').encode()
    return len(zlib.compress(raw, 6))+256


def npz_bytes(arrays):
    buffer = io.BytesIO(); np.savez_compressed(buffer, **arrays)
    return len(buffer.getvalue())+256


def audit_zip(k, horizon, rng):
    return npz_bytes({'paths': rng.integers(0, 702, (k, 64, horizon), dtype=np.uint16),
        'terminal_utility': rng.uniform(-100., 100., (k, 64)), 'candidates': np.arange(k),
        'world_ids': np.array([0, 32]), 'conditional_worlds': rng.uniform(-100., 100., (2, 1404)),
        'conditional_worlds_sha256': np.array(rng.bytes(32).hex())})


def estimate(libraries):
    rng = np.random.Generator(np.random.PCG64(9026120615))
    forecast = npz_bytes({key: rng.uniform(-100., 100., (14, 702)) for key in ['mean', 'variance', 'ei']}|
        {'eligible': rng.integers(0, 2, (14, 702), dtype=np.uint8).astype(bool)})
    per_episode = {}
    for planning in [False, True]:
        history, rows = episode_bytes(planning, packets=True)
        hist = zipped_json(history, rng)
        # JSONL uses a distinct entropy-realization to avoid cross-file compression assumptions.
        raw_rows = '\n'.join(json.dumps(entropy(controller.plain(row), rng), sort_keys=True) for row in rows).encode()
        commits = len(zlib.compress(raw_rows, 6))+256
        audits = sum(audit_zip(24, h, rng) for h in [14, 8, 2]) if planning else 0
        per_episode[str(planning)] = {'history_zip': hist, 'commitment_zip': commits, 'forecast_npz': forecast,
            'audit_npz': audits, 'record_trajectory_reserve': 16384,
            'total': hist+commits+forecast+audits+16384}
    # A1024-record sample is larger than DEFLATE's window and varies ALL hashes/mantissas.
    validation_metadata = zipped_json({'blocks': [block(2, 1) for _ in range(1024)]}, rng)*4*10
    nominations = 10*(zipped_json({'blocks': [block(696, 0) for _ in range(8)]}, rng)+
        zipped_json({'blocks': [block(17, 0) for _ in range(64)]}, rng)+
        zipped_json({'blocks': [block(24, 0) for _ in range(16)]}, rng))
    audits = sum(2*audit_zip(696, h, rng)+2*audit_zip(17, h, rng)+2*audit_zip(24, h, rng)+4*audit_zip(2, h, rng)
        for h in [14]*4+[8]*4+[2]*2)
    history_prefix = 2*6*(zipped_json({'planning': {'blocks': [block(24, 0)]*16}}, rng)+audit_zip(24, 14, rng))
    loss_tapes = 10*131072*8  # Deliberately no compression credit.
    # Each fixed same-physics prior archive measured5,424,146B;25%buffer andtwoarchives.
    priors = 2*5424146*1.25
    fields = (libraries+1+3)*65536
    trajectory = 2*(libraries+1)*(per_episode['True']['total']+per_episode['False']['total'])
    misc = 4*1024**2
    components = {'all_fake_and_profile_episodes': trajectory, 'validation_block_metadata': validation_metadata,
        'nomination_metadata': nominations, 'validation_audits': audits, 'rollout_history_prefixes': history_prefix,
        'loss_tapes_no_compression_credit': loss_tapes, 'two_fixed_prior_archives': priors,
        'field_archives_no_compression_credit': fields, 'remaining_summary_manifest_log_reserve': misc}
    return {'fixture_seed': 9026120615, 'randomized_hashes_and_full_precision_mantissas': True,
        'high_entropy_finite_binary_arrays': True, 'episode_samples': per_episode,
        'components': components, 'empirical_sum_bytes': sum(components.values()),
        'padded_zip_upper_bytes': int(np.ceil(1.10*sum(components.values()))),
        'empirical_padding_factor': 1.10,
        'padding_interpretation': 'Empirical cushion on randomized high-entropy format fixtures; actual wrapper hardcap remains mandatory, not a formal compression guarantee',
        'source_of_prior_size': 'E63 known_priors.npz actualsize; unchanged deterministic kernel arrays'}


if __name__ == '__main__':
    print(json.dumps(estimate(32), indent=2))
