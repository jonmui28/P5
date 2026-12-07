"""Two one-attempt allocations for reviewed Experiment66; no historical program reset."""
from datetime import datetime,timezone
from hashlib import sha256
import json
from pathlib import Path,PurePosixPath
import shlex
import sys
from zipfile import ZipFile,ZIP_DEFLATED

HERE=Path(__file__).resolve().parent
PROFILE=Path('C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/programs/locust-worker.json')
LIMITS={'preflight':{'cpus':8,'memory_mib':16384,'slurm_minutes':90,'worker_seconds':4800},
        'development':{'cpus':8,'memory_mib':16384,'slurm_minutes':45,'worker_seconds':2400},
        'science':{'cpus':8,'memory_mib':16384,'slurm_minutes':45,'worker_seconds':2400}}
RUNTIME=('generator.py','joint_gp.py','controller.py','worker.py','preflight_worker.py','resource_fixture.py')

def digest(path):return sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def write(path,value):Path(path).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
def utc():return datetime.now(timezone.utc).isoformat()
def paths(phase):
    if phase not in LIMITS:raise ValueError('Unknown stage.')
    return HERE/(phase+'_state.json'),HERE/('frozen_'+phase),HERE/(phase+'_input.zip'),HERE/(phase+'_result')
def network():
    from research_factory.ssh_campaign import _ssh,read_target
    return _ssh,read_target(PROFILE)

def scientific_gate(config):
    state=read(HERE/'preflight_state.json');audit=read(HERE/'preflight_audit.json')
    summary=read(HERE/'preflight_result/output/preflight_summary.json')
    if (state['status']!='complete' or audit.get('status')!='pass'
            or audit.get('all_independent_checks_pass') is not True
            or audit.get('scientific_admission_pass') is not True
            or summary.get('scientific_admission_pass') is not True):
        raise ValueError('Complete independently audited preflight admission required.')
    for key,path in {'preflight_summary_sha256':HERE/'preflight_result/output/preflight_summary.json',
            'preflight_config_sha256':HERE/'frozen_preflight/preflight_config.json',
            'preflight_manifest_sha256':HERE/'preflight_result/output/artifact_manifest.json'}.items():
        if audit[key]!=digest(path):raise ValueError('Changed prerequisite: '+key)
    n=audit['chosen_library_count']
    if n not in (128,256) or n!=summary['chosen_library_count'] or config['library_count']!=n:
        raise ValueError('Use exact admitted variance-only cohort, no fallback.')
    if (audit['model_specification']!=config['settings']['model_specification']
            or audit['policy_specification']!=config['settings']['policy_specification']
            or audit['scientific_spec_sha256']!=digest(HERE/'SCIENTIFIC_SPEC.json')):
        raise ValueError('Prerequisite model/policy/specification differs.')
    for name in RUNTIME:
        if (digest(HERE/name)!=digest(HERE/'frozen_preflight'/name)
                or config['implementation_sha256'][name]!=digest(HERE/name)
                or audit['implementation_sha256'][name]!=digest(HERE/name)):
            raise ValueError('Preflight-bound runtime changed: '+name)
    required={'preflight_audit.json','preflight_summary.json'}
    if not required<=set(config['inputs_sha256']):raise ValueError('Missing science prerequisite input bindings.')
    for name,expected in config['inputs_sha256'].items():
        if digest(HERE/name)!=expected:raise ValueError('Changed science input: '+name)

