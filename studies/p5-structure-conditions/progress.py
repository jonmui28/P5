"""Read-only count of complete histories from the single submitted study."""
import json
from pathlib import Path
import shlex

from research_factory.ssh_campaign import _ssh, read_target

here = Path(__file__).resolve().parent
state = json.loads((here/'build_state.json').read_text())
target = read_target(Path('C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/programs/locust-worker.json'))
remote = '/home/jonmui28/'+state['remote_directory']+'/stage/output'
program = ('from pathlib import Path;import json;root=Path('+repr(remote)+');'
           'print(json.dumps({"completed_episode_histories":len(list(root.glob("episodes/*/history_before_scoring.json"))),'
           '"result_ready":(root.parent.parent/"result.zip").exists()}))')
command = '/home/jonmui28/'+target['python']+' -B -c '+shlex.quote(program)
print(_ssh(target, command).decode())
