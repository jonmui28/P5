#!/usr/bin/env bash
set -euo pipefail
umask 077

source_dir="$HOME/research-factory-workers/p5-e114-58fbbb006483"
python="$HOME/research-factory-workers/conda-worker/bin/python"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1

sha256sum -c launch_sha256.txt
(
    cd "$source_dir"
    printf '%s  %s\n' \
        e28b6d6a3e25cf5bf6443f0bdbb4ca5cd0c17c0f79ea722b1ad675832a17d0d0 public.npz \
        e736147331e52282faf8011bc1806ab06490951acd1cb216f9cae0ccb67404cb evaluator.npz |
        sha256sum -c -
)

mkdir -m 700 results
pids=()
status=0
for i in {0..11}; do
    "$python" -B replay.py run "$source_dir/public.npz" "$source_dir/evaluator.npz" \
        registration.json "results/start-$i.json" --worker-index "$i" >"results/start-$i.log" 2>&1 &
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
sha256sum results/start-*.json > results/sha256.txt
