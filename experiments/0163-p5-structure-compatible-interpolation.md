# Experiment 163: Can compatible paid structures identify worthwhile composition interpolants?

- Experiment number: **163**
- Experiment key: `study:p5-structure-compatible-interpolation`
- Status: `science_complete`
- [Original report](../studies/p5-structure-compatible-interpolation/FINDINGS.md)
- Original report SHA-256: `f3d1900e12b0c1368ab30690969587c88ee3e107f0226d57294844f700e6bb68`

The structure-compatibility bonus gave no practical improvement. The FCC recipe-only baseline left 76.46 meV/atom of mean regret over assays 13–20. The measured policy's early gain was −1.50 [−4.47, 0.33] against recipe EI and −0.80 [−2.91, 0.00] against the matched property-only bonus. Oxynitride early gain was +0.33 [0.00, 1.67] against recipe EI and exactly zero against the matched bonus.

Every start tied its matched controls at assay 40 on both banks. Mean terminal regret was 1.43 meV/atom in FCC alloys and 26.50 in oxynitrides. Geometrically supported starting sets yielded few different choices after the bonus was applied. On the same measured histories, the policy changed 38 of 672 FCC choices and 2 of 672 oxynitride choices compared with recipe EI. No start passed the structural reassignment activity criterion. The next experiment returns to the stronger AFLOW forest result and checks transfer with fresh starts and two other calculated lineages. [Researcher guidance](../studies/p5-structure-compatible-interpolation/STEERING.md)

## Campaign design

Experiment 162's forest hurt early performance on FCC alloys. This design restores the frozen composition GP and adds a bounded bonus for exact public pair or triangle interpolants with compatible paid endmembers. The matched policy uses paid leave-one-out property residuals. The FCC starting panel uses public-only nominal endmembers to provide feasible actions on all 24 starts. All 12 starts count in all arms. Oxynitrides retain their original ordered starts and already support midpoint tests. The FCC roster and calculated outcomes are unchanged. No forecast score decides whether to run.

All policies use the same 12 initial measured compositions, counted within the maximum of 40.
The earlier summary averages confirmed regret over assays 13–20. The terminal summary uses assay 40.
Fixed composition EI is independently audited on the registered starts. Intervals describe variation across starts within the registered calculated archives. The registered alpha adjustment covers all reported controlled gains and both endpoints across the included banks. [Registration](../studies/p5-structure-compatible-interpolation/registration.json) · [Execution receipt](../studies/p5-structure-compatible-interpolation/execution_receipt.json)

## Confirmed simple regret

Values are in meV/atom. Positive paired gains favor the measured-structure arm.

### FCC alloys, composition-simplex starting panels

975 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0140-p5-sqs-observation-leverage.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 76.46 | 1.43 | 23/24 |
| Measured structure | 77.96 | 1.43 | 23/24 |
| Availability-matched nominal input | 78.20 | 1.43 | 23/24 |
| Paired readout reassignment | 77.96 | 1.43 | 23/24 |
| Matched ablation | 77.16 | 1.43 | 23/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -1.50 [-4.47, +0.33] | +0.00 [+0.00, +0.00] |
| Availability-matched nominal input | +0.24 [+0.00, +1.21] | +0.00 [+0.00, +0.00] |
| Paired readout reassignment | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Matched ablation | -0.80 [-2.91, +0.00] | +0.00 [+0.00, +0.00] |

The measured arm changed 38 same-history decisions against composition EI and 6 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 0/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### Cubic oxynitride alloys

1378 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0139-p5-oxynitride-strain-observation.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 57.04 | 26.50 | 7/24 |
| Measured structure | 56.71 | 26.50 | 7/24 |
| Availability-matched nominal input | 56.71 | 26.50 | 7/24 |
| Paired readout reassignment | 56.71 | 26.50 | 7/24 |
| Matched ablation | 56.71 | 26.50 | 7/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | +0.33 [+0.00, +1.67] | +0.00 [+0.00, +0.00] |
| Availability-matched nominal input | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Paired readout reassignment | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Matched ablation | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |

The measured arm changed 2 same-history decisions against composition EI and 0 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 0/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

[Numerical assessment](../studies/p5-structure-compatible-interpolation/assessment.json) · [Independent post-run review](../studies/p5-structure-compatible-interpolation/POST_RUN_REVIEW.md) · [Exact replay audit](../studies/p5-structure-compatible-interpolation/independent_audit.json)
