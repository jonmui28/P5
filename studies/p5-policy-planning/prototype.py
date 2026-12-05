"""Minimal full702/H14 timing prototype, exclusively fresh fabricated fields."""
import json
import hashlib
import platform
import ctypes
import os
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.spatial.distance import cdist
from threadpoolctl import threadpool_limits, threadpool_info

import generator as gen
import joint_gp as gp
import rollout


def peak_rss_bytes():
    if os.name != 'nt':
        import resource
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)*1024
    class Counters(ctypes.Structure):
        _fields_ = [('cb', ctypes.c_ulong), ('PageFaultCount', ctypes.c_ulong)]+[(name, ctypes.c_size_t) for name in
                    ['PeakWorkingSetSize', 'WorkingSetSize', 'QuotaPeakPagedPoolUsage', 'QuotaPagedPoolUsage',
                     'QuotaPeakNonPagedPoolUsage', 'QuotaNonPagedPoolUsage', 'PagefileUsage', 'PeakPagefileUsage']]
    counters = Counters(); counters.cb = ctypes.sizeof(counters)
    kernel = ctypes.WinDLL('kernel32'); kernel.GetCurrentProcess.restype = ctypes.c_void_p
    psapi = ctypes.WinDLL('psapi')
    psapi.GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.POINTER(Counters), ctypes.c_ulong]
    if not psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(), ctypes.byref(counters), counters.cb):
        raise ctypes.WinError()
    return int(counters.PeakWorkingSetSize)


def initial_sets(base):
    rng = np.random.Generator(np.random.PCG64(2026120509))
    anchor = int(rng.permutation(len(base))[0]); chosen = [anchor]
    distances = cdist(base, base)
    while len(chosen) < 3:
        available = np.array(sorted(set(range(len(base)))-set(chosen)))
        chosen.append(int(available[np.argmax(distances[np.ix_(available, chosen)].min(axis=1))]))
    return [index for pair in [(row, len(base)+row) for row in chosen] for index in pair]


def main():
    root = Path(__file__).parent
    pins = {name: hashlib.sha256((root/name).read_bytes()).hexdigest()
            for name in ['generator.py', 'joint_gp.py', 'rollout.py', 'prototype.py']}
    began = perf_counter()
    base = gp.ternary_grid(); priors, factors = gp.build_priors(base)
    fields = gen.generate_library(factors, gen.FIXTURE_LIBRARY_BASE, purpose='fabricated_fixture', master_seed=gen.FIXTURE_MASTER_SEED)
    ids = initial_sets(base); records = []
    for paired in [False, True]:
        model_begin = perf_counter(); model = rollout.GaussianModel(priors['near'], paired)
        factor_seconds = perf_counter()-model_begin
        context_begin = perf_counter()
        context = model.condition(ids, fields['y'][ids], fields['s_near'][ids] if paired else None)
        context_seconds = perf_counter()-context_begin
        sample_begin = perf_counter(); worlds = rollout.sample_worlds(context, 32, 902612051200)
        sample_seconds = perf_counter()-sample_begin
        available = np.array(sorted(set(range(702))-set(ids)))
        ei = gp.expected_improvement(context.mean[:702], np.diag(context.covariance)[:702], context.incumbent)
        ei_candidate = int(available[np.argmax(ei[available])])
        coverage = np.r_[available[::max(1, len(available)//16)], ei_candidate]
        candidates = np.array(sorted(set(coverage.tolist())))[:16]
        if ei_candidate not in candidates:
            candidates[-1] = ei_candidate; candidates.sort()
        decision_begin = perf_counter()
        result = rollout.evaluate_actions(context, worlds, candidates, 14)
        seconds = perf_counter()-decision_begin
        record = {'paired': paired, 'candidate_count': len(candidates), 'fantasies': 32, 'remaining_horizon': 14,
            'all_ei_tail_candidates': 702, 'factor_seconds': factor_seconds, 'context_seconds': context_seconds,
            'sample_seconds': sample_seconds, 'decision_seconds': seconds,
            'hypothetical_experiments': int(result['paths'].size),
            'projected_episode_seconds_F64_K24_upper_workload_7_5': 3*7.5*seconds+14*(context_seconds+2*sample_seconds),
            'scope': 'Timing only, not finalized policy or numerical-accuracy evidence'}
        records.append(record); print(json.dumps(record), flush=True)
    after = {name: hashlib.sha256((root/name).read_bytes()).hexdigest() for name in pins}
    assert after == pins
    payload = {'scope': 'Full702-domain fabricated H14 prototype; no scientific namespaces generated',
        'implementation_sha256_before': pins, 'implementation_sha256_after': after,
        'all_source_pins_unchanged': True, 'platform': platform.platform(),
        'threadpool_info': threadpool_info(),
        'peak_rss_bytes': peak_rss_bytes(),
        'hypothetical_experiments_completed': sum(row['hypothetical_experiments'] for row in records),
        'records': records, 'elapsed_seconds': perf_counter()-began}
    (root/'prototype_result.json').write_text(json.dumps(payload, indent=2)+'\n')


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        main()