def prepare(phase):
    state_path,frozen,bundle,_=paths(phase)
    if state_path.exists() or frozen.exists() or bundle.exists():raise ValueError('Existing stage must be preserved.')
    review=read(HERE/(phase+'_review_approval.json'))
    if review.get('status')!='approved' or review.get('phase')!=phase or not 1<=review['formal_review_pass']<=3:
        raise ValueError('Exact-source independent stage approval required.')
    required=set(RUNTIME)|{'AUTHORIZATION.md','DESIGN.md','SCIENTIFIC_SPEC.json','STORAGE_PROFILE.json',
        'dispatch.py','remote_entry.py','result_transport.py','trajectory_verifier.py',phase+'_config.json',
        'test_dispatch.py','test_remote_entry.py','test_result_transport.py'}
    if phase!='preflight':required.update({'continuation_driver.py','OPERATIONAL_AMENDMENT.md','CONTINUATION_SPEC.json',
        'CONTINUATION_STORAGE_PROFILE.json','continuation_admission.json'})
    config=read(HERE/(phase+'_config.json'))
    required.update(config['inputs_sha256'])
    if not required<=set(review['sha256']):raise ValueError('Review omits required plan/source/config/guards.')
    for name,expected in review['sha256'].items():
        from result_transport import safe_name
        safe_name(name);path=(HERE/name).resolve()
        if not path.is_relative_to(HERE.resolve()) or digest(path)!=expected:raise ValueError('Changed reviewed file: '+name)
        if path.suffix.lower() in {'.npz','.npy','.mat','.zip'}:raise ValueError('Only code/configuration may be uploaded.')
    if config['phase']!=phase or config['implementation_sha256']!={n:digest(HERE/n) for n in RUNTIME}:
        raise ValueError('Wrong phase/runtime source map.')
    if phase!='preflight':
        from continuation_driver import validate_config,require_prerequisites
        validate_config(config);require_prerequisites(config)
    names=sorted(set(review['sha256'])|{phase+'_review_approval.json','REVIEW.md'})
    if any(not (HERE/n).is_file() for n in names):raise ValueError('Complete reviewed packet required before freezing.')
    if sum((HERE/n).stat().st_size for n in names)>8*1024**2:raise ValueError('Code-only bundle exceeds8MiB.')
    frozen.mkdir()
    for name in names:
        dest=frozen/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((HERE/name).read_bytes())
    from result_transport import LIMITS as delivery_limits
    freeze={'experiment_number':66,'phase':phase,'limits':LIMITS[phase],'prepared_at_utc':utc(),
        'maximum_submitted_jobs':1,'remote_inputs':{},'archive_layout':{'format':'p5_bounded_result_parts_v1',**delivery_limits},
        'inputs_sha256':{p.relative_to(frozen).as_posix():digest(p) for p in frozen.rglob('*') if p.is_file()}}
    write(frozen/'freeze.json',freeze)
    with ZipFile(bundle,'x',ZIP_DEFLATED) as archive:
        for p in sorted(frozen.rglob('*')):
            if p.is_file():archive.write(p,p.relative_to(frozen).as_posix())
    if bundle.stat().st_size>8*1024**2:raise ValueError('Input archive exceeds8MiB.')
    state={'phase':phase,'status':'prepared','submitted_jobs':0,'job_id':None,'prepared_at_utc':utc(),
        'freeze_sha256':digest(frozen/'freeze.json'),'input_zip_sha256':digest(bundle),'limits':LIMITS[phase],
        'remote_directory':'research-factory-workers/studies/p5-'+phase+'-e66-'+digest(frozen/'freeze.json')[:16]}
    write(state_path,state);print(json.dumps(state))

def submit(phase):
    state_path,frozen,bundle,_=paths(phase);state=read(state_path)
    if state['status']!='prepared' or state['submitted_jobs']!=0:raise ValueError('Stage start consumed or uncertain.')
    if digest(frozen/'freeze.json')!=state['freeze_sha256'] or digest(bundle)!=state['input_zip_sha256']:
        raise ValueError('Frozen payload changed.')
    sys.path.insert(0,str(HERE.parent/'p5-spectral-replication'))
    from quota_preflight import read_quota
    floor=384 if phase=='preflight' else 512
    ssh,target=network();quota=read_quota(target,minimum_free_mib=floor,allow_small_archive=True)
    write(HERE/(phase+'_quota_preflight.json'),quota)
    if not quota['headroom_passes']:raise ValueError(f'Locust HOME{floor}MiB floor not met; no start consumed.')
    remote=shlex.quote(state['remote_directory']);python='"$HOME"/'+target['python'];limits=LIMITS[phase]
    job=f'umask 077; {python} -m zipfile -e input.zip stage && cd stage && PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 {python} remote_entry.py'
    args=['sbatch','--parsable',f"--account={target['account']}",f"--partition={target['partition']}",f"--qos={target['qos']}",
        f"--time={limits['slurm_minutes']}",'--nodes=1','--ntasks=1','--cpus-per-task=8','--mem=16384M','--no-requeue',
        f'--job-name=p5-e66-{phase}','--output=slurm.log','--wrap',job]
    command=(f'umask 077; mkdir -p {remote} && cd {remote} || exit 1; '
        'if test -s job-id; then cat job-id; exit; fi; '
        'if ! mkdir submitting 2>/dev/null; then echo "Submission uncertain; inspect receipt." >&2; exit 1; fi; '
        f'cat >input.zip && {python} -m zipfile -t input.zip >/dev/null && {shlex.join(args)} >job-id.tmp && mv job-id.tmp job-id && cat job-id')
    state.update(status='submitting',submitted_jobs=1,submission_attempt_at_utc=utc());write(state_path,state)
    try:
        raw=ssh(target,command,bundle.read_bytes()).decode().strip();job=raw.split(';')[0]
        if not job.isascii() or not job.isdigit():raise ValueError('Invalid job receipt: '+raw)
        state.update(status='submitted',job_id=job);write(state_path,state)
    except Exception as exc:
        state.update(status='submission_uncertain',error=repr(exc));write(state_path,state);raise
    print(json.dumps(state))

