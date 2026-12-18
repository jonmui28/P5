# Experiment 160: Can structural surprise improve uncertainty-aware composition search?

- Experiment number: **160**
- Experiment key: `study:p5-structural-confidence-calibration`
- Status: `science_complete`
- [Original report](../studies/p5-structural-confidence-calibration/FINDINGS.md)
- Original report SHA-256: `cb4d72ff61005fbc2e618c9ff6854dec22ec02449d96fd16939db5696514f657`

Adjusting predictive uncertainty while preserving the reward means did not establish a practical campaign gain. All 24 MAX starts tied composition EI and matched composition calibration at assay 40. In oxynitrides the terminal gain over the matched calibration was 2.67 meV/atom [−2.67, 11.67]. In AFLOW it was 7.93 [−17.18, 58.82], with 45 of 48 start-level ties. The AFLOW gain against ordinary EI was 30.34 [−17.18, 128.56], driven by two improved starts. The early effects against the matched calibration ranged from −2.38 to +0.75 meV/atom.

The reassignment activity threshold was met in 0 of 24 MAX starts, 1 of 24 oxynitride starts, and 2 of 48 AFLOW starts. The bounded confidence intervention rarely changed which high-performing recipes were found. Experiment 161 alters the predicted mean using paid reward contrasts while preserving the same composition covariance and confirmed incumbent. [Researcher guidance](../studies/p5-structural-confidence-calibration/STEERING.md)

## Campaign design

Experiment 159 showed an AFLOW advantage over standard EI from altered exploration, with an uncertain incremental effect over matched property-only diversity. This test changes the confidence used by EI at each step while holding reward means, kernels and mixture weights fixed. It relates paid leave-one-out structural surprise to the magnitude of paid reward prediction errors, projects a bounded variance correction using public composition similarities, and compares an equal-capacity composition-only calibration. Forecast quantities are inputs to the policy or diagnostics and do not act as campaign approval or efficacy gates.

All policies use the same 12 initial measured compositions, counted within the maximum of 40.
The earlier summary averages confirmed regret over assays 13–20. The terminal summary uses assay 40.
Fixed composition EI is independently audited on the registered starts. Intervals describe variation across starts within the registered calculated archives. The registered alpha adjustment covers all reported controlled gains and both endpoints across the included banks. [Registration](../studies/p5-structural-confidence-calibration/registration.json) · [Execution receipt](../studies/p5-structural-confidence-calibration/execution_receipt.json)

## Confirmed simple regret

Values are in meV/atom. Positive paired gains favor the measured-structure arm.

### Layered MAX carbides

1298 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0138-p5-max-donor-transfer.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 90.48 | 17.37 | 17/24 |
| Measured structure | 91.99 | 17.37 | 17/24 |
| Availability-matched nominal input | 89.60 | 17.37 | 17/24 |
| Paired readout reassignment | 92.22 | 17.37 | 17/24 |
| Matched ablation | 89.60 | 17.37 | 17/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -1.51 [-8.72, +1.16] | +0.00 [+0.00, +0.00] |
| Availability-matched nominal input | -2.38 [-13.07, +1.16] | +0.00 [+0.00, +0.00] |
| Paired readout reassignment | +0.23 [+0.00, +1.16] | +0.00 [+0.00, +0.00] |
| Matched ablation | -2.38 [-13.07, +1.16] | +0.00 [+0.00, +0.00] |

The measured arm changed 14 same-history decisions against composition EI and 14 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 0/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### Cubic oxynitride alloys

1378 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0139-p5-oxynitride-strain-observation.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 57.04 | 26.50 | 7/24 |
| Measured structure | 58.56 | 24.67 | 8/24 |
| Availability-matched nominal input | 57.17 | 28.33 | 6/24 |
| Paired readout reassignment | 59.08 | 25.50 | 8/24 |
| Matched ablation | 56.52 | 27.33 | 7/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -1.52 [-5.85, +0.00] | +1.83 [-2.67, +9.17] |
| Availability-matched nominal input | -1.40 [-6.05, +1.09] | +3.67 [-2.00, +13.00] |
| Paired readout reassignment | +0.52 [-1.04, +3.65] | +0.83 [-4.67, +8.33] |
| Matched ablation | -2.04 [-7.42, +0.33] | +2.67 [-2.67, +11.67] |

The measured arm changed 23 same-history decisions against composition EI and 28 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 1/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### AFLOW B1/B2 pairs

1036 eligible recipes and 48 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 1,001.16 | 690.97 | 2/48 |
| Measured structure | 1,003.60 | 660.63 | 2/48 |
| Availability-matched nominal input | 1,002.85 | 691.96 | 2/48 |
| Paired readout reassignment | 1,002.52 | 684.94 | 2/48 |
| Matched ablation | 1,004.36 | 668.56 | 2/48 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -2.44 [-15.40, +2.17] | +30.34 [-17.18, +128.56] |
| Availability-matched nominal input | -0.75 [-4.69, +1.62] | +31.33 [-15.21, +129.68] |
| Paired readout reassignment | -1.08 [-16.18, +12.19] | +24.31 [-41.31, +120.60] |
| Matched ablation | +0.75 [-14.72, +13.45] | +7.93 [-17.18, +58.82] |

The measured arm changed 61 same-history decisions against composition EI and 82 against reassignment out of 1344. The reassignment had at least five adequately perturbed steps in 2/48 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

[Numerical assessment](../studies/p5-structural-confidence-calibration/assessment.json) · [Independent post-run review](../studies/p5-structural-confidence-calibration/POST_RUN_REVIEW.md) · [Exact replay audit](../studies/p5-structural-confidence-calibration/independent_audit.json)
