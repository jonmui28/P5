"""Back up one complete audited stage before reclaiming redundant remote copies."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile,ZIP_DEFLATED

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'output'
PREFIX='p5-experiment-0065-candidate-selection-repair-checkpoint-'

def digest(path):return sha256(Path(path).read_bytes()).hexdigest()
def read(name):return json.loads((HERE/name).read_text(encoding='utf-8'))

def main():
    phase=sys.argv[1] if len(sys.argv)==2 else ''
    if phase not in {'diagnostic','validation','science'}:raise SystemExit('checkpoint_results.py diagnostic|validation|science')
    state=read(phase+'_state.json');audit=read(phase+'_audit.json');final=read(phase+'_final_audit.json')
    if (state['status']!='complete' or not final['all_checks_pass']
            or audit['status'] not in {'pass','not_passed'}
            or not (audit.get('audit_integrity_verified') is True or audit.get('all_independent_checks_pass') is True)):
        raise ValueError('Complete independently verified stage required for checkpoint.')
    files=[]
    for folder in ['frozen_'+phase,phase+'_result']:
        files.extend(p for p in (HERE/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    files.extend(HERE/name for name in [phase+'_state.json',phase+'_audit.json',phase+'_final_audit.json'])
    for name in ['DIAGNOSTIC_FINDINGS.md','diagnostic_results.png','DIAGNOSTIC_AUDITOR_CORRECTION.md','supplemental_diagnostic_verifier.py']:
        if (HERE/name).is_file():files.append(HERE/name)
    if phase=='validation':
        for name in ['supplemental_validation_verifier.py','validation_audit_failed_attempt.json',
                'validation_independent_audit.stdout.json','validation_independent_audit.stderr.txt',
                'review_validation_adapter_regression.py','validation_auditor_schema_regression.json',
                'validation_delivery_audit.json','validation_supplemental_audit.stdout.json',
                'validation_supplemental_audit.stderr.txt','validation_audit_unaugmented.json',
                'VALIDATION_AUDITOR_CORRECTION.md']:
            path=HERE/name
            if not path.is_file():raise ValueError('Complete supplemental audit provenance required: '+name)
            files.append(path)
    part_metadata=HERE/(phase+'_result_parts/result_parts.json')
    if part_metadata.exists():files.append(part_metadata)
    files=sorted(set(files));groups=[];group=[];size=0
    for path in files:
        n=path.stat().st_size
        if n>80*1024**2:raise ValueError('Single checkpoint member exceeds80MiB.')
        if group and size+n>80*1024**2:groups.append(group);group=[];size=0
        group.append(path);size+=n
    if group:groups.append(group)
    names=[PREFIX+phase+f'-part-{i:02d}.zip' for i in range(1,len(groups)+1)]
    if any((OUT/name).exists() for name in names):raise ValueError('Preserve existing checkpoint; no overwrite.')
    inventory={p.relative_to(HERE).as_posix():{'part':name,'bytes':p.stat().st_size,'sha256':digest(p)}
               for name,group in zip(names,groups) for p in group}
    manifest={'schema':'p5_complete_stage_checkpoint_v1','experiment_number':65,'phase':phase,'job_id':state['job_id'],
        'purpose':'Complete audited stage backup only; no future-stage admission or optimizer efficacy claim',
        'stage_outcome':audit['status'],'parts':names,'files':inventory}
    raw=(json.dumps(manifest,indent=2)+'\n').encode();receipts=[];OUT.mkdir(exist_ok=True)
    for name,group in zip(names,groups):
        target=OUT/name
        with ZipFile(target,'x',ZIP_DEFLATED) as archive:
            archive.writestr('CHECKPOINT_MANIFEST.json',raw)
            for path in group:archive.write(path,path.relative_to(HERE).as_posix())
        if target.stat().st_size>=95*1024**2:raise ValueError('Checkpoint part exceeds95MiB.')
        with ZipFile(target) as archive:
            if archive.testzip() is not None or archive.read('CHECKPOINT_MANIFEST.json')!=raw:raise ValueError('Checkpoint CRC/manifest mismatch.')
            for path in group:
                name_in_archive=path.relative_to(HERE).as_posix();item=inventory[name_in_archive];value=archive.read(name_in_archive)
                if len(value)!=item['bytes'] or sha256(value).hexdigest()!=item['sha256']:raise ValueError('Checkpoint member mismatch.')
        receipts.append({'path':str(target.resolve()),'bytes':target.stat().st_size,'sha256':digest(target)})
    (HERE/('checkpoint_'+phase+'_manifest.json')).write_bytes(raw)
    receipt={'schema':'p5_stage_checkpoint_receipt_v1','phase':phase,'job_id':state['job_id'],'status':'verified_local_checkpoint',
        'manifest_sha256':sha256(raw).hexdigest(),'components':receipts,'members':len(inventory),'remote_verification_pending':True}
    (HERE/('checkpoint_'+phase+'_receipt.json')).write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(receipt))

if __name__=='__main__':main()
