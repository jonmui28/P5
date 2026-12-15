#!/usr/bin/env bash
set -euo pipefail
umask 077

python="$HOME/research-factory-workers/conda-worker/bin/python"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c launch_sha256.txt

mkdir -m 700 results
pids=()
status=0
for part in {0..15}; do
    "$python" -B replay.py run registration.json "results/part-$part.json" \
        --first-family "$((4 * part))" --family-count 4 >"results/part-$part.log" 2>&1 &
    pids+=("$!")
    if (( ${#pids[@]} == 4 )); then
        for pid in "${pids[@]}"; do
            wait "$pid" || status=1
        done
        pids=()
    fi
done
if (( status )); then
    exit "$status"
fi
"$python" -B audit_inputs.py registration.json results
sha256sum results/part-*.json results/evaluator_tapes.npz > results/sha256.txt
