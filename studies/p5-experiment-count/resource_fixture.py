"""Fabricated complete-count resource rehearsal; no actual scientific inputs."""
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
    value = Counters(); value.cb = ctypes.sizeof(value)
    ctypes.windll.kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    handle = ctypes.windll.kernel32.GetCurrentProcess()
    ctypes.windll.psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
    ctypes.windll.psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
    if not ctypes.windll.psapi.GetProcessMemoryInfo(handle, ctypes.byref(value), value.cb):
        raise ValueError('Peak working set could not be measured.')
    return int(value.PeakWorkingSetSize)


def fake_datasets():
    x, raw, y = fabricated_pool(count=921, channels=89)
    _, smooth_raw, smooth_y = fabricated_pool(count=921, channels=89, smooth=True)
    axis = np.linspace(1., 4., 89); result = []
    for library_seed in worker.SEEDS:
        rng = np.random.default_rng(library_seed)
        hidden = np.sin(x@(6*rng.normal(size=(3, 4)))).sum(axis=1)
        for condition in ['clean', 'leading_signal']:
            target = y+.3*hidden if condition == 'clean' else 2+y+.15*hidden
            result.append(worker.Dataset(f'synthetic-{library_seed}-{condition}', x, raw, target, axis,
                'FABRICATED units', condition, library_seed))
    result.append(worker.Dataset('measured-feco-coercivity', x, smooth_raw, smooth_y, axis,
                                 'FABRICATED units', 'measured', None))
    return result


def main():
    began = perf_counter(); measurements = []
    for pool_size, starts in [(177, 2), (177, 1), (121, 1)]:
        begin = perf_counter()
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)/'output'
            with threadpool_limits(limits=1):
                diagnostic = worker.run_study(fake_datasets(), pool_size, starts, worker.ctl.DEFAULT_SETTINGS, output)
            records = json.loads((output/'records.json').read_text())
            output_bytes = sum(path.stat().st_size for path in output.rglob('*') if path.is_file())
            output_files = sum(path.is_file() for path in output.rglob('*'))
            value = {'pool_size': pool_size, 'starts': starts, 'completed_episodes': len(records),
                'elapsed_seconds': perf_counter()-begin, 'peak_working_set_bytes_windows': peak_memory(),
                'output_bytes': output_bytes, 'output_files': output_files,
                'all_structural_checks_pass': diagnostic['all_structural_checks_pass'],
                'min_property_count': min(row['property_count'] for row in records),
                'max_property_count': max(row['property_count'] for row in records),
                'max_xrd_count': max(row['xrd_count'] for row in records),
                'max_kg_recomputations': max(row['kg_recomputations'] for row in records),
                'terminal_rule': worker.ctl.DEFAULT_SETTINGS['terminal_rule']}
        value['twice_runtime_at_most_1800_seconds'] = 2*value['elapsed_seconds'] <= 1800
        value['peak_below_1_5_gib'] = value['peak_working_set_bytes_windows'] < 1.5*1024**3
        value['output_below_80_mib'] = output_bytes < 80*1024**2
        measurements.append(value)
        print(json.dumps(value, allow_nan=False), flush=True)
        if all(value[key] for key in ['twice_runtime_at_most_1800_seconds', 'peak_below_1_5_gib', 'output_below_80_mib']):
            break
    last = measurements[-1]
    if not all(last[key] for key in ['twice_runtime_at_most_1800_seconds', 'peak_below_1_5_gib', 'output_below_80_mib']):
        raise ValueError('No prospectively registered fabricated resource plan fits; do not dispatch.')
    payload = {'scope': 'Fabricated full20-experiment episodes only; no actual scientific arrays opened',
        'resource_ladder': [[177, 2], [177, 1], [121, 1]], 'measurements': measurements,
        'chosen_shape': {'pool_size': last['pool_size'], 'starts': last['starts']},
        'settings': worker.ctl.DEFAULT_SETTINGS, 'total_elapsed_seconds': perf_counter()-began,
        'implementation_sha256': {name: worker.digest(Path(__file__).parent/name)
                                  for name in worker.MODEL_SOURCES+['controller.py', 'worker.py']},
        'platform': platform.platform(),
        'limit': 'Prospective resource planning only; actual Locust cap1CPU/2GiB/45min/2400sec, no outcome-driven fallback or retry'}
    worker.write_json(Path(__file__).with_name('resource_fixture_result.json'), payload)
    print(json.dumps({'chosen_shape': payload['chosen_shape'], 'total_elapsed_seconds': payload['total_elapsed_seconds']}))


if __name__ == '__main__':
    main()
