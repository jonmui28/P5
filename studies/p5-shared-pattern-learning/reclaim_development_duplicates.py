"""Reclaim only exact owned inactive E66 copies with verified complete GitHub evidence."""
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile
import dispatch

HERE=Path(__file__).resolve().parent
OLD=HERE
P5=Path('C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5')
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def digest(p):return sha256(p.read_bytes()).hexdigest()

def main():
    checkpoint=read(HERE/'checkpoint_development_receipt.json')
    if checkpoint['remote_verification_pending']:raise ValueError('GitHub checkpoint verification required.')
    if digest(HERE/'checkpoint_development_manifest.json')!=checkpoint['manifest_sha256']:raise ValueError('Checkpoint manifest changed.')
    action=sys.argv[1] if len(sys.argv)==2 else ''
    if action not in {'inspect','delete'}:raise SystemExit('inspect|delete')
    receipt=HERE/('reclaim_development_'+action+'_receipt.json')
    if receipt.exists():raise ValueError('Preserve existing cleanup receipt.')
    state=read(OLD/'development_state.json');final=read(OLD/'development_final_audit.json');audit=read(OLD/'development_audit.json')
    if state['status']!='complete' or not final['all_checks_pass'] or audit['status']!='pass':raise ValueError('Completed audited E66 development required.')
    remote='research-factory-workers/studies/p5-development-e66-'+state['freeze_sha256'][:16]
    if state['remote_directory']!=remote:raise ValueError('Unexpected exact E66 directory.')
    backup=read(P5/'artifacts/github-backup-verification.json');manifest=read(OLD/'checkpoint_development_manifest.json')
    if not backup['verified']:raise ValueError('GitHub archive verification required.')
    verified={r['path']:r for r in backup['archives'] if r.get('verified')};proofs=[]
    required={};candidates=[]
    def bind(local,relative,member):
        item=manifest['files'][member]
        if item['sha256']!=digest(local) or item['bytes']!=local.stat().st_size:raise ValueError('Local evidence differs from archived inventory: '+member)
        required[member]=item
        candidates.append({'relative_path':remote+'/'+relative,'sha256':digest(local),'bytes':local.stat().st_size})
    frozen=OLD/'frozen_development'
    for p in sorted(frozen.rglob('*')):
        if p.is_file():bind(p,'stage/'+p.relative_to(frozen).as_posix(),'frozen_development/'+p.relative_to(frozen).as_posix())
    input_zip=OLD/'development_input.zip'
    if digest(input_zip)!=state['input_zip_sha256']:raise ValueError('Original local input ZIP changed.')
    with ZipFile(input_zip) as archive:
        for name in archive.namelist():
            item=required['frozen_development/'+name]
            if sha256(archive.read(name)).hexdigest()!=item['sha256']:raise ValueError('Original input ZIP is not fully backed up.')
    candidates.append({'relative_path':remote+'/input.zip','sha256':digest(input_zip),'bytes':input_zip.stat().st_size})
    descriptor_path=OLD/'development_result_parts/result_parts.json';descriptor=read(descriptor_path)
    if digest(descriptor_path)!=state['result_delivery_manifest_sha256'] or descriptor['parts']!=state['result_parts']:raise ValueError('Original result descriptor changed.')
    bind(descriptor_path,'result_parts.json','development_result_parts/result_parts.json')
    for name,item in descriptor['delivery']['inventory'].items():
        member='development_result/'+name;entry=manifest['files'][member]
        if item['bytes']!=entry['bytes'] or item['sha256']!=entry['sha256']:raise ValueError('Unique returned evidence not covered.')
        required[member]=entry
    sys.path.insert(0,str(OLD))
    from result_transport import META,encoded
    for row in descriptor['parts']:
        p=OLD/'development_result_parts'/row['name']
        if p.stat().st_size!=row['bytes'] or digest(p)!=row['sha256']:raise ValueError('Original local result ZIP differs.')
        with ZipFile(p) as archive:
            if archive.read(META)!=encoded(descriptor['delivery']):raise ValueError('Repeated metadata not reconstructible.')
        candidates.append({'relative_path':remote+'/'+row['name'],'sha256':row['sha256'],'bytes':row['bytes']})
    with ExitStack() as stack:
        archives={}
        for name in sorted({r['component'] for r in required.values()}):
            path=P5/'artifacts'/name;row=verified['artifacts/'+name]
            if path.stat().st_size!=row['bytes'] or digest(path)!=row['sha256']:raise ValueError('GitHub-backed archive differs locally.')
            archives[name]=stack.enter_context(ZipFile(path));proofs.append(row)
        for name,item in required.items():
            h=sha256();n=0
            with archives[item['component']].open(name) as stream:
                for b in iter(lambda:stream.read(1024**2),b''):h.update(b);n+=len(b)
            if n!=item['bytes'] or h.hexdigest()!=item['sha256']:raise ValueError('Backed-up member differs: '+name)
    request={'action':action,'candidates':candidates,'job_id':state['job_id'],'exact_directory':remote}
    script='''import hashlib,json,os,subprocess
from pathlib import Path
r=json.loads(REQUEST_LITERAL);home=Path.home().resolve();base=home/r['exact_directory'];observed=[]
active=subprocess.run(['squeue','-h','-u',str(os.getuid()),'-o','%i'],capture_output=True,text=True,check=True).stdout.split()
if r['job_id'] in active:raise ValueError('Job remains active.')
for row in r['candidates']:
 rel=Path(row['relative_path']);p=home/rel
 if rel.is_absolute() or '..' in rel.parts or p.resolve()!=p or not p.is_relative_to(base) or p.is_symlink():raise ValueError('Unsafe exact path.')
 if not p.is_file() or p.stat().st_uid!=os.getuid():raise ValueError('Exact owned regular file required.')
 h=hashlib.sha256()
 with p.open('rb') as stream:
  for b in iter(lambda:stream.read(1048576),b''):h.update(b)
 if p.stat().st_size!=row['bytes'] or h.hexdigest()!=row['sha256']:raise ValueError('Remote duplicate differs.')
 observed.append(row)
if r['action']=='delete':
 for row in observed:(home/row['relative_path']).unlink()
print(json.dumps({'action':r['action'],'verified_files':observed,'unique_evidence_deleted':False}))
'''.replace('REQUEST_LITERAL',repr(json.dumps(request)))
    ssh,target=dispatch.network();result=json.loads(ssh(target,'"$HOME"/'+target['python']+' -',script.encode()).decode())
    result.update(verified_remote_commit=backup['verified_commit'],backup_archives=proofs,
        all_original_local_files_and_containers_retained=True,unique_members_covered=len(required))
    receipt.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'action':action,'verified_files':len(candidates),'bytes':sum(r['bytes'] for r in candidates),
        'unique_members_covered':len(required),'unique_evidence_deleted':False}))

if __name__=='__main__':main()
