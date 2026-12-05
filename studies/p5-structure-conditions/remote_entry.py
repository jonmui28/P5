"""Bounded controlled-information generation and full optimization study."""
from hashlib import sha256
import json
import os
from pathlib import Path
import socket
import shutil
import subprocess
import sys
import time
from zipfile import ZipFile, ZIP_DEFLATED


def main():
    root = Path(__file__).resolve().parent
    os.chdir(root)
    pins = json.loads((root / 'freeze.json').read_text())
    for name, expected in pins['inputs_sha256'].items():
        if sha256((root / name).read_bytes()).hexdigest() != expected:
            raise ValueError('Frozen input differs: ' + name)
    for name, spec in pins['remote_inputs'].items():
        destination = (root / name).resolve()
        if not destination.is_relative_to(root):
            raise ValueError('Remote input destination escapes the bundle.')
        source = Path(spec['remote_path'])
        if sha256(source.read_bytes()).hexdigest() != spec['sha256']:
            raise ValueError('Existing remote source differs: ' + name)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        if sha256(destination.read_bytes()).hexdigest() != spec['sha256']:
            raise ValueError('Local-to-Locust source copy differs: ' + name)
    started = time.monotonic()
    status, code = 'failed', None
    try:
        with open('worker.stdout.txt', 'wb') as out, open('worker.stderr.txt', 'wb') as err:
            result = subprocess.run(
                [sys.executable, 'worker.py', '--config', 'config.json', '--output', 'output'],
                stdout=out, stderr=err, timeout=2400, check=False,
            )
        code = result.returncode
        status = 'complete' if code == 0 else 'failed'
    except subprocess.TimeoutExpired:
        status = 'timeout'
    except Exception as exc:
        (root / 'entry_error.txt').write_text(repr(exc))
    files = [p for p in (root / 'output').rglob('*') if p.is_file()] if (root / 'output').exists() else []
    files += [root / name for name in ['worker.stdout.txt', 'worker.stderr.txt', 'entry_error.txt'] if (root / name).exists()]
    envelope = {
        'status': status, 'returncode': code, 'elapsed_seconds': time.monotonic() - started,
        'slurm_job_id': os.environ.get('SLURM_JOB_ID'), 'host': socket.gethostname(),
        'python': sys.version, 'freeze_sha256': sha256((root / 'freeze.json').read_bytes()).hexdigest(),
        'files_sha256': {p.relative_to(root).as_posix(): sha256(p.read_bytes()).hexdigest() for p in files},
        'scope': 'one reviewed controlled structural-information study at fixed synthesis/property counts',
    }
    (root / 'remote_result.json').write_text(json.dumps(envelope, indent=2) + '\n')
    with ZipFile(root.parent / 'result.zip.tmp', 'w', ZIP_DEFLATED) as archive:
        for p in files + [root / 'remote_result.json']:
            archive.write(p, p.relative_to(root).as_posix())
    (root.parent / 'result.zip.tmp').replace(root.parent / 'result.zip')
    return 0 if status == 'complete' else 1


if __name__ == '__main__':
    raise SystemExit(main())
