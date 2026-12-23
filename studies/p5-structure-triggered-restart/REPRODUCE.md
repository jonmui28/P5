# Reproduce Experiment 211

Unpack the E211 ZIP. The study folder contains the fixed registration, development qualification, the plan and reviews, worker source, audit code, and the Locust return bundle. The source staging script verifies the existing P5 E136 and E202 publication archives and reconstructs their reusable files. Pass `--p5` with a local P5 checkout containing those archives. Use Python 3.11 or later and NumPy, SciPy and Matplotlib. Locust used Python 3.11.18, NumPy 2.4.6 and SciPy 1.17.1.

```text
python -B stage_source.py --p5 PATH_TO_P5
python -B test211.py
python -B worker211.py qualify --source source_e136 --out FRESH_RESULTS --jobs 4
python -B worker211.py run --source source_e136 --out FRESH_RESULTS --jobs 6
python -B analyze211.py --source source_e136 --out FRESH_RESULTS
```

The E136 public archive contains the exact original outcome tape and source pages. The E202 archive supplies the immutable composition-only forest. The E211 publication saves the independent source receipt, nominal-neighbor audit, hashed Slurm launch bundle, delivery checksum, execution receipt, and the raw panel tapes inside the returned result bundle. Comparing runtimes across systems requires separate measurement.

[Original E136 archive](../../artifacts/p5-experiment-0136-p5-mixed-se-topology-local.zip) · [Original E202 report](../../experiments/0202-p5-aflow-paid-volume-interaction-selection.md) · [Design](DESIGN.md)
