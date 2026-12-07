# Experiment 45: p5-nonlinear-kg-e45-v1-block

- Experiment number: **45**
- Experiment key: `campaign:p5-nonlinear-kg-e45-v1-block`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-nonlinear-kg-ten-v1.md`.

Original record SHA-256: `772a9c8377443921b5d8b40cd08699300e789890ecb0587b61a5ac3c1e8a7e21`.

## Experiment 45: Does conditional function-network KG improve confirmed outcomes when XRD is cheap enough to preserve the property-assay count, on the same libraries and total budget as the price0.25 comparison?

State: complete.

Factory analysis (local execution artifact)

- Yes, against composition-only expected improvement (EI) on native spectra at XRD price 0.01. Both policies measured 10 properties. Mean confirmed regret was 0.2355 for network KG and 0.3019 for composition-only EI. The paired difference was −0.0664, with a simultaneous interval of [−0.1272, −0.0148]. Lower regret is better.
- The price comparison used the same 64 independent synthetic libraries, one start per library, six matched initial property coordinates and a total budget of 10.5 per arm. The protocol specified common Sobol seeds. The replay verified identical starting data, model fits and raw KG gains across prices, identical composition-only EI paths, and reconciled costs. The intervals use the registered 11-contrast family with whole libraries as the units of replication.
- At price 0.25, network KG measured eight properties and composition-only EI measured ten. The native regret difference was +0.0563 [−0.0098, 0.1306], and the null-spectrum difference was +0.0897 [0.0293, 0.1639]. Lowering the price to 0.01 improved KG’s position against composition-only EI in both conditions. The paired low-minus-high differences were −0.1227 [−0.2027, −0.0548] for native spectra and −0.0878 [−0.1575, −0.0336] for null spectra.
- The near-free native benefit did not establish an advantage specific to KG. Against paired EI, which also measured ten properties and ten spectra, the native KG difference was −0.00139 [−0.00726, 0.00031]. The low-price native-minus-null contrast favored native spectra at −0.0683 [−0.1348, −0.0089]. The null KG-minus-composition estimate was +0.0019 [−0.0356, 0.0429], leaving plausible harm above the registered 0.02 margin.
- The low-price readiness gate failed on two criteria: the native KG-minus-paired-EI upper bound exceeded zero, and the null KG-minus-composition upper bound exceeded 0.02. Independent action agreement passed the 0.80 threshold in both conditions (93.75% native and 90.63% null). E45 completed the final authorized slot, supporting the registered stop after ten experiments.

## Scope and limits

All measurements are simulated; no physical experiments or external publication.
Oracle-spectrum diagnostics are not feasible BO policies or evidence of net measurement value.
Nonlinear mixture models approximate a conditional function network; finite particles, Jacobian propagation, empirical kernel selection and a frozen PCA leave model uncertainty unresolved.
