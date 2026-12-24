# Reproduce Experiment 216

The [E215 input archive](../../artifacts/p5-experiment-0215-p5-cameo-experimental-boundaries.zip) contains the immutable MAT records, site joins and seed registrations. Its full SHA-256 and the four numeric file digests are recorded in the [E216 registration](registration.json). The original NIST and Caltech data links and scope are in [the plan](DESIGN.md). The E216 archive contains the Python implementation and 72 four-arm result files. The file paths below are relative to the extracted E216 study directory. Use the Python, SciPy and NumPy versions recorded in the registration, plus Matplotlib for rendering.

To recheck the archived results, use the following commands with the E215 archive path on the local machine. Run on a copy to preserve the distributed receipts and figures.

```text
python -B check_prototype.py
python -B analyze.py
python -B audit.py --archive PATH_TO_E215_ZIP
```

For a clean adaptive replay, copy the study to a fresh directory with the original registration, review files and implementation and omit the results directory. Keep the registered byte hashes intact. Use the following command and then run the analysis and independent audit above.

```text
python -B campaign.py --archive PATH_TO_E215_ZIP --workers 8
```

The worker reads only registered panels with valid study and input hashes. It resumes completed panels by registration hash. The registration is already provided. The staging switch is for reconstructing the receipt in an empty study folder. Use standard Python assertion checks throughout. Evaluation IDs in the panel trails are one-based. Permutations in the reassignment receipts index zero-based rows of the acquired history. Same-history control scores are diagnostics evaluated on the paired-XRD trajectory. Arm-level regret uses each method's independently acquired history.

Some paths can vary with numeric optimizers and library versions. The archived measurements and selections allow every reported regret to be reconstructed without a fresh fit. The independent audit additionally refits sampled decisions with a separate dense linear algebra implementation. The scientific results are conditional on the reused fixed libraries and paired starting recipes.
