# Experiment 42: p5-nonlinear-kg-e42-v1-block

- Experiment number: **42**
- Experiment key: `campaign:p5-nonlinear-kg-e42-v1-block`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-nonlinear-kg-ten-v1.md`.

Original record SHA-256: `772a9c8377443921b5d8b40cd08699300e789890ecb0587b61a5ac3c1e8a7e21`.

## Experiment 42: Does the frozen local-mixture approximation distort spectral information relative to direct nonlinear conditional-GP integration under the same paid initial data and common scans?

State: complete.

Factory analysis (local execution artifact)

- Yes, for expected improvement (EI) scores after a native XRD scan. Increasing the frozen local mixture from 16 to 64 particles reduced EI root-mean-square error against quadrature for all three common scan rules. The 64-minus-16 differences were −0.00356 for composition EI times variance, −0.00303 for maximum source variance, and −0.00085 for random scans. All three simultaneous intervals lay below zero. Before scanning, the native interval crossed zero. Under null spectra, only maximum source variance showed a clear post-scan reduction.
- The approximation comparison used 32 independent synthetic libraries, one registered seeded start per library, the same paid initial paired observations, and the same scan within each scan rule. Initial model-class weights matched across methods. Quadrature orders 32 and 48 selected the same terminal property assay in every comparison. Their maximum absolute EI gaps were 0.00032 for native spectra and 0.00017 for null spectra.
- Better EI scores did not establish better assay choices. For every post-scan rule in both spectral conditions, the simultaneous interval for the 64-minus-16 difference in quadrature EI lost at the selected assay crossed zero. In the separate utility analysis, the largest observed native regret reduction for quadrature was 0.0537 after the composition-EI-times-variance scan, relative to its own direct EI control. The signed interval was [−0.1497, 0], and the scan branch used an additional XRD measurement.
