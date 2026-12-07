"""Pre-screen full-domain fabricated conditional-context resource benchmark."""
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
from time import perf_counter
import threading
import ctypes
import shutil
from concurrent.futures import ProcessPoolExecutor
import multiprocessing
import zipfile
import tempfile
from argparse import ArgumentParser

import numpy as np
from scipy.spatial.distance import cdist
from threadpoolctl import threadpool_info, threadpool_limits

import generator as gen
import joint_gp as gp
import rollout


def process_tree_rss():
    """Simultaneous resident memory of this process and all descendants."""
    current = os.getpid()
    if os.name != 'nt':
        process = {}
        for entry in Path('/proc').iterdir():
            if not entry.name.isdigit():
                continue
            try:
                values = dict(line.split(':', 1) for line in (entry/'status').read_text().splitlines() if ':' in line)
                process[int(entry.name)] = (int(values['PPid']), int(values.get('VmRSS', '0 kB').split()[0])*1024)
            except (OSError, KeyError, ValueError):
                continue
    else:
        from ctypes import wintypes
        class Entry(ctypes.Structure):
            _fields_ = [('dwSize', wintypes.DWORD), ('cntUsage', wintypes.DWORD), ('pid', wintypes.DWORD),
                ('heap', ctypes.c_size_t), ('module', wintypes.DWORD), ('threads', wintypes.DWORD),
                ('parent', wintypes.DWORD), ('priority', wintypes.LONG), ('flags', wintypes.DWORD),
                ('exe', wintypes.WCHAR*260)]
        class Counters(ctypes.Structure):
            _fields_ = [('cb', wintypes.DWORD), ('faults', wintypes.DWORD)]+[(name, ctypes.c_size_t) for name in
                ['peak', 'rss', 'pp', 'p', 'np', 'n', 'page', 'peakpage']]
        kernel = ctypes.WinDLL('kernel32', use_last_error=True); psapi = ctypes.WinDLL('psapi')
        kernel.CreateToolhelp32Snapshot.restype = ctypes.c_void_p
        kernel.Process32FirstW.argtypes = [ctypes.c_void_p, ctypes.POINTER(Entry)]
        kernel.Process32NextW.argtypes = [ctypes.c_void_p, ctypes.POINTER(Entry)]
        kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel.OpenProcess.restype = ctypes.c_void_p; kernel.CloseHandle.argtypes = [ctypes.c_void_p]
        psapi.GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.POINTER(Counters), wintypes.DWORD]
        snapshot = kernel.CreateToolhelp32Snapshot(2, 0); entry = Entry(); entry.dwSize = ctypes.sizeof(entry)
        process = {}
        try:
            found = kernel.Process32FirstW(snapshot, ctypes.byref(entry))
            while found:
                process[int(entry.pid)] = (int(entry.parent), None)
                found = kernel.Process32NextW(snapshot, ctypes.byref(entry))
        finally:
            kernel.CloseHandle(snapshot)
    selected = {current}; previous = None
    while previous != selected:
        previous = selected.copy()
        selected |= {pid for pid, (parent, _) in process.items() if parent in selected}
    total = 0
    for pid in selected:
        if os.name != 'nt':
            total += process.get(pid, (0, 0))[1]
        else:
            handle = kernel.OpenProcess(0x0400|0x0010, False, pid)
            if handle:
                counters = Counters(); counters.cb = ctypes.sizeof(counters)
                if psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
                    total += counters.rss
                kernel.CloseHandle(handle)
    return total, len(selected)


class MemoryMonitor:
    def __init__(self):
        self.peak = 0; self.process_count_peak = 0; self.stop_event = threading.Event()
        self.thread = threading.Thread(target=self.run, daemon=True)

    def sample(self):
        resident, count = process_tree_rss(); self.peak = max(self.peak, resident)
        self.process_count_peak = max(self.process_count_peak, count)

    def run(self):
        while not self.stop_event.is_set():
            self.sample(); self.stop_event.wait(.2)

    def __enter__(self):
        self.thread.start(); return self

    def __exit__(self, *args):
        self.stop_event.set(); self.thread.join(); self.sample()

    def evidence(self):
        return {'aggregate_peak_rss_bytes': self.peak, 'memory_measurement': 'simultaneous process-tree RSS sampled every0.2s',
                'observed_process_tree_size_peak_including_parent_and_runtime_helpers': self.process_count_peak}


