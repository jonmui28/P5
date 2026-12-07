"""Source-bound scratch storage admission; existing historical guards unchanged."""
from hashlib import sha256
import json
from pathlib import Path
import sys

MIB=1024**2

def digest(path):return sha256(Path(path).read_bytes()).hexdigest()

def validate_evidence(root,phase,code_only=True):
    root=Path(root)
    multipart=phase!='diagnostic'
    profile=json.loads((root/('STORAGE_PROFILE_MULTIPART.json' if multipart else 'STORAGE_PROFILE.json')).read_text())
    required_floor=384 if multipart else 256;zip_cap=256 if multipart else 128
    if (profile['profile']!=('p5_repair_e65_bounded_parts_256' if multipart else 'p5_repair_e65_private_scratch_256')
            or profile['minimum_home_free_mib']!=required_floor or profile['maximum_raw_output_mib']!=256
            or profile['maximum_returned_zip_mib']!=zip_cap
            or profile['minimum_private_compute_scratch_free_mib']!=4096
            or profile.get('max_science_libraries_by_io')!=32
            or sum(profile[key] for key in ['maximum_returned_zip_mib','maximum_uploaded_code_mib',
                'maximum_extracted_code_mib','logs_and_metadata_allowance_mib','reserve_mib'])!=required_floor):
        raise ValueError('Unreviewed scratch storage profile.')
    if multipart and (profile.get('maximum_part_zip_mib')!=128 or profile.get('maximum_zip_parts')!=5
            or profile.get('maximum_logical_group_mib')!=64 or profile.get('archive_format')!='p5_bounded_result_parts_v1'):
        raise ValueError('Unreviewed multipart archive profile.')
    config=json.loads((root/(phase+'_config.json')).read_text())
    name={'diagnostic':'diagnostic_resource_profile.json','validation':'validation_resource_profile_multipart.json','science':'resource_fixture_result.json'}[phase]
    evidence=json.loads((root/name).read_text())
    pins=config['implementation_sha256']
    if (evidence['implementation_sha256_before']!=pins or evidence['implementation_sha256_after']!=pins
            or evidence['settings']!=config['settings']):
        raise ValueError('Resource source/settings evidence differs.')
    for source,expected in pins.items():
        if digest(root/source)!=expected:raise ValueError('Resource-sized source changed: '+source)
    if (not 0<evidence['aggregate_peak_rss_bytes']<=12*1024**3
            or not 0<evidence['output_upper_bound_bytes']<=256*MIB
            or not 0<evidence['zip_upper_bound_bytes']<=zip_cap*MIB
            or evidence['all_resource_checks_pass'] is not True):
        raise ValueError('Reviewed memory/output resource bounds not met.')
    if phase=='diagnostic':
        if not 0<evidence['conservative_runtime_seconds']<=2100:
            raise ValueError('Diagnostic work projection exceeds prospective 2100-second allowance.')
        if evidence.get('new_scientific_fields_generated')!=0:
            raise ValueError('Diagnostic must use saved acquired labels only.')
    elif phase=='validation':
        if (evidence.get('archive_format')!='p5_bounded_result_parts_v1' or evidence.get('maximum_part_zip_bytes')!=128*MIB
                or evidence.get('max_aggregate_zip_bytes')!=256*MIB or evidence.get('maximum_parts')!=5
                or evidence.get('logical_group_bytes')!=64*MIB):raise ValueError('Wrong multipart admission bounds.')
        if not 0<evidence['conservative_runtime_seconds']<=12000:raise ValueError('Validation resource projection exceeds budget.')
        if (evidence.get('resource_admission_mode')!='target_only_all_pool_coarse_refine'
                or evidence.get('fixed_production_fantasies')!=2048
                or evidence.get('max_science_libraries_by_io')!=32):
            raise ValueError('Fixed-fidelity target-only resource admission required.')
        if evidence.get('diagnostic_summary_sha256')!=digest(root/'diagnostic_summary.json'):
            raise ValueError('Validation bootstrap does not bind the saved target microbenchmark.')
    elif phase=='science':
        if (not evidence['complete_full_cohort_rehearsal'] or not 0<evidence['elapsed_seconds']<=6600
                or evidence['library_count']!=config['library_count'] or evidence['library_count']!=32
                or evidence['completed_episodes']!=config['expected_episodes']
                or evidence['fantasies']!=config['stage_binding']['chosen_fantasies'] or evidence['fantasies']!=2048):
            raise ValueError('Scientific full-cohort rehearsal differs or exceeds bounds.')
    else:raise ValueError('Unknown phase.')
    if code_only and sum(path.stat().st_size for path in root.rglob('*') if path.is_file())>8*MIB:
        # This function runs on the frozen code-only root, not the local evidence directory.
        raise ValueError('Extracted frozen code exceeds8MiB allowance.')
    return profile,evidence

def evaluate_headroom(report,minimum_free_mib=256):
    free=(report['hard_limit_kib']-report['used_kib'])/1024
    if free<minimum_free_mib:raise ValueError(f'Locust HOME has{free:.1f}MiB free;{minimum_free_mib}MiB required.')
    return free

def require_headroom(target,evidence_root,phase):
    profile,evidence=validate_evidence(evidence_root,phase)
    sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'p5-spectral-replication'))
    from quota_preflight import read_quota
    observed=read_quota(target,minimum_free_mib=384,allow_small_archive=True)
    free=evaluate_headroom(observed,profile['minimum_home_free_mib'])
    return {'profile':profile['profile'],'phase':phase,'free_mib':free,'minimum_free_mib':profile['minimum_home_free_mib'],
        'headroom_passes':True,'generic_384mib_guard_passes':observed['headroom_passes'],
        'quota_observation':observed,'historical_files_deleted_or_moved':False,
        'resource_evidence_sha256':digest(Path(evidence_root)/{'diagnostic':'diagnostic_resource_profile.json','validation':'validation_resource_profile_multipart.json','science':'resource_fixture_result.json'}[phase])}
