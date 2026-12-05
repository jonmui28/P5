"""Full-episode fabricated resource rehearsal; never opens actual study inputs."""
import ctypes
from ctypes import wintypes
import json
from pathlib import Path
import platform
import tempfile
from time import perf_counter

import numpy as np
from threadpoolctl import threadpool_limits

import worker
from test_controller import fabricated_pool


def peak_memory():
    class Counters(ctypes.Structure):
        _fields_ = [('cb', wintypes.DWORD), ('PageFaultCount', wintypes.DWORD)]+[
            (name, ctypes.c_size_t) for name in ['PeakWorkingSetSize', 'WorkingSetSize',
                'QuotaPeakPagedPoolUsage', 'QuotaPagedPoolUsage', 'QuotaPeakNonPagedPoolUsage',
                'QuotaNonPagedPoolUsage', 'PagefileUsage', 'PeakPagefileUsage']]
    counters = Counters(); counters.cb = ctypes.sizeof(counters)
    ctypes.windll.kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    handle = ctypes.windll.kernel32.GetCurrentProcess()
    ctypes.windll.psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
    ctypes.windll.psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
    if not ctypes.windll.psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
        raise ValueError('Peak memory query failed.')
    return int(counters.PeakWorkingSetSize)


def fake_datasets():
    x, raw, y = fabricated_pool(count=921, channels=89)
    axis = np.linspace(1., 4., 89)
    result = []
    for library_seed in worker.SEEDS:
        rng = np.random.default_rng(library_seed)
        frequency = rng.normal(size=(3, 4))*6
        hidden = np.sin(x@frequency).sum(axis=1)
        for condition in ['clean', 'leading_signal']:
            target = y+.3*hidden if condition == 'clean' else 2+y+.15*hidden
            result.append(worker.Dataset(f'synthetic-{library_seed}-{condition}', x, raw, target, axis,
                                        'FABRICATED units', condition, library_seed))
    result.append(worker.Dataset('measured-feco-coercivity', x, raw, y, axis, 'FABRICATED units', 'measured', None))
    return result


def main():
    began = perf_counter()
    records = []
    for pool_size, starts in [(49, 2), (25, 2), (25, 1)]:
        begin = perf_counter()
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)/'output'
            with threadpool_limits(limits=1):
                result = worker.run_study(fake_datasets(), pool_size, starts, worker.ctl.DEFAULT_SETTINGS, output)
            rows = json.loads((output/'records.json').read_text())
            output_bytes = sum(path.stat().st_size for path in output.rglob('*') if path.is_file())
            output_files = sum(path.is_file() for path in output.rglob('*'))
            measurement = {'pool_size': pool_size, 'starts': starts, 'completed_episodes': len(rows),
                'elapsed_seconds': perf_counter()-begin, 'peak_working_set_bytes_windows': peak_memory(),
                'output_bytes': output_bytes, 'output_files': output_files,
                'all_structural_checks_pass': result['all_structural_checks_pass'],
                'max_xrd_count': max(row['xrd_count'] for row in rows),
                'max_property_count': max(row['property_count'] for row in rows),
                'max_repeated_kg_decisions': max(row['kg_recomputations'] for row in rows)}
        measurement['twice_runtime_at_most_1800_seconds'] = 2*measurement['elapsed_seconds'] <= 1800
        measurement['peak_below_1_5_gib'] = measurement['peak_working_set_bytes_windows'] < 1.5*1024**3
        measurement['output_below_80_mib'] = output_bytes < 80*1024**2
        records.append(measurement)
        print(json.dumps(measurement, allow_nan=False), flush=True)
        if all(measurement[key] for key in ['twice_runtime_at_most_1800_seconds', 'peak_below_1_5_gib', 'output_below_80_mib']):
            break
    payload = {'scope': 'Full-size FABRICATED complete episodes only; no actual study data opened',
        'resource_ladder': [[49, 2], [25, 2], [25, 1]], 'measurements': records,
        'chosen_shape': {'pool_size': records[-1]['pool_size'], 'starts': records[-1]['starts']},
        'settings': worker.ctl.DEFAULT_SETTINGS, 'total_elapsed_seconds': perf_counter()-began,
        'implementation_sha256': {name: worker.digest(Path(__file__).parent/name)
                                  for name in worker.MODEL_SOURCES+['controller.py', 'worker.py']},
        'platform': platform.platform(),
        'limits': 'Resource planning only; actual Locust execution retains 1CPU/2GiB/45min/2400sec ceilings and no retry'}
    worker.write_json(Path(__file__).with_name('resource_fixture_result.json'), payload)
    print(json.dumps({'chosen_shape': payload['chosen_shape'], 'total_elapsed_seconds': payload['total_elapsed_seconds']}))


if __name__ == '__main__':
    main()