def deduplicate_profile_files(root, directories, canonical_by_sha, aliases):
    """Only equal-byte copies; retain all unique data and per-copy timing summaries."""
    import worker as common
    root = Path(root).resolve()
    for directory in directories:
        directory = Path(directory).resolve()
        if not directory.is_relative_to(root):
            raise ValueError('Profile deduplication path leaves the new profile tree.')
        for path in sorted(directory.rglob('*')):
            if not path.is_file():
                continue
            sha = common.digest(path); relative = path.relative_to(root).as_posix(); nbytes = path.stat().st_size
            canonical = canonical_by_sha.get(sha)
            if canonical is None:
                canonical_by_sha[sha] = relative
            elif canonical != relative:
                canonical_path = (root/canonical).resolve()
                if (not canonical_path.is_relative_to(root) or not canonical_path.is_file()
                        or canonical_path.stat().st_size != nbytes or common.digest(canonical_path) != sha
                        or canonical_path.read_bytes() != path.read_bytes()):
                    raise ValueError('Equal profile digest did not establish equal retained bytes.')
                aliases.append({'path': relative, 'canonical_path': canonical, 'sha256': sha, 'bytes': nbytes})
                path.unlink()  # Newly generated equal-byte timing duplicate only.


def resolve_profile_artifact(root, logical_path, aliases):
    """Saved-only resolver; aliases cannot authorize a changed canonical artifact."""
    import worker as common
    root = Path(root).resolve(); path = (root/logical_path).resolve()
    if not path.is_relative_to(root):
        raise ValueError('Logical profile path leaves its profile.')
    if path.is_file():
        return path
    found = [row for row in aliases if row['path'] == logical_path]
    if len(found) != 1:
        raise ValueError('Missing or ambiguous logical profile artifact.')
    row = found[0]; canonical = (root/row['canonical_path']).resolve()
    if (not canonical.is_relative_to(root) or canonical.stat().st_size != row['bytes']
            or common.digest(canonical) != row['sha256']):
        raise ValueError('Retained canonical profile artifact changed.')
    return canonical


