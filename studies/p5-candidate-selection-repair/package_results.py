"""Deliver complete audited data in independent GitHub-sized ZIP components."""
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'output'
PREFIX='p5-experiment-0065-candidate-selection-repair-part-'
PART_LOGICAL_LIMIT=80*1024**2
PART_PHYSICAL_LIMIT=95*1024**2

def digest(path):return sha256(Path(path).read_bytes()).hexdigest()
def read(name):return json.loads((HERE/name).read_text())

def main():
    public=read('public_summary.json');phase='validation' if (HERE/'validation_state.json').exists() else 'diagnostic'
    state=read(phase+'_state.json');artifact=read(phase+'_final_audit.json');audit=read(phase+'_audit.json')
    if state['status']!='complete' or not artifact['all_checks_pass'] or audit['status'] not in {'pass','not_passed'}:
        raise ValueError('Completed and independently verified numerical stage required.')
    if not (HERE/'FINDINGS.md').exists():raise ValueError('Final findings required; do not package a pending scientific study.')
    if public['status']=='science_complete':
        if (read('science_state.json')['status']!='complete' or not read('science_final_audit.json')['all_checks_pass']
                or read('science_audit.json')['status']!='pass'):
            raise ValueError('Full completed scientific stage and both audits required.')
    elif public['status'] not in {'predev_resource_stop','numerical_nonpass','fake_rehearsal_admission_stop','fake_rehearsal_resource_nonpass','repair_resource_stop','execution_failure'}:
        raise ValueError('Unexpected final workflow outcome.')
    if not (HERE/'POST_RUN_REVIEW.md').is_file():raise ValueError('Independent final interpretation required.')
    if list(OUT.glob(PREFIX+'*.zip')):raise ValueError('Preserve existing delivery; never overwrite components.')
    notes=('''# Experiment 65: complete evidence delivery

Start with FINDINGS.md, VALIDATION_FINDINGS.md and POST_RUN_REVIEW.md.
Each numbered component is an independent standard ZIP. Extract ALL components
into the same empty directory to recover the complete study. The repeated
DELIVERY_MANIFEST.json is byte-identical in every part and maps every original
relative path to its component, byte count and SHA256. No concatenation utility
or specialized split-archive software is needed.

frozen_diagnostic/, frozen_validation/ and frozen_science/ contain the exact reviewed payloads when
the corresponding stage was prepared. diagnostic_result/, validation_result/ and science_result/
contain complete collected artifacts for stages that ran. Remote wrapper ZIP
bytes remain retained separately in the working repository; the components
preserve their extracted members and exact file hashes. No scientific field is
regenerated for delivery.

All collected Locust output members are included. The timing-profile alias
inventory preserves each original logical path and its exact canonical bytes;
episode histories resolve complete decisions from canonical commitment JSONL.
reporting_source/ preserves the pre-run reporting helper. Retained
hypothetical audit coverage is explicitly limited in the independent certificates.
Only saved algorithmic fantasy streams are replayed for audit, never new
scientific ground-truth draws or fits.

Each component is capped below95MiB for ordinary GitHub storage. Artifacts and
their receipt must be verified on GitHub after publication before calling them
remote backups. No automatic additional job or altered statistical gate follows.
''')
    (HERE/'PACKAGE_NOTES.md').write_text(notes,encoding='utf-8')
    suffixes={'.py','.md','.json','.png','.csv','.txt'}
    files=[path for path in HERE.iterdir() if path.is_file() and path.suffix in suffixes
        and path.name not in {'DELIVERY_MANIFEST.json','delivery_receipt.json'}]
    for folder in ['preparation_attempts','data','lineage_source','frozen_diagnostic','diagnostic_result','frozen_validation','validation_result','frozen_science','science_result','reporting_source']:
        root=HERE/folder
        if root.is_dir():files.extend(path for path in root.rglob('*') if path.is_file() and '__pycache__' not in path.parts)
    for folder in ['validation_result_parts','science_result_parts']:
        root=HERE/folder
        if root.is_dir():files.extend(path for path in root.glob('*.json') if path.is_file())
    attempts=HERE/'resource_attempts'
    if attempts.is_dir():files.extend(path for path in attempts.rglob('*') if path.is_file() and path.suffix in suffixes and '__pycache__' not in path.parts)
    files=sorted(set(files));groups=[];current=[];size=0
    for path in files:
        length=path.stat().st_size
        if length>PART_LOGICAL_LIMIT:raise ValueError('Single evidence member needs an explicit large-file delivery: '+str(path))
        if current and size+length>PART_LOGICAL_LIMIT:groups.append(current);current=[];size=0
        current.append(path);size+=length
    if current:groups.append(current)
    inventory={}
    names=[PREFIX+f'{index:02d}.zip' for index in range(1,len(groups)+1)]
    for name,group in zip(names,groups):
        for path in group:inventory[path.relative_to(HERE).as_posix()]={'component':name,'bytes':path.stat().st_size,'sha256':digest(path)}
    manifest={'schema_version':1,'outcome':public['status'],'parts':names,'files':inventory,
        'scientific_optimization_episodes':public.get('episodes',0),'independent_libraries':public.get('libraries',0)}
    manifest_bytes=(json.dumps(manifest,indent=2)+'\n').encode()
    (HERE/'DELIVERY_MANIFEST.json').write_bytes(manifest_bytes);OUT.mkdir(exist_ok=True)
    receipts=[]
    for name,group in zip(names,groups):
        destination=OUT/name
        with ZipFile(destination,'x',ZIP_DEFLATED) as archive:
            archive.writestr('DELIVERY_MANIFEST.json',manifest_bytes)
            for path in group:archive.write(path,path.relative_to(HERE).as_posix())
        if destination.stat().st_size>=PART_PHYSICAL_LIMIT:raise ValueError('Delivery component exceeds GitHub-sized cap.')
        with ZipFile(destination) as archive:
            if archive.testzip() is not None or len(archive.namelist())!=len(set(archive.namelist())):raise ValueError('ZIP CRC/path validation failed.')
            if archive.read('DELIVERY_MANIFEST.json')!=manifest_bytes:raise ValueError('Manifest differs across components.')
            for path in group:
                relative=path.relative_to(HERE).as_posix();data=archive.read(relative);item=inventory[relative]
                if len(data)!=item['bytes'] or sha256(data).hexdigest()!=item['sha256']:raise ValueError('Delivery evidence differs: '+relative)
        receipts.append({'path':str(destination.resolve()),'bytes':destination.stat().st_size,'sha256':digest(destination),'members':len(group)+1})
    receipt={'status':'complete_verified_delivery','outcome':public['status'],'components':receipts,
        'complete_payload_files':len(inventory),'manifest_sha256':digest(HERE/'DELIVERY_MANIFEST.json'),
        'scientific_optimization_episodes':public.get('episodes',0),'independent_libraries':public.get('libraries',0)}
    (HERE/'delivery_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt))

if __name__=='__main__':main()
