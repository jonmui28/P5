"""Sync numbered Experiment65 publications, preserving prior studies and archives."""
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import sys
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
FACTORY=HERE.parents[1]
P5=Path('C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5')
sys.path.insert(0,str(FACTORY/'src'))
from research_factory.report_numbering import write_report

KEY='study:p5-candidate-selection-repair'
PREFIX='p5-experiment-0065-candidate-selection-repair-part-'
FORBIDDEN=re.compile(rb'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9]{25,}|\bgithub_pat_[A-Za-z0-9_]{25,}|\bsk-(?:proj-|svcacct-)[A-Za-z0-9_-]{25,}')


def digest(path):return sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def main():
    destination=P5/'studies/p5-candidate-selection-repair';destination.mkdir(parents=True,exist_ok=True)
    phase='preparing';job_id=None
    for name in ['science_state.json','validation_state.json','diagnostic_state.json']:
        if (HERE/name).is_file():
            state=read(HERE/name);phase=state['phase']+'_'+state['status'];job_id=state.get('job_id');break
    public=read(HERE/'public_summary.json') if (HERE/'public_summary.json').is_file() else None
    if public:phase=public['status']
    status=(f'# Experiment 65: Candidate-selection repair study\n\n'
        f'- Experiment number: **65**\n- Status: `{phase}`\n- Latest Locust job: `{job_id}`\n\n'
        'The bounded study diagnoses the saved Experiment64 failure, screens all eligible candidates at64 worlds and refines16 at2048 worlds, then uses fresh numerical validation and full target rehearsal before conditional science. '
        'One diagnostic, one combined validation/rehearsal and one conditional scientific job are authorized. Experiment64 remains an audited numerical nonpass.\n\n'
        '[Authorization](AUTHORIZATION.md) · [Design](DESIGN.md) · [Numbered report](../../experiments/0065-p5-candidate-selection-repair.md).\n')
    (HERE/'STATUS.md').write_text(status,encoding='utf-8',newline='\n')
    reviewed=(HERE/'diagnostic_review_approval.json').is_file()
    allowed={'AUTHORIZATION.md','DESIGN.md','SCIENTIFIC_SPEC.json','STATUS.md'}
    snapshots=[]
    for source in HERE.iterdir():
        if not source.is_file() or source.suffix.lower() not in {'.py','.md','.json','.png','.csv','.txt'}:continue
        if not reviewed and source.name not in allowed:continue
        if source.name in {'build_target_bootstrap.py','empirical_zip_bounds.py'} and not (HERE/'validation_resource_profile.json').is_file():continue # Legacy baseline auxiliaries are not E65 admission evidence.
        raw=source.read_bytes()
        if source.suffix.lower() in {'.py','.md','.json','.csv','.txt'} and FORBIDDEN.search(raw):
            raise ValueError('Possible credential in study snapshot: '+source.name)
        target=destination/source.name
        if not target.exists() or target.read_bytes()!=raw:target.write_bytes(raw)
        snapshots.append({'path':target.relative_to(P5).as_posix(),'bytes':len(raw),'sha256':sha256(raw).hexdigest()})
    source=destination/'FINDINGS.md' if (destination/'FINDINGS.md').is_file() else destination/'STATUS.md'
    numbered=write_report(P5,KEY,'Bounded candidate-selection repair study',source.read_text(encoding='utf-8'),
        number=65,status=phase,source_report=source)
    snapshots.append({'path':numbered.relative_to(P5).as_posix(),'bytes':numbered.stat().st_size,'sha256':digest(numbered)})
    manifest_path=P5/'artifacts/manifest.json';manifest=read(manifest_path)
    existing={row['path']:row for row in manifest['readable_snapshots']}
    existing.update({row['path']:row for row in snapshots})
    manifest['readable_snapshots']=list(existing.values())
    archives={row['path']:row for row in manifest['archives']}
    added=[]
    archive_paths=set((FACTORY/'output').glob(PREFIX+'*.zip'))
    archive_paths.update((FACTORY/'output').glob('p5-experiment-0065-candidate-selection-repair-checkpoint-*.zip'))
    for path in sorted(archive_paths):
        if path.stat().st_size>=95*1024**2:raise ValueError('Publication archive exceeds reviewed GitHub-sized part cap.')
        with ZipFile(path) as archive:
            if archive.testzip() is not None:raise ValueError('Archive CRC failure.')
            for item in archive.infolist():
                if Path(item.filename).suffix.lower() in {'.py','.md','.json','.txt','.toml','.yaml','.yml'} and FORBIDDEN.search(archive.read(item)):
                    raise ValueError('Possible credential in evidence archive.')
        target=P5/'artifacts'/path.name
        if not target.exists():shutil.copyfile(path,target)
        if digest(target)!=digest(path):raise ValueError('Existing published archive differs; preserve it.')
        relative=target.relative_to(P5).as_posix()
        archives[relative]={'path':relative,'bytes':target.stat().st_size,'sha256':digest(target),
            'source_path':str(path),'zip_crc_verified':True}
        added.append(relative)
    manifest['archives']=[archives[name] for name in sorted(archives)]
    verification=read(P5/'artifacts/github-backup-verification.json')
    verified={row['path']:row for row in verification['archives'] if row.get('verified')}
    count=sum(row['path'] in verified and verified[row['path']]['sha256']==row['sha256'] and verified[row['path']]['bytes']==row['bytes'] for row in manifest['archives'])
    manifest.update(verified_remote_archives=count,status=f"{count}/{len(archives)} archive objects covered by the recorded GitHub verification; all local CRC/SHA256 checks pass")
    manifest_path.write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8',newline='\n')

    readme_path=P5/'README.md';readme=readme_path.read_text(encoding='utf-8')
    a=readme.index('## Current status');b=readme.index('## Project records',a)
    old=readme[a:b]
    links=[line for line in old.splitlines() if line.startswith('- [') and '0065-' not in line]
    links=[line.replace('reports 1–63','reports 1–65').replace('reports 1–64','reports 1–65') for line in links]
    sentence=(public.get('conclusion') if public else f'Experiment65 is {phase.replace("_"," ")}'+(f' on Locust job{job_id}.' if job_id else '.'))
    current='## Current status\n\n'+sentence+'\n\n'
    current+='- [Experiment 65: Candidate-selection repair study](experiments/0065-p5-candidate-selection-repair.md)\n'
    current+='\n'.join(links)+'\n\n'
    readme=readme[:a]+current+readme[b:]
    readme=readme.replace('## Latest revised workflow result','## Experiment 63 outcome (preserved)')
    readme_path.write_text(readme,encoding='utf-8',newline='\n')
    history=P5/'experiment_history.md';text=history.read_text(encoding='utf-8')
    marker='## Experiment 65 authorized — 2026-12-07'
    if marker not in text:
        text+='\n\n'+marker+'\n\nThe researcher requested "do this please", authorizing one bounded diagnosis and candidate-selection repair cycle following Experiment64. The saved failure is development evidence only; fresh namespaces and unchanged0.01 accuracy tolerance precede conditional four-arm full20 science. Budget: one8CPU16GiB45min/2400s diagnostic, one225min/12600s combined profile/validation/fullfake, and one conditional135min/7200s scientific job; maximum3formalreviews perstage, no automatic replacement. See [numbered report](experiments/0065-p5-candidate-selection-repair.md) and [authorization](studies/p5-candidate-selection-repair/AUTHORIZATION.md).\n'
        history.write_text(text,encoding='utf-8',newline='\n')
    guidance=P5/'agent_instructions.md';text=guidance.read_text(encoding='utf-8')
    marker='## Experiment 65 active authorization — 2026-12-07'
    if marker not in text:
        text+='\n\n'+marker+'\n\nThe latest instruction authorizes tmp/p5-candidate-selection-repair as one bounded diagnostic/repair/fresh-validation cycle and conditional matched four-arm full20 science. Follow its reviewed AUTHORIZATION/DESIGN, guarded perstage state and exact-source resource evidence. At most one diagnostic, one combined targetprofile/DEV2/heldout8/fullfake and one conditional science allocation; maximum3formalreviews/stage. Do not reopen Experiment64, retune after a fresh nonpass, use economics or isolated-measurement efficacy endpoints, or resume the exhausted historical connector. Keep Experiment65 sources, audits, outcomes and verified archives numbered and current.\n'
        guidance.write_text(text,encoding='utf-8',newline='\n')
    print(json.dumps({'experiment_number':65,'status':phase,'job_id':job_id,'reviewed_source_snapshot':reviewed,
        'snapshots':len(snapshots),'new_archives':added,'verified_archives':count,'total_archives':len(archives)}))


if __name__=='__main__':main()
