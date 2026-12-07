"""Checkpoint a complete audited phase before reclaiming redundant remote containers."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile,ZIP_DEFLATED

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'output'
def digest(p):return sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))

def main():
    phase=sys.argv[1] if len(sys.argv)==2 else ''
    if phase not in {'preflight','development','science'}:raise SystemExit('checkpoint_results.py preflight|development|science')
    state=read(HERE/(phase+'_state.json'));audit=read(HERE/(phase+'_audit.json'))
    if (state['status']!='complete' or not read(HERE/(phase+'_final_audit.json'))['all_checks_pass']
            or audit['status']!='pass' or audit.get('all_independent_checks_pass') is not True):
        raise ValueError('Complete independently verified stage required.')
    prefix='p5-experiment-0066-shared-pattern-learning-checkpoint-'+phase+'-part-'
    if list(OUT.glob(prefix+'*.zip')):raise ValueError('Preserve existing checkpoint.')
    files=[p for p in HERE.iterdir() if p.is_file() and p.suffix in {'.py','.md','.json','.txt','.png','.csv'}
        and (p.name.lower().startswith(phase+'_') or 'cache' in p.name.lower())]
    for folder in ['frozen_'+phase,phase+'_result','preparation_attempts','audit_attempts']:
        files.extend(p for p in (HERE/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    files.extend((HERE/(phase+'_result_parts')).glob('*.json'))
    groups=[];group=[];size=0
    for p in sorted(set(files)):
        n=p.stat().st_size
        if n>80*1024**2:raise ValueError('Single checkpoint member exceeds80MiB.')
        if group and size+n>80*1024**2:groups.append(group);group=[];size=0
        group.append(p);size+=n
    if group:groups.append(group)
    names=[prefix+f'{i:02d}.zip' for i in range(1,len(groups)+1)]
    inventory={p.relative_to(HERE).as_posix():{'component':name,'bytes':p.stat().st_size,'sha256':digest(p)} for name,g in zip(names,groups) for p in g}
    manifest={'schema':'p5_e66_complete_stage_checkpoint_v1','phase':phase,'experiment_number':66,
        'job_id':state['job_id'],'purpose':'Complete audited stage backup only; no future-stage admission or efficacy claim',
        'parts':names,'files':inventory}
    raw=(json.dumps(manifest,indent=2)+'\n').encode();OUT.mkdir(exist_ok=True);components=[]
    for name,g in zip(names,groups):
        p=OUT/name
        with ZipFile(p,'x',ZIP_DEFLATED) as archive:
            archive.writestr('CHECKPOINT_MANIFEST.json',raw)
            for member in g:archive.write(member,member.relative_to(HERE).as_posix())
        if p.stat().st_size>=95*1024**2:raise ValueError('Checkpoint exceeds GitHub-sized part cap.')
        with ZipFile(p) as archive:
            if archive.testzip() is not None or archive.read('CHECKPOINT_MANIFEST.json')!=raw:raise ValueError('Checkpoint CRC/manifest differs.')
            for member in g:
                if sha256(archive.read(member.relative_to(HERE).as_posix())).hexdigest()!=digest(member):raise ValueError('Checkpoint payload differs.')
        components.append({'path':str(p.resolve()),'bytes':p.stat().st_size,'sha256':digest(p)})
    path=HERE/('checkpoint_'+phase+'_manifest.json');path.write_bytes(raw)
    receipt={'schema':'p5_e66_stage_checkpoint_receipt_v1','phase':phase,'job_id':state['job_id'],
        'status':'verified_local_checkpoint','manifest_sha256':digest(path),'components':components,
        'members':len(inventory),'remote_verification_pending':True}
    (HERE/('checkpoint_'+phase+'_receipt.json')).write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps(receipt))

if __name__=='__main__':main()
