"""Fixture-only dispatch.prepare integration in isolated temporary clones.
Never imports scientific runtime modules, executes a gate, or permits network/process calls.
"""
from contextlib import ExitStack, redirect_stdout
from hashlib import sha256
import importlib.abc
import importlib.util
import io
import json
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
from unittest.mock import patch
from zipfile import ZipFile
import zlib

HERE=Path(__file__).resolve().parent
EXPECTED_CONFIG='95668c56d16a5ad3cd0baa0ab0327b17f847c64c4c4ca3d4a0bb63f550bf8360'
EXPECTED_SPEC='b6fbd3646bdd0221e38c7a18687953dd968581e1635a84ffe36d60b63c45c1b5'
RUNTIME=('generator.py','joint_gp.py','controller.py','worker.py','preflight_worker.py','resource_fixture.py')
FORBIDDEN_IMPORTS=set(RUNTIME_NAME.removesuffix('.py') for RUNTIME_NAME in RUNTIME)|{'research_factory'}


def digest(path):return sha256(Path(path).read_bytes()).hexdigest()

def read(path):return json.loads(Path(path).read_text())

def write(path,value):Path(path).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')


class ScientificImportBlocker(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        if fullname.split('.')[0] in FORBIDDEN_IMPORTS:
            raise AssertionError('Scientific/remote module import forbidden in packaging-only fixture: '+fullname)
        return None


def required_names(config):
    return set(RUNTIME)|{'AUTHORIZATION.md','DESIGN.md','SCIENTIFIC_SPEC.json','STORAGE_PROFILE.json',
        'dispatch.py','remote_entry.py','result_transport.py','trajectory_verifier.py','preflight_config.json',
        'test_dispatch.py','test_remote_entry.py','test_result_transport.py'}|set(config['inputs_sha256'])


def make_clone(base,scenario,config):
    clone=base/scenario;clone.mkdir()
    names=required_names(config)|{'REVIEW.md'}
    for name in sorted(names):
        target=clone/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(HERE/name,target)
    (clone/'FIXTURE_ONLY.txt').write_text('TEMPORARY CLONE ONLY. No real approval, submission, scientific gate or field execution.\n')
    approval={'status':'approved','phase':'preflight','formal_review_pass':1,
        'fixture_only':True,'not_an_actual_research_approval':True,
        'reviewed_by':'isolated packaging integration fixture ONLY',
        'sha256':{name:digest(clone/name) for name in sorted(names)}}
    write(clone/'preflight_review_approval.json',approval)
    return clone,approval


def run_prepare(clone,scenario,blocked_calls):
    spec=importlib.util.spec_from_file_location('fixture_dispatch_'+scenario,clone/'dispatch.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    if module.HERE!=clone:raise AssertionError('Dispatch must resolve only the temporary clone.')
    def deny(*args,**kwargs):
        blocked_calls.append({'scenario':scenario,'message':'forbidden network/process path attempted'})
        raise AssertionError('Network/process execution forbidden in prepare-only fixture.')
    previous_transport=sys.modules.pop('result_transport',None);sys.path.insert(0,str(clone))
    try:
        with ExitStack() as stack:
            for owner,name in [(socket,'create_connection'),(socket,'getaddrinfo'),(socket.socket,'connect'),
                    (socket.socket,'connect_ex'),(subprocess,'run'),(subprocess,'Popen'),(subprocess,'check_call'),(subprocess,'check_output')]:
                stack.enter_context(patch.object(owner,name,side_effect=deny))
            stack.enter_context(patch.object(module,'network',side_effect=deny))
            output=io.StringIO()
            with redirect_stdout(output):module.prepare('preflight')
            return output.getvalue()
    finally:
        sys.path.remove(str(clone));sys.modules.pop('result_transport',None)
        if previous_transport is not None:sys.modules['result_transport']=previous_transport


def protected_snapshot():
    result={}
    for name in ['preflight_state.json','preflight_input.zip','frozen_preflight']:
        path=HERE/name
        if path.is_dir():result[name]={'kind':'directory','members':{p.relative_to(path).as_posix():digest(p) for p in path.rglob('*') if p.is_file()}}
        elif path.is_file():result[name]={'kind':'file','sha256':digest(path)}
        else:result[name]={'kind':'absent'}
    return result


def main():
    if digest(HERE/'preflight_config.json')!=EXPECTED_CONFIG or digest(HERE/'SCIENTIFIC_SPEC.json')!=EXPECTED_SPEC:
        raise ValueError('This fixture binds the exact final reviewed-to-be E66 config and SPEC.')
    if any(name in sys.modules for name in FORBIDDEN_IMPORTS):raise AssertionError('Run in fresh packaging-only interpreter, no scientific imports.')
    config=read(HERE/'preflight_config.json');real_hashes={name:digest(HERE/name) for name in sorted(required_names(config))}
    real_protected_before=protected_snapshot()
    base=Path(tempfile.mkdtemp(prefix='p5-e66-prepare-fixture-')).resolve()
    if not base.name.startswith('p5-e66-prepare-fixture-') or not base.is_dir():raise AssertionError('Unexpected temporary clone root.')
    # Explicitly retain labeled small clones for inspection; no recursive deletion.
    blocked=[];finder=ScientificImportBlocker();sys.meta_path.insert(0,finder)
    checks={};negative=[]
    try:
        clone,approval=make_clone(base,'successful_preparation',config)
        run_prepare(clone,'success',blocked)
        frozen=clone/'frozen_preflight';bundle=clone/'preflight_input.zip';state=read(clone/'preflight_state.json');freeze=read(frozen/'freeze.json')
        expected=set(approval['sha256'])|{'preflight_review_approval.json','REVIEW.md'}
        checks['frozen_exact_inventory']={p.relative_to(frozen).as_posix() for p in frozen.rglob('*') if p.is_file()}==expected|{'freeze.json'}
        checks['frozen_source_and_inputs_SHA_preserved']=all(digest(frozen/name)==digest(clone/name) for name in expected)
        checks['freeze_input_map_exact']=freeze['inputs_sha256']=={name:digest(clone/name) for name in expected}
        checks['actual_six_runtime_pins_preserved']=read(frozen/'preflight_config.json')['implementation_sha256']=={name:digest(frozen/name) for name in RUNTIME}==config['implementation_sha256']
        checks['config_and_SPEC_exact']=digest(frozen/'preflight_config.json')==EXPECTED_CONFIG and digest(frozen/'SCIENTIFIC_SPEC.json')==EXPECTED_SPEC
        checks['fixture_approval_clear']=read(frozen/'preflight_review_approval.json')['fixture_only'] is True and read(frozen/'preflight_review_approval.json')['not_an_actual_research_approval'] is True
        checks['prepared_not_submitted']=state['status']=='prepared' and state['submitted_jobs']==0 and state['job_id'] is None
        checks['source_only_no_external_inputs']=freeze['remote_inputs']=={} and all(Path(name).suffix.lower() in {'.py','.md','.json'} for name in expected|{'freeze.json'})
        with ZipFile(bundle) as archive:
            checks['ZIP_exact_members']=set(archive.namelist())==expected|{'freeze.json'} and len(archive.namelist())==len(expected)+1
            checks['ZIP_CRC_all_pass']=archive.testzip() is None and all(info.CRC==(zlib.crc32(archive.read(info.filename))&0xffffffff) for info in archive.infolist())
            checks['ZIP_member_SHA_matches_frozen']=all(sha256(archive.read(name)).hexdigest()==digest(frozen/name) for name in archive.namelist())
        payload_bytes=sum((clone/name).stat().st_size for name in expected)
        checks['code_payload_and_ZIP_within8MiB']=payload_bytes<=8*1024**2 and bundle.stat().st_size<=8*1024**2
        for scenario,refresh in [('changed_source',False),('changed_source_forged_fixture_map',True),('numeric_payload',True)]:
            clone_bad,approval_bad=make_clone(base,scenario,config)
            if scenario.startswith('changed_source'):
                path=clone_bad/'worker.py';path.write_bytes(path.read_bytes()+b'\n# fixture-only tampering\n')
                if refresh:approval_bad['sha256']['worker.py']=digest(path)
            else:
                path=clone_bad/'forbidden_payload.npz';path.write_bytes(b'fixture-only numeric-extension payload, no scientific array')
                approval_bad['sha256'][path.name]=digest(path)
            write(clone_bad/'preflight_review_approval.json',approval_bad)
            try:run_prepare(clone_bad,scenario,blocked)
            except ValueError as exc:message=str(exc)
            else:raise AssertionError('Rejected scenario unexpectedly prepared: '+scenario)
            untouched=all(not (clone_bad/name).exists() for name in ['frozen_preflight','preflight_state.json','preflight_input.zip'])
            negative.append({'scenario':scenario,'rejected':True,'rejected_before_any_freeze_state_or_ZIP':untouched,'reason':message})
        checks['all_negative_cases_rejected_before_freeze']=all(row['rejected_before_any_freeze_state_or_ZIP'] for row in negative)
        checks['no_network_or_process_calls']=not blocked
        checks['no_scientific_runtime_imported']=not any(name in sys.modules for name in FORBIDDEN_IMPORTS)
    finally:sys.meta_path.remove(finder)
    checks['real_required_files_unchanged']=real_hashes=={name:digest(HERE/name) for name in real_hashes}
    checks['real_state_frozen_and_inputZIP_unchanged']=protected_snapshot()==real_protected_before
    receipt={'schema_version':'p5_e66_temporary_clone_prepare_integration_v1','fixture_only':True,
        'not_an_actual_review_approval_or_stage_preparation':True,'all_checks_pass':all(checks.values()),'checks':checks,
        'negative_cases':negative,'network_process_attempts':blocked,'temporary_clone_root':str(base),
        'actual_config_sha256':EXPECTED_CONFIG,'actual_spec_sha256':EXPECTED_SPEC,
        'actual_implementation_sha256':config['implementation_sha256'],'mandatory_actual_source_sha256':real_hashes,
        'success_fixture_payload_bytes':payload_bytes,'success_fixture_ZIP_bytes':bundle.stat().st_size,
        'success_fixture_ZIP_sha256':digest(bundle),'fixture_frozen_member_count':len(expected)+1,
        'real_protected_paths_before':real_protected_before,'helper_sha256':digest(__file__),
        'scientific_gate_fields_fits_or_jobs_executed':False}
    write(HERE/'prepare_clone_integration.json',receipt)
    if not receipt['all_checks_pass']:raise AssertionError(receipt['checks'])
    print(json.dumps({'all_checks_pass':True,'checks':len(checks),'negative_cases':len(negative),
        'payload_bytes':payload_bytes,'ZIP_bytes':bundle.stat().st_size,'receipt_sha256':digest(HERE/'prepare_clone_integration.json'),
        'temporary_clone_root':str(base)},indent=2))

if __name__=='__main__':main()
