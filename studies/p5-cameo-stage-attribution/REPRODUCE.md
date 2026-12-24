# Reproduce Experiment 218

Use a working copy of the E218 [campaign archive](../../artifacts/p5-experiment-0218-p5-cameo-stage-attribution.zip), the [frozen E215 archive](../../artifacts/p5-experiment-0215-p5-cameo-experimental-boundaries.zip) and the [pinned controller](https://github.com/KusneNIST/CAMEO_NComm/tree/f4f1ef44a4f9dcb8fd8adba2edbcd91fd10feab3). Preserve the upstream filenames and binary bytes. Put the upstream release in `p5-cameo-upstream` beside the extracted study directory. The registration records hashes for 67 files and the exact E215 artifact. This study uses the same measured rows, ID order, properties and spectra as E215.

## Verify the archived measurements

Run from the extracted E218 study directory with Python 3.11, NumPy, SciPy and Matplotlib. Keep assertions enabled. Replace E215_ZIP with the path to the E215 archive. The staging scripts reconstruct the MAT files, initial policy records and offline wrapper. Preserve the original registration in your evidence copy. In a separate working directory, copy the study scripts and reviews, omitting registration.json, both results folders and registration-amendment.json during staging.

```text
python -B stage.py --archive E215_ZIP
python -B stage_controller.py --source E215_ZIP
```

Restore both archived registration files and copy the archived results folder, including the replay diagnostic, into that working directory. Retain the original review.json and all source bytes. The following commands check the sources, regenerate all statistics from the paid histories and independently verify their paired comparisons.

```text
python -B audit.py --e215 E215_ZIP --preflight
python -B analyze.py
python -B audit.py --e215 E215_ZIP
```

The paired CSV uses one line per start and target. IDs refer to one-based rows of the appropriate measured archive. Panel numbers are zero-based. Each policy pays for its first six recipes and all 34 adaptive choices. The phase mapping stage ends one count before the first property selection. Reassigned donor IDs are in ascending order of recipient recipe ID. The recorded EI benchmark is the E215 composition policy.

## Replay controller choices

Use MATLAB R2024b with Statistics and Machine Learning Toolbox and the supplied Windows x64 graph-cut MEX. Use a separate staged directory without results or existing registrations. Retain the frozen source and review files. Record the newly created registration and launch the original verification pass.

```text
python -B launch.py --freeze
python -B launch.py --workers 6 --chunk 4
```

Native graph-cut expansion uses its own clock-seeded random label order. A fresh run may produce different later choices even with the same Twister state. The initial launcher stops an affected chunk on a mismatch. Preserve every history. The independently reviewed [technical amendment](AMENDMENT.md) describes the conditions for a continuation. Freeze the receipt once, then use the interrupted range with the original start IDs. The first interruption in the archived run covered IDs 4 through 7.

```text
python -B resume.py --freeze
python -B resume.py --first 4 --last 7
```

This example applies only when the corresponding native reference check was interrupted. The continuation rejects an earlier mismatch or a changed switch. Preserve a fresh run's own receipts and log files. The archived analysis explicitly expects its own recorded interruption list. Use the archived traces for exact numerical verification of the published results. A new native realization tests repeatability. The receipt for the first launch, the [initial review](independent-review.md), the [amendment review](amendment-review.md) and the [independent result audit](independent-audit.json) document those decisions.
