"""Reclaim four exact redundant remote files after local and GitHub backup checks."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile
import dispatch

HERE=Path(__file__).resolve().parent
P5=Path('C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5')
OLD=HERE.parent/'p5-planning-locust-1024'

def digest(path):
    value=sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024**2),b''):value.update(block)
    return value.hexdigest()

def main():
    action=sys.argv[1] if len(sys.argv)==2 else ''
    if action not in {'inspect','delete'}:raise SystemExit('reclaim_verified_copies.py inspect|delete')
    receipt_path=HERE/('remote_redundant_copy_'+action+'_receipt.json')
    if receipt_path.exists():raise ValueError('Preserve existing cleanup receipt; no repeat action.')
    backup=json.loads((HERE/'checkpoint_backup_verification.json').read_text())
    if not backup['verified']:raise ValueError('Verified GitHub backup receipt required.')
    rows={r['path']:r for r in backup['archives'] if r.get('verified')}
    candidates=[];job_ids=[];coverage=[]
    for root,phase,experiment,archive_name in [
        (OLD,'validation',64,'p5-experiment-0064-planning-locust-1024-part-01.zip'),
        (HERE,'diagnostic',65,'p5-experiment-0065-candidate-selection-repair-checkpoint-diagnostic-part-01.zip')]:
        state=json.loads((root/(phase+'_state.json')).read_text())
        final=json.loads((root/(phase+'_final_audit.json')).read_text())
        expected=f"research-factory-workers/studies/p5-{phase}-e{experiment}-"+state['freeze_sha256'][:16]
        if state['status']!='complete' or not final['all_checks_pass'] or state['remote_directory']!=expected:
            raise ValueError('Exact terminal job/source directory required.')
        job_ids.append(state['job_id']);archive_path='artifacts/'+archive_name;archive=P5/archive_path
        receipt=rows[archive_path]
        if digest(archive)!=receipt['sha256'] or archive.stat().st_size!=receipt['bytes']:raise ValueError('Verified backup archive changed.')
        result_zip=root/(phase+'_result.zip')
        if digest(result_zip)!=state['result_zip_sha256']:raise ValueError('Exact local original result ZIP required.')
        with ZipFile(archive) as saved,ZipFile(result_zip) as original:
            for member in original.namelist():
                value=original.read(member);name=phase+'_result/'+member
                if sha256(value).hexdigest()!=sha256(saved.read(name)).hexdigest():raise ValueError('Remote result payload absent from verified GitHub backup.')
            coverage.append({'job_id':state['job_id'],'archive_path':archive_path,'git_blob_sha':receipt['git_blob_sha'],
                'archive_sha256':receipt['sha256'],'verified_remote_commit':backup['verified_commit'],'all_result_members_covered':len(original.namelist())})
            candidates.append({'relative_path':expected+'/result.zip','sha256':digest(result_zip),'bytes':result_zip.stat().st_size})
            if experiment==65:
                input_zip=root/'diagnostic_input.zip'
                if digest(input_zip)!=state['input_zip_sha256']:raise ValueError('Exact local input ZIP required.')
                with ZipFile(input_zip) as inputs:
                    for member in inputs.namelist():
                        if sha256(inputs.read(member)).hexdigest()!=sha256(saved.read('frozen_diagnostic/'+member)).hexdigest():
                            raise ValueError('Frozen input member absent from verified backup.')
                prior=root/'frozen_diagnostic/data/E64_known_priors.npz'
                if digest(prior)!=sha256(saved.read('frozen_diagnostic/data/E64_known_priors.npz')).hexdigest():raise ValueError('Prior backup differs.')
                candidates.extend([
                    {'relative_path':expected+'/input.zip','sha256':digest(input_zip),'bytes':input_zip.stat().st_size},
                    {'relative_path':expected+'/stage/data/E64_known_priors.npz','sha256':digest(prior),'bytes':prior.stat().st_size}])
    request={'action':action,'candidates':candidates,'job_ids':job_ids}
    remote='''import hashlib,json,os,subprocess
from pathlib import Path
request=json.loads(REQUEST_LITERAL)
home=Path.home().resolve();observed=[]
active=subprocess.run(['squeue','-h','-u',str(os.getuid()),'-o','%i'],capture_output=True,text=True,check=True).stdout.split()
if set(active)&set(request['job_ids']):raise ValueError('A selected stage job is still active.')
for row in request['candidates']:
 relative=Path(row['relative_path'])
 if relative.is_absolute() or '..' in relative.parts:raise ValueError('Unsafe cleanup path.')
 path=home/relative
 if path.resolve()!=path or not path.is_relative_to(home/'research-factory-workers/studies') or path.is_symlink():raise ValueError('Cleanup resolution differs.')
 if not path.exists():observed.append(dict(row,present=False));continue
 if not path.is_file() or path.stat().st_uid!=os.getuid():raise ValueError('Cleanup candidate is not our regular file.')
 h=hashlib.sha256()
 with path.open('rb') as stream:
  for block in iter(lambda:stream.read(1048576),b''):h.update(block)
 if path.stat().st_size!=row['bytes'] or h.hexdigest()!=row['sha256']:raise ValueError('Cleanup source SHA/size differs.')
 observed.append(dict(row,present=True))
if request['action']=='delete':
 for row in observed:
  if row['present']:(home/row['relative_path']).unlink()
print(json.dumps({'action':request['action'],'verified_files':observed,'only_exact_regular_files':True,'unique_evidence_deleted':False}))
'''.replace('REQUEST_LITERAL',repr(json.dumps(request)))
    ssh,target=dispatch.network();response=json.loads(ssh(target,'"$HOME"/'+target['python']+' -',remote.encode()).decode())
    response.update(local_and_GitHub_backups=coverage,local_original_container_bytes_retained=True)
    receipt_path.write_text(json.dumps(response,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(response))

if __name__=='__main__':main()
