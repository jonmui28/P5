"""Freeze, dispatch and collect exactly one job for each reviewed P5 repair stage."""
from datetime import datetime,timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path,PurePosixPath
import shlex
import sys
from zipfile import ZipFile,ZIP_DEFLATED

HERE=Path(__file__).resolve().parent
PROFILE=Path('C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/programs/locust-worker.json')
LIMITS={'diagnostic':{'cpus':8,'memory_mib':16384,'slurm_minutes':45,'worker_seconds':2400},
        'validation':{'cpus':8,'memory_mib':16384,'slurm_minutes':225,'worker_seconds':12600},
        'science':{'cpus':8,'memory_mib':16384,'slurm_minutes':135,'worker_seconds':7200}}
ALGORITHMS=('generator.py','joint_gp.py','rollout.py','controller.py')

def digest(path):return sha256(Path(path).read_bytes()).hexdigest()
def write(path,value):Path(path).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
def utc():return datetime.now(timezone.utc).isoformat()
def paths(phase):
    if phase not in LIMITS:raise ValueError('Unknown phase.')
    return HERE/(phase+'_state.json'),HERE/('frozen_'+phase),HERE/(phase+'_input.zip'),HERE/(phase+'_result')
def network():
    from research_factory.ssh_campaign import _ssh,read_target
    return _ssh,read_target(PROFILE)

def diagnostic_gate(config):
    audit=json.loads((HERE/'diagnostic_audit.json').read_text())
    state=json.loads((HERE/'diagnostic_state.json').read_text())
    if (state['status']!='complete' or audit.get('status')!='pass'
            or audit.get('audit_integrity_verified') is not True
            or audit.get('diagnostic_protocol_completed') is not True
            or audit.get('all_registered_looks_complete') is not True):
        raise ValueError('Independent completed diagnostic integrity audit required.')
    output=HERE/'diagnostic_result/output'
    for key,path in {'diagnostic_manifest_sha256':output/'artifact_manifest.json',
                     'diagnostic_summary_sha256':output/'diagnostic_summary.json',
                     'diagnostic_config_sha256':HERE/'frozen_diagnostic/diagnostic_config.json'}.items():
        if audit[key]!=digest(path):raise ValueError('Diagnostic certificate binding changed: '+key)
    binding=config['stage_binding']
    if (digest(HERE/'diagnostic_summary.json')!=audit['diagnostic_summary_sha256']
            or binding['diagnostic_summary_sha256']!=audit['diagnostic_summary_sha256']):
        raise ValueError('Copied diagnostic summary does not match audited target evidence.')
    if binding['diagnostic_certificate_sha256']!=digest(HERE/'diagnostic_audit.json'):
        raise ValueError('Wrong diagnostic certificate binding.')
    if config['implementation_sha256']!=audit['implementation_sha256']:
        from source_equivalence import require_diagnostic_binding
        summary=json.loads((HERE/'diagnostic_summary.json').read_text())
        require_diagnostic_binding(HERE,config,summary,config['implementation_sha256'])
        if summary['implementation_sha256_before']!=audit['implementation_sha256']:
            raise ValueError('Wrong historical diagnostic source map.')
    else:
        for name,value in config['implementation_sha256'].items():
            if digest(HERE/name)!=value or digest(HERE/'frozen_diagnostic'/name)!=value:
                raise ValueError('Diagnostic-profiled implementation changed: '+name)