def profile_production(output, *, remaining_numerical_seconds, stage_started):
    """Eight full timing copies/arm, service wall=batchwall/8; no efficacy readout."""
    import worker as common
    import controller as ctl
    job = os.environ.get('SLURM_JOB_ID', '')
    if not job.isdigit() or int(job) <= 0:
        raise ValueError('This profile is target-hardware-only inside its reviewed Locust allocation.')
    fidelities = (2048,)
    root = Path(output); root.mkdir(parents=True, exist_ok=False)
    before = common.source_pins(); began = perf_counter(); base = gp.ternary_grid()
    _, factors = gp.build_priors(base)
    seed = gen.FIXTURE_LIBRARY_BASE+3
    fields = gen.generate_library(factors, seed, purpose='fabricated_fixture', master_seed=gen.FIXTURE_MASTER_SEED)
    source = root/'profile_source_fields.npz'; np.savez_compressed(source, **fields)
    canonical_by_sha = {common.digest(source): source.relative_to(root).as_posix()}; aliases = []
    measurements = []; arm_seconds = {}; payload = {'scope': 'Full20 timing only; no efficacy metric inspection',
        'fixture_library_seed': seed, 'implementation_sha256_before': before, 'measurements': measurements,
        'pool_size': 702, 'workers': 8, 'copies_per_arm': 8, 'EI_batches_reused_across_fidelities': True,
        'profiled_fidelities': list(fidelities),
        'resource_admission_mode': 'target_only_all_pool_coarse_refine', 'production_policy': ctl.PRODUCTION_POLICY,
        'remaining_numerical_bound_seconds': remaining_numerical_seconds,
        'artifact_aliases': aliases, 'deduplication': 'equal_bytes_only_unique_data_retained',
        'completed_arm_rejection_rule': 'P32>6600 OR elapsedStage+remainingNumericalBound+P32>12000'}
    with MemoryMonitor() as memory, ProcessPoolExecutor(max_workers=8,
            mp_context=multiprocessing.get_context('spawn'), initializer=common.initialize_episode_worker,
            initargs=(base,)) as pool:
        for fantasies in fidelities:
            table = {}
            for arm in ctl.ARMS:
                if arm.endswith('_ei') and arm in arm_seconds:
                    table[arm] = arm_seconds[arm]
                else:
                    tasks = []
                    for copy in range(8):
                        copy_root = root/f'F{fantasies}-{arm}-copy{copy}'
                        folder = copy_root/'evaluator_only'; folder.mkdir(parents=True)
                        target = folder/source.name; shutil.copyfile(source, target)
                        tasks.append((str(target), str(copy_root), seed, arm, fantasies))
                    start = perf_counter(); results = list(pool.map(common.episode_task, tasks, chunksize=1))
                    wall = perf_counter()-start
                    if len(results) != 8 or any(row['property_count'] != 20 for row in results):
                        raise ValueError('Resource profile did not complete all eight full episodes.')
                    table[arm] = wall/8
                    deduplicate_profile_files(root, [Path(task[1]) for task in tasks], canonical_by_sha, aliases)
                    measurements.append({'fantasies': fantasies, 'arm': arm, 'copies': 8,
                        'completed_episodes': 8, 'batch_wall_seconds': wall,
                        'effective_eight_CPU_service_wall_seconds_per_episode': wall/8})
                    if arm.endswith('_ei'):
                        arm_seconds[arm] = wall/8
                    print(json.dumps({'profile': 'full20', 'F': fantasies, 'arm': arm, 'batch_wall_seconds': wall}), flush=True)
                payload.update(elapsed_seconds=perf_counter()-began, **memory.evidence())
                common.write_json(root/'production_profile.json', payload)
                projected32 = 120+1.25*32*sum(table.values())
                if (projected32 > 6600 or perf_counter()-stage_started+remaining_numerical_seconds+projected32 > 12000):
                    break
            unrun = [arm for arm in ctl.ARMS if arm not in table]
            payload.setdefault('by_fidelity', {})[fantasies] = {'four_arm_service_wall_seconds': table,
                'sum_four_arm_service_wall_seconds': sum(table.values()),
                'completed_arms': list(table), 'unrun_arms': unrun,
                'full_four_arm_measurement_complete': not unrun,
                'resource_rejected_after_completed_arms': bool(unrun),
                'sum_completed_arm_service_wall_seconds': sum(table.values()),
                'projection_is_lower_bound': bool(unrun),
                'remaining_numerical_bound_seconds': remaining_numerical_seconds,
                'combined_stage_lower_bound_seconds': {libraries: perf_counter()-stage_started+
                    remaining_numerical_seconds+120+1.25*libraries*sum(table.values()) for libraries in [32, 64]},
                'projected_science_seconds': {libraries: 120+1.25*libraries*sum(table.values()) for libraries in [32, 64]}}
            common.write_json(root/'production_profile.json', payload)
    after = common.source_pins()
    if before != after:
        raise ValueError('Profile implementation changed during full-episode measurements.')
    payload.update(completed=True, implementation_sha256_after=after, all_source_pins_unchanged=True,
        elapsed_seconds=perf_counter()-began, **memory.evidence(),
        output_bytes=sum(path.stat().st_size for path in root.rglob('*') if path.is_file()))
    common.write_json(root/'production_profile.json', payload)
    return payload


