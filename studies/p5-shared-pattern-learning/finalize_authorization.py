"""Record the existing researcher approval; this does not approve a technical stage."""
from pathlib import Path

HERE=Path(__file__).resolve().parent
path=HERE/'AUTHORIZATION.md'
text=path.read_text(encoding='utf-8')
replacements={
    '# E66 authorization draft — shared-pattern learning':'# Experiment 66 authorization — shared-pattern learning',
    'This draft is not an independent execution approval.':'The researcher instruction supplies scope authorization; each stage separately requires independent exact-source technical approval.',
    "Status: prospective authorized-scope draft awaiting root's final grant record, exact source/configuration/resource pins and independent stage approval. No new prerequisite, field draw or Locust start is approved by this file alone.":
    'Status: researcher-authorized bounded scope recorded by root. Exact source/configuration/resource pins and independent stage approval are required before each of the two possible starts. User approval does not need to be requested again within this scope.'}
for old,new in replacements.items():
    if text.count(old)!=1:raise ValueError('Unexpected authorization text; preserve existing record.')
    text=text.replace(old,new)
path.write_text(text,encoding='utf-8',newline='\n')
print('Recorded existing explicit researcher approval; stage review still required.')
