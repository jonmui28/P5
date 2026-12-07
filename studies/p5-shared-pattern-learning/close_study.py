"""Record verified E66 completion and exhausted stage starts without altering results."""
from datetime import datetime,timezone
from hashlib import sha256
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
P5=Path('C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5')
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def digest(p):return sha256(p.read_bytes()).hexdigest()

def main():
    path=HERE/'CLOSURE.json'
    if path.exists():raise ValueError('Preserve original closure.')
    states={p:read(HERE/(p+'_state.json')) for p in ('preflight','development','science')}
    if any(v['status']!='complete' or v['submitted_jobs']!=1 for v in states.values()):raise ValueError('All three one-start phases must be complete.')
    if any(read(HERE/(p+'_audit.json'))['status']!='pass' or not read(HERE/(p+'_final_audit.json'))['all_checks_pass'] for p in states):
        raise ValueError('All independent/terminal audits required.')
    primary=read(HERE/'science_result/output/primary_contrasts.json')['contrasts']['shared_pattern_ei-minus-property_only_ei']
    pins=read(HERE/'science_config.json')['implementation_sha256']
    if any(digest(HERE/n)!=h or digest(HERE/'frozen_preflight'/n)!=h for n,h in pins.items()):raise ValueError('Original scientific sources changed.')
    result={'schema':'p5_e66_authorization_closure_v1','experiment_number':66,'status':'complete',
        'closed_at_utc':datetime.now(timezone.utc).isoformat(),'original_preflight_outcome_preserved':'resource_nonpass',
        'operational_continuation':'separate_delivery_admission_and_budget_neutral_90_45_45_split',
        'stages':{p:{'job_id':v['job_id'],'status':v['status'],'submitted_jobs':v['submitted_jobs'],'limits':v['limits']} for p,v in states.items()},
        'maximum_total_slurm_minutes':sum(v['limits']['slurm_minutes'] for v in states.values()),
        'maximum_total_worker_seconds':sum(v['limits']['worker_seconds'] for v in states.values()),
        'science_audit_sha256':digest(HERE/'science_audit.json'),'science_delivery_audit_sha256':digest(HERE/'science_delivery_audit.json'),
        'scientific_libraries':256,'scientific_episodes':1024,'primary_contrast':primary,
        'remaining_automatic_starts':0,'scientific_source_six_unchanged':True,'automatic_replacement_or_retuning_authorized':False}
    if result['maximum_total_slurm_minutes']!=180 or result['maximum_total_worker_seconds']!=9600:raise ValueError('Computing ceiling changed.')
    path.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    marker='## Experiment 66 closed — 2026-12-07'
    body=('Experiment66 is complete. Jobs184776,184809 and184817 each ran once and completed successfully. '
        'The original archive-planning nonpass remains unchanged; the separately reviewed delivery-only continuation preserved all scientific code and rules within the same180-minute/9600-worker-second ceiling. '
        'DEV64 selected256 fresh scientific libraries; all1024 full20 episodes and independent audits passed. '
        'Shared-structure EI minus property-only EI mean terminal regret was−0.005367, approximate95% interval[−0.029920,+0.018591]. '
        'The registered0.05-unit worthwhile gain is excluded at this approximate precision; smaller benefit versus no benefit remains unresolved. '
        'Early parameter learning improved, while property-only learning largely caught up bycount20; this is descriptive mechanism evidence, not a unique causal explanation or universal dataset rule. '
        'All authorizations in this cycle are exhausted: do not reopen stages, add cohorts, change scientific thresholds or reset historical programs without a new researcher instruction. '
        'See studies/p5-shared-pattern-learning/CLOSURE.json and the numbered report.')
    for name in ['experiment_history.md','agent_instructions.md']:
        p=P5/name;old=p.read_text(encoding='utf-8')
        if marker in old:continue
        if name=='agent_instructions.md':
            title='# P5 agent guidance\n\n'
            if not old.startswith(title):raise ValueError('Unexpected guidance title.')
            new=title+marker+'\n\n'+body+'\n\n'+old[len(title):]
        else:new=old+'\n\n'+marker+'\n\n'+body+'\n'
        p.write_text(new,encoding='utf-8',newline='\n')
    print(json.dumps(result))

if __name__=='__main__':main()
