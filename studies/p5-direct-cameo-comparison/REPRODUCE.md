# Reproduce Experiment 213

Use MATLAB R2024b with the Statistics and Machine Learning Toolbox and the authors’ Graph Cut MEX, plus Python 3.11 or newer, NumPy, SciPy and Matplotlib. This release was executed locally on Windows with `maxNumCompThreads(1)` in each worker. The source and public archive hashes are frozen in the registration. Keep the existing publication archives available in the P5 checkout.

Extract the E213 artifact. Copy its `studies/p5-direct-cameo-comparison` directory beside the confirmed `p5-cameo-upstream` checkout under `Agentic-Research-Factory-v2/tmp`, and run the commands from the copied directory. Use the published input MAT files, code, registration and review together for the executed run. Place an archived copy of `results` aside if running fresh. The launcher skips existing panel files. Fresh staging from the published source archives recreates the same arrays and panels. The MAT headers contain timestamps, so a fresh stage emits a new byte-level receipt.

```text
python -B launch.py --workers 7 --chunk 3
python -B analyze.py
```

The worker reads only one family’s staged inputs at a time. `run_panel.m` keeps archived outcomes in the evaluator and passes the author controller a callback that reveals data after recipe commitment. The independent Python audit checks blind tape indices, exact starting observations, policy counts and regret reconstruction. A native error saves the last valid prefix. The report’s carry-forward score uses that observed incumbent.

[Verified author controller](../p5-cameo-archive-replay/DIRECT-CAMEO.md) · [Direct release](https://doi.org/10.5281/zenodo.3998287) · [Frozen design](DESIGN.md)
