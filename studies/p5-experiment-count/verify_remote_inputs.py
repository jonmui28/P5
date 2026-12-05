"""Read-only checksum/size verification of already-existing Locust inputs."""
import json
from pathlib import Path
import shlex

from research_factory.ssh_campaign import _ssh, read_target

HERE = Path(__file__).resolve().parent
PROFILE = Path('C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/programs/locust-worker.json')


def main():
    inputs = json.loads((HERE / 'remote_inputs.json').read_text())
    target = read_target(PROFILE)
    probe = ('from pathlib import Path;from hashlib import sha256;import json,sys;'
             'items=json.loads(sys.argv[1]);'
             'print(json.dumps({name:{"sha256":sha256(Path(spec["remote_path"]).read_bytes()).hexdigest(),'
             '"bytes":Path(spec["remote_path"]).stat().st_size} for name,spec in items.items()}))')
    command = ('"$HOME"/' + target['python'] + ' -B -c ' + shlex.quote(probe) + ' ' + shlex.quote(json.dumps(inputs)))
    report = json.loads(_ssh(target, command))
    if set(report) != set(inputs) or not all(report[name]['sha256'] == spec['sha256'] for name, spec in inputs.items()):
        raise ValueError('An existing remote input differs.')
    envelope = {'host': target['host'], 'account': target['user'], 'all_pins_match': True,
                'data_upload_required': False, 'inputs': report}
    (HERE / 'remote_input_verification.json').write_text(json.dumps(envelope, indent=2) + '\n')
    print(json.dumps({'all_pins_match': True, 'existing_remote_files': len(report), 'data_upload_required': False}))


if __name__ == '__main__':
    main()
