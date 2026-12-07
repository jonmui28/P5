"""Lightweight resource observations and fixed-shape accounting, not policy tuning."""
from pathlib import Path
import json
import ctypes
import os
import tempfile
import threading
from time import perf_counter
import zipfile

MIB=1024**2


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
        self.peak=0;self.process_count_peak=0;self.stop=threading.Event();self.thread=threading.Thread(target=self.run,daemon=True)
    def sample(self):
        value,count=process_tree_rss();self.peak=max(self.peak,value);self.process_count_peak=max(self.process_count_peak,count)
    def run(self):
        while not self.stop.is_set():self.sample();self.stop.wait(.2)
    def __enter__(self):self.sample();self.thread.start();return self
    def __exit__(self,*unused):self.stop.set();self.thread.join();self.sample()
    def evidence(self):return {'aggregate_peak_rss_bytes':self.peak,'memory_measurement':'simultaneous process-tree RSS sampled every0.2s',
        'observed_process_tree_size_peak_including_parent_and_helpers':self.process_count_peak}


def literal_shape_bounds(libraries=256,development=64):
    n=351;steps=14
    forecast=3*(steps*2*n*8)+steps*2*8+steps*n*8+steps*n+6*512
    # Writer-enforced serialization ceilings, with complete literal decision and
    # receipt payloads (no aliases/precision changes). Reserved per-episode misc
    # covers record, trajectory and sealed-summary JSON separately from bothlogs.
    episode=forecast+56*1024+32*1024+12*1024
    field=5*n*8+2*8+7*512
    priors=2*2*n*n*8+n*3*8+3*512
    total_libraries=libraries+development
    raw=4*total_libraries*episode+total_libraries*field+2*priors+24*MIB
    return {'libraries_resource':libraries,'libraries_development':development,'episodes':4*total_libraries,
        'forecasts_npz_per_episode_upper':forecast,'history_json_per_episode_upper':56*1024,
        'decision_JSONL_per_episode_upper':32*1024,'other_episode_JSON_upper':12*1024,
        'episode_upper':episode,'source_NPZ_per_library_upper':field,'known_priors_NPZ_per_study_upper':priors,
        'outer_manifest_wrapper_global_metadata_reserve':24*MIB,'wrapper_logs_metadata_reserve':16*MIB,'global_duplicate_indices_manifests_reserve':8*MIB,'combined_raw_upper_bytes':raw,
        'forecast_schema':'componentmean/variance/EI each14x2x351float64;weights14x2float64;mixtureEI14x351float64;eligible14x351bool',
        'NPZ_member_header_and_DEFLATE_allowance_bytes':512,'all_evidence_retained':True,'forecast_aliasing':'exact_null_same_library_whole_NPZ_v1','safe_raw_bound_assumes_no_alias_savings':True,
        'expected_full_exact_alias_saving_bytes':total_libraries*(forecast-1024)}



def preflight_literal_profile():
    import worker as common
    bounds=literal_shape_bounds()
    return {'schema_version':'p5_shared_pattern_literal_resource_v1','implementation_sha256':common.source_pins(),
        'settings':common.SETTINGS,'literal_shape_bounds':bounds,'output_upper_bound_bytes':bounds['combined_raw_upper_bytes'],
        'all_literal_checks_pass':bounds['combined_raw_upper_bytes']<=512*MIB,
        'source_field_or_kernel_calculations_executed':False,
        'ZIP_scope':'Actual source-identical full256 fake ZIP and complete-phase projection must pass beforeDEV; no unmeasured compression guarantee',
        'no_field_draws':True,'maximum_worker_processes':8,'BLAS_threads_per_process':1}


def enforce_episode_sizes(folder):
    folder=Path(folder);bound=literal_shape_bounds()
    for name,key in [('history.json','history_json_per_episode_upper'),('prequery_decisions.jsonl','decision_JSONL_per_episode_upper'),('forecasts.npz','forecasts_npz_per_episode_upper')]:
        if name=='forecasts.npz' and not (folder/name).exists():
            if not (folder/'forecast_alias.json').is_file() or (folder/'forecast_alias.json').stat().st_size>1024:raise ValueError('Missing bounded exact-null alias descriptor.')
        elif (folder/name).stat().st_size>bound[key]:raise ValueError('Literal serialized episode bound exceeded: '+name)
    existing=[folder/name for name in ['sealed_summary.json','record.json','experiment_count_trajectory.json'] if (folder/name).exists()]
    if sum(path.stat().st_size for path in existing)>bound['other_episode_JSON_upper']:raise ValueError('Literal episode metadata bound exceeded.')


