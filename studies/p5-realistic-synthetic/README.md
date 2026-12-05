# Experimental-style synthetic dataset

This dataset-construction task was requested on 2026-12-04. The agents built
and independently reviewed a source-conditioned semisynthetic family based on the existing
Fe–Co–Ni composition/spectrum archive. See [DESIGN.md](DESIGN.md) for the
scientific assumptions and [REVIEW.md](REVIEW.md) for independent review.

The family preserves the measured composition geometry and spectral axis,
generates new spectra from calibration-only local template mixtures, and retains
spectral complexity beyond two components. Six matched conditions distinguish
leading-component target signal, additional-component signal, nuisance spectra,
assumed observation noise, weaker coupling, and no explicit spectral target term.
The last condition is not a statistical independence claim.

Targets are synthetic and dimensionless. Measured coercivity labels are not
decoded or used. Added noise is a sensitivity assumption, not an estimate of
instrument noise. Three fixed-seed replicates share one measured source and
are not independent physical material libraries. Similarity is assessed against
held-out spectral rows without using any BO result to select the data.

## Build status

**Complete.** Locust job 181861 completed 0:0 in six seconds. All 15 fabricated
implementation tests and all 57 final source/configuration/artifact/resource
audit checks passed. The three replicates each contain six conditions over
921 compositions and 89 spectral channels. No BO trajectories were run.

See [SUMMARY.md](SUMMARY.md), [result/output/diagnostics.json](result/output/diagnostics.json)
and [final_audit.json](final_audit.json). The complete raw worker output is
[result.zip](result.zip). The reproducible source/configuration snapshot is in
`frozen/`; do not edit those files.

All three clean replicates passed the registered morphology engineering flags.
Their unshifted spectral rank is 88, versus at most two in the previous generator.
On held-out geometry rows, two components retain 90.0–90.7% of generated spectral
energy versus about 90.0% in the measured holdout. Local composition-neighbor
spectral roughness is still 1.41–1.73 times the measured reference. These checks
qualify spectral morphology, not a physically calibrated target/noise mechanism.

The nuisance/noisy/weak/no-direct variants fail the local-roughness tolerance
in every seed (about 2.5–2.7 times the measured reference). They are retained
stress conditions, not morphology-matched replicas. See the all-condition
table in the summary and the separate post-build review.

The initial automatic approval review rejected archive upload because destination
authorization was unclear. A read-only checksum check confirmed that the identical
archive already resided at its original path in the same Locust account. The
original submission was then approved with that provenance evidence. No bypass,
additional recipient or extra job was used.

## Execution

The reviewed build uses one Locust job with one CPU, 2048 MB, a 45-minute Slurm
limit and a 2400-second worker timeout. The old experiment ledgers stay closed.
No BO comparison, physical measurement or publication is part of this task.

The following records the commands used by the coordinator in the repository's
`agentic-research-factory` Python environment. The build is now complete; do not
restart it or reset its one-job guard:

```powershell
python tmp/p5-realistic-synthetic/dispatch.py prepare
python tmp/p5-realistic-synthetic/dispatch.py submit
python tmp/p5-realistic-synthetic/dispatch.py poll
python tmp/p5-realistic-synthetic/dispatch.py collect
python tmp/p5-realistic-synthetic/dispatch.py finalize
```

Each command is a separate action. Submission requires restored SSH and verified
quota headroom. `prepare` refuses an existing frozen build; `submit` refuses a
second or uncertain submission. Inspect an uncertain submission rather than
retrying. `collect` verifies source/job/file bindings; `finalize` checks artifact
inventories and terminal Slurm accounting before marking the build complete.

Scientific calibration, generation and morphology validation run on Locust.
Local implementation checks use fabricated fixtures only. Future BO policies
must access observations through the query interface and fit encoders from
queried spectra; generator PCA, complete assay stores and evaluator truth are
not policy inputs.
