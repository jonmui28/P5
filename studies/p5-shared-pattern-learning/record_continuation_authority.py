"""Persist the budget-neutral operational interpretation of the existing study instruction."""
from pathlib import Path
import dispatch

P5=Path('C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5')
assert sum(v['slurm_minutes'] for v in dispatch.LIMITS.values())==180
assert sum(v['worker_seconds'] for v in dispatch.LIMITS.values())==9600
marker='## Experiment 66 delivery-only continuation — 2026-12-07'
body=('The existing researcher instruction to carry out the shared-pattern study covers the separately reviewed operational continuation in '
    '[OPERATIONAL_AMENDMENT.md](studies/p5-shared-pattern-learning/OPERATIONAL_AMENDMENT.md). '
    'Preserve job184776 and its audited resource_nonpass: prior and maximum256-library rehearsal passed, only the combined archive projection failed; DEV and science were unopened. '
    'Replace the unused90-minute scientific allocation with DEV45 and conditionalSCI45 at8CPU16GiB each,2400worker seconds each. '
    'Together with the original90-minute/4800-second preflight, the amended maximum remains180Slurmminutes and9600worker seconds; at most3allocations total. '
    'This is a prospective operational exception to the original two-job routing, not a relabeling of its nonpass or an increase in the computing ceiling. '
    'Use the new separately bound continuation driver/admission and384MiB archive/HOME512 profile, keeping every original scientific source/SPEC/seed/variance-sizing/endpoint rule unchanged. '
    'No prior or resource field rerun, no replacement starts, no mean-based sizing, no sample extension or scientific retuning. '
    'DEV64 must be independently audited before conditionalSCI128/256; a power or execution nonpass ends continuation. '
    'Each new stage needs exact technical review, at most3passes, and fresh quota verification. '
    'Older remote result containers listed in historical_container_delete_receipt.json and the retired preflight copies listed in reclaim_e66_delete_receipt.json were reclaimed only after full GitHub member/hash verification; all original local containers remain available. '
    'Restore future historical inputs from local originals or verified GitHub evidence rather than assume those remote paths still exist.')
path=P5/'agent_instructions.md';old=path.read_text(encoding='utf-8');title='# P5 agent guidance\n\n'
if marker not in old:
    assert old.startswith(title);path.write_text(title+marker+'\n\n'+body+'\n\n'+old[len(title):],encoding='utf-8',newline='\n')
path=P5/'experiment_history.md';old=path.read_text(encoding='utf-8')
if marker not in old:path.write_text(old+'\n\n'+marker+'\n\n'+body+'\n',encoding='utf-8',newline='\n')
print('Recorded budget-neutral operational continuation; technical stage approval remains separate.')