def scientific_gate(config):
    audit=json.loads((HERE/'validation_audit.json').read_text())
    state=json.loads((HERE/'validation_state.json').read_text())
    if (audit['status']!='pass' or state['status']!='complete'
            or audit.get('all_independent_checks_pass') is not True
            or audit.get('all_numerical_checks_pass') is not True
            or audit.get('all_phase1_checks_pass') is not True):
        raise ValueError('Independent validated first stage required.')
    binding=config['stage_binding']
    if (binding['validation_certificate_sha256']!=digest(HERE/'validation_audit.json')
            or binding['chosen_fantasies']!=audit['chosen_fantasies'] or binding['chosen_fantasies']!=2048
            or config['library_count']!=audit['library_count'] or config['library_count']!=32
            or binding['full_rehearsal_sha256']!=audit['full_rehearsal_sha256']):
        raise ValueError('Invalid validated fidelity/cohort lineage.')
    output=HERE/'validation_result/output'
    checks={'validation_manifest_sha256':output/'artifact_manifest.json',
        'validation_summary_sha256':output/'validation_summary.json',
        'validation_config_sha256':HERE/'frozen_validation/validation_config.json',
        'cohort_seal_sha256':output/'cohort_seal_before_development.json'}
    summary=json.loads((output/'validation_summary.json').read_text())
    resource=(output/summary['resource_profile_file']).resolve()
    if not resource.is_relative_to(output.resolve()):raise ValueError('Resource certificate path escapes result.')
    checks['resource_profile_sha256']=resource
    rehearsal=(output/summary['full_rehearsal_file']).resolve()
    if not rehearsal.is_relative_to(output.resolve()):raise ValueError('Rehearsal path escapes result.')
    checks['full_rehearsal_sha256']=rehearsal
    for key,path in checks.items():
        if audit[key]!=digest(path):raise ValueError('Validation certificate does not bind saved result: '+key)
    for name in ALGORITHMS:
        if (digest(HERE/name)!=digest(HERE/'frozen_validation'/name)
                or audit['validated_algorithm_sha256'][name]!=digest(HERE/name)):
            raise ValueError('Validated production algorithm changed: '+name)

def config_source_names():
    from source_equivalence import SOURCE_FILES
    return SOURCE_FILES


def permitted_frozen_binary(phase,name,expected,config):
    if PurePosixPath(name).suffix.lower() not in {'.npz','.npy','.mat','.zip'}:return True
    if phase=='diagnostic':
        return name=='data/E64_known_priors.npz' and config['inputs_sha256'].get(name)==expected
    allowed={'diagnostic_result/output/H14-'+model+'-'+suffix+'.npz'
        for model in ['composition','near'] for suffix in ['tables','audit-coarse-0','audit-fine-0','audit-fine-31']}
    if phase!='validation' or name not in allowed:return False
    profile=json.loads((HERE/'validation_resource_profile_multipart.json').read_text())
    audit=json.loads((HERE/'diagnostic_audit.json').read_text())
    manifest_path=HERE/'diagnostic_result/output/artifact_manifest.json'
    manifest=json.loads(manifest_path.read_text());relative=PurePosixPath(name).relative_to('diagnostic_result/output').as_posix()
    return (audit.get('audit_integrity_verified') is True and audit.get('status')=='pass'
        and digest(manifest_path)==audit['diagnostic_manifest_sha256']
        and profile['bootstrap_source_sha256'].get(name)==expected
        and manifest['artifacts'].get(relative,{}).get('sha256')==expected
        and digest(HERE/name)==expected)


