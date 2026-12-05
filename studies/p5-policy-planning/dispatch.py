"""Freeze and dispatch one reviewed structural policy-planning study, uploading code only.

This deliberately does not invoke or reset an existing experiment program.
All network operations use the configured, host-key-verified Locust SSH client.
"""
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import shlex
import sys
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
PROFILE = Path('C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/programs/locust-worker.json')
STATE = HERE / 'build_state.json'
FROZEN = HERE / 'frozen'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')


def utc():
    return datetime.now(timezone.utc).isoformat()


def prepare():
    if STATE.exists() or FROZEN.exists():
        raise ValueError('Build already frozen. Preserve it; do not prepare a replacement.')
    from accuracy_gate import validate_accuracy
    validate_accuracy(HERE,verify_numeric_artifacts=True)
    review = json.loads((HERE / 'review_approval.json').read_text())
    if review.get('status') != 'approved' or not review.get('sha256'):
        raise ValueError('Exact-source independent approval is required.')
    for name, expected in review['sha256'].items():
        if digest(HERE / name) != expected:
            raise ValueError('Reviewed source changed: ' + name)
    required = {'accuracy_gate.py','NUMERICAL_SCREEN.json','accuracy_result.json','accuracy.py','prototype.py','test_accuracy_gate.py','rollout.py', 'test_remote_entry.py', 'controller.py', 'worker.py', 'generator.py', 'joint_gp.py', 'config.json', 'DESIGN.md', 'dispatch.py', 'remote_entry.py', 'remote_inputs.json', 'remote_input_verification.json', 'AUTHORIZATION.md', 'SCIENTIFIC_SPEC.json', 'EVALUATION_POLICY.md', 'trajectory_verifier.py', 'test_trajectory_verifier.py', 'test_planning.py', 'resource_fixture.py', 'resource_fixture_result.json', 'storage_profile.py', 'STORAGE_PROFILE.json', 'test_storage_profile.py'}
    if not required <= set(review['sha256']):
        raise ValueError('Review must bind scientific code, configuration, and design.')
    names = sorted(set(review['sha256']) | {'review_approval.json', 'REVIEW.md', 'AUTHORIZATION.md', 'remote_entry.py'})
    FROZEN.mkdir()
    for name in names:
        dst = FROZEN / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes((HERE / name).read_bytes())
    remote_inputs = json.loads((HERE / 'remote_inputs.json').read_text())
    inputs = {p.relative_to(FROZEN).as_posix(): digest(p) for p in FROZEN.rglob('*') if p.is_file()}
    freeze = {'schema_version': 1, 'prepared_at_utc': utc(), 'inputs_sha256': inputs, 'remote_inputs': remote_inputs,
              'maximum_submitted_jobs': 1, 'policy_planning_study_blocks_authorized': 1,
              'resources': {'cpus': 1, 'memory_mb': 2048, 'slurm_minutes': 45, 'worker_seconds': 2400}}
    write(FROZEN / 'freeze.json', freeze)
    freeze_sha = digest(FROZEN / 'freeze.json')
    remote = 'research-factory-workers/studies/p5-policy-planning-' + freeze_sha[:16]
    with ZipFile(HERE / 'input.zip', 'w', ZIP_DEFLATED) as archive:
        for p in sorted(FROZEN.rglob('*')):
            if p.is_file():
                if p.suffix.lower() in {'.npz', '.npy', '.mat', '.zip'}:
                    raise ValueError('The submission bundle must contain code/configuration only.')
                archive.write(p, p.relative_to(FROZEN).as_posix())
    state = {'status': 'prepared', 'submitted_jobs': 0, 'prepared_at_utc': utc(),
             'freeze_sha256': freeze_sha, 'input_zip_sha256': digest(HERE / 'input.zip'),
             'remote_directory': remote, 'job_id': None}
    write(STATE, state)
    print(json.dumps(state))


def network():
    from research_factory.ssh_campaign import _ssh, read_target
    return _ssh, read_target(PROFILE)


