"""Full toy-namespace rehearsal with unchanged-code and returned-ZIP size proofs."""
import ctypes
from ctypes import wintypes
import json
from pathlib import Path
import platform
import sys
import tempfile
from time import perf_counter
from zipfile import ZipFile, ZIP_DEFLATED

from threadpoolctl import threadpool_limits

import generator as gen
import worker


def source_pins():
    return {name: worker.digest(Path(__file__).parent/name) for name in worker.SOURCE_FILES}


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
        raise ValueError('Peak working set measurement failed.')
    return int(value.PeakWorkingSetSize)


def wrapper_zip(stage, destination, elapsed):
    for name in ['worker.stdout.txt', 'worker.stderr.txt']:
        # Producer prints one final environment JSON on success. These placeholders
        # deliberately exceed that output; remaining log allowance is separate.
        (stage/name).write_bytes((b'BOUNDED_FABRICATED_LOG\n'*4000)[:65536])
    files = [path for path in (stage/'output').rglob('*') if path.is_file()]
    files += [stage/'worker.stdout.txt', stage/'worker.stderr.txt']
    envelope = {'status': 'complete', 'returncode': 0, 'elapsed_seconds': elapsed,
        'slurm_job_id': 'FABRICATED_RESOURCE_ONLY', 'host': platform.node(), 'python': sys.version,
        'freeze_sha256': '0'*64,
        'files_sha256': {path.relative_to(stage).as_posix(): worker.digest(path) for path in files},
        'scope': 'Wrapper-equivalent returned archive for fabricated resource sizing only'}
    worker.write_json(stage/'remote_result.json', envelope)
    with ZipFile(destination, 'w', ZIP_DEFLATED) as archive:
        for path in files+[stage/'remote_result.json']:
            archive.write(path, path.relative_to(stage).as_posix())
    return destination.stat().st_size


def main():
    overall_begin = perf_counter(); before = source_pins(); measurements = []
    driver_before = worker.digest(Path(__file__))
    for library_count, starts in [(64, 2), (64, 1), (32, 1)]:
        begin = perf_counter(); attempt_before = source_pins()
        if attempt_before != before:
            raise ValueError('Scientific sources changed before a resource attempt.')
        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp)/'stage'; stage.mkdir(); output = stage/'output'
            with threadpool_limits(limits=1):
                result = worker.run_study(library_count, starts, output, purpose='fabricated_fixture',
                    library_seed_base=gen.FIXTURE_LIBRARY_BASE, master_seed=gen.FIXTURE_MASTER_SEED)
            worker.seal_artifacts(output, 'FABRICATED_RESOURCE_CONFIG', before, result,
                {'python': sys.version, 'numpy': worker.np.__version__, 'platform': platform.platform(),
                 'elapsed_seconds': perf_counter()-begin, 'peak_rss_native': peak_memory()//1024,
                 'peak_rss_native_units': 'Windows planning working-set KiB; not scientific execution'})
            output_bytes = sum(path.stat().st_size for path in output.rglob('*') if path.is_file())
            output_files = sum(path.is_file() for path in output.rglob('*'))
            zip_bytes = wrapper_zip(stage, Path(tmp)/'result.zip', perf_counter()-begin)
            after = source_pins()
            if after != before or worker.digest(Path(__file__)) != driver_before:
                raise ValueError('Scientific sources changed during the full rehearsal; evidence invalid.')
            value = {'pool_size': 702, 'library_count': library_count, 'starts': starts,
                'completed_episodes': result['completed_episodes'], 'elapsed_seconds': perf_counter()-begin,
                'peak_working_set_bytes_windows': peak_memory(), 'output_bytes': output_bytes,
                'output_files': output_files, 'result_zip_bytes': zip_bytes,
                'stage_plus_result_bytes': output_bytes+zip_bytes,
                'wrapper_dummy_stdout_bytes': 65536, 'wrapper_dummy_stderr_bytes': 65536,
                'all_structural_checks_pass': result['all_structural_checks_pass'],
                'unique_forecast_objects': result['unique_forecast_objects'],
                'purpose': 'fabricated_fixture', 'library_seed_base': gen.FIXTURE_LIBRARY_BASE,
                'master_seed': gen.FIXTURE_MASTER_SEED,
                'implementation_sha256_before': attempt_before, 'implementation_sha256_after': after}
        value['twice_runtime_at_most_1800_seconds'] = 2*value['elapsed_seconds'] <= 1800
        value['peak_below_1_5_gib'] = value['peak_working_set_bytes_windows'] < 1.5*1024**3
        value['output_below_64_mib'] = output_bytes <= 64*1024**2
        value['stage_plus_result_below_128_mib'] = value['stage_plus_result_bytes'] <= 128*1024**2
        measurements.append(value)
        print(json.dumps(value, allow_nan=False), flush=True)
        if all(value[key] for key in ['twice_runtime_at_most_1800_seconds', 'peak_below_1_5_gib',
                                     'output_below_64_mib', 'stage_plus_result_below_128_mib']):
            break
    last = measurements[-1]
    if not all(last[key] for key in ['twice_runtime_at_most_1800_seconds', 'peak_below_1_5_gib',
                                   'output_below_64_mib', 'stage_plus_result_below_128_mib']):
        raise ValueError('No preregistered resource plan fits; do not dispatch scientific study.')
    after = source_pins()
    driver_after = worker.digest(Path(__file__))
    if after != before or driver_after != driver_before:
        raise ValueError('Scientific source fingerprints changed before final resource record.')
    payload = {'scope': 'Full toy-library20-count rehearsal; scientific seed namespaces never drawn locally',
        'resource_ladder': [{'pool_size': 702, 'library_count': libraries, 'starts': starts} for libraries, starts in [(64, 2), (64, 1), (32, 1)]],
        'measurements': measurements, 'chosen_shape': {key: last[key] for key in ['pool_size', 'library_count', 'starts']},
        'settings': worker.SETTINGS, 'total_elapsed_seconds': perf_counter()-overall_begin,
        'implementation_sha256': after, 'implementation_sha256_before': before, 'implementation_sha256_after': after,
        'resource_driver_sha256_before': driver_before, 'resource_driver_sha256_after': driver_after,
        'platform': platform.platform(), 'limits': 'Actual scientific run remains1CPU2GiB45min2400sec; no outcome-driven fallback or retry'}
    worker.write_json(Path(__file__).with_name('resource_fixture_result.json'), payload)
    print(json.dumps({'chosen_shape': payload['chosen_shape'], 'total_elapsed_seconds': payload['total_elapsed_seconds']}))


if __name__ == '__main__':
    main()
