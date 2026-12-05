"""Read-only storage planning for the next study; no historical mutations."""
import json
from pathlib import Path
import shlex
from research_factory.ssh_campaign import _ssh, read_target

HERE = Path(__file__).resolve().parent
PROFILE = Path('C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/programs/locust-worker.json')

target = read_target(PROFILE)
program = '''from pathlib import Path
import json,os,shutil,subprocess
roots=[Path('/scratch'),Path('/scratch/users'),Path('/scratch/users/jonmui28'),Path('/tmp'),Path('/home/jonmui28/research-factory-workers')]
info=[]
for p in roots:
    if p.exists():
        d=shutil.disk_usage(p)
        info.append({'path':str(p),'is_directory':p.is_dir(),'writable':os.access(p,os.W_OK),'free_bytes':d.free})
root=Path('/home/jonmui28/research-factory-workers')
sizes=subprocess.run(['du','-k','--max-depth=2',str(root)],capture_output=True,text=True,check=True).stdout
print(json.dumps({'storage':info,'worker_directory_sizes_kib':sizes}))
'''
command = '"$HOME"/' + target['python'] + ' -B -c ' + shlex.quote(program)
report = json.loads(_ssh(target, command))
(HERE/'storage_probe.json').write_text(json.dumps(report, indent=2)+'\n')
print(json.dumps(report))
