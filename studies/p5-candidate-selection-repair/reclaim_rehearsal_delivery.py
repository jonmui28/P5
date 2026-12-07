"""Reclaim only backed-up result parts after a complete validated rehearsal."""
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile
import dispatch
from result_transport import digest,validate_descriptor,encoded,META

HERE=Path(__file__).resolve().parent
P5=Path('C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5')

def main():
    action=sys.argv[1] if len(sys.argv)==2 else ''
    if action not in {'inspect','delete'}:raise SystemExit('reclaim_rehearsal_delivery.py inspect|delete')
    receipt_path=HERE/('remote_rehearsal_delivery_'+action+'_receipt.json')
    if receipt_path.exists():raise ValueError('Preserve existing receipt; no repeated cleanup action.')
    state=json.loads((HERE/'validation_state.json').read_text())
    audit=json.loads((HERE/'validation_audit.json').read_text())
    final=json.loads((HERE/'validation_final_audit.json').read_text())
    if (state['status']!='complete' or not final['all_checks_pass'] or audit['status']!='pass'
            or audit['all_phase1_checks_pass'] is not True):raise ValueError('Complete independently passing rehearsal required.')
    expected='research-factory-workers/studies/p5-validation-e65-'+state['freeze_sha256'][:16]
    if state['remote_directory']!=expected:raise ValueError('Unexpected exact stage directory.')
    parts_directory=HERE/'validation_result_parts';descriptor_path=parts_directory/'result_parts.json'
    descriptor=json.loads(descriptor_path.read_text())
    validate_descriptor(descriptor,{'phase':'validation','slurm_job_id':state['job_id'],'freeze_sha256':state['freeze_sha256']})
    if digest(descriptor_path)!=state['result_delivery_manifest_sha256'] or descriptor['parts']!=state['result_parts']:
        raise ValueError('Returned delivery metadata changed.')
    checkpoint=json.loads((HERE/'checkpoint_validation_receipt.json').read_text())
    if checkpoint['remote_verification_pending']:raise ValueError('GitHub checkpoint verification required.')
    manifest=json.loads((HERE/'checkpoint_validation_manifest.json').read_text())
    if digest(HERE/'checkpoint_validation_manifest.json')!=checkpoint['manifest_sha256']:raise ValueError('Checkpoint manifest changed.')
    backup=json.loads((HERE/'checkpoint_backup_verification.json').read_text())
    verified={row['path']:row for row in backup['archives'] if row.get('verified')};coverage=[]
    with ExitStack() as stack:
        archives={}
        for name in manifest['parts']:
            path=P5/'artifacts'/name;row=verified['artifacts/'+name]
            if path.stat().st_size!=row['bytes'] or digest(path)!=row['sha256']:raise ValueError('Verified GitHub checkpoint differs locally.')
            archive=stack.enter_context(ZipFile(path));archives[name]=archive
            if archive.read('CHECKPOINT_MANIFEST.json')!=(HERE/'checkpoint_validation_manifest.json').read_bytes():
                raise ValueError('Archive checkpoint inventory differs.')
            coverage.append(row)
        expected_members={'validation_result/'+name:item for name,item in descriptor['delivery']['inventory'].items()}
        expected_members['validation_result_parts/result_parts.json']={'bytes':descriptor_path.stat().st_size,'sha256':digest(descriptor_path)}
        for name,item in expected_members.items():
            entry=manifest['files'][name]
            if entry['sha256']!=item['sha256'] or entry['bytes']!=item['bytes']:raise ValueError('Checkpoint omits/differs from returned evidence.')
            value=sha256();n=0
            with archives[entry['part']].open(name) as stream:
                for chunk in iter(lambda:stream.read(1024**2),b''):value.update(chunk);n+=len(chunk)
            if n!=item['bytes'] or value.hexdigest()!=item['sha256']:raise ValueError('Actual backed-up member differs.')
    candidates=[]
    for row in descriptor['parts']:
        local=parts_directory/row['name']
        if local.stat().st_size!=row['bytes'] or digest(local)!=row['sha256']:raise ValueError('Exact local returned part is not retained.')
        with ZipFile(local) as archive:
            if archive.read(META)!=encoded(descriptor['delivery']):raise ValueError('Part manifest is not reconstructible from backed-up descriptor.')
        candidates.append({'relative_path':expected+'/'+row['name'],'sha256':row['sha256'],'bytes':row['bytes']})
    candidates.append({'relative_path':expected+'/result_parts.json','sha256':digest(descriptor_path),'bytes':descriptor_path.stat().st_size})
    request={'action':action,'candidates':candidates,'job_id':state['job_id']}
    script='''import hashlib,json,os,subprocess
from pathlib import Path
r=json.loads(REQUEST_LITERAL);home=Path.home().resolve();observed=[]
active=subprocess.run(['squeue','-h','-u',str(os.getuid()),'-o','%i'],capture_output=True,text=True,check=True).stdout.split()
if r['job_id'] in active:raise ValueError('Stage job remains active.')
for row in r['candidates']:
 rel=Path(row['relative_path']);p=home/rel
 if rel.is_absolute() or '..' in rel.parts or p.resolve()!=p or not p.is_relative_to(home/'research-factory-workers/studies') or p.is_symlink():raise ValueError('Unsafe exact cleanup path.')
 if not p.is_file() or p.stat().st_uid!=os.getuid():raise ValueError('Exact owned regular remote file required.')
 h=hashlib.sha256()
 with p.open('rb') as stream:
  for b in iter(lambda:stream.read(1048576),b''):h.update(b)
 if p.stat().st_size!=row['bytes'] or h.hexdigest()!=row['sha256']:raise ValueError('Remote part differs from retained local original.')
 observed.append(row)
if r['action']=='delete':
 for row in observed:(home/row['relative_path']).unlink()
print(json.dumps({'action':r['action'],'verified_files':observed,'unique_evidence_deleted':False}))
'''.replace('REQUEST_LITERAL',repr(json.dumps(request)))
    ssh,target=dispatch.network();result=json.loads(ssh(target,'"$HOME"/'+target['python']+' -',script.encode()).decode())
    result.update(verified_remote_commit=backup['verified_commit'],backup_archives=coverage,
                  all_original_local_parts_retained=True,all_unique_members_backed_up=len(expected_members))
    receipt_path.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))

if __name__=='__main__':main()