def poll(phase):
    state=read(paths(phase)[0]);ssh,target=network();remote=shlex.quote(state['remote_directory'])
    if not state.get('job_id'):raise ValueError('Missing receipt; do not resubmit uncertain start.')
    command=(f'cd {remote} && sacct -X -n -P -j '+shlex.quote(state['job_id'])+' -o JobID,State,ExitCode,Elapsed,ReqMem,AllocCPUS; '
        'if test -s result_parts.json; then echo RESULT_READY; fi; '
        'if test -s terminal_failure.json; then cat terminal_failure.json; fi; '
        'if test -s progress.json; then tail -n 3 progress.json; fi')
    print(ssh(target,command).decode())

def collect(phase):
    import tempfile
    from result_transport import validate_descriptor,extract,download_part,strict_loads
    state_path,_,_,destination=paths(phase);state=read(state_path)
    if not state.get('job_id') or destination.exists():raise ValueError('Missing receipt or results already collected.')
    ssh,target=network();remote=shlex.quote(state['remote_directory']);raw=ssh(target,f'cd {remote} && cat result_parts.json')
    if len(raw)>4*1024**2:raise ValueError('Descriptor exceeds4MiB.')
    descriptor=strict_loads(raw);binding={'phase':phase,'slurm_job_id':state['job_id'],'freeze_sha256':state['freeze_sha256']}
    layout=read(HERE/('frozen_'+phase)/'freeze.json')['archive_layout'];dl={k:v for k,v in layout.items() if k!='format'}
    validate_descriptor(descriptor,binding,dl);parts=HERE/(phase+'_result_parts');parts.mkdir(exist_ok=True)
    dp=parts/'result_parts.json'
    if dp.exists() and dp.read_bytes()!=raw:raise ValueError('Changed cached descriptor.')
    if not dp.exists():dp.write_bytes(raw)
    for row in descriptor['parts']:
        path=parts/row['name']
        if path.exists():
            if path.stat().st_size!=row['bytes'] or digest(path)!=row['sha256']:raise ValueError('Changed cached part.')
            continue
        temp=path.with_suffix('.zip.partial');i=1
        while temp.exists():i+=1;temp=path.with_suffix('.zip.attempt'+str(i)+'.partial')
        download_part(target,f'cd {remote} && cat '+shlex.quote(row['name']),temp,row['bytes'],row['sha256']);temp.rename(path)
    staging=Path(tempfile.mkdtemp(prefix=phase+'_collection_',dir=HERE))/'result'
    inventory=extract(descriptor,parts,staging,binding,dl);envelope=read(staging/'remote_result.json')
    expected=envelope['files_sha256']
    if (any(envelope[k]!=v for k,v in binding.items()) or envelope['status'] not in {'complete','failed','timeout'}
            or (envelope['status']=='complete' and envelope['returncode']!=0)
            or not envelope['whole_process_group_stopped'] or envelope['raw_outputs_in_home']
            or set(inventory)!=set(expected)|{'remote_result.json'}
            or any(inventory[n]['sha256']!=v for n,v in expected.items())):
        raise ValueError('Result envelope/inventory/source/job differs.')
    staging.rename(destination)
    state.update(status='collected',worker_status=envelope['status'],result_delivery_manifest_sha256=digest(dp),
        result_parts=descriptor['parts'],aggregate_returned_zip_bytes=descriptor['total_zip_bytes'],collected_at_utc=utc())
    write(state_path,state);print(json.dumps({'phase':phase,'status':'collected','worker_status':envelope['status'],
        'parts':len(descriptor['parts']),'aggregate_zip_bytes':descriptor['total_zip_bytes'],'files':len(expected)}))

