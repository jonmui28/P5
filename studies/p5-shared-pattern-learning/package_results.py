"""Complete independently audited E66 evidence in ordinary GitHub-sized ZIPs."""
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'output'
PREFIX='p5-experiment-0066-shared-pattern-learning-part-'
def digest(p):return sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))

def main():
    public=read(HERE/'public_summary.json');status=public['status']
    if (read(HERE/'preflight_state.json')['status']!='complete'
            or not read(HERE/'preflight_final_audit.json')['all_checks_pass']
            or read(HERE/'preflight_audit.json')['status']!='pass'):
        raise ValueError('Complete independently audited preflight evidence required.')
    if status=='science_complete':
        if (read(HERE/'development_state.json')['status']!='complete' or not read(HERE/'development_final_audit.json')['all_checks_pass']
                or read(HERE/'development_audit.json')['status']!='pass'):
            raise ValueError('Complete independently audited development evidence required.')
        if (read(HERE/'science_state.json')['status']!='complete' or not read(HERE/'science_final_audit.json')['all_checks_pass']
                or read(HERE/'science_audit.json')['status']!='pass'):
            raise ValueError('Complete independently audited scientific evidence required.')
    elif status not in {'prior_gate_nonpass','resource_nonpass','development_power_nonpass'}:
        raise ValueError('Pending or unknown final outcome cannot be packaged.')
    for name in ['FINDINGS.md','POST_RUN_REVIEW.md','CLOSURE.json']:
        if not (HERE/name).is_file():raise ValueError('Final report/review/closure required.')
    if list(OUT.glob(PREFIX+'*.zip')):raise ValueError('Preserve existing complete delivery.')
    notes='''# Experiment 66 complete evidence delivery

Start with FINDINGS.md and POST_RUN_REVIEW.md. Extract ALL numbered components
into the same empty directory. Each is an ordinary independent ZIP with the
same DELIVERY_MANIFEST.json mapping every path to component, size and SHA256.
Exact reviewed code/configuration is under frozen_preflight/, frozen_development/ and frozen_science/
when those phases were prepared. Collected outputs include every source field,
innovation, receipt, full-precision posterior/EI forecast and trajectory for the
phases that actually ran. Original returned ZIP containers remain retained
locally; their complete extracted members and delivery descriptors are backed
up here. No field or optimizer result is regenerated for packaging.

A prerequisite nonpass is preserved with its actual scope, not called an
optimization result. Known-pattern EI is an oracle diagnostic, not a performance
bound. Archive publication must be independently verified against GitHub Git
objects before the files are called remote backups. All prior grants stay closed.
'''
    (HERE/'PACKAGE_NOTES.md').write_text(notes,encoding='utf-8',newline='\n')
    suffixes={'.py','.md','.json','.png','.csv','.txt'}
    files=[p for p in HERE.iterdir() if p.is_file() and p.suffix in suffixes and p.name not in {'DELIVERY_MANIFEST.json','delivery_receipt.json'}]
    for folder in ['preparation_attempts','audit_attempts','frozen_preflight','preflight_result','frozen_development','development_result','frozen_science','science_result','reporting_source']:
        if (HERE/folder).is_dir():files.extend(p for p in (HERE/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    for folder in ['preflight_result_parts','development_result_parts','science_result_parts']:
        if (HERE/folder).is_dir():files.extend((HERE/folder).glob('*.json'))
    groups=[];group=[];size=0
    for p in sorted(set(files)):
        n=p.stat().st_size
        if n>80*1024**2:raise ValueError('Single member exceeds80MiB.')
        if group and size+n>80*1024**2:groups.append(group);group=[];size=0
        group.append(p);size+=n
    if group:groups.append(group)
    names=[PREFIX+f'{i:02d}.zip' for i in range(1,len(groups)+1)]
    inventory={p.relative_to(HERE).as_posix():{'component':name,'bytes':p.stat().st_size,'sha256':digest(p)} for name,group in zip(names,groups) for p in group}
    manifest={'schema':'p5_e66_complete_evidence_v1','experiment_number':66,'outcome':status,'parts':names,'files':inventory,
        'scientific_episodes':public.get('episodes',0),'independent_libraries':public.get('libraries',0)}
    raw=(json.dumps(manifest,indent=2)+'\n').encode();(HERE/'DELIVERY_MANIFEST.json').write_bytes(raw);OUT.mkdir(exist_ok=True)
    components=[]
    for name,group in zip(names,groups):
        p=OUT/name
        with ZipFile(p,'x',ZIP_DEFLATED) as archive:
            archive.writestr('DELIVERY_MANIFEST.json',raw)
            for member in group:archive.write(member,member.relative_to(HERE).as_posix())
        if p.stat().st_size>=95*1024**2:raise ValueError('ZIP exceeds GitHub-sized cap.')
        with ZipFile(p) as archive:
            if archive.testzip() is not None or len(archive.namelist())!=len(set(archive.namelist())) or archive.read('DELIVERY_MANIFEST.json')!=raw:
                raise ValueError('CRC/path/manifest mismatch.')
            for member in group:
                value=archive.read(member.relative_to(HERE).as_posix())
                if sha256(value).hexdigest()!=digest(member):raise ValueError('Backed-up member differs.')
        components.append({'path':str(p.resolve()),'bytes':p.stat().st_size,'sha256':digest(p),'members':len(group)+1})
    receipt={'status':'verified_local_complete_delivery','outcome':status,'components':components,
        'complete_payload_files':len(inventory),'manifest_sha256':digest(HERE/'DELIVERY_MANIFEST.json'),
        'remote_verification_pending':True,'scientific_episodes':public.get('episodes',0),'independent_libraries':public.get('libraries',0)}
    (HERE/'delivery_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps(receipt))

if __name__=='__main__':main()
