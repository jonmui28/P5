# Experiment 70: Does acquired XRD improve optimization of archived FeCoNi coercivity?

- Experiment number: **70**
- Experiment key: `study:p5-feconi-acquired-xrd`
- Status: `science_complete`
- [Original report](../studies/p5-feconi-acquired-xrd/FINDINGS.md)
- Original report SHA-256: `1f9424332eb950e9c8b99f50b86e9da8cc392c4c6a1d97860b06de44a8035455`

Experiment 70 completed 96 full twenty-measurement replays on the 921-material FeCoNi archive. Across the 32 fixed starts, intact-XRD minus composition mean regret was +0.184613 mT (strict −0.05 mT engineering criterion unmet). Intact minus local-shuffled XRD was +0.074312 mT (strict zero criterion unmet). These are descriptive outcomes for one reused archive. The study tests history-only spectral covariance evidence with repeated empirical model fitting. Independent-material transfer and a physical structural mechanism remain open.

Independent audit: [independent_audit.json](../studies/p5-feconi-acquired-xrd/independent_audit.json).

Each policy starts with the same six recorded property observations and completes fourteen adaptive selections. The objective maximizes recorded coercivity in mT. Structural information enters only after a material is selected. The full 921-material candidate pool is retained.

| Policy | Mean archive regret after 20 (mT) | Archive optimum found |
|---|---:|---:|
| Composition | 1.872103 | 2/32 |
| Intact XRD | 2.056716 | 2/32 |
| Local-shuffled XRD | 1.982403 | 3/32 |

The one start that included the archive optimum was retained.

| Fixed-case contrast | Mean (mT) | Median (mT) | Strict criterion | Status |
|---|---:|---:|---|---|
| Intact − composition | +0.184613 | +0.000000 | mean < -0.05 mT | unmet |
| Intact − local shuffle | +0.074312 | +0.000000 | mean < +0.00 mT | unmet |

The 0.05 mT margin is a preregistered engineering choice. Both criteria are required for the combined fixed-case practical-and-local-association result. The starting cases overlap within one heavily reused archive. Their outcomes describe this replay set. They supply neither independent-material replication nor population confidence intervals.

![Complete replay curves and all paired case differences](../studies/p5-feconi-acquired-xrd/e70_results.png)

## Model and acquired information

The common model averages six Matérn covariance components. XRD is normalized and reduced to two PCs using only the current acquired spectra. The structural evidence weight is selected from 0, 0.25 and 1 using property leave-one-out predictive density. Every fold rebuilds its features and scales with both held-out property and spectrum omitted. Features and model evidence are refitted before each adaptive choice at acquired counts 6–19. The source influences covariance-model weights. Candidate spectra remain hidden.

| Policy | Adaptive fits with weight 0 | Weight 0.25 | Weight 1 |
|---|---:|---:|---:|
| Composition | 448 | 0 | 0 |
| Intact XRD | 201 | 32 | 215 |
| Local-shuffled XRD | 181 | 66 | 201 |

These counts cover 448 adaptive fits per policy. Source-weight use and predictive fit are mechanism descriptions. The endpoint remains recorded archive regret after twenty measurements.

## Local-shuffle control

The composition-only partition contains 32 leaves, with sizes 28–29. Every row receives a different donor inside its leaf. Within-leaf spectral multisets are preserved. Fine association changes while coarse structural information can remain.

Assigned donor-composition distance quantiles (minimum, 25%, median, 75%, maximum): 0.026843, 0.055154, 0.083328, 0.114571, 0.261089.

The reassignment is an artificial local association control. It approximates composition locality rather than an exact conditional null. Similar intact and local-shuffled performance can reflect preserved coarse information or model effects.

## Complete fixed-case outcomes