def finalize(phase):
    state_path,frozen,_,result=paths(phase);state=read(state_path);root=result/'output'
    if state['status']!='collected' or state['worker_status']!='complete':raise ValueError('Successful collected worker required.')
    manifest=read(root/'artifact_manifest.json');env=read(root/'execution_environment.json')
    config=read(frozen/(phase+'_config.json'));envelope=read(result/'remote_result.json')
    checks={'manifest_bound':env['artifact_manifest_sha256']==digest(root/'artifact_manifest.json'),
        'config_bound':manifest['config_sha256']==digest(frozen/(phase+'_config.json')),
        'implementation_bound':manifest['implementation_sha256']==config['implementation_sha256'],
        'input_pins_bound':manifest['input_sha256']==config['inputs_sha256'],
        'no_physical_measurements':manifest['new_physical_measurements']==0,
        'worker_within_limit':0<=envelope['elapsed_seconds']<=state['limits']['worker_seconds']+10,
        'whole_group_stopped':envelope['whole_process_group_stopped'],
        'aggregate_memory_below12GiB':0<envelope['peak_process_group_rss_bytes']<=12*1024**3,
        'actual_descendant_timeout_test':read(result/'process_group_guard.json')['passed'] is True}
    if phase!='preflight':
        checks['full_expected_episodes']=manifest['completed_episodes']==config['expected_episodes']
        checks['operational_source_bound']=manifest['operational_sha256']==config['operational_sha256']
    else:
        summary=read(root/'preflight_summary.json')
        checks['completed_preflight_scope']=(summary['completed'] is True and summary['scientific_fields_generated']==0
            and manifest['completed_episodes']==summary['completed_episodes']
            and 0<=summary['completed_episodes']<=config['expected_episodes'])
    from result_transport import safe_name,validate_descriptor
    for name,item in manifest['artifacts'].items():
        safe_name(name);checks['artifact:'+name]=digest(root/name)==item['sha256'] and (root/name).stat().st_size==item['bytes']
    checks['exact_output_inventory']={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}==set(manifest['artifacts'])|{'artifact_manifest.json','execution_environment.json'}
    checks['structural_checks_pass']=read(root/'diagnostics.json')['all_structural_checks_pass'] is True
    parts=HERE/(phase+'_result_parts');descriptor=read(parts/'result_parts.json')
    layout=read(frozen/'freeze.json')['archive_layout'];dl={k:v for k,v in layout.items() if k!='format'}
    validate_descriptor(descriptor,{'phase':phase,'slurm_job_id':state['job_id'],'freeze_sha256':state['freeze_sha256']},dl)
    checks['delivery_descriptor_unchanged']=digest(parts/'result_parts.json')==state['result_delivery_manifest_sha256']
    checks['exact_part_inventory']={p.name for p in parts.glob('*.zip')}=={r['name'] for r in descriptor['parts']}
    checks['physical_parts_unchanged']=descriptor['parts']==state['result_parts'] and all(
        (parts/r['name']).stat().st_size==r['bytes'] and digest(parts/r['name'])==r['sha256'] for r in descriptor['parts'])
    ssh,target=network();accounting=ssh(target,'sacct -X -n -P -j '+shlex.quote(state['job_id'])+' -o JobID,State,ExitCode,ElapsedRaw,ReqMem,AllocCPUS,TimelimitRaw').decode()
    rows=[line.split('|') for line in accounting.splitlines() if line.split('|')[0]==state['job_id']]
    checks['terminal_scheduler_receipt']=len(rows)==1 and rows[0][1:3]==['COMPLETED','0:0'] and int(rows[0][3])<=state['limits']['slurm_minutes']*60 and rows[0][4] in {'16384M','16G'} and rows[0][5:7]==['8',str(state['limits']['slurm_minutes'])]
    checks['no_active_stage_job']=state['job_id'] not in ssh(target,'squeue -h -u '+shlex.quote(target['user'])+' -o %i').decode().split()
    audit={'phase':phase,'job_id':state['job_id'],'checked_at_utc':utc(),'checks':checks,'all_checks_pass':all(checks.values()),
        'slurm_accounting':accounting,'freeze_sha256':state['freeze_sha256'],
        'result_delivery_manifest_sha256':state['result_delivery_manifest_sha256'],'result_parts':state['result_parts']}
    write(HERE/(phase+'_final_audit.json'),audit)
    if not audit['all_checks_pass']:raise ValueError('Final audit failed; preserve evidence.')
    state.update(status='complete',final_audit_sha256=digest(HERE/(phase+'_final_audit.json')),completed_at_utc=utc());write(state_path,state)
    print(json.dumps({'phase':phase,'status':'complete','job_id':state['job_id'],'checks_passed':len(checks)}))

if __name__=='__main__':
    commands={'prepare':prepare,'submit':submit,'poll':poll,'collect':collect,'finalize':finalize}
    if len(sys.argv)!=3 or sys.argv[1] not in commands or sys.argv[2] not in LIMITS:raise SystemExit('dispatch.py prepare|submit|poll|collect|finalize preflight|development|science')
    commands[sys.argv[1]](sys.argv[2])