def full_rehearsal(output, validation_summary_path, libraries, maximum_elapsed_seconds=6600):
    import worker as common
    validation = json.loads(Path(validation_summary_path).read_text())
    if (not validation['all_numerical_checks_pass'] or validation['chosen_fantasies'] != 2048
            or validation['production_policy'] != common.ctl.PRODUCTION_POLICY
            or libraries not in [32, 64] or libraries != validation['chosen_library_count']
            or not 0 < maximum_elapsed_seconds <= 6600):
        raise ValueError('Full resource rehearsal requires sealed heldout pass and unchanged fidelity.')
    job = os.environ.get('SLURM_JOB_ID', '')
    if not job.isdigit() or int(job) <= 0:
        raise ValueError('The complete rehearsal runs in the same reviewed Locust allocation.')
    fantasies = validation['chosen_fantasies']; root = Path(output)
    root.mkdir(parents=True, exist_ok=False); before = common.source_pins(); began = perf_counter()
    config = {'implementation_sha256': before, 'inputs_sha256': {}}
    config_sha = sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()
    with MemoryMonitor() as memory:
        records = common.run_study(libraries, fantasies, root/'output', purpose='fabricated_fixture',
            library_seed_base=gen.FIXTURE_LIBRARY_BASE, master_seed=gen.FIXTURE_MASTER_SEED)
        common.seal_artifacts(root/'output', config, config_sha, began, len(records), memory.evidence())
        (root/'worker.stdout.txt').write_text('Bounded wrapper-equivalent resource fixture log\n')
        (root/'worker.stderr.txt').write_text('')
        common.write_json(root/'remote_envelope.json', {'fixture': True,
            'artifact_manifest_sha256': common.digest(root/'output'/'artifact_manifest.json')})
        with tempfile.NamedTemporaryFile(prefix='p5-rehearsal-size-', suffix='.zip',
                dir=root.parent.parent, delete=False) as temporary:
            zip_path = Path(temporary.name)
        with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
            for path in root.rglob('*'):
                if path.is_file():
                    archive.write(path, path.relative_to(root).as_posix())
        zip_bytes = zip_path.stat().st_size; zip_sha = common.digest(zip_path)
        zip_path.unlink()  # Newly created size-proof archive only; raw evidence remains intact.
    after = common.source_pins()
    if before != after:
        raise ValueError('Runtime sources changed during the full-cohort resource rehearsal.')
    elapsed = perf_counter()-began
    output_bytes = sum(path.stat().st_size for path in root.rglob('*') if path.is_file())+65536
    row = {'pool_size': 702, 'library_count': libraries, 'starts': 1, 'fantasies': fantasies,
        'completed_episodes': len(records), 'expected_episodes': 4*libraries,
        'all_structural_checks_pass': True, 'elapsed_seconds': elapsed, 'output_bytes': output_bytes,
        'result_zip_bytes': zip_bytes, **memory.evidence()}
    passed = (elapsed <= maximum_elapsed_seconds and row['aggregate_peak_rss_bytes'] <= 12*1024**3
        and output_bytes <= 256*1024**2 and row['result_zip_bytes'] <= 128*1024**2)
    result = {'completed': True, 'all_resource_checks_pass': passed,
        'complete_full_cohort_rehearsal': True, 'elapsed_seconds': elapsed, 'library_count': libraries,
        'completed_episodes': len(records), 'aggregate_peak_rss_bytes': memory.peak,
        'output_upper_bound_bytes': output_bytes, 'zip_upper_bound_bytes': zip_bytes,
        'maximum_elapsed_seconds': maximum_elapsed_seconds, 'temporary_size_zip_sha256': zip_sha,
        'elapsed_limit_enforcement': 'post_run_acceptance_threshold; global12600process_group_hardcap',
        'temporary_size_zip_retained': False,
        'chosen_shape': {'pool_size': 702, 'library_count': libraries, 'starts': 1},
        'fantasies': fantasies, 'expected_episodes': 4*libraries, 'measurements': [row],
        'settings': common.SETTINGS, 'implementation_sha256': before,
        'implementation_sha256_before': before, 'implementation_sha256_after': after,
        'validation_summary_sha256': common.digest(validation_summary_path)}
    common.write_json(root/'resource_fixture_result.json', result)
    return result


def main():
    parser = ArgumentParser(); parser.add_argument('--mode', choices=['profile', 'rehearsal'], required=True)
    parser.add_argument('--output'); parser.add_argument('--validation-summary'); parser.add_argument('--libraries', type=int)
    parser.add_argument('--remaining-numerical-seconds', type=float)
    args = parser.parse_args()
    if args.mode == 'profile':
        if not args.output or args.remaining_numerical_seconds is None:
            raise ValueError('Profile requires a fresh output and the reviewed remaining numerical bound.')
        profile_production(args.output, remaining_numerical_seconds=args.remaining_numerical_seconds,
            stage_started=perf_counter())
    else:
        full_rehearsal(args.output, args.validation_summary, args.libraries)


if __name__ == '__main__':
    for variable in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']:
        os.environ[variable] = '1'
    with threadpool_limits(limits=1):
        main()
