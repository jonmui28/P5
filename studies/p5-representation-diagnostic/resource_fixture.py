"""Full-size fabricated planning fixture, never measured-array science."""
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
from test_predictor import fixture_dataset


def peak_windows_working_set():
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
        raise ValueError('Peak memory measurement failed.')
    return int(counters.PeakWorkingSetSize)


def main():
    begin = perf_counter()
    base = fixture_dataset(n=921, channels=89)
    datasets = []
    for seed in worker.SEEDS:
        for condition in ['clean', 'leading_signal']:
            target = base.target+np.random.default_rng(seed).normal(0., .1, size=921)
            datasets.append(worker.Dataset(f'synthetic-{seed}-{condition}', base.composition, base.spectra,
                target, base.axis, 'FABRICATED units', condition, seed))
    datasets.append(worker.Dataset('measured-feco-coercivity', base.composition, base.spectra,
        base.target, base.axis, 'FABRICATED units', 'measured', None))
    distance = np.sum((base.composition[:, None]-base.composition[None, :])**2, axis=2)
    anchors = np.random.default_rng(561200).permutation(921)[:32].tolist()
    initial = []
    for anchor in anchors:
        chosen = [anchor]
        while len(chosen) < 6:
            available = np.array(sorted(set(range(921))-set(chosen)))
            chosen.append(int(available[np.argmax(distance[np.ix_(available, chosen)].min(axis=1))]))
        initial.append(chosen)
    schedule = {'anchors': anchors, 'initial_by_start': initial}
    with tempfile.TemporaryDirectory() as tmp:
        output = Path(tmp)/'output'
        with threadpool_limits(limits=1):
            result = worker.run_diagnostic(datasets, schedule, output)
        output_bytes = sum(path.stat().st_size for path in output.rglob('*') if path.is_file())
        output_files = sum(path.is_file() for path in output.rglob('*'))
    peak = peak_windows_working_set()
    record = {'scope': 'Full-size FABRICATED fixture only; no actual scientific input opened',
        'rows': 921, 'channels': 89, 'datasets': 7, 'cases': 32, 'training_counts': [6, 10],
        'models': list(worker.pred.MODELS), 'model_predictions': result['model_predictions'],
        'elapsed_seconds': perf_counter()-begin, 'peak_working_set_bytes_windows': peak,
        'output_bytes': output_bytes, 'output_files': output_files,
        'all_structural_checks_pass': result['all_structural_checks_pass'],
        'implementation_sha256': {name: worker.digest(Path(__file__).parent/name) for name in ['predictor.py', 'worker.py']},
        'platform': platform.platform(),
        'limit': 'Planning estimate on fabricated data, not a resource guarantee; reviewed Locust ceilings remain mandatory'}
    worker.write_json(Path(__file__).with_name('resource_fixture_result.json'), record)
    print(json.dumps(record, allow_nan=False))


if __name__ == '__main__':
    main()