def prepare(phase):
    state_path,frozen,bundle,_=paths(phase)
    if state_path.exists() or frozen.exists() or bundle.exists():raise ValueError('Preserve existing stage; never reset/reprepare.')
    review_name=phase+'_review_approval.json';review=json.loads((HERE/review_name).read_text())
    if review.get('status')!='approved' or review.get('phase')!=phase or not 1<=review['formal_review_pass']<=3:
        raise ValueError('Independent exact-source phase approval required.')
    required={'AUTHORIZATION.md','DESIGN.md','SCIENTIFIC_SPEC.json','STORAGE_PROFILE.json','storage_profile.py',
        'dispatch.py','remote_entry.py','test_remote_entry.py','test_dispatch.py','test_storage_profile.py',
        'generator.py','joint_gp.py','rollout.py','controller.py','worker.py','validation_worker.py',
        'resource_fixture.py','diagnostic_worker.py','trajectory_verifier.py','test_trajectory_verifier.py','test_planning.py',phase+'_config.json',
        'diagnostic_resource_profile.json' if phase=='diagnostic' else ('validation_resource_profile_multipart.json' if phase=='validation' else 'resource_fixture_result.json')}
    if phase=='science':required.add('validation_audit.json')
    if phase=='diagnostic':
        required.add('E64_TARGET_EXECUTION_ENVIRONMENT.json')
        required.update(path.relative_to(HERE).as_posix() for path in (HERE/'data').iterdir() if path.is_file())
    if phase=='validation':required.update({'diagnostic_audit.json','diagnostic_summary.json'})
    if phase!='diagnostic':
        required.update({'STORAGE_AMENDMENT.md','STORAGE_PROFILE_MULTIPART.json','source_equivalence.py','source_equivalence_approval.json','result_transport.py','test_result_transport.py'})
        required.update('lineage_source/'+name for name in config_source_names())
    if not required<=set(review['sha256']):raise ValueError('Review omits mandatory source/config/resource evidence.')
    for name,expected in review['sha256'].items():
        path=(HERE/name).resolve()
        if not path.is_relative_to(HERE.resolve()) or digest(path)!=expected:raise ValueError('Reviewed source changed: '+name)
    config=json.loads((HERE/(phase+'_config.json')).read_text())
    import worker
    worker.validate_config(config,phase)
    if phase=='validation':diagnostic_gate(config)
    if phase=='science':scientific_gate(config)
    from storage_profile import validate_evidence
    validate_evidence(HERE,phase,code_only=False)
    names=sorted(set(review['sha256'])|{review_name,'REVIEW.md'})
    if sum((HERE/name).stat().st_size for name in names)>8*1024**2:
        raise ValueError('Frozen code/configuration exceeds8MiB allowance.')
    for name in names:
        if not permitted_frozen_binary(phase,name,digest(HERE/name),config):
            raise ValueError('Unapproved binary payload rejected before freezing: '+name)
    frozen.mkdir()
    for name in names:
        destination=frozen/name;destination.parent.mkdir(parents=True,exist_ok=True)
        destination.write_bytes((HERE/name).read_bytes())
    validate_evidence(frozen,phase)
    freeze={'experiment_number':65,'phase':phase,'prepared_at_utc':utc(),'limits':LIMITS[phase],'remote_inputs':{},'maximum_submitted_jobs':1,
        'inputs_sha256':{path.relative_to(frozen).as_posix():digest(path) for path in frozen.rglob('*') if path.is_file()}}
    if phase!='diagnostic':
        from result_transport import LIMITS as delivery_limits
        freeze['archive_layout']={'format':'p5_bounded_result_parts_v1',**delivery_limits}
    write(frozen/'freeze.json',freeze)
    freeze_sha=digest(frozen/'freeze.json')
    with ZipFile(bundle,'x',ZIP_DEFLATED) as archive:
        for path in sorted(frozen.rglob('*')):
            if path.is_file():
                archive.write(path,path.relative_to(frozen).as_posix())
    if bundle.stat().st_size>8*1024**2:raise ValueError('Code archive exceeds8MiB allowance.')
    state={'phase':phase,'status':'prepared','submitted_jobs':0,'job_id':None,'prepared_at_utc':utc(),
        'freeze_sha256':freeze_sha,'input_zip_sha256':digest(bundle),'limits':LIMITS[phase],
        'remote_directory':f'research-factory-workers/studies/p5-{phase}-e65-'+freeze_sha[:16]}
    write(state_path,state);print(json.dumps(state))

