"""Sync numbered Experiment64 publications, preserving prior studies and archives."""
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

KEY='study:p5-planning-locust-1024'
PREFIX='p5-experiment-0064-planning-locust-1024-part-'
FORBIDDEN=re.compile(rb'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9]{25,}|\bgithub_pat_[A-Za-z0-9_]{25,}|\bsk-(?:proj-|svcacct-)[A-Za-z0-9_-]{25,}')


def digest(path):return sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def main():
    destination=P5/'studies/p5-planning-locust-1024';destination.mkdir(parents=True,exist_ok=True)
    phase='preparing';job_id=None
    for name in ['science_state.json','validation_state.json']:
        if (HERE/name).is_file():
            state=read(HERE/name);phase=state['phase']+'_'+state['status'];job_id=state.get('job_id');break
    public=read(HERE/'public_summary.json') if (HERE/'public_summary.json').is_file() else None
    if public:phase=public['status']
    status=(f'# Experiment 64: Locust-only F1024 planning study\n\n'
        f'- Experiment number: **64**\n- Status: `{phase}`\n- Latest Locust job: `{job_id}`\n\n'
        'Production fidelity is fixed at1024 simulated futures. The new protocol uses target-only timing, fresh independent numerical validation, and a full fabricated cohort rehearsal in the same first allocation. '
        'A separately reviewed four-arm scientific comparison follows only after complete validation/resource passes. Experiment63 remains closed and preserved.\n\n'
        '[Authorization](AUTHORIZATION.md) · [Design](DESIGN.md) · [Numbered report](../../experiments/0064-p5-planning-locust-1024.md).\n')
    (HERE/'STATUS.md').write_text(status,encoding='utf-8',newline='\n')
    reviewed=(HERE/'validation_review_approval.json').is_file()
    allowed={'AUTHORIZATION.md','DESIGN.md','SCIENTIFIC_SPEC.json','STATUS.md'}
    snapshots=[]
    for source in HERE.iterdir():
        if not source.is_file() or source.suffix.lower() not in {'.py','.md','.json','.png','.csv','.txt'}:continue
        if not reviewed and source.name not in allowed:continue
        raw=source.read_bytes()
        if source.suffix.lower() in {'.py','.md','.json','.csv','.txt'} and FORBIDDEN.search(raw):
            raise ValueError('Possible credential in study snapshot: '+source.name)
        target=destination/source.name
        if not target.exists() or target.read_bytes()!=raw:target.write_bytes(raw)
        snapshots.append({'path':target.relative_to(P5).as_posix(),'bytes':len(raw),'sha256':sha256(raw).hexdigest()})
    source=destination/'FINDINGS.md' if (destination/'FINDINGS.md').is_file() else destination/'STATUS.md'
    numbered=write_report(P5,KEY,'Locust-only fixed-fidelity planning study',source.read_text(encoding='utf-8'),
        number=64,status=phase,source_report=source)
    snapshots.append({'path':numbered.relative_to(P5).as_posix(),'bytes':numbered.stat().st_size,'sha256':digest(numbered)})
    manifest_path=P5/'artifacts/manifest.json';manifest=read(manifest_path)
    existing={row['path']:row for row in manifest['readable_snapshots']}
    existing.update({row['path']:row for row in snapshots})
    manifest['readable_snapshots']=list(existing.values())
    archives={row['path']:row for row in manifest['archives']}
    added=[]
    for path in sorted((FACTORY/'output').glob(PREFIX+'*.zip')):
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
    links=[line for line in old.splitlines() if line.startswith('- [') and '0064-' not in line]
    links=[line.replace('reports 1–63','reports 1–64') for line in links]
    sentence=(public.get('conclusion') if public else f'Experiment64 is {phase.replace("_"," ")}'+(f' on Locust job{job_id}.' if job_id else '.'))
    current='## Current status\n\n'+sentence+'\n\n'
    current+='- [Experiment 64: Locust-only F1024 planning study](experiments/0064-p5-planning-locust-1024.md)\n'
    current+='\n'.join(links)+'\n\n'
    readme=readme[:a]+current+readme[b:]
    readme=readme.replace('## Latest revised workflow result','## Experiment 63 outcome (preserved)')
    readme_path.write_text(readme,encoding='utf-8',newline='\n')
    history=P5/'experiment_history.md';text=history.read_text(encoding='utf-8')
    marker='## Experiment 64 authorized — 2026-12-06'
    if marker not in text:
        text+='\n\n'+marker+'\n\nThe researcher requested "have the factory do this", authorizing the new target-only fixedF1024 validation/rehearsal and conditional four-arm scientific comparison. The study preserves Experiment63 and all previous grants. Fresh namespaces, unchanged702-candidate law,20 synthesis/property counts, numerical tolerance.01 and worthwhile margin.05 are fixed prospectively. The primary family includes the policy-by-structure interaction. One combined135-minute/7200-second validation job and one conditional90-minute/4800-second science job,8CPUs/16GiB each, maximum3formalreviewpasses perstage. No automatic replacement or additional dataset-condition studies. [Numbered report](experiments/0064-p5-planning-locust-1024.md) and [authorization](studies/p5-planning-locust-1024/AUTHORIZATION.md).\n'
        history.write_text(text,encoding='utf-8',newline='\n')
    guidance=P5/'agent_instructions.md';text=guidance.read_text(encoding='utf-8')
    marker='## Experiment 64 active authorization — 2026-12-06'
    if marker not in text:
        text+='\n\n'+marker+'\n\nThe latest researcher instruction authorizes tmp/p5-planning-locust-1024 as a new bounded target-only F1024 study. Do not reopen Experiment63 or the stale factory connector. Follow its reviewed AUTHORIZATION/DESIGN and guarded perstage state; at most one combinedprofile/DEV2/heldout8/fullfake Locust job and one conditional science job. Phase1 8CPU16GiB135min7200seconds; science90min4800seconds; max3reviews/stage. Source-bound target-only cohortselection beforeDEV, fixed1024, unchanged.01accuracy/.05worthwhile criteria, no postoutcomecohortchange. Preserve recorded failures and all old archives; no economics, one-step efficacy metric or physical assays. Publish numbered Experiment64 reports and verify GitHub evidence. Further dataset-condition experiments are recommendations until separately scoped. See studies/p5-planning-locust-1024/AUTHORIZATION.md.\n'
        guidance.write_text(text,encoding='utf-8',newline='\n')
    print(json.dumps({'experiment_number':64,'status':phase,'job_id':job_id,'reviewed_source_snapshot':reviewed,
        'snapshots':len(snapshots),'new_archives':added,'verified_archives':count,'total_archives':len(archives)}))


if __name__=='__main__':main()
