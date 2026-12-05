"""Same-shape FABRICATED resource test; never opens measured archive data."""
import json
from pathlib import Path
import platform
import tempfile
from time import perf_counter

from threadpoolctl import threadpool_limits
import generator as gen
import worker
from test_generator import fixture_arrays


def main():
    begin = perf_counter()
    arrays = fixture_arrays(921, 89)
    reference = gen.validate_reference(arrays, expected_shape=(921, 89))
    with tempfile.TemporaryDirectory() as tmp:
        output = Path(tmp)/'output'
        with threadpool_limits(limits=1):
            worker.export_build(reference, output, worker.SEEDS, gen.DEFAULT_SETTINGS, 'FABRICATED_RESOURCE_FIXTURE', {})
        total_bytes = sum(path.stat().st_size for path in output.rglob('*') if path.is_file())
        files = sum(path.is_file() for path in output.rglob('*'))
    try:
        import psutil
        memory = psutil.Process().memory_info()
        peak = getattr(memory, 'peak_wset', None)
        memory_measurement = 'Windows peak working set bytes'
    except ImportError:
        peak = None
        memory_measurement = 'Unavailable'
    if peak is None:
        try:
            import ctypes
            from ctypes import wintypes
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
            if ctypes.windll.psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
                peak = counters.PeakWorkingSetSize
                memory_measurement = 'Windows GetProcessMemoryInfo peak working set bytes'
        except (AttributeError, ImportError):
            pass
    if peak is None:
        try:
            import resource
            peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024
            memory_measurement = 'Linux peak resident set converted KiB to bytes'
        except ImportError:
            pass
    result = {'scope': 'Fabricated numeric fixture only; no measured archive arrays opened',
        'candidates': 921, 'channels': 89, 'seeds': worker.SEEDS,
        'conditions': list(gen.CONDITIONS), 'elapsed_seconds': perf_counter()-begin,
        'peak_memory_bytes': peak, 'memory_measurement': memory_measurement,
        'output_bytes': total_bytes, 'output_files': files,
        'platform': platform.platform(), 'implementation_sha256': {
            name: gen.digest(Path(__file__).parent/name) for name in ['generator.py', 'worker.py']},
        'limits': 'Fabricated timing/memory is a planning estimate, not a guarantee for measured reference; one Locust job retains resource ceilings'}
    worker.write_json(Path(__file__).with_name('resource_fixture_result.json'), result)
    print(json.dumps(result, allow_nan=False))


if __name__ == '__main__':
    main()
