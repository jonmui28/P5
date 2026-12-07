"""Read scheduler and selection counts only, without inspecting scientific outcomes."""
import json
import shlex
import dispatch

state=json.loads((dispatch.HERE/'science_state.json').read_text())
ssh,target=dispatch.network()
script='''import json,subprocess
from pathlib import Path
root=Path.home()/DIRECTORY
accounting=subprocess.run(['sacct','-X','-n','-P','-j',JOB,'-o','JobID,State,ExitCode,Elapsed,ReqMem,AllocCPUS'],capture_output=True,text=True,check=True).stdout.strip()
counts={}
path=root/'progress.json'
if path.exists():
 for line in path.read_text().splitlines():
  try:row=json.loads(line)
  except json.JSONDecodeError:continue
  if all(k in row for k in ['library_seed','arm','experiment_count']):
   key=(row['library_seed'],row['arm']);counts[key]=max(counts.get(key,0),row['experiment_count'])
print(json.dumps({'scheduler':accounting,'episodes_with_progress':len(counts),'episodes_at20':sum(v==20 for v in counts.values()),'selections_recorded':sum(counts.values()),'result_ready':(root/'result_parts.json').is_file(),'terminal_wrapper_failure':(root/'terminal_failure.json').is_file()}))
'''.replace('DIRECTORY',repr(state['remote_directory'])).replace('JOB',repr(state['job_id']))
print(ssh(target,'"$HOME"/'+target['python']+' -',script.encode()).decode())
