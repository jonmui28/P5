"""Copy reviewed phase-neutral transport and process guards; no scientific execution."""
from pathlib import Path
import shutil

HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'p5-candidate-selection-repair'
source=(OLD/'remote_entry.py').read_text()
source=source[:source.index('def execute(source,context):')]
source=source.replace('Bounded three-stage P5 repair execution','Bounded two-stage P5 shared-pattern execution')
source=source.replace('RAW_LIMIT=256*MIB','RAW_LIMIT=512*MIB').replace('p5-repair-e65-','p5-shared-pattern-e66-')
for name,value in [('remote_entry.py',source),('result_transport.py',
        (OLD/'result_transport.py').read_text().replace("'maximum_parts':5","'maximum_parts':9").replace('>256*MIB','>512*MIB'))]:
    target=HERE/name
    if target.exists():raise ValueError('Do not overwrite existing orchestration source.')
    target.write_text(value,encoding='utf-8',newline='\n')
for name in ['test_result_transport.py','test_remote_entry.py']:
    shutil.copyfile(OLD/name,HERE/name)
print('Created phase-neutral wrapper/transport base; no worker executed.')
