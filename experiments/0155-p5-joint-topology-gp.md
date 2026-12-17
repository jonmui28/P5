# Experiment 155: Can an acquired topology field improve reward optimization through a shared GP component?

- Experiment number: **155**
- Experiment key: `study:p5-joint-topology-gp`
- Status: `science_complete`
- [Original report](../studies/p5-joint-topology-gp/FINDINGS.md)
- Original report SHA-256: `1f8a15ad9a26b3f9f2be306a497ace0cb066a008967a88a1b5e250da2ef0d1d0`

A structure class measured during the campaign can inform a shared long-scale property component even if phase-specific models or chemistry weights did not use it effectively.

The GP mixes two signs of the cross-covariance inferred from paid data. The uncoupled comparator retains the same marginal reward covariance. The study includes the published Experiment 136 mixed selenium oxide archive with one corner-sharing topology observation per composition and a fresh frozen composition EI evaluation on its original nominal starts. AFLOW and Li64 retain their previously registered starts.

All policies use the same 12 initial measured compositions, counted within the maximum of 40.
The earlier summary averages confirmed regret over assays 13–20. The terminal summary uses assay 40.
Fixed composition EI is independently audited on the registered starts. Intervals describe variation across starts within the registered calculated archives. The registered alpha adjustment covers all reported controlled gains and both endpoints across the included banks. [Registration](../studies/p5-joint-topology-gp/registration.json) · [Execution receipt](../studies/p5-joint-topology-gp/execution_receipt.json)

The acquired topology GP did not meet the registered improvement criterion on any of the three calculated archives. On the mixed selenium oxides, its gain at assay 40 over the same GP without topology coupling was 6.41 meV/atom [−15.14, 28.54]. The corresponding AFLOW gain was 29.45 [−66.28, 150.57]. The Li64 estimate was 20.21 [0.00, 55.65] against the uncoupled GP, while its mean terminal regret was 2.50 meV/atom higher than standard composition EI. Early gains against the uncoupled GP were 1.77, −10.31 and 0.74 meV/atom, respectively, with all intervals spanning zero.

In the selenium oxide source, the reassignment was active in all 24 starts and gave the same mean terminal regret as the correctly paired labels. AFLOW reassignment was active in all 48 starts and had lower mean terminal regret than the measured arm, with uncertainty spanning both directions. These tests leave open whether the approximate coupling could help if topology and reward are known to share a component. Experiment 156 will vary that relationship directly on matched simulated landscapes.

## Confirmed simple regret

Values are in meV/atom. Positive paired gains favor the measured-structure arm.

### Mixed selenium oxides

3526 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0136-p5-mixed-se-topology-local.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 146.32 | 109.72 | 0/24 |
| Measured structure | 148.42 | 100.31 | 0/24 |
| Availability-matched nominal input | 150.19 | 105.39 | 0/24 |
| Paired readout reassignment | 149.48 | 100.31 | 0/24 |
| Matched ablation | 150.19 | 106.72 | 0/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -2.09 [-7.84, +2.94] | +9.41 [-1.35, +29.20] |
| Availability-matched nominal input | +1.77 [-1.78, +6.94] | +5.08 [-22.85, +31.77] |
| Paired readout reassignment | +1.07 [-2.83, +7.28] | +0.00 [-18.92, +18.65] |
| Matched ablation | +1.77 [-0.68, +6.30] | +6.41 [-15.14, +28.54] |

The measured arm changed 373 same-history decisions against composition EI and 441 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 24/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### AFLOW B1/B2 pairs

1036 eligible recipes and 48 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 1,001.16 | 690.97 | 2/48 |
| Measured structure | 1,020.51 | 660.29 | 2/48 |
| Availability-matched nominal input | 1,027.57 | 750.29 | 3/48 |
| Paired readout reassignment | 982.61 | 618.89 | 3/48 |
| Matched ablation | 1,010.20 | 689.74 | 2/48 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -19.35 [-57.07, +19.18] | +30.68 [-86.05, +160.48] |
| Availability-matched nominal input | +7.06 [-16.59, +40.84] | +90.00 [-62.34, +259.40] |
| Paired readout reassignment | -37.90 [-145.14, +16.88] | -41.40 [-188.14, +113.38] |
| Matched ablation | -10.31 [-32.97, +14.64] | +29.45 [-66.28, +150.57] |

The measured arm changed 594 same-history decisions against composition EI and 784 against reassignment out of 1344. The reassignment had at least five adequately perturbed steps in 48/48 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### Li 64-ion pairs

281 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0142-p5-phase-attribution.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 135.30 | 47.04 | 17/24 |
| Measured structure | 135.62 | 49.54 | 13/24 |
| Availability-matched nominal input | 136.56 | 51.50 | 15/24 |
| Paired readout reassignment | 135.97 | 63.23 | 12/24 |
| Matched ablation | 136.37 | 69.75 | 10/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -0.32 [-2.33, +3.00] | -2.50 [-32.25, +20.31] |
| Availability-matched nominal input | +0.94 [-0.76, +4.05] | +1.96 [-27.24, +23.25] |
| Paired readout reassignment | +0.35 [-1.35, +3.51] | +13.69 [-25.10, +52.39] |
| Matched ablation | +0.74 [-0.53, +3.79] | +20.21 [+0.00, +55.65] |

The measured arm changed 269 same-history decisions against composition EI and 182 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 17/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

[Numerical assessment](../studies/p5-joint-topology-gp/assessment.json) · [Independent post-run review](../studies/p5-joint-topology-gp/POST_RUN_REVIEW.md) · [Exact replay audit](../studies/p5-joint-topology-gp/independent_audit.json)
