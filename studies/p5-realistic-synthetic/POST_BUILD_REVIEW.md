# Experiment 56: Independent post-build interpretation

<!-- research-factory:report-numbering -->
**Report coverage:** Experiment 56. Labels 56–63 were assigned retrospectively on 6 December 2026; this is not a new execution.
[Open the numbered experiment report](../../experiments/0056-p5-realistic-synthetic.md).
<!-- /research-factory:report-numbering -->

Status: **dataset build completed; empirical-morphology qualification is partial
and condition-specific**.

This review reads saved JSON diagnostics, manifests and terminal receipts only.
It performs no fitting, regeneration, target calibration, BO replay or new
scientific run. The frozen pre-build review remains unchanged.

## Build and structural checks

Locust job **181861** completed with exit code **0:0** in six seconds. The final
audit records **57 passing checks**, including source/configuration/output
bindings, exact output inventory, resource bounds and no active build job. The
review independently confirmed the saved diagnostics SHA against the artifact
manifest and checked that every saved final-audit flag is true.

The bundle contains three seeds, six matched conditions, 921 composition rows
and 89 spectral channels. The source split contains 614 calibration and 307
morphology-holdout rows. Saved structural checks confirm a complete disjoint
split, calibration-only donors, finite valid observations and the registered
cross-condition invariants. No measured property labels or BO trajectories were
used.

All three **unshifted** clean libraries have centered spectral rank **88** and
**9.59–10.00%** of spectral energy beyond the first two components. Thus the old
exact rank-two shortcut has been removed before spectral shifts or added noise.
Rank 88 does not imply 88 equally useful physical factors: the effective
dimension remains much smaller and two components still explain about 90% of
the variance.

## Similarity to the saved measured holdout

The held-out spectra have self-fit two-PC retained energy **90.043%** and
effective rank **2.793**. Calibration spectra have corresponding values
**89.002%** and **2.910**, showing a modest same-pool split difference even before
generation.

The following ranges span the three retained seeds. Ratios compare synthetic
spectra with measured holdout rows at the same composition geometry. Local
roughness means the median spectral L2 distance to the nearest composition
neighbor; it is not channel roughness or an instrument-noise estimate.

| Condition | Two-PC energy | Effective-rank ratio | Local-roughness ratio | Engineering flags per seed |
|---|---:|---:|---:|---|
| clean | 90.00–90.66% | 0.977–1.001 | 1.409–1.733 | 3/3 pass |
| leading_signal | 90.00–90.66% | 0.977–1.001 | 1.409–1.733 | 3/3 pass |
| nuisance | 89.92–90.38% | 0.985–1.007 | 2.511–2.672 | 2/3 pass; roughness fails |
| noisy | 89.85–90.31% | 0.992–1.014 | 2.527–2.650 | 2/3 pass; roughness fails |
| weak | 89.85–90.31% | 0.992–1.014 | 2.527–2.650 | 2/3 pass; roughness fails |
| no_direct_spectral_term | 89.85–90.31% | 0.992–1.014 | 2.527–2.650 | 2/3 pass; roughness fails |

Clean and leading-signal spectra therefore preserve global spectral complexity
closely under the registered metrics. Their local variation remains **41–73%
higher** than the measured holdout, despite passing the broad factor-two
engineering tolerance. They should not be described as an exact match to the
experimental distribution.

The nuisance and noise-containing settings exceed the predeclared local-
roughness tolerance in every seed. These are retained **stress variants**, not
fully morphology-matched experimental replicas. Their passing global PCA and
effective-rank flags do not cancel the local mismatch. Weak and no-direct-term
settings intentionally share their observed spectra with noisy; identical
morphology is an invariant, not additional independent evidence. No setting,
seed or row was removed or redrawn in response to these flags.

## Interpretation limits

Every seed contains 921 distinct clean generated rows, with no exact clean
spectrum equal to a source row. Nevertheless, donor dependence remains strong:
473–488 distinct dominant donors and 581–586 total donors are reused from 614
calibration spectra. Dominant self-donation occurs at 99–114 source-composition
rows. This is source-conditioned semisynthetic variation from one reused
physical library, not independent experimental replication.

The saved component correlations reach absolute correlation **0.419**. Separate
RNG streams do not guarantee orthogonal components, and the target coefficients
are amplitudes rather than explained-variance shares. The no-direct-term
condition removes the explicit structural coefficient; composition-mediated
spectral/property association can remain. The leading-signal target control
changes dimensionality and component placement together.

No spectral bins required clipping in the retained build. This is a numerical
observation about the declared perturbation, not evidence that its Gaussian
noise model or its magnitude matches an instrument. Synthetic targets,
structure–property coupling, hidden-field amplitudes and additional noise are
not calibrated to measured coercivity. Original unknown variation in donor
spectra also remains present in the clean condition.

The completed bundle is a useful improvement for testing the earlier model's
strong spectral assumptions: empirical composition geometry, empirical spectral
shapes, residual dimensions beyond two PCs and explicit controlled stressors
are available. It does **not** establish the actual coercivity mechanism,
explain all prior synthetic-to-measured performance differences, or demonstrate
that an acquisition method works. No further scientific run or redesign is
part of this review.

## Evidence

- `result/output/diagnostics.json`, SHA-256
  `f7cb5b63391370ce5c560979d4ce1f600b87bb874f67928ee5b939b65a2f1794`.
- `result/output/artifact_manifest.json` and `final_audit.json`.
- Exact configuration and source pins are preserved with the frozen pre-build
  `DESIGN.md`, `REVIEW.md` and `review_approval.json`.
