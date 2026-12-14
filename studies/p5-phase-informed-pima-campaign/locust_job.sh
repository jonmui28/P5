#!/usr/bin/env bash
set -euo pipefail
umask 077
python="$HOME/research-factory-workers/conda-worker/bin/python"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p results
pids=()
status=0
for i in {0..11}; do
    "$python" -B replay.py run public.npz evaluator.npz templates.npz registration.json "results/start-$i.json" --worker-index "$i" >"results/start-$i.log" 2>&1 &
    pids+=("$!")
    if (( ${#pids[@]} == 4 || i == 11 )); then
        for pid in "${pids[@]}"; do
            wait "$pid" || status=1
        done
        pids=()
    fi
done
exit "$status"