def submit(phase):
    state_path,frozen,bundle,_=paths(phase);state=json.loads(state_path.read_text())
    if state['status']!='prepared' or state['submitted_jobs']!=0:raise ValueError('Stage consumed/uncertain; no second submission.')
    if digest(frozen/'freeze.json')!=state['freeze_sha256'] or digest(bundle)!=state['input_zip_sha256']:
        raise ValueError('Frozen payload changed.')
    from storage_profile import require_headroom
    ssh,target=network();quota=require_headroom(target,frozen,phase);write(HERE/(phase+'_quota_preflight.json'),quota)
    remote=shlex.quote(state['remote_directory']);python='"$HOME"/'+target['python'];limits=LIMITS[phase]
    job=f'umask 077; {python} -m zipfile -e input.zip stage && cd stage && OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 {python} remote_entry.py'
    args=['sbatch','--parsable',f"--account={target['account']}",f"--partition={target['partition']}",f"--qos={target['qos']}",
        f"--time={limits['slurm_minutes']}",'--nodes=1','--ntasks=1','--cpus-per-task=8','--mem=16384M','--no-requeue',
        f'--job-name=p5-e65-{phase}','--output=slurm.log','--wrap',job]
    command=(f'umask 077; mkdir -p {remote} && cd {remote} || exit 1; '
        'if test -s job-id; then cat job-id; exit; fi; '
        'if ! mkdir submitting 2>/dev/null; then echo "Submission uncertain; inspect receipt." >&2; exit 1; fi; '
        f'cat > input.zip && {python} -m zipfile -t input.zip >/dev/null && {shlex.join(args)} >job-id.tmp && mv job-id.tmp job-id && cat job-id')
    state.update(status='submitting',submitted_jobs=1,submission_attempt_at_utc=utc());write(state_path,state)
    try:
        raw=ssh(target,command,bundle.read_bytes()).decode().strip();job_id=raw.split(';')[0]
        if not job_id.isascii() or not job_id.isdigit():raise ValueError('Invalid Slurm receipt: '+raw)
        state.update(status='submitted',job_id=job_id);write(state_path,state)
    except Exception as exc:
        state.update(status='submission_uncertain',error=str(exc));write(state_path,state);raise
    print(json.dumps(state))

def poll(phase):
    state=json.loads(paths(phase)[0].read_text())
    if not state.get('job_id'):raise ValueError('No job receipt; inspect uncertain state.')
    ssh,target=network();remote=shlex.quote(state['remote_directory']);job=shlex.quote(state['job_id'])
    command=(f'cd {remote} && sacct -X -n -P -j {job} -o JobID,State,ExitCode,Elapsed,MaxRSS,ReqMem,AllocCPUS; '
        'if test -s result.zip || test -s result_parts.json; then echo RESULT_READY; fi; if test -s terminal_failure.json; then cat terminal_failure.json; fi; '
        'if test -s progress.json; then tail -n 3 progress.json; fi')
    print(ssh(target,command).decode())

def collect(phase):
    state_path,_,_,destination=paths(phase);state=json.loads(state_path.read_text())
    if not state.get('job_id') or destination.exists():raise ValueError('Missing job receipt or results already collected.')
    if phase!='diagnostic':return collect_multipart(phase)
    ssh,target=network();raw=ssh(target,f"cd {shlex.quote(state['remote_directory'])} && cat result.zip")
    if len(raw)>128*1024**2:raise ValueError('Result archive exceeds reviewed cap.')
    with ZipFile(BytesIO(raw)) as archive:
        names=archive.namelist()
        if len(names)!=len(set(names)):raise ValueError('Duplicate archive paths.')
        for name in names:
            path=PurePosixPath(name)
            if path.is_absolute() or '..' in path.parts or ':' in name or '\\' in name:raise ValueError('Unsafe archive path.')
        envelope=json.loads(archive.read('remote_result.json'))
        if envelope['freeze_sha256']!=state['freeze_sha256'] or envelope['slurm_job_id']!=state['job_id'] or envelope['phase']!=phase:
            raise ValueError('Wrong stage/job/freeze archive binding.')
        if (envelope['status'] not in {'complete','failed','timeout'}
                or (envelope['status']=='complete' and envelope['returncode']!=0)
                or not envelope['whole_process_group_stopped'] or envelope['raw_outputs_in_home']):
            raise ValueError('Worker outcome or process-group safety invalid.')
        expected=envelope['files_sha256']
        if set(names)!=set(expected)|{'remote_result.json'}:raise ValueError('Result inventory differs.')
        for name,value in expected.items():
            if sha256(archive.read(name)).hexdigest()!=value:raise ValueError('Result member hash differs: '+name)
        archive.extractall(destination)
    result_zip=HERE/(phase+'_result.zip');result_zip.write_bytes(raw)
    state.update(status='collected',worker_status=envelope['status'],result_zip_sha256=digest(result_zip),collected_at_utc=utc())
    write(state_path,state);print(json.dumps({'phase':phase,'status':'collected','worker_status':envelope['status'],'files':len(expected)}))