def output_bytes(folder):return sum(p.stat().st_size for p in Path(folder).rglob('*') if p.is_file())


def maximum_cohort_resource(output,config,config_sha,bank,memory):
    import worker as common
    import generator as gen
    folder=Path(output);folder.mkdir(parents=True,exist_ok=False);before=common.source_pins();began=perf_counter()
    if literal_shape_bounds()['combined_raw_upper_bytes']>512*MIB:
        raise ValueError('Literal full-stage raw bound must pass before any resource field draws.')
    records,summary=common.run_study(folder/'output',256,purpose='resource_fixture',library_seed_base=gen.RESOURCE_LIBRARY_BASE,master_seed=gen.RESOURCE_MASTER_SEED,bank=bank)
    common.seal_artifacts(folder/'output',config,config_sha,began,len(records),memory.evidence())
    # The size probe retains no duplicate inner ZIP in the final outer package.
    with tempfile.NamedTemporaryFile(prefix='p5-e66-resource-size-',suffix='.zip',dir=folder.parent.parent,delete=False) as handle:zip_path=Path(handle.name)
    try:
        with zipfile.ZipFile(zip_path,'w',compression=zipfile.ZIP_DEFLATED) as archive:
            for path in sorted((folder/'output').rglob('*')):
                if path.is_file():archive.write(path,path.relative_to(folder).as_posix())
        zipped=zip_path.stat().st_size;zip_sha=common.digest(zip_path)
    finally:zip_path.unlink()
    elapsed=perf_counter()-began;raw=output_bytes(folder);after=common.source_pins();literal=literal_shape_bounds()
    # DEV64 is1/4 the fixed resource256. The extra10percent is an empirical
    # compression cushion, not a theorem. Repeated multipartmetadata max9x3MiB
    # and outer/wrapperJSON/log reserve24MiB are counted without compression credit.
    projected_zip=int(1.10*1.25*zipped+0.999999)+27*MIB+24*MIB
    proof={'complete_maximum_resource_cohort':True,'library_count':256,'completed_episodes':len(records),
        'elapsed_seconds':elapsed,'actual_resource_raw_bytes':raw,'actual_resource_zip_bytes':zipped,
        'temporary_size_zip_sha256':zip_sha,'temporary_size_zip_retained':False,
        'aggregate_peak_rss_bytes':memory.peak,'literal_shape_bounds':literal,
        'projected_complete_preflight_zip_bytes':projected_zip,
        'zip_projection':'1.10empiricalcushion x1.25measuredfullfakeZIP for256resource+64DEV; plus27MiB repeatedmultipartmetadata and24MiB outer/global/logreserve; no effect-based sizing',
        'implementation_sha256_before':before,'implementation_sha256_after':after,'settings':common.SETTINGS,
        'scientific_spec_sha256':config['stage_binding']['scientific_spec_sha256'],
        'model_specification':common.MODEL_SPEC,'policy_specification':common.POLICY_SPEC,
        'resource_output_manifest_sha256':common.digest(folder/'output/artifact_manifest.json'),
        'scope':'Maximum256-library complete4arm resourcefixture; never a BO efficacy selection gate',
        'diagnostic_physical_measurements':0}
    checks={'source_unchanged':before==after,'full_1024_episodes':len(records)==1024,
        'maxscience_resource_elapsed_within4200':elapsed<=4200,
        'combined_literal_raw_within512MiB':literal['combined_raw_upper_bytes']<=512*MIB,
        'combined_empirical_ZIP_within256MiB':projected_zip<=256*MIB,'RSS_within12GiB':memory.peak<=12*1024**3}
    proof.update(resource_checks=checks,all_resource_checks_pass=all(checks.values()))
    common.write_json(folder/'resource_fixture_result.json',proof)
    return proof
