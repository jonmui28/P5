"""Full independent-TOY-library resource rehearsal; never uses scientific seeds."""
import ctypes
from ctypes import wintypes
import json
from pathlib import Path
import platform
import tempfile
from time import perf_counter

from threadpoolctl import threadpool_limits

import generator as gen
import worker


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
        raise ValueError('Peak memory measurement failed.')
    return int(value.PeakWorkingSetSize)


def main():
    began = perf_counter(); measurements = []
    for library_count, starts in [(32, 2), (32, 1), (16, 1)]:
        begin = perf_counter()
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)/'output'
            with threadpool_limits(limits=1):
                result = worker.run_study(library_count, starts, output, purpose='fabricated_fixture',
                    library_seed_base=gen.FIXTURE_LIBRARY_BASE, master_seed=gen.FIXTURE_MASTER_SEED)
            output_bytes = sum(path.stat().st_size for path in output.rglob('*') if path.is_file())
            output_files = sum(path.is_file() for path in output.rglob('*'))
            value = {'pool_size': 351, 'library_count': library_count, 'starts': starts,
                'completed_episodes': result['completed_episodes'], 'elapsed_seconds': perf_counter()-begin,
                'peak_working_set_bytes_windows': peak_memory(), 'output_bytes': output_bytes,
                'output_files': output_files, 'all_structural_checks_pass': result['all_structural_checks_pass'],
                'unique_forecast_objects': result['unique_forecast_objects'],
                'purpose': 'fabricated_fixture', 'library_seed_base': gen.FIXTURE_LIBRARY_BASE,
                'master_seed': gen.FIXTURE_MASTER_SEED}
        value['twice_runtime_at_most_1800_seconds'] = 2*value['elapsed_seconds'] <= 1800
        value['peak_below_1_5_gib'] = value['peak_working_set_bytes_windows'] < 1.5*1024**3
        value['output_below_80_mib'] = output_bytes < 80*1024**2
        measurements.append(value)
        print(json.dumps(value, allow_nan=False), flush=True)
        if all(value[key] for key in ['twice_runtime_at_most_1800_seconds', 'peak_below_1_5_gib', 'output_below_80_mib']):
            break
    last = measurements[-1]
    if not all(last[key] for key in ['twice_runtime_at_most_1800_seconds', 'peak_below_1_5_gib', 'output_below_80_mib']):
        raise ValueError('No prospectively registered resource plan fits; no scientific dispatch.')
    payload = {'scope': 'Full fabricated-namespace GP libraries andcomplete20-count episodes; no scientific seeds/generated scientific fields',
        'resource_ladder': [{'pool_size': 351, 'library_count': libraries, 'starts': starts} for libraries, starts in [(32, 2), (32, 1), (16, 1)]],
        'measurements': measurements,
        'chosen_shape': {key: last[key] for key in ['pool_size', 'library_count', 'starts']},
        'settings': worker.SETTINGS, 'total_elapsed_seconds': perf_counter()-began,
        'implementation_sha256': {name: worker.digest(Path(__file__).parent/name) for name in worker.SOURCE_FILES},
        'platform': platform.platform(), 'limits': 'Planning evidence only; actual1CPU2GiB45min2400sec withno automatic retry/fallback'}
    worker.write_json(Path(__file__).with_name('resource_fixture_result.json'), payload)
    print(json.dumps({'chosen_shape': payload['chosen_shape'], 'total_elapsed_seconds': payload['total_elapsed_seconds']}))


if __name__ == '__main__':
    main()