| Case | Composition regret | Intact regret | Local-shuffle regret | Intact − composition | Intact − shuffle |
|---|---:|---:|---:|---:|---:|
| 1 | 1.796100 | 1.796100 | 2.076700 | +0.000000 | -0.280600 |
| 2 | 1.796100 | 1.796100 | 1.796100 | +0.000000 | +0.000000 |
| 3 | 1.796100 | 6.475900 | 1.796100 | +4.679800 | +4.679800 |
| 4 | 1.949600 | 1.949600 | 1.796100 | +0.000000 | +0.153500 |
| 5 | 1.010100 | 1.010100 | 1.010100 | +0.000000 | +0.000000 |
| 6 | 1.841100 | 1.841100 | 1.841100 | +0.000000 | +0.000000 |
| 7 | 0.775000 | 0.775000 | 0.775000 | +0.000000 | +0.000000 |
| 8 | 0.791000 | 0.791000 | 0.791000 | +0.000000 | +0.000000 |
| 9 | 1.010100 | 2.076700 | 1.358700 | +1.066600 | +0.718000 |
| 10 | 1.841100 | 1.841100 | 0.000000 | +0.000000 | +1.841100 |
| 11 | 1.443500 | 1.443500 | 1.443500 | +0.000000 | +0.000000 |
| 12 | 0.791000 | 1.645500 | 1.645500 | +0.854500 | +0.000000 |
| 13 | 0.000000 | 0.000000 | 0.000000 | +0.000000 | +0.000000 |
| 14 | 1.841100 | 1.841100 | 1.841100 | +0.000000 | +0.000000 |
| 15 | 6.438900 | 6.438900 | 6.469100 | +0.000000 | -0.030200 |
| 16 | 3.204400 | 3.204400 | 6.438900 | +0.000000 | -3.234500 |
| 17 | 1.841100 | 1.796100 | 1.796100 | -0.045000 | +0.000000 |
| 18 | 2.005100 | 2.005100 | 6.475900 | +0.000000 | -4.470800 |
| 19 | 1.841100 | 1.841100 | 1.358700 | +0.000000 | +0.482400 |
| 20 | 0.367000 | 0.367000 | 0.920000 | +0.000000 | -0.553000 |
| 21 | 2.175800 | 2.320000 | 2.175800 | +0.144200 | +0.144200 |
| 22 | 2.005100 | 6.536900 | 2.005100 | +4.531800 | +4.531800 |
| 23 | 0.000000 | 0.000000 | 0.000000 | +0.000000 | +0.000000 |
| 24 | 0.754000 | 0.754000 | 0.754000 | +0.000000 | +0.000000 |
| 25 | 1.450600 | 1.450600 | 1.450600 | +0.000000 | +0.000000 |
| 26 | 6.438900 | 6.438900 | 6.438900 | +0.000000 | +0.000000 |
| 27 | 1.443500 | 1.443500 | 2.005100 | +0.000000 | -0.561600 |
| 28 | 0.775000 | 0.775000 | 0.775000 | +0.000000 | +0.000000 |
| 29 | 1.645500 | 1.645500 | 1.645500 | +0.000000 | +0.000000 |
| 30 | 0.920000 | 0.920000 | 0.920000 | +0.000000 | +0.000000 |
| 31 | 6.475900 | 1.841100 | 1.841100 | -4.634800 | +0.000000 |
| 32 | 1.443500 | 0.754000 | 1.796100 | -0.689500 | -1.042100 |

All table entries are derived archive regrets or paired regret differences, in mT. Raw property values and spectra remain at the pinned private source.

Composition comparison: intact better/tied/worse = 3/24/5. Ordered paths changed in 26/32 cases.

Local shuffle comparison: intact better/tied/worse = 7/18/7. Ordered paths changed in 30/32 cases.

## Scope and numerical replay

The working model tests whether acquired spectral covariance transfers to property inference. Its finite-grid empirical refitting, tempering and two-PC representation define the tested pipeline. Regional latent-pattern results from earlier simulators provide motivation. The measured relationship is evaluated here on its own terms. Transfer to another library or a physical structure–property explanation requires further independent evidence.

Independent replay recorded 0 lambda-selection and 0 EI-ordering ambiguities within the frozen numerical allowances. Committed choices were preserved. Exact archive, receipt and scalar commitments accompany numerical reconstruction. Unretained dense-vector and preprocessing hashes retain their producing-host scope.
