"""Explicit evidence-bound quota admission for the policy-planning scratch-worker study."""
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
    if (profile['profile'] != 'p5_policy_planning_scratch_trace_v1'
            or profile['minimum_free_mib'] != 128
            or profile['maximum_fabricated_output_mib'] != 64):
        raise ValueError('Unreviewed policy-planning scratch-worker storage profile.')
    if (evidence['implementation_sha256'] != config['implementation_sha256']
            or evidence['settings'] != config['settings']):
        raise ValueError('Resource source/settings evidence differs from frozen configuration.')
    before = evidence['implementation_sha256_before']
    after = evidence['implementation_sha256_after']
    if before != after or before != config['implementation_sha256']:
        raise ValueError('Scientific sources changed during the full resource rehearsal.')
    for name,expected in config['implementation_sha256'].items():
        if sha256((root/name).read_bytes()).hexdigest() != expected:
            raise ValueError('Resource-sized scientific source changed: '+name)
    shape = {key:config[key] for key in ['pool_size','library_count','starts']}
    if evidence['chosen_shape'] != shape:
        raise ValueError('Resource cohort differs from frozen study.')
    rows = [row for row in evidence['measurements'] if all(row[key] == value for key,value in shape.items())]
    if len(rows) != 1:
        raise ValueError('Exactly one resolved full-cohort rehearsal is required.')
    row = rows[0]
    if (not row['all_structural_checks_pass'] or row['completed_episodes'] != config['expected_episodes']
            or not 0 < row['output_bytes'] <= 64*MIB
            or not 0 < row['result_zip_bytes'] <= 64*MIB
            or row['stage_plus_result_bytes'] != row['output_bytes']+row['result_zip_bytes']
            or row['stage_plus_result_bytes'] > 128*MIB):
        raise ValueError('Complete stage/returned-ZIP evidence exceeds storage profile.')
    allowances = ['stage_output_and_result_archive_allowance_mib','copied_source_input_allowance_mib',
                  'uploaded_and_extracted_code_allowance_mib','logs_and_metadata_allowance_mib','additional_reserve_mib']
    if (sum(profile[key] for key in allowances) != 128
            or profile.get('minimum_compute_scratch_free_mib') != 1024
            or profile.get('raw_outputs_in_private_compute_scratch') is not True):
        raise ValueError('Storage allowances do not reconcile.')
    inputs = json.loads((root/'remote_input_verification.json').read_text())
    if config['inputs_sha256'] != {} or inputs.get('all_pins_match') is not True or inputs['inputs'] != {}:
        raise ValueError('This no-external-input storage profile cannot admit copied numerical sources.')
    bundle = root.parent/'input.zip'
    if bundle.exists() and bundle.stat().st_size > 8*MIB:
        raise ValueError('Compressed code bundle exceeds 8MiB allowance.')
    if sum(path.stat().st_size for path in root.rglob('*') if path.is_file()) > 8*MIB:
        raise ValueError('Extracted code/configuration exceeds 8MiB allowance.')
    return profile,row


def evaluate_headroom(report, minimum_free_mib):
    free_mib = (report['hard_limit_kib']-report['used_kib'])/1024
    if minimum_free_mib != 128 or free_mib < 128:
        raise ValueError(f'Insufficient policy-planning scratch-worker headroom: {free_mib:.1f}MiB available;128 required.')
    return free_mib


def require_headroom(target,evidence_root):
    profile,row = validate_evidence(evidence_root)
    sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'p5-spectral-replication'))
    from quota_preflight import read_quota
    inherited = read_quota(target,minimum_free_mib=384,allow_small_archive=True)
    free_mib = evaluate_headroom(inherited,profile['minimum_free_mib'])
    return {'profile':profile['profile'],'minimum_free_mib':128,'free_mib':free_mib,
            'headroom_passes':True,'generic_384mib_guard_passes':inherited['headroom_passes'],
            'fabricated_output_bytes':row['output_bytes'],'fabricated_result_zip_bytes':row['result_zip_bytes'],
            'fabricated_stage_plus_result_bytes':row['stage_plus_result_bytes'],
            'resource_evidence_sha256':sha256((Path(evidence_root)/'resource_fixture_result.json').read_bytes()).hexdigest(),
            'historical_files_deleted_or_moved':False,'quota_observation':inherited}