def submit():
    state = json.loads(STATE.read_text())
    if state['status'] != 'prepared' or state['submitted_jobs'] != 0:
        raise ValueError('A build was already submitted or submission is uncertain. Inspect; never submit twice.')
    if digest(FROZEN / 'freeze.json') != state['freeze_sha256'] or digest(HERE / 'input.zip') != state['input_zip_sha256']:
        raise ValueError('Frozen payload differs.')
    ssh, target = network()
    from storage_profile import require_headroom
    quota = require_headroom(target, evidence_root=FROZEN)
    write(HERE / 'quota_preflight.json', quota)
    # Check every existing input before reserving the one job. No data is uploaded.
    remote_inputs = json.loads((FROZEN / 'remote_inputs.json').read_text())
    for name, spec in remote_inputs.items():
        actual = ssh(target, 'sha256sum ' + shlex.quote(spec['remote_path'])).decode().split()[0]
        if actual != spec['sha256']:
            raise ValueError('Existing remote input differs: ' + name)
    remote = shlex.quote(state['remote_directory'])
    python = '"$HOME"/' + target['python']
    job = (f'umask 077; {python} -m zipfile -e input.zip stage && cd stage && '
           f'OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 {python} remote_entry.py')
    args = ['sbatch', '--parsable', f"--account={target['account']}", f"--partition={target['partition']}",
            f"--qos={target['qos']}", '--time=45', '--nodes=1', '--ntasks=1', '--cpus-per-task=1',
            '--mem=2048M', '--no-requeue', '--job-name=p5-policy-planning', '--output=slurm.log', '--wrap', job]
    command = (f'umask 077; mkdir -p {remote} && cd {remote} || exit 1; '
               'if test -s job-id; then cat job-id; exit; fi; '
               'if ! mkdir submitting 2>/dev/null; then echo "Submission uncertain; inspect before retry." >&2; exit 1; fi; '
               f'cat >input.zip && {python} -m zipfile -t input.zip >/dev/null && '
               f'{shlex.join(args)} >job-id.tmp && mv job-id.tmp job-id && cat job-id')
    state.update(status='submitting', submitted_jobs=1, submission_attempt_at_utc=utc())
    write(STATE, state)
    try:
        raw = ssh(target, command, (HERE / 'input.zip').read_bytes()).decode().strip()
        job_id = raw.split(';')[0]
        if not job_id.isascii() or not job_id.isdigit():
            raise ValueError('Invalid job receipt: ' + raw)
        state.update(status='submitted', job_id=job_id)
        write(STATE, state)
    except Exception as exc:
        state.update(status='submission_uncertain', error=str(exc))
        write(STATE, state)
        raise
    print(json.dumps(state))


def poll():
    state = json.loads(STATE.read_text())
    if not state.get('job_id'):
        raise ValueError('No job receipt. Inspect state; do not resubmit blindly.')
    ssh, target = network()
    job = shlex.quote(state['job_id'])
    remote = shlex.quote(state['remote_directory'])
    command = (f'cd {remote} && sacct -X -n -P -j {job} -o JobID,State,ExitCode,Elapsed,MaxRSS,ReqMem,AllocCPUS '
               '&& if test -s result.zip; then echo RESULT_READY; fi; '
               'if test -s terminal_failure.json; then cat terminal_failure.json; fi')
    print(ssh(target, command).decode())


def collect():
    state = json.loads(STATE.read_text())
    if not state.get('job_id'):
        raise ValueError('No job receipt.')
    ssh, target = network()
    raw = ssh(target, f"cd {shlex.quote(state['remote_directory'])} && cat result.zip")
    with ZipFile(BytesIO(raw)) as archive:
        if len(archive.namelist()) != len(set(archive.namelist())):
            raise ValueError('Duplicate result paths.')
        for name in archive.namelist():
            p = PurePosixPath(name)
            if p.is_absolute() or '..' in p.parts or ':' in name or '\\' in name:
                raise ValueError('Unsafe result path.')
        envelope = json.loads(archive.read('remote_result.json'))
        if envelope['freeze_sha256'] != state['freeze_sha256'] or envelope['slurm_job_id'] != state['job_id']:
            raise ValueError('Result binding differs.')
        if (envelope.get('status') not in {'complete', 'failed', 'timeout'}
                or (envelope['status'] == 'complete' and envelope.get('returncode') != 0)
                or (envelope['status'] == 'failed' and envelope.get('returncode') == 0)
                or (envelope['status'] == 'timeout' and envelope.get('returncode') is not None)):
            raise ValueError('Invalid worker outcome.')
        expected = set(envelope['files_sha256']) | {'remote_result.json'}
        if set(archive.namelist()) != expected:
            raise ValueError('Result file inventory differs.')
        for name, expected_sha in envelope['files_sha256'].items():
            if sha256(archive.read(name)).hexdigest() != expected_sha:
                raise ValueError('Result hash differs: ' + name)
        destination = HERE / 'result'
        if destination.exists():
            raise ValueError('Already collected. Preserve existing results.')
        archive.extractall(destination)
    (HERE / 'result.zip').write_bytes(raw)
    # Slurm accounting is recorded separately before the final completion claim.
    state.update(status='collected', worker_status=envelope['status'], collected_at_utc=utc(), result_zip_sha256=digest(HERE / 'result.zip'))
    write(STATE, state)
    print(json.dumps({'state': state, 'worker': envelope}))


