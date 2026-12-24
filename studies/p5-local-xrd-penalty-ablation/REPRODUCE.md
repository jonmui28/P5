# Reproduce Experiment 217

Use the [E215 measured-input ZIP](../../artifacts/p5-experiment-0215-p5-cameo-experimental-boundaries.zip) and [E216 reference ZIP](../../artifacts/p5-experiment-0216-p5-local-xrd-contrasts.zip) as two separate local files. Both SHA-256 digests are bound in [registration.json](registration.json). E215 supplies recipe composition, physical XRD and target measurements. E216 supplies all starting sets and archived paths. Its composition-only policy is reused exactly. The 72 new result files each contain three adaptive trajectories and that matched baseline. The E217 archive includes the Python code, registration, verification and acquisition records. Run the commands below from a working copy of the extracted E217 study folder, with both ZIP paths specified. Use Python with NumPy, SciPy and Matplotlib. The receipt lists the original runtime versions.

## Check existing evidence

```text
python -B check_prototype.py
python -B analyze.py --previous PATH_TO_E216_ZIP
python -B audit.py --archive PATH_TO_E215_ZIP --previous PATH_TO_E216_ZIP
```

Run with assertions enabled. The analysis uses 50,000 matched bootstrap draws with the registered seed and writes its own curve figure. The independent validation checks every path against the numerical archive and every primary and early estimate against the stored paired data. Set the same single-thread BLAS environment as the worker if refitting on another runtime.

## Regenerate the adaptive paths

Create a fresh study folder with the archived implementation, registration, plan, review and source files. Leave out the results directory. Retain the original file bytes of all sealed inputs. Then run the following and repeat the analysis and audit above.

```text
python -B campaign.py --archive PATH_TO_E215_ZIP --previous PATH_TO_E216_ZIP --workers 8
```

The runner validates each source, verifies the local model against the exact single-term deletion in the E216 program, and resumes registered panels. The settings retain the historical scale of 0.15 as inert metadata. The fit scores each grid point with its data term and log determinant. The implementation leaves all regularization on the base composition GP intact.

Each trace uses one-based recipe IDs with an ordered paid prefix. Reassigned donors use zero-based rows within that prefix. A same-history comparison scores alternative models at the intact history, without committing their choices to that history. Regret is scored separately on the actual choices of each policy. Different numerical optimization libraries can affect individual paths. The released traces support recomputation of every paired comparison without replaying the model.
