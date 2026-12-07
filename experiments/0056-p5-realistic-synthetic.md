# Experiment 56: Synthetic dataset build

- Experiment number: **56**
- Experiment key: `study:p5-realistic-synthetic`
- Status: `build_complete`

Numbering provenance: retrospective report label assigned 6 December 2026 after Experiment 55. No new run was performed.

Original publication record: `studies/p5-realistic-synthetic/SUMMARY.md`.

Original record SHA-256: `17a1a39e103a8ee7b9d4a9afd7a015bc613e3989daa9bdc7b05ce2c60b8688f1`.

This record is a build/diagnostic/preflight or a scientific study as stated below; a number does not imply a completed optimizer-efficacy experiment.




Locust job 181861 completed with a passing artifact/resource audit.

The bundle contains 3 fixed-seed replicates, 6 conditions per replicate, 921 composition rows and 89 spectral channels.

The source is one reused Fe–Co–Ni spectral/composition archive. These are source-conditioned semisynthetic replicates, not independent experimental libraries. Measured property labels were not decoded or used. Targets are dimensionless synthetic values; coupling, hidden-process and additional-noise settings are assumptions.

## Clean-spectrum similarity to held-out measurements

| Seed | Unshifted spectral rank | Held-out / synthetic two-PC energy | Effective-rank ratio | Local spectral-roughness ratio | Similarity flags |
|---|---:|---:|---:|---:|---|
| 61001 | 88 | 90.0% / 90.7% | 0.977 | 1.733 | 3/3 pass |
| 61002 | 88 | 90.0% / 90.5% | 0.983 | 1.492 | 3/3 pass |
| 61003 | 88 | 90.0% / 90.0% | 1.001 | 1.409 | 3/3 pass |

The flags use predeclared engineering tolerances: two-PC energy difference at most 0.10, effective-rank ratio 0.5–2, and local spectral-roughness ratio 0.5–2. They describe spectral morphology, not calibrated physical realism. Every seed and condition is retained; no BO method was run or used for selection.

## All-condition similarity qualification

| Condition | Replicates passing all three flags | Local spectral-roughness ratio range |
|---|---:|---:|
| clean | 3/3 | 1.409–1.733 |
| nuisance | 0/3 | 2.511–2.672 |
| noisy | 0/3 | 2.527–2.650 |
| weak | 0/3 | 2.527–2.650 |
| no_direct_spectral_term | 0/3 | 2.527–2.650 |
| leading_signal | 3/3 | 1.409–1.733 |

The nuisance and noisy variants are stress conditions. They exceed the measured local-roughness tolerance in all three seeds, despite passing the global spectral-energy and effective-rank flags. They must not be described as morphology-matched experimental replicas. The clean and leading-signal cases are the closest measured-morphology anchors in this bundle.

## Conditions

The six conditions are clean, nuisance, noisy, weak, no_direct_spectral_term and leading_signal. The leading-signal control changes the target map to the leading two generator components. The no-direct-term control removes the explicit spectral target term; composition can still associate spectra with the property, so this is not a statistical independence null.

## Files and use

- `result.zip`: complete output bundle, provenance and worker receipts.
- `result/output/candidates.npz`: public composition geometry and row identities.
- `result/output/seed-*/<condition>/assay_store.npz`: evaluator-owned observed arrays.
- `result/output/evaluator_only/`: generator calibration, latent variables and noiseless truth.
- `result/output/diagnostics.json`: all saved morphology and structural checks.
- `final_audit.json`: source/configuration/output bindings and terminal Slurm/resource checks.

Future policies must receive only public geometry and requested observations through the query interface. They must not receive complete assay stores, source calibration PCA or evaluator truth. No new BO comparison has been performed.

Diagnostics SHA-256: `f7cb5b63391370ce5c560979d4ce1f600b87bb874f67928ee5b939b65a2f1794`.