def collect_multipart(phase):
    import tempfile
    from result_transport import validate_descriptor,extract,download_part,strict_loads,digest as file_digest
    state_path,_,_,destination=paths(phase);state=json.loads(state_path.read_text())
    ssh,target=network();remote=shlex.quote(state['remote_directory'])
    raw=ssh(target,f'cd {remote} && cat result_parts.json')
    if len(raw)>4*1024**2:raise ValueError('Result descriptor exceeds4MiB.')
    descriptor=strict_loads(raw)
    binding={'phase':phase,'slurm_job_id':state['job_id'],'freeze_sha256':state['freeze_sha256']}
    validate_descriptor(descriptor,binding)
    part_directory=HERE/(phase+'_result_parts');part_directory.mkdir(exist_ok=True)
    descriptor_path=part_directory/'result_parts.json'
    if descriptor_path.exists() and descriptor_path.read_bytes()!=raw:raise ValueError('Changed existing delivery descriptor.')
    if not descriptor_path.exists():descriptor_path.write_bytes(raw)
    for row in descriptor['parts']:
        target_path=part_directory/row['name']
        if target_path.exists():
            if target_path.stat().st_size!=row['bytes'] or file_digest(target_path)!=row['sha256']:raise ValueError('Changed previously downloaded part.')
            continue
        temporary=target_path.with_suffix('.zip.partial');attempt=1
        while temporary.exists():
            attempt+=1;temporary=target_path.with_suffix('.zip.attempt'+str(attempt)+'.partial')
        download_part(target,f'cd {remote} && cat '+shlex.quote(row['name']),temporary,row['bytes'],row['sha256'])
        temporary.rename(target_path)
    staging=Path(tempfile.mkdtemp(prefix=phase+'_collection_',dir=HERE))/'result'
    inventory=extract(descriptor,part_directory,staging,binding)
    envelope=strict_loads((staging/'remote_result.json').read_bytes())
    if (envelope['freeze_sha256']!=state['freeze_sha256'] or envelope['slurm_job_id']!=state['job_id'] or envelope['phase']!=phase
            or envelope['status'] not in {'complete','failed','timeout'}
            or (envelope['status']=='complete' and envelope['returncode']!=0)
            or not envelope['whole_process_group_stopped'] or envelope['raw_outputs_in_home']):
        raise ValueError('Multipart worker outcome/source/job binding differs.')
    expected=envelope['files_sha256']
    if set(inventory)!=set(expected)|{'remote_result.json'} or any(inventory[name]['sha256']!=value for name,value in expected.items()):
        raise ValueError('Aggregate delivery differs from worker inventory.')
    staging.rename(destination)
    state.update(status='collected',worker_status=envelope['status'],result_delivery_manifest_sha256=digest(descriptor_path),
        result_parts=descriptor['parts'],aggregate_returned_zip_bytes=descriptor['total_zip_bytes'],collected_at_utc=utc())
    write(state_path,state);print(json.dumps({'phase':phase,'status':'collected','worker_status':envelope['status'],
        'parts':len(descriptor['parts']),'aggregate_zip_bytes':descriptor['total_zip_bytes'],'files':len(expected)}))


