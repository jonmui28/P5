"""Fabricated matrix-layout microbenchmark; no GP fields or policy outcomes."""
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from threadpoolctl import threadpool_info, threadpool_limits


def main():
    path = Path(__file__); before = sha256(path.read_bytes()).hexdigest()
    rng = np.random.Generator(np.random.PCG64(9026120529)); rows = []
    for f in [64, 256]:
        old = rng.normal(size=(f, 1404, 28)); new = np.ascontiguousarray(old.transpose(0, 2, 1))
        for rank in range(2, 26, 2):
            coefficient = rng.normal(size=(f, rank, 2))
            reference = np.matmul(old[:, :, :rank], coefficient)
            candidate = np.matmul(coefficient.transpose(0, 2, 1), new[:, :rank, :]).transpose(0, 2, 1)
            np.testing.assert_allclose(reference, candidate, rtol=1e-13, atol=1e-13)
            seconds = []
            for transposed in [False, True]:
                began = perf_counter()
                for repeat in range(12):
                    if transposed:
                        np.matmul(coefficient.transpose(0, 2, 1), new[:, :rank, :])
                    else:
                        np.matmul(old[:, :, :rank], coefficient)
                seconds.append((perf_counter()-began)/12)
            rows.append({'worlds': f, 'D': 1404, 'rank': rank, 'old_seconds': seconds[0],
                'transposed_seconds': seconds[1], 'speedup': seconds[0]/seconds[1],
                'maximum_absolute_difference': float(np.max(np.abs(reference-candidate)))})
    assert sha256(path.read_bytes()).hexdigest() == before
    result = {'purpose': 'Pure fabricated Gaussian-algebra operands; no field generation or fidelity selection',
        'source_sha256_before': before, 'source_sha256_after': before,
        'threadpool_info': threadpool_info(), 'measurements': rows,
        'full_episode_operational_rank_weighting': 'nearpairedrankr=2s occurs13-s times over remainingH14..2;RBfinalstepnotupdated',
        'weighted_speedups': {f: sum(row['old_seconds']*(13-row['rank']//2) for row in rows if row['worlds'] == f)/
            sum(row['transposed_seconds']*(13-row['rank']//2) for row in rows if row['worlds'] == f) for f in [64, 256]}}
    (path.parent/'layout_benchmark_result.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        main()
