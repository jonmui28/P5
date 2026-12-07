"""SCI prepare release witness in labeled temporary clones only.
No real approval/state/freeze/job. Network/process/scientific entrypoints are blocked.
"""
from contextlib import ExitStack,redirect_stdout
from hashlib import sha256
import importlib
import importlib.util
import io
import json
import platform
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
EXPECTED_CONFIG='383e5abd8008e6affa0df18989c27554b13fe5506c369aa94b0406acae92ed9c'
SCI_MODULES=('joint_gp','generator','controller','worker','preflight_worker','resource_fixture','continuation_driver','result_transport')
RUNTIME=('generator.py','joint_gp.py','controller.py','worker.py','preflight_worker.py','resource_fixture.py')


def digest(path):return sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text())
def write(path,value):Path(path).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')


def required(config):
    return set(RUNTIME)|{'AUTHORIZATION.md','DESIGN.md','SCIENTIFIC_SPEC.json','STORAGE_PROFILE.json',
        'dispatch.py','remote_entry.py','result_transport.py','trajectory_verifier.py','science_config.json',
        'test_dispatch.py','test_remote_entry.py','test_result_transport.py','continuation_driver.py',
        'OPERATIONAL_AMENDMENT.md','CONTINUATION_SPEC.json','CONTINUATION_STORAGE_PROFILE.json','continuation_admission.json'}|set(config['inputs_sha256'])


def clone(base,name,config):
    target=base/name;target.mkdir();names=required(config)|{'REVIEW.md'}
    for relative in sorted(names):
        path=target/relative;path.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(HERE/relative,path)
    (target/'FIXTURE_ONLY.txt').write_text('Isolated SCI prepare test only. No execution approval or remote start.\n')
    approval={'status':'approved','phase':'science','formal_review_pass':1,
        'fixture_only':True,'not_an_actual_research_approval':True,'reviewed_by':'TEMPORARY CLONE FIXTURE ONLY',
        'sha256':{relative:digest(target/relative) for relative in sorted(names)}}
    write(target/'science_review_approval.json',approval)
    return target,approval


def prepare(target,label,attempts):
    previous={name:sys.modules.pop(name,None) for name in SCI_MODULES};sys.path.insert(0,str(target))
    def denied(kind):
        def stop(*args,**kwargs):attempts.append({'scenario':label,'entrypoint':kind});raise AssertionError('Forbidden prepare-fixture call: '+kind)
        return stop
    try:
        with ExitStack() as stack:
            # NumPy's import-time Windows descriptor probe otherwise shells out
            # to `ver`. Keep every process call forbidden; fake only descriptors
            # in this test harness, never scientific implementation/settings.
            stack.enter_context(patch.object(platform,'machine',return_value='AMD64'))
            stack.enter_context(patch.object(platform,'system',return_value='Windows'))
            stack.enter_context(patch.object(platform,'win32_ver',return_value=('10','10.0.0','','Multiprocessor Free')))
            stack.enter_context(patch.object(platform,'uname',return_value=platform.uname_result('Windows','fixture-only','10','fixture-only','AMD64')))
            for owner,name in [(socket,'create_connection'),(socket,'getaddrinfo'),(subprocess,'run'),(subprocess,'Popen'),(subprocess,'check_call'),(subprocess,'check_output')]:
                stack.enter_context(patch.object(owner,name,side_effect=denied('network_or_process.'+name)))
            for name in ['connect','connect_ex','send','sendall','sendto','bind','listen','accept']:
                stack.enter_context(patch.object(socket.socket,name,side_effect=denied('socket.'+name)))
            gp=importlib.import_module('joint_gp');gen=importlib.import_module('generator')
            for owner,name in [(gp,'build_priors'),(gp,'covariance_identifiability'),(gen,'generate_library'),(gen,'sampling_factors')]:
                stack.enter_context(patch.object(owner,name,side_effect=denied('scientific.'+name)))
            common=importlib.import_module('worker');stack.enter_context(patch.object(common,'run_study',side_effect=denied('scientific.run_study')))
            old=importlib.import_module('preflight_worker');resource=importlib.import_module('resource_fixture')
            for owner,name in [(old,'run_preflight'),(old,'prior_identifiability'),(resource,'maximum_cohort_resource')]:
                stack.enter_context(patch.object(owner,name,side_effect=denied('scientific.'+name)))
            module_spec=importlib.util.spec_from_file_location('SCI_fixture_dispatch_'+label,target/'dispatch.py')
            module=importlib.util.module_from_spec(module_spec);module_spec.loader.exec_module(module)
            if module.HERE!=target:raise AssertionError('Dispatch resolved outside its temporary clone.')
            stack.enter_context(patch.object(module,'network',side_effect=denied('dispatch.network')))
            capture=io.StringIO()
            with redirect_stdout(capture):module.prepare('science')
            driver=sys.modules.get('continuation_driver')
            if driver is not None and driver.HERE!=target:raise AssertionError('Driver resolved outside its temporary clone.')
            return capture.getvalue()
    finally:
        sys.path.remove(str(target))
        for name,old in previous.items():
            sys.modules.pop(name,None)
            if old is not None:sys.modules[name]=old


