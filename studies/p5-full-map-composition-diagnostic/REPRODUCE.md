# Reproduce the full-map diagnostic

The [Experiment 180 archive](../../artifacts/p5-experiment-0180-p5-full-map-composition-diagnostic.zip) contains the scripts, E179 prepared input and archived reference paths, and all new result paths. The copied E179 model sources retain their published hashes. The diagnostic alters what the new policy sees at selection. It keeps the E179 map, achievable specimens and outcomes unchanged. [Experiment 179 source and execution](../../experiments/0179-p5-synthetic-xrd-composition-correction.md)

Extract the archive to a scratch directory with Python, NumPy, SciPy and Matplotlib available. Run the worker with a fresh output file, then reconstruct the summary and plot.

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
python -B full_map_worker.py prepared.npz reproduced-paths.jsonl
python -B analyze.py prepared.npz e179_paths.jsonl reproduced-paths.jsonl reproduced-summary.json
python -B plot_results.py reproduced-summary.json reproduced-regret.png
```

The archived `paths.jsonl` lets the analysis be reproduced without running the optimizer again. The preregistration gives the exact comparison family and bootstrap seed. [Preregistration](PREREGISTRATION.md) · [Independent review](POST_RUN_REVIEW.md)
