"""Fail-closed exact-byte delivery-only lineage bridge; no scientific exceptions."""
from hashlib import sha256
import json
from pathlib import Path

SOURCE_FILES = ('generator.py','joint_gp.py','rollout.py','controller.py','worker.py','validation_worker.py','resource_fixture.py','diagnostic_worker.py')
ORIGINAL_PINS = {
 'generator.py':'bdc177dfbc4c440ddab6c675fec6845183e03ad8bdb4a091f5f74ecdeff9a91b',
 'joint_gp.py':'51b58ed6964e1744012d7774b57ab5674b22cec2458d4d3c2eae4599fa8f4c55',
 'rollout.py':'4c08c4b1b681ad57b1921377038ce564ce010f4f01e6fddc2ab0a62fbd8471f6',
 'controller.py':'b2badebfe6affcbe11b2f990de4e81215c59b418d8c34bfc6eb2d6605902d6c8',
 'worker.py':'badd058c89e523f93ee28da6a7c5fcd5ee0b90793063c2b6bb303d97409fa5bd',
 'validation_worker.py':'7fd84ea224d74bc0ba7bcef2e8dc8c45385210a2802ac18c21c227bd7107af68',
 'resource_fixture.py':'ef51a60dfbd27edeb56683b66b96c7db4a7a6897b5093d24184123b01b9c9ddc',
 'diagnostic_worker.py':'e425d11614b727c747581b18d8d0896955a24b9ae5f04e40da83d1f015a25f8b'}
TRANSFORM_ID = 'delivery_guards_128_to_256_and_exact_diagnostic_delegate_v1'
ORIGINAL_NEGATIVE_SHA = '125e7e0969041acff436a03ce09063c0dad597c5c11a034c7f90c4ff68cbd886'
DIAGNOSTIC_SUMMARY_SHA = 'e9863e7d869cdc611de653f234ae791db6f06232bd307a409d615de0c2181d72'


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def expected_current_bytes(name, original):
    if name not in ORIGINAL_PINS or sha256(original).hexdigest() != ORIGINAL_PINS[name]:
        raise ValueError('Original lineage bytes differ from the frozen audited diagnostic.')
    transforms = []
    if name == 'validation_worker.py':
        transforms.append((b"or prospective['zip_upper_bound_bytes'] > 128*1024**2):",
                           b"or prospective['zip_upper_bound_bytes'] > 256*1024**2):"))
        old = """            or diagnostic['production_policy_frozen_before_diagnostic'] != ctl.PRODUCTION_POLICY
            or diagnostic['implementation_sha256_before'] != common.source_pins()
            or diagnostic['implementation_sha256_after'] != common.source_pins()):
        raise ValueError('The source-identical diagnostic is incomplete or changed policy.')"""
        new = """            or diagnostic['production_policy_frozen_before_diagnostic'] != ctl.PRODUCTION_POLICY):
        raise ValueError('The source-identical diagnostic is incomplete or changed policy.')
    from source_equivalence import require_diagnostic_binding
    require_diagnostic_binding(root, prospective, diagnostic, common.source_pins())"""
        transforms.append((old.replace('\n','\r\n').encode(),new.replace('\n','\r\n').encode()))
    if name == 'resource_fixture.py':
        transforms.append((b"and row['result_zip_bytes'] <= 128*1024**2)",
                           b"and row['result_zip_bytes'] <= 256*1024**2)"))
    result = original
    for before, after in transforms:
        if result.count(before) != 1:
            raise ValueError('Whitelisted original IO byte fragment is not unique.')
        result = result.replace(before, after, 1)
    return result


def within(root, relative):
    path = (root/relative).resolve()
    if not path.is_relative_to(root):
        raise ValueError('Source-equivalence input leaves the reviewed bundle.')
    return path


def verify_source_bytes(root, current_pins):
    root = Path(root).resolve()
    if set(current_pins) != set(SOURCE_FILES):
        raise ValueError('Current runtime source set differs.')
    original_root = within(root,'lineage_source')
    for name in SOURCE_FILES:
        old = (original_root/name).read_bytes(); new = (root/name).read_bytes()
        if new != expected_current_bytes(name,old) or sha256(new).hexdigest() != current_pins[name]:
            raise ValueError('Unlisted source change: '+name)
    return True


def require_diagnostic_binding(root, prospective_or_config, diagnostic_summary, current_pins):
    root = Path(root).resolve()
    binding = prospective_or_config.get('stage_binding',prospective_or_config)
    approval_path = within(root,binding['source_equivalence_approval_path'])
    if digest(approval_path) != binding['source_equivalence_approval_sha256']:
        raise ValueError('The reviewed source-equivalence approval changed.')
    approval = json.loads(approval_path.read_text(encoding='utf-8-sig'))
    if (approval.get('schema_version') != 'p5_delivery_source_equivalence_v1'
            or approval.get('status') != 'approved' or approval.get('allowed_transform_id') != TRANSFORM_ID
            or approval.get('old_implementation_sha256') != ORIGINAL_PINS
            or approval.get('new_implementation_sha256') != current_pins
            or approval.get('source_equivalence_sha256') != digest(root/'source_equivalence.py')
            or approval.get('lineage_source_directory') != 'lineage_source'
            or approval.get('diagnostic_summary_sha256') != DIAGNOSTIC_SUMMARY_SHA
            or approval.get('original_negative_resource_profile_sha256') != ORIGINAL_NEGATIVE_SHA):
        raise ValueError('Source-equivalence approval does not bind this exact reviewed amendment.')
    verify_source_bytes(root,current_pins)
    if (diagnostic_summary['implementation_sha256_before'] != ORIGINAL_PINS
            or diagnostic_summary['implementation_sha256_after'] != ORIGINAL_PINS):
        raise ValueError('Diagnostic did not use the exact frozen original runtime.')
    path_key = 'diagnostic_summary_path'
    source = binding if path_key in binding else prospective_or_config
    if path_key not in source:
        raise ValueError('Exact saved diagnostic summary file binding required.')
    summary_path = within(root,source[path_key])
    if digest(summary_path) != DIAGNOSTIC_SUMMARY_SHA or json.loads(summary_path.read_text()) != diagnostic_summary:
        raise ValueError('Diagnostic summary object differs from its reviewed bytes.')
    return True