def protected():
    result={}
    for name in ['preflight_state.json','frozen_preflight','preflight_input.zip','development_state.json','frozen_development','development_input.zip','science_state.json','frozen_science','science_input.zip']:
        path=HERE/name
        if path.is_file():result[name]={'kind':'file','sha256':digest(path)}
        elif path.is_dir():result[name]={'kind':'directory','members':{p.relative_to(path).as_posix():digest(p) for p in path.rglob('*') if p.is_file()}}
        else:result[name]={'kind':'absent'}
    return result


def main():
    if digest(HERE/'science_config.json')!=EXPECTED_CONFIG:raise ValueError('Fixture requires actual final SCI config383e5abd...')
    config=read(HERE/'science_config.json');source_before={name:digest(HERE/name) for name in sorted(required(config))}
    real_before=protected();old_witness={name:digest(HERE/name) for name in ['prepare_clone_integration.json','check_prepare_clone.py','DEV_prepare_clone_integration.json','check_DEV_prepare_clone.py']}
    base=Path(tempfile.mkdtemp(prefix='p5-e66-SCI-prepare-fixture-')).resolve()
    if not base.name.startswith('p5-e66-SCI-prepare-fixture-'):raise AssertionError('Unexpected temp root.')
    attempts=[];checks={};negative=[]
    target,approval=clone(base,'success',config);prepare(target,'success',attempts)
    frozen=target/'frozen_science';archive_path=target/'science_input.zip';freeze=read(frozen/'freeze.json');state=read(target/'science_state.json')
    names=set(approval['sha256'])|{'science_review_approval.json','REVIEW.md'}
    checks['frozen_inventory_exact']={p.relative_to(frozen).as_posix() for p in frozen.rglob('*') if p.is_file()}==names|{'freeze.json'}
    checks['frozen_byte_SHA_preservation']=all(digest(frozen/name)==digest(target/name) for name in names)
    checks['freeze_map_exact']=freeze['inputs_sha256']=={name:digest(target/name) for name in names}
    checks['config_exact']=digest(frozen/'science_config.json')==EXPECTED_CONFIG
    checks['six_scientific_sources_exact']=config['implementation_sha256']=={name:digest(frozen/name) for name in RUNTIME}
    checks['driver_operational_pin_exact']=config['operational_sha256']=={'continuation_driver.py':digest(frozen/'continuation_driver.py')}
    checks['all_bound_original_and_new_JSON_inputs_exact']=all(digest(frozen/name)==sha for name,sha in config['inputs_sha256'].items())
    checks['code_only_extensions']=all(Path(name).suffix.lower() in {'.py','.json','.md'} for name in names|{'freeze.json'})
    checks['fixture_approval_unambiguous']=read(frozen/'science_review_approval.json')['fixture_only'] is True and read(frozen/'science_review_approval.json')['not_an_actual_research_approval'] is True
    checks['prepared_never_submitted']=state['status']=='prepared' and state['submitted_jobs']==0 and state['job_id'] is None
    checks['new_job_and_transport_limits']=freeze['limits']=={'cpus':8,'memory_mib':16384,'slurm_minutes':45,'worker_seconds':2400} and freeze['archive_layout']['total_zip_bytes']==384*1024**2
    checks['real_DEV_admission_and_selected_cohort_bound']=(config['library_count']==256 and config['expected_episodes']==1024
        and config['stage_binding']['development_certificate_sha256']=='6f8e751e15050561b809e1b49db4a848c73d69dcaee7759f2c023edca80149b8'
        and read(frozen/config['stage_binding']['development_certificate_path'])['scientific_admission_pass'] is True
        and read(frozen/config['stage_binding']['development_certificate_path'])['chosen_library_count']==256)
    checks['no_external_numeric_inputs']=freeze['remote_inputs']=={}
    with ZipFile(archive_path) as archive:
        checks['ZIP_exact_members']=set(archive.namelist())==names|{'freeze.json'} and len(archive.namelist())==len(names)+1
        checks['ZIP_CRC_all_pass']=archive.testzip() is None and all(info.CRC==(zlib.crc32(archive.read(info.filename))&0xffffffff) for info in archive.infolist())
        checks['ZIP_member_SHA_exact']=all(sha256(archive.read(name)).hexdigest()==digest(frozen/name) for name in archive.namelist())
    raw_bytes=sum((target/name).stat().st_size for name in names)
    checks['payload_and_ZIP_within8MiB']=raw_bytes<=8*1024**2 and archive_path.stat().st_size<=8*1024**2
    cases=[('source_tamper','worker.py',False),('source_forged_fixture_map','worker.py',True),
        ('driver_tamper','continuation_driver.py',False),('driver_forged_fixture_map','continuation_driver.py',True),
        ('input_tamper','original_prior_gate.json',False),('input_forged_fixture_map','original_prior_gate.json',True),
        ('numeric_payload','forbidden_payload.npz',True)]
    for label,name,refresh in cases:
        bad,map_=clone(base,label,config);path=bad/name
        if label=='numeric_payload':path.write_bytes(b'fixture-only numeric-extension sentinel')
        else:path.write_bytes(path.read_bytes()+b'\n# fixture byte tamper\n' if path.suffix=='.py' else path.read_bytes()+b'\n ')
        if refresh:map_['sha256'][name]=digest(path)
        write(bad/'science_review_approval.json',map_)
        try:prepare(bad,label,attempts)
        except (ValueError,json.JSONDecodeError) as exc:reason=str(exc)
        else:raise AssertionError('Unexpected preparation success: '+label)
        clean=all(not (bad/name).exists() for name in ['science_state.json','frozen_science','science_input.zip'])
        negative.append({'scenario':label,'rejected_before_any_freeze_state_or_ZIP':clean,'reason':reason})
    for label,mutation in [('DEV_certificate_unadmitted',{'scientific_admission_pass':False}),('DEV_certificate_wrong_cohort',{'chosen_library_count':128})]:
        bad,map_=clone(base,label,config);badconfig=read(bad/'science_config.json')
        certpath=bad/badconfig['stage_binding']['development_certificate_path'];certificate=read(certpath);certificate.update(mutation);write(certpath,certificate)
        sha=digest(certpath);badconfig['stage_binding']['development_certificate_sha256']=sha;badconfig['inputs_sha256'][certpath.name]=sha
        write(bad/'science_config.json',badconfig)
        map_['sha256'][certpath.name]=sha;map_['sha256']['science_config.json']=digest(bad/'science_config.json');write(bad/'science_review_approval.json',map_)
        try:prepare(bad,label,attempts)
        except ValueError as exc:reason=str(exc)
        else:raise AssertionError('Changed DEV admission/cohort unexpectedly prepared SCI: '+label)
        negative.append({'scenario':label,'rejected_before_any_freeze_state_or_ZIP':all(not (bad/name).exists() for name in ['science_state.json','frozen_science','science_input.zip']),'reason':reason})
    checks['all_nine_negative_cases_rejected_before_freeze']=all(row['rejected_before_any_freeze_state_or_ZIP'] for row in negative)
    checks['no_network_process_gate_or_field_attempts']=not attempts
    checks['real_required_source_inputs_unchanged']=source_before=={name:digest(HERE/name) for name in source_before}
    checks['real_protected_state_and_frozen_paths_unchanged']=real_before==protected()
    checks['previous_preflight_and_DEV_witnesses_preserved']=old_witness=={name:digest(HERE/name) for name in old_witness}
    receipt={'schema_version':'p5_e66_SCI_temporary_clone_prepare_integration_v1','fixture_only':True,
        'not_an_execution_approval_or_real_preparation':True,'all_checks_pass':all(checks.values()),'checks':checks,
        'negative_cases':negative,'blocked_entrypoint_attempts':attempts,'temporary_clone_root':str(base),
        'actual_science_config_sha256':EXPECTED_CONFIG,'implementation_sha256':config['implementation_sha256'],
        'operational_sha256':config['operational_sha256'],'mandatory_source_input_sha256':source_before,
        'fixture_payload_bytes':raw_bytes,'fixture_ZIP_bytes':archive_path.stat().st_size,'fixture_ZIP_sha256':digest(archive_path),
        'frozen_member_count':len(names)+1,'real_protected_paths_before':real_before,'old_preflight_witness_sha256':old_witness,
        'helper_sha256':digest(__file__),'new_fields_native_gates_or_jobs_executed':False}
    write(HERE/'SCI_prepare_clone_integration.json',receipt)
    if not receipt['all_checks_pass']:raise AssertionError(checks)
    print(json.dumps({'all_checks_pass':True,'checks':len(checks),'negative_cases':len(negative),'payload_bytes':raw_bytes,
        'ZIP_bytes':archive_path.stat().st_size,'receipt_sha256':digest(HERE/'SCI_prepare_clone_integration.json'),'temporary_clone_root':str(base)},indent=2))

if __name__=='__main__':main()
