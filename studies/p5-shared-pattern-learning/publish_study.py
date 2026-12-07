"""Publish numbered E66 plans/evidence while preserving all older studies."""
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
KEY='study:p5-shared-pattern-learning'
PREFIX='p5-experiment-0066-shared-pattern-learning-'
FORBIDDEN=re.compile(rb'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9]{25,}|\bgithub_pat_[A-Za-z0-9_]{25,}|\bsk-(?:proj-|svcacct-)[A-Za-z0-9_-]{25,}')
def digest(p):return sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,t):p.write_text(t,encoding='utf-8',newline='\n')

def main():
    dest=P5/'studies/p5-shared-pattern-learning';dest.mkdir(parents=True,exist_ok=True)
    status='planning';job=None
    for phase in ['science','development','preflight']:
        path=HERE/(phase+'_state.json')
        if path.exists():
            state=read(path);status=phase+'_'+state['status'];job=state.get('job_id');break
    public=read(HERE/'public_summary.json') if (HERE/'public_summary.json').exists() else None
    if public:status=public['status']
    continuing=(HERE/'continuation_admission.json').exists()
    if continuing and status=='preflight_complete' and not public:status='development_planning'
    text=(f'# Experiment 66: Learning a shared unknown spatial pattern\n\n'
        f'- Experiment number: **66**\n- Status: `{status}`\n- Latest Locust job: `{job}`\n\n'
        'This study tests whether post-selection structure helps fixed-EI optimization by learning a shared unknown covariance regime. '
        'The prior-only identifiability prerequisite, development-only variance sizing and full maximum-cohort resource rehearsal precede conditional fresh full20 science. '+
        ('The original archive-planning nonpass is preserved. A separately reviewed delivery-only continuation splits the unused90-minute allocation into DEV45 plus conditionalSCI45, preserving the original total180-minute/9600-worker-second ceiling and all scientific code and rules.\n\n' if continuing else
         'At most one preflight allocation and one conditional scientific allocation are authorized; failed gates have no automatic replacement.\n\n')+
        '[Authorization](AUTHORIZATION.md) · [Design](DESIGN.md) · [Numbered report](../../experiments/0066-p5-shared-pattern-learning.md).\n')
    write(HERE/'STATUS.md',text)
    reviewed=(HERE/'preflight_review_approval.json').exists()
    allowed={'AUTHORIZATION.md','DESIGN.md','SCIENTIFIC_SPEC.json','STORAGE_PROFILE.json','STATUS.md'}
    snapshots=[]
    for p in HERE.iterdir():
        if not p.is_file() or p.suffix.lower() not in {'.py','.md','.json','.png','.csv','.txt'}:continue
        if not reviewed and p.name not in allowed:continue
        raw=p.read_bytes()
        if p.suffix.lower()!='.png' and FORBIDDEN.search(raw):raise ValueError('Possible credential in snapshot: '+p.name)
        target=dest/p.name
        if not target.exists() or target.read_bytes()!=raw:target.write_bytes(raw)
        snapshots.append({'path':target.relative_to(P5).as_posix(),'bytes':len(raw),'sha256':sha256(raw).hexdigest()})
    source=dest/'FINDINGS.md' if (dest/'FINDINGS.md').exists() else dest/'STATUS.md'
    numbered=write_report(P5,KEY,'Learning a shared unknown spatial pattern',source.read_text(encoding='utf-8'),
        number=66,status=status,source_report=source)
    snapshots.append({'path':numbered.relative_to(P5).as_posix(),'bytes':numbered.stat().st_size,'sha256':digest(numbered)})
    path=P5/'artifacts/manifest.json';manifest=read(path)
    saved={r['path']:r for r in manifest['readable_snapshots']};saved.update({r['path']:r for r in snapshots})
    manifest['readable_snapshots']=list(saved.values());archives={r['path']:r for r in manifest['archives']}
    for p in sorted((FACTORY/'output').glob(PREFIX+'*.zip')):
        if p.stat().st_size>=95*1024**2:raise ValueError('GitHub-sized archive cap exceeded.')
        with ZipFile(p) as archive:
            if archive.testzip() is not None:raise ValueError('Archive CRC failure.')
            for item in archive.infolist():
                if Path(item.filename).suffix.lower() in {'.py','.md','.json','.txt','.toml','.yaml','.yml'} and FORBIDDEN.search(archive.read(item)):
                    raise ValueError('Possible credential in archive.')
        target=P5/'artifacts'/p.name
        if not target.exists():shutil.copyfile(p,target)
        if digest(target)!=digest(p):raise ValueError('Preserve existing different archive.')
        rel=target.relative_to(P5).as_posix();archives[rel]={'path':rel,'bytes':target.stat().st_size,'sha256':digest(target),
            'source_path':str(p),'zip_crc_verified':True}
    manifest['archives']=[archives[n] for n in sorted(archives)]
    verification=read(P5/'artifacts/github-backup-verification.json')
    verified={r['path']:r for r in verification['archives'] if r.get('verified')}
    count=sum(r['path'] in verified and all(verified[r['path']][k]==r[k] for k in ['bytes','sha256']) for r in manifest['archives'])
    manifest.update(verified_remote_archives=count,status=f'{count}/{len(archives)} archives covered by recorded GitHub verification; local CRC/SHA256 checks pass')
    write(path,json.dumps(manifest,indent=2)+'\n')
    path=P5/'README.md';old=path.read_text(encoding='utf-8');a=old.index('## Current status');b=old.index('## Project records',a)
    links=[line for line in old[a:b].splitlines() if line.startswith('- [') and '0066-' not in line]
    sentence=public['conclusion'] if public else f'Experiment66 is {status.replace("_"," ")}'+(f' on Locust job{job}.' if job else '.')
    current='## Current status\n\n'+sentence+'\n\n- [Experiment 66: Shared-pattern learning](experiments/0066-p5-shared-pattern-learning.md)\n'+'\n'.join(links)+'\n\n'
    write(path,old[:a]+current+old[b:])
    path=P5/'experiment_history.md';old=path.read_text(encoding='utf-8');marker='## Experiment 66 authorized — 2026-12-07'
    if marker not in old:
        write(path,old+'\n\n'+marker+'\n\nThe researcher requested "do this please" after the agents recommended fixed-EI shared-unknown-pattern learning. '
            'One bounded prerequisite/development/resource allocation and one conditional fresh full20 science allocation are authorized, each8CPU/16GiB/90Slurmmin/4800worker seconds; max3formalreviews perstage, no replacements. '
            'Preflight fixes initial-prior identifiability, DEV64 variance-only selection128/256 orSTOP, and full256-library resource proof before confirmation. '
            'See [authorization](studies/p5-shared-pattern-learning/AUTHORIZATION.md) and [numbered report](experiments/0066-p5-shared-pattern-learning.md).\n')
    path=P5/'agent_instructions.md';old=path.read_text(encoding='utf-8');marker='## Experiment 66 current authorization — 2026-12-07'
    if marker not in old:
        title='# P5 agent guidance\n\n'
        if not old.startswith(title):raise ValueError('Unexpected guidance heading.')
        grant=(marker+'\n\nThe latest "do this please" authorizes the single reviewed shared-pattern-learning study, following the current dataset-conditions goal. '
            'Follow studies/p5-shared-pattern-learning/AUTHORIZATION.md and DESIGN.md, exact stage approvals and guarded one-start states. '
            'At most one preflight and one conditional scientific allocation,8CPU16GiB90min4800s each, max3reviews perstage. '
            'Freeze the prior-only gate, DEV64 variance-only128/256-orSTOP rule and full256 resource proof before outcomes; no new pattern pair, mean-based sizing, retuning or automatic retry. '
            'Keep fixed EI,20 synthesis/property counts, after-selection structure, exact factorized null and diagnostic oracle. '
            'Preserve no-economics/no-isolated-step-metric rules and all E1–65 closures. Publish numbered source/results and verify complete archives.\n\n')
        write(path,title+grant+old[len(title):])
    print(json.dumps({'experiment_number':66,'status':status,'job_id':job,'reviewed_source_snapshot':reviewed,
        'snapshots':len(snapshots),'archives':len(archives),'verified_archives':count}))

if __name__=='__main__':main()
