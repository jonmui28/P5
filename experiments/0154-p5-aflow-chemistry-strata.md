# Experiment 154: Does the geometry supplement add value within narrower AFLOW chemistry groups?

- Experiment number: **154**
- Experiment key: `study:p5-aflow-chemistry-strata`
- Status: `science_complete`
- [Original report](../studies/p5-aflow-chemistry-strata/FINDINGS.md)
- Original report SHA-256: `b8f2e523d92d990aecc280b48edb0c9a707e3486c959a93c53ad8b7dcd2b2240`

A geometry supplement may add incremental value within chemically narrower libraries even if it does not on the heterogeneous full AFLOW roster.

E153 tested the full AFLOW archive. E154 locks two disjoint chemistry groups from nominal formula alone (both d-block, or d-block with one specified main-group partner) and sets fresh public-only maximin pilots within each. The method, 25% geometry share, and matched property-only metric are unchanged, and newly run recipe EI supplies the 40-assay baseline.

All policies use the same 12 initial measured compositions, counted within the maximum of 40.
The earlier summary averages confirmed regret over assays 13–20. The terminal summary uses assay 40.
Fixed composition EI is independently audited on the registered starts. Intervals describe variation across starts within the registered calculated archives. The registered alpha adjustment covers all reported controlled gains and both endpoints across the included banks. [Registration](../studies/p5-aflow-chemistry-strata/registration.json) · [Execution receipt](../studies/p5-aflow-chemistry-strata/execution_receipt.json)

The 25% geometry supplement did not improve confirmed campaign regret in either fixed AFLOW chemistry group. The assay-40 gains against the matched property-only model were −4.06 meV/atom [−51.78, 50.91] for two d-block components and −16.19 [−35.62, 0.00] for the d-block and main-group compositions. The corresponding gains against standard composition EI were −0.71 and −9.15 meV/atom, with wide intervals in both groups. Early comparisons also fell short of the registered improvement criterion.

Each group used 24 fresh composition-only starts. The eligible recipes in the two groups are disjoint, but both groups come from the same calculated archive used in Experiment 153. The reassignment was sufficiently active in 14 of 24 and 1 of 24 starts, so it supplies limited evidence about geometry-specific attribution. The next experiment will test whether paid topology can inform a shared reward component directly, including a separate public source with one structure per composition.

## Confirmed simple regret

Values are in meV/atom. Positive paired gains favor the measured-structure arm.

### AFLOW, two d-block components

351 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 622.06 | 357.91 | 4/24 |
| Measured structure | 633.78 | 358.62 | 3/24 |
| Availability-matched nominal input | 631.72 | 334.68 | 4/24 |
| Paired readout reassignment | 629.17 | 354.90 | 5/24 |
| Matched ablation | 634.31 | 354.55 | 4/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -11.73 [-53.96, +8.73] | -0.71 [-105.76, +102.34] |
| Availability-matched nominal input | -2.06 [-19.76, +10.04] | -23.94 [-136.20, +69.52] |
| Paired readout reassignment | -4.62 [-22.44, +7.80] | -3.72 [-72.16, +58.53] |
| Matched ablation | +0.53 [-6.03, +8.47] | -4.06 [-51.78, +50.91] |

The measured arm changed 341 same-history decisions against composition EI and 138 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 14/24 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

### AFLOW, d-block and main-group pairs

221 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 326.18 | 80.39 | 2/24 |
| Measured structure | 341.14 | 89.54 | 2/24 |
| Availability-matched nominal input | 326.58 | 76.59 | 6/24 |
| Paired readout reassignment | 339.26 | 89.54 | 2/24 |
| Matched ablation | 338.37 | 73.35 | 7/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -14.96 [-102.85, +47.38] | -9.15 [-61.36, +39.16] |
| Availability-matched nominal input | -14.56 [-76.77, +21.74] | -12.95 [-56.02, +30.11] |
| Paired readout reassignment | -1.88 [-9.38, +0.00] | +0.00 [+0.00, +0.00] |
| Matched ablation | -2.77 [-12.73, +4.55] | -16.19 [-35.62, +0.00] |

The measured arm changed 263 same-history decisions against composition EI and 31 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 1/24 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

[Numerical assessment](../studies/p5-aflow-chemistry-strata/assessment.json) · [Independent post-run review](../studies/p5-aflow-chemistry-strata/POST_RUN_REVIEW.md) · [Exact replay audit](../studies/p5-aflow-chemistry-strata/independent_audit.json)
