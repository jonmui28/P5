"""Prospective delivery-only amendment of the preserved negative IO admission.
The old proof, every projected byte count, padding and scientific source are retained.
"""
from argparse import ArgumentParser
import copy
import json
from pathlib import Path

import worker
import source_equivalence as bridge

MIB=1024**2


def build(root):
    root=Path(root).resolve()
    original_path=root/'resource_attempts/post_diagnostic_admission/validation_resource_profile.json'
    if worker.digest(original_path)!=bridge.ORIGINAL_NEGATIVE_SHA:
        raise ValueError('Original negative resource proof changed.')
    original=json.loads(original_path.read_text())
    approval_path=root/'source_equivalence_approval.json'
    if not approval_path.is_file():
        raise FileNotFoundError('Fresh concrete source-equivalence approval required before amended admission.')
    binding={'source_equivalence_approval_path':approval_path.name,
        'source_equivalence_approval_sha256':worker.digest(approval_path),
        'diagnostic_summary_path':original['diagnostic_summary_path']}
    diagnostic=json.loads((root/original['diagnostic_summary_path']).read_text())
    before=worker.source_pins()
    bridge.require_diagnostic_binding(root,binding,diagnostic,before)
    new=copy.deepcopy(original)
    new.update(schema_version='p5_candidate_selection_repair_multipart_admission_v1',
        implementation_sha256=before,implementation_sha256_before=before,implementation_sha256_after=worker.source_pins(),
        source_equivalence_approval_path=binding['source_equivalence_approval_path'],
        source_equivalence_approval_sha256=binding['source_equivalence_approval_sha256'],
        source_equivalence_sha256=worker.digest(root/'source_equivalence.py'),
        diagnostic_implementation_sha256=bridge.ORIGINAL_PINS,
        original_negative_resource_profile_path=original_path.relative_to(root).as_posix(),
        original_negative_resource_profile_sha256=bridge.ORIGINAL_NEGATIVE_SHA,
        original_resource_checks=original['resource_checks'],
        max_part_zip_bytes=128*MIB,max_aggregate_zip_bytes=256*MIB,
        maximum_zip_parts=5,logical_group_max_bytes=64*MIB,
        maximum_part_zip_bytes=128*MIB,maximum_parts=5,logical_group_bytes=64*MIB,
        archive_format='p5_bounded_result_parts_v1',
        inner_rehearsal_max_zip_bytes=256*MIB,
        base_original_padded_zip_bytes=original['zip_upper_bound_bytes'],
        multipart_metadata_allowance_bytes=10*MIB,
        zip_upper_bound_bytes=original['zip_upper_bound_bytes']+10*MIB,
        common_metadata_per_part_max_bytes=2*MIB,outer_descriptor_max_bytes=4*MIB,
        multipart_delivery={'version':'p5_multipart_delivery_v1','per_part_cap_bytes':128*MIB,
            'aggregate_cap_bytes':256*MIB,'maximum_parts':5,'logical_group_bytes':64*MIB,
            'actual_part_and_aggregate_checks_required':True,'deterministic_complete_inventory_and_reassembly_required':True},
        storage_amendment='Prospective transport-only: exact same logical evidence, raw256MiB/RSS12GiB/science unchanged; multipart128MiBpart/256MiBaggregate; measured inner rehearsalZIP256MiB; no padding or layout adjustment; original128MiB aggregate nonpass retained.',
        bootstrap_auxiliary_sha256=worker.digest(__file__))
    new['cohort_io_bounds']['32'].update(
        base_original_padded_zip_bytes=original['cohort_io_bounds']['32']['combined_zip_upper'],
        multipart_metadata_allowance_bytes=10*MIB,combined_zip_upper=new['zip_upper_bound_bytes'])
    bindings=new['bootstrap_source_sha256']
    bindings.update({original_path.relative_to(root).as_posix():bridge.ORIGINAL_NEGATIVE_SHA,
        'source_equivalence.py':worker.digest(root/'source_equivalence.py'),
        'source_equivalence_approval.json':worker.digest(approval_path)})
    bindings.update({f'lineage_source/{name}':worker.digest(root/'lineage_source'/name) for name in bridge.SOURCE_FILES})
    # Preserve the original padded content projection. Account separately for
    # newly repeated multipart common metadata: max5parts x2MiB, no compression
    # credit. The outer descriptor's4MiB cap remains in the existing HOME/logs
    # allowance and is not another copied ZIP payload. Actual parts remain gated.
    checks={key:value for key,value in original['resource_checks'].items() if key!='ZIP_within128MiB'}
    checks.update(source8_equal_before_after_current=before==new['implementation_sha256_after']==worker.source_pins(),
        exact_delivery_only_source_equivalence=bridge.verify_source_bytes(root,before),
        original_negative_proof_preserved=worker.digest(original_path)==bridge.ORIGINAL_NEGATIVE_SHA,
        ZIP_aggregate_within256MiB=new['zip_upper_bound_bytes']<=new['max_aggregate_zip_bytes'],
        declared_part_limits_unchanged=new['max_part_zip_bytes']==128*MIB and new['maximum_zip_parts']==5 and new['logical_group_max_bytes']==64*MIB,
        all_original_projection_and_padding_numbers_unchanged=(new['base_original_padded_zip_bytes']==original['zip_upper_bound_bytes'] and
            new['output_upper_bound_bytes']==original['output_upper_bound_bytes'] and new['entropy_ZIP_fixture']==original['entropy_ZIP_fixture'] and
            new['conservative_runtime_seconds']==original['conservative_runtime_seconds']),
        repeated_common_metadata_accounted_without_compression_credit=(
            new['multipart_metadata_allowance_bytes']==5*2*MIB and
            new['zip_upper_bound_bytes']==new['base_original_padded_zip_bytes']+new['multipart_metadata_allowance_bytes']))
    new['cohort_io_bounds']['32']['io_admissible']=checks['raw_within256MiB'] and checks['ZIP_aggregate_within256MiB']
    new.update(resource_checks=checks,all_resource_checks_pass=all(checks.values()),
        admission_status='admitted_for_review_under_prospective_multipart_amendment' if all(checks.values()) else 'resource_nonpass',
        failed_resource_checks=[key for key,value in checks.items() if not value])
    return new


def main():
    parser=ArgumentParser();parser.add_argument('--root',default=str(Path(__file__).resolve().parent))
    args=parser.parse_args();root=Path(args.root).resolve();value=build(root)
    target=root/'validation_resource_profile_multipart.json'
    if target.exists() and json.loads(target.read_text())!=value:
        raise ValueError('Preserve an existing distinct amended admission attempt.')
    worker.write_json(target,value)
    print(json.dumps({'proof':target.name,'sha256':worker.digest(target),'all_resource_checks_pass':value['all_resource_checks_pass'],
        'original_negative_sha256':value['original_negative_resource_profile_sha256'],
        'base_original_padded_zip_bytes':value['base_original_padded_zip_bytes'],'aggregate_zip_upper_bound_bytes':value['zip_upper_bound_bytes'],'max_aggregate_zip_bytes':value['max_aggregate_zip_bytes']},indent=2))

if __name__=='__main__':main()
