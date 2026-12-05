"""Explicit prospective storage admission for this controlled-information study only."""
from hashlib import sha256
import json
from pathlib import Path
import sys

MIB = 1024**2


def validate_evidence(root):
    root = Path(root)
    profile = json.loads((root/'STORAGE_PROFILE.json').read_text())
    config = json.loads((root/'config.json').read_text())
    evidence = json.loads((root/'resource_fixture_result.json').read_text())
    if (profile['profile'] != 'p5_structural_information_conditions_bounded_trace_v1'
            or profile['minimum_free_mib'] != 256
            or profile['maximum_fabricated_output_mib'] != 80):
        raise ValueError('Unreviewed study storage profile.')
    if (evidence['implementation_sha256'] != config['implementation_sha256']
            or evidence['settings'] != config['settings']):
        raise ValueError('Resource evidence source pins or numerical settings differ from configuration.')
    for name, expected in config['implementation_sha256'].items():
        if sha256((root/name).read_bytes()).hexdigest() != expected:
            raise ValueError('Resource-sized implementation differs: ' + name)
    if evidence['chosen_shape'] != {'pool_size': config['pool_size'], 'starts': config['starts'],
                                    'library_count': config['library_count']}:
        raise ValueError('Resource workload differs from frozen cohort.')
    matching = [row for row in evidence['measurements']
                if row['pool_size'] == config['pool_size'] and row['starts'] == config['starts']
                and row['library_count'] == config['library_count']]
    if (len(matching) != 1 or not matching[0]['all_structural_checks_pass']
            or matching[0]['completed_episodes'] != config['expected_episodes']
            or not 0 < matching[0]['output_bytes'] <= 80*MIB):
        raise ValueError('Complete fabricated output evidence exceeds storage profile.')
    allowance_keys = ['stage_output_and_result_archive_allowance_mib',
                      'copied_source_input_allowance_mib',
                      'uploaded_and_extracted_code_allowance_mib',
                      'logs_and_metadata_allowance_mib', 'additional_reserve_mib']
    if sum(profile[key] for key in allowance_keys) != 256:
        raise ValueError('Storage planning allowances do not reconcile.')
    inputs = json.loads((root/'remote_input_verification.json').read_text())
    if (inputs.get('all_pins_match') is not True
            or set(inputs['inputs']) != set(config['inputs_sha256'])
            or any(row['sha256'] != config['inputs_sha256'][name]
                   for name, row in inputs['inputs'].items())
            or sum(row['bytes'] for row in inputs['inputs'].values()) > 16*MIB):
        raise ValueError('Verified copied inputs exceed the registered source allowance or differ.')
    if (root.parent/'input.zip').exists() and (root.parent/'input.zip').stat().st_size > 8*MIB:
        raise ValueError('Code bundle exceeds uploaded/extracted code allowance.')
    if sum(path.stat().st_size for path in root.rglob('*') if path.is_file()) > 8*MIB:
        raise ValueError('Uncompressed frozen code/configuration exceeds extraction allowance.')
    return profile, matching[0]


def evaluate_headroom(report, minimum_free_mib):
    free_mib = (report['hard_limit_kib']-report['used_kib'])/1024
    if minimum_free_mib != 256 or free_mib < minimum_free_mib:
        raise ValueError(f'Insufficient study-specific home quota: {free_mib:.1f} MiB available; 256 required.')
    return free_mib


def require_headroom(target, evidence_root):
    profile, measurement = validate_evidence(evidence_root)
    # Reuse the established strict per-user quota parser, retaining its original
    # generic 384 MiB verdict separately. Do not mutate its historical defaults.
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'p5-spectral-replication'))
    from quota_preflight import read_quota
    inherited = read_quota(target, minimum_free_mib=384, allow_small_archive=True)
    free_mib = evaluate_headroom(inherited, profile['minimum_free_mib'])
    return {'profile': profile['profile'], 'minimum_free_mib': 256,
            'free_mib': free_mib, 'headroom_passes': True,
            'generic_384mib_guard_passes': inherited['headroom_passes'],
            'fabricated_output_bytes': measurement['output_bytes'],
            'resource_evidence_sha256': sha256((Path(evidence_root)/'resource_fixture_result.json').read_bytes()).hexdigest(),
            'historical_files_deleted_or_moved': False, 'quota_observation': inherited}