def finalize():
    """Audit saved artifacts and terminal Slurm receipt, without fitting models."""
    state = json.loads(STATE.read_text())
    if state['status'] != 'collected' or state['worker_status'] != 'complete':
        raise ValueError('A successfully collected dataset is required.')
    root = HERE / 'result/output'
    manifest = json.loads((root / 'artifact_manifest.json').read_text())
    environment = json.loads((root / 'execution_environment.json').read_text())
    config = json.loads((FROZEN / 'config.json').read_text())
    remote_inputs = json.loads((FROZEN / 'remote_inputs.json').read_text())
    checks = {
        'manifest_bound_by_environment': environment['artifact_manifest_sha256'] == digest(root / 'artifact_manifest.json'),
        'config_bound_by_manifest': manifest['config_sha256'] == digest(FROZEN / 'config.json'),
        'implementation_pins_match': manifest['implementation_sha256'] == config['implementation_sha256'],
        'input_pins_match': manifest['input_sha256'] == config['inputs_sha256'],
        'remote_input_pins_match': all(config['inputs_sha256'].get(name) == spec['sha256'] for name, spec in remote_inputs.items()),
        'uploaded_configuration_pins_match': all(digest(FROZEN / name) == expected for name, expected in config['inputs_sha256'].items() if name not in remote_inputs),
        'no_new_physical_measurements': manifest['new_physical_measurements'] == 0,
        'completed_full_budget_episodes': manifest['completed_episodes'] == config['expected_episodes'],
        'worker_within_timeout': 0 <= environment['elapsed_seconds'] <= 2400,
    }
    for name, item in manifest['artifacts'].items():
        p = PurePosixPath(name)
        if p.is_absolute() or '..' in p.parts or ':' in name or '\\' in name:
            raise ValueError('Unsafe artifact-manifest path.')
        checks['artifact:' + name] = digest(root / name) == item['sha256'] and (root / name).stat().st_size == item['bytes']
    expected_files = set(manifest['artifacts']) | {'artifact_manifest.json', 'execution_environment.json'}
    checks['exact_output_inventory'] = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()} == expected_files
    diagnostics = json.loads((root / 'diagnostics.json').read_text())
    checks['structural_validation_passed'] = diagnostics['all_structural_checks_pass'] is True
    ssh, target = network()
    accounting = ssh(target, 'sacct -n -P -j ' + shlex.quote(state['job_id']) +
                     ' -o JobID,State,ExitCode,ElapsedRaw,MaxRSS,ReqMem,AllocCPUS,TimelimitRaw').decode()
    rows = [line.strip().split('|') for line in accounting.splitlines() if line.strip()]
    parent = [row for row in rows if row[0] == state['job_id']]
    checks['exact_terminal_slurm_parent'] = (len(parent) == 1 and parent[0][1:3] == ['COMPLETED', '0:0']
        and int(parent[0][3]) <= 2700 and parent[0][5] in {'2048M', '2G'} and parent[0][6:8] == ['1', '45'])
    rss = environment.get('peak_rss_native')
    checks['memory_within_2048mib'] = isinstance(rss, (int, float)) and 0 < rss <= 2048 * 1024
    queue = ssh(target, 'squeue -h -u ' + shlex.quote(target['user']) + ' -o %i').decode().splitlines()
    checks['no_active_build_job'] = state['job_id'] not in {line.strip() for line in queue}
    audit = {'checked_at_utc': utc(), 'job_id': state['job_id'], 'checks': checks,
             'all_checks_pass': all(checks.values()), 'slurm_accounting': accounting,
             'freeze_sha256': state['freeze_sha256'], 'result_zip_sha256': state['result_zip_sha256'],
             'primary_metric': 'terminal confirmed best-observed simple regret at matched synthesis/property experiment count'}
    write(HERE / 'final_audit.json', audit)
    if not audit['all_checks_pass']:
        raise ValueError('Final audit failed; preserve the build and inspect final_audit.json.')
    state.update(status='complete', audited_at_utc=utc(), final_audit_sha256=digest(HERE / 'final_audit.json'))
    write(STATE, state)
    print(json.dumps({'status': state['status'], 'job_id': state['job_id'], 'checks_passed': len(checks)}))


if __name__ == '__main__':
    actions = {'prepare': prepare, 'submit': submit, 'poll': poll, 'collect': collect, 'finalize': finalize}
    if len(sys.argv) != 2 or sys.argv[1] not in actions:
        raise SystemExit('Usage: dispatch.py prepare|submit|poll|collect|finalize')
    actions[sys.argv[1]]()
