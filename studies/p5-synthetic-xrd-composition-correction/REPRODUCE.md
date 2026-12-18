# Reproduce the synthetic composition-correction replay

The experiment archive contains the source scripts, pre-run registration and review, original Synthetic D input and manifest, prepared trial tape, selected command paths, machine-readable summary and independent post-run review. Existing synthetic outcomes and spectra are retained exactly as archived. The simulation experiment adds a command-to-achieved mapping.

Extract the experiment archive into a scratch directory. Install NumPy, SciPy and Matplotlib in the Python environment used for reproduction. From the scratch directory, run:

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
python -B prepare.py validation.npz --out .
python -B campaign_worker.py prepared.npz reproduced-paths.jsonl --workers 4
python -B analyze.py prepared.npz reproduced-paths.jsonl reproduced-summary.json
python -B plot_results.py reproduced-summary.json reproduced-regret.png
```

The source preparation checks the original archive and companion manifest hashes. Its existing output files are preserved if their contents match. The campaign worker requires a new output path, emits 48 trajectories per world, and reveals achieved composition only to the diagnostic oracle for paid commands. The saved paths and source tape are enough to reconstruct the plotted outcomes and contrasts without running the optimizer again. [Source receipt](SOURCE_RECEIPT.json) · [Prespecified design](PREREGISTRATION.md) · [Independent data and path verifier](independent_audit.py)