def finalize(phase):
    state_path,frozen,_,result=paths(phase);state=json.loads(state_path.read_text());root=result/'output'
    if state['status']!='collected' or state['worker_status']!='complete':raise ValueError('Successful collected worker required.')
    manifest=json.loads((root/'artifact_manifest.json').read_text());environment=json.loads((root/'execution_environment.json').read_text())
    config=json.loads((frozen/(phase+'_config.json')).read_text());envelope=json.loads((result/'remote_result.json').read_text())
    limits=LIMITS[phase]
    checks={'manifest_bound':environment['artifact_manifest_sha256']==digest(root/'artifact_manifest.json'),
        'config_bound':manifest['config_sha256']==digest(frozen/(phase+'_config.json')),
        'implementation_bound':manifest['implementation_sha256']==config['implementation_sha256'],
        'input_pins_bound':manifest['input_sha256']==config['inputs_sha256'],
        'full_expected_episodes':manifest['completed_episodes']==config['expected_episodes'],
        'no_physical_measurements':manifest['new_physical_measurements']==0,
        'worker_within_limit':0<=envelope['elapsed_seconds']<=limits['worker_seconds']+10,
        'whole_group_stopped':envelope['whole_process_group_stopped'],
        'aggregate_memory_within_16gib':0<envelope['peak_process_group_rss_bytes']<=16384*1024**2,
        'actual_descendant_timeout_test':json.loads((result/'process_group_guard.json').read_text())['passed'] is True}
    for name,item in manifest['artifacts'].items():
        path=PurePosixPath(name)
        if path.is_absolute() or '..' in path.parts or ':' in name or '\\' in name:raise ValueError('Unsafe manifest path.')
        checks['artifact:'+name]=digest(root/name)==item['sha256'] and (root/name).stat().st_size==item['bytes']
    checks['exact_output_inventory']={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}==set(manifest['artifacts'])|{'artifact_manifest.json','execution_environment.json'}
    checks['structural_checks_pass']=json.loads((root/'diagnostics.json').read_text())['all_structural_checks_pass'] is True
    ssh,target=network();accounting=ssh(target,'sacct -X -n -P -j '+shlex.quote(state['job_id'])+' -o JobID,State,ExitCode,ElapsedRaw,ReqMem,AllocCPUS,TimelimitRaw').decode()
    parents=[line.split('|') for line in accounting.splitlines() if line.split('|')[0]==state['job_id']]
    checks['terminal_scheduler_receipt']=(len(parents)==1 and parents[0][1:3]==['COMPLETED','0:0']
        and int(parents[0][3])<=limits['slurm_minutes']*60 and parents[0][4] in {'16384M','16G'}
        and parents[0][5:7]==['8',str(limits['slurm_minutes'])])
    active=ssh(target,'squeue -h -u '+shlex.quote(target['user'])+' -o %i').decode().splitlines()
    checks['no_active_stage_job']=state['job_id'] not in {row.strip() for row in active}
    if phase!='diagnostic':
        from result_transport import validate_descriptor,digest as file_digest
        part_directory=HERE/(phase+'_result_parts');descriptor_path=part_directory/'result_parts.json'
        descriptor=json.loads(descriptor_path.read_text())
        validate_descriptor(descriptor,{'phase':phase,'slurm_job_id':state['job_id'],'freeze_sha256':state['freeze_sha256']})
        checks['delivery_descriptor_unchanged']=digest(descriptor_path)==state['result_delivery_manifest_sha256']
        checks['complete_ordered_part_set']=descriptor['parts']==state['result_parts']
        checks['exact_physical_part_inventory']={p.name for p in part_directory.glob('*.zip')}=={row['name'] for row in descriptor['parts']}
        checks['all_physical_parts_unchanged']=all((part_directory/row['name']).stat().st_size==row['bytes']
            and file_digest(part_directory/row['name'])==row['sha256'] for row in descriptor['parts'])
        checks['aggregate_returned_ZIP_within256MiB']=descriptor['total_zip_bytes']<=256*1024**2
    audit={'phase':phase,'job_id':state['job_id'],'checked_at_utc':utc(),'checks':checks,
        'all_checks_pass':all(checks.values()),'slurm_accounting':accounting,
        'freeze_sha256':state['freeze_sha256'],'result_zip_sha256':state.get('result_zip_sha256'),'result_delivery_manifest_sha256':state.get('result_delivery_manifest_sha256'),
        'result_parts':state.get('result_parts',[])}
    write(HERE/(phase+'_final_audit.json'),audit)
    if not audit['all_checks_pass']:raise ValueError('Final stage audit failed; preserve evidence.')
    state.update(status='complete',final_audit_sha256=digest(HERE/(phase+'_final_audit.json')),completed_at_utc=utc());write(state_path,state)
    print(json.dumps({'phase':phase,'status':'complete','job_id':state['job_id'],'checks_passed':len(checks)}))

if __name__=='__main__':
    commands={'prepare':prepare,'submit':submit,'poll':poll,'collect':collect,'finalize':finalize}
    if len(sys.argv)!=3 or sys.argv[1] not in commands or sys.argv[2] not in LIMITS:raise SystemExit('dispatch.py prepare|submit|poll|collect|finalize diagnostic|validation|science')
    commands[sys.argv[1]](sys.argv[2])
