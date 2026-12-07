"""Exact inactive raw-container copies whose every member is GitHub-backed."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile
import dispatch

HERE=Path(__file__).resolve().parent
P5=Path('C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5')
ARCHIVES={'p5-experiment-count':'p5-experiment-count-v1.zip',
    'p5-information-location':'p5-information-location-v1.zip',
    'p5-realistic-synthetic':'p5-experimental-style-synthetic-v1.zip',
    'p5-repeated-kg':'p5-repeated-kg-full-budget-v1.zip',
    'p5-representation-diagnostic':'p5-representation-diagnostic-v1.zip',
    'p5-structure-conditions':'p5-structure-conditions-v1.zip'}
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def digest(p):
    h=sha256()
    with p.open('rb') as stream:
        for b in iter(lambda:stream.read(1024**2),b''):h.update(b)
    return h.hexdigest()
def member_digest(z,name):
    h=sha256();n=0
    with z.open(name) as stream:
        for b in iter(lambda:stream.read(1024**2),b''):h.update(b);n+=len(b)
    return n,h.hexdigest()

def main():
    action=sys.argv[1] if len(sys.argv)==2 else ''
    if action not in {'inspect','delete'}:raise SystemExit('inspect|delete')
    receipt=HERE/('historical_container_'+action+'_receipt.json')
    if receipt.exists():raise ValueError('Preserve existing receipt; no repeated cleanup.')
    old=read(HERE.parent/'p5-storage-cleanup-20261205/local_backup_verification.json')
    verified=read(P5/'artifacts/github-backup-verification.json')
    if not verified['verified']:raise ValueError('Verified GitHub backup required.')
    backups={r['path']:r for r in verified['archives'] if r.get('verified')};candidates=[];coverage=[]
    for row in old['studies']:
        name=row['study'];local=Path(row['local_result_zip']);rel='artifacts/'+ARCHIVES[name];archive=P5/rel;back=backups[rel]
        if local.stat().st_size!=row['local_result_zip_bytes'] or digest(local)!=row['local_result_zip_sha256']:
            raise ValueError('Original local raw container changed: '+name)
        if archive.stat().st_size!=back['bytes'] or digest(archive)!=back['sha256']:raise ValueError('GitHub-backed archive differs locally.')
        members=0
        with ZipFile(local) as source,ZipFile(archive) as saved:
            for info in source.infolist():
                if info.is_dir():continue
                n,h=member_digest(source,info.filename);m,g=member_digest(saved,'result/'+info.filename)
                if n!=m or h!=g:raise ValueError('Historical unique member is not preserved: '+info.filename)
                members+=1
        remote=row['remote_directory']+'/result.zip'
        if not any(remote.startswith('research-factory-workers/'+kind+'/p5-') for kind in ('studies','datasets','diagnostics')):
            raise ValueError('Unexpected exact historical target.')
        candidates.append({'relative_path':remote,'sha256':row['local_result_zip_sha256'],'bytes':row['local_result_zip_bytes'],
            'job_id':row['job_id'],'study':name})
        coverage.append({'study':name,'unique_members_verified':members,'archive':back})
    request={'action':action,'candidates':candidates}
    script='''import hashlib,json,os,subprocess
from pathlib import Path
r=json.loads(REQUEST_LITERAL);home=Path.home().resolve();observed=[]
active=subprocess.run(['squeue','-h','-u',str(os.getuid()),'-o','%i'],capture_output=True,text=True,check=True).stdout.split()
for row in r['candidates']:
 if row['job_id'] in active:raise ValueError('Historical job remains active.')
 rel=Path(row['relative_path']);p=home/rel
 if rel.is_absolute() or '..' in rel.parts or p.resolve()!=p or not p.is_relative_to(home/'research-factory-workers') or p.is_symlink():raise ValueError('Unsafe exact path.')
 if not p.is_file() or p.stat().st_uid!=os.getuid():raise ValueError('Owned regular file required.')
 h=hashlib.sha256()
 with p.open('rb') as stream:
  for b in iter(lambda:stream.read(1048576),b''):h.update(b)
 if p.stat().st_size!=row['bytes'] or h.hexdigest()!=row['sha256']:raise ValueError('Remote copy differs from retained original.')
 observed.append(row)
if r['action']=='delete':
 for row in observed:(home/row['relative_path']).unlink()
print(json.dumps({'action':r['action'],'verified_files':observed,'unique_evidence_deleted':False}))
'''.replace('REQUEST_LITERAL',repr(json.dumps(request)))
    ssh,target=dispatch.network();result=json.loads(ssh(target,'"$HOME"/'+target['python']+' -',script.encode()).decode())
    result.update(verified_remote_commit=verified['verified_commit'],backup_coverage=coverage,all_local_original_containers_retained=True)
    receipt.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'action':action,'files':len(candidates),'bytes':sum(r['bytes'] for r in candidates),
        'unique_members_verified':sum(r['unique_members_verified'] for r in coverage),'unique_evidence_deleted':False}))

if __name__=='__main__':main()
