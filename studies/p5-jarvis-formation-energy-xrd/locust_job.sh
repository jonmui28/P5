#!/usr/bin/env bash
set -euo pipefail
umask 077

python="$HOME/research-factory-workers/conda-worker/bin/python"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1

sha256sum -c launch_sha256.txt
sha256sum -c preflight_sha256.txt
mkdir -m 700 results

pids=()
status=0
for stratum in alkaline_transition lanthanide_transition; do
    for start in {0..11}; do
        stem="results/$stratum-start-$start"
        "$python" -B replay.py run public.npz evaluator.npz registration.json preflight.json \
            "$stem.json" --stratum "$stratum" --start-index "$start" >"$stem.log" 2>&1 &
        pids+=("$!")
        if (( ${#pids[@]} == 4 )); then
            for pid in "${pids[@]}"; do
                wait "$pid" || status=1
            done
            pids=()
        fi
    done
done
if (( status )); then
    exit "$status"
fi

sha256sum results/*-start-*.json > results/sha256.txt
tar -czf results.tar.gz results registration.json preflight.json preflight_sha256.txt
sha256sum results.tar.gz > results_tar_sha256.txt
