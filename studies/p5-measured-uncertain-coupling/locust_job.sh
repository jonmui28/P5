#!/usr/bin/env bash
set -euo pipefail
umask 077
python="$HOME/research-factory-workers/conda-worker/bin/python"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p results
jobs=()
for input in inputs/*.npz; do
    key=${input##*/}
    key=${key%.npz}
    "$python" -B replay.py run "$input" "registration/$key.json" "results/$key.json" >"results/$key.log" 2>&1 &
    jobs+=("$!")
done
status=0
for pid in "${jobs[@]}"; do
    wait "$pid" || status=1
done
exit "$status"
