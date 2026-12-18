# Experiment 165: Does the repeat-avoidance policy improve regret with fresh starts and across calculated sources?

- Experiment number: **165**
- Experiment key: `study:p5-repeat-avoidance-fresh-transfer`
- Status: `science_complete`
- [Original report](../studies/p5-repeat-avoidance-fresh-transfer/FINDINGS.md)
- Original report SHA-256: `fcdd2aec8688b4315cd63fabd2bb34ccc62124344e7870c673aeccea3aebdbcb`

On the full AFLOW roster, the fresh-start terminal point gains were +173.19 meV/atom [−22.92, 468.27] against standard EI and +45.97 [−129.47, 300.69] against the matched property-residual policy. Early gain against that matched policy was −76.15 [−206.65, 11.77]. Neither endpoint met the registered criteria. Reassignment was adequately active in 7 of 24 fresh starts.

For the d-block and main-group stratum, the measured policy increased regret versus the matched policy by 72.33 meV/atom [19.70, 139.25] early and 47.44 [6.48, 107.49] at assay 40. The two-d-block group had a −134.63 terminal point gain versus its matched policy, with a wide interval. In the FCC archive, measured diversity increased early regret versus recipe EI by 13.44 [2.28, 27.72]. All policies tied at assay 40 on the FCC starts.

The contrast between the full AFLOW terminal point estimate and the early results motivates testing whether a policy can adjust its exploration allocation from completed blocks of paid observations. The final experiment retains a guaranteed diversity block, equal budgets and matched controls, and judges performance by campaign regret. [Researcher guidance](../studies/p5-repeat-avoidance-fresh-transfer/STEERING.md)

## Campaign design

Experiment 159 showed lower terminal AFLOW regret than ordinary EI, with the advantage over the matched residual-diversity policy unresolved. This test freezes the exact policy and fixed eight-assay schedule. It evaluates 24 fresh full-roster AFLOW starts and both previously registered AFLOW chemistry groups as separate source-internal stresses. An FCC alloy bank supplies a first transfer test for this policy, with room for a practical early gain in its earlier recipe baseline and a saturated terminal baseline. The three AFLOW cases share one source. The matched property-only policy and nominal and reassigned controls retain the same intervention schedule. No forecast score can block execution.

All policies use the same 12 initial measured compositions, counted within the maximum of 40.
The earlier summary averages confirmed regret over assays 13–20. The terminal summary uses assay 40.
Fixed composition EI is independently audited on the registered starts. Intervals describe variation across starts within the registered calculated archives. The registered alpha adjustment covers all reported controlled gains and both endpoints across the included banks. [Registration](../studies/p5-repeat-avoidance-fresh-transfer/registration.json) · [Execution receipt](../studies/p5-repeat-avoidance-fresh-transfer/execution_receipt.json)

## Confirmed simple regret

Values are in meV/atom. Positive paired gains favor the measured-structure arm.

### AFLOW B1/B2, fresh full-roster starts

1036 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 1,030.77 | 720.28 | 1/24 |
| Measured structure | 1,042.89 | 547.10 | 2/24 |
| Availability-matched nominal input | 1,079.68 | 690.63 | 2/24 |
| Paired readout reassignment | 1,058.76 | 687.47 | 1/24 |
| Matched ablation | 966.74 | 593.07 | 2/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -12.12 [-82.09, +52.94] | +173.19 [-22.92, +468.27] |
| Availability-matched nominal input | +36.79 [-34.83, +126.91] | +143.54 [+9.22, +359.57] |
| Paired readout reassignment | +15.88 [-17.64, +62.19] | +140.37 [-26.97, +428.46] |
| Matched ablation | -76.15 [-206.65, +11.77] | +45.97 [-129.47, +300.69] |

The measured arm changed 183 same-history decisions against composition EI and 84 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 7/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### AFLOW, two d-block components

351 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 622.06 | 357.91 | 4/24 |
| Measured structure | 661.86 | 337.76 | 7/24 |
| Availability-matched nominal input | 675.09 | 320.72 | 8/24 |
| Paired readout reassignment | 679.15 | 290.06 | 5/24 |
| Matched ablation | 638.71 | 203.13 | 8/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -39.80 [-144.79, +34.58] | +20.15 [-198.81, +242.28] |
| Availability-matched nominal input | +13.23 [-47.80, +86.37] | -17.04 [-251.19, +197.48] |
| Paired readout reassignment | +17.30 [-22.77, +70.07] | -47.70 [-235.94, +147.91] |
| Matched ablation | -23.15 [-101.86, +46.78] | -134.63 [-347.25, +68.29] |

The measured arm changed 186 same-history decisions against composition EI and 109 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 14/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### AFLOW, d-block and main-group pairs

221 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 326.18 | 80.39 | 2/24 |
| Measured structure | 409.14 | 83.06 | 4/24 |
| Availability-matched nominal input | 404.86 | 129.37 | 1/24 |
| Paired readout reassignment | 379.74 | 57.72 | 9/24 |
| Matched ablation | 336.81 | 35.62 | 13/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -82.97 [-152.02, -9.00] | -2.67 [-61.36, +49.54] |
| Availability-matched nominal input | -4.28 [-56.65, +38.48] | +46.30 [+0.00, +110.90] |
| Paired readout reassignment | -29.40 [-83.28, +4.62] | -25.34 [-65.38, +0.00] |
| Matched ablation | -72.33 [-139.25, -19.70] | -47.44 [-107.49, -6.48] |

The measured arm changed 188 same-history decisions against composition EI and 93 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 6/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### FCC alloy displacement

975 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0140-p5-sqs-observation-leverage.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 71.91 | 0.00 | 24/24 |
| Measured structure | 85.35 | 0.00 | 24/24 |
| Availability-matched nominal input | 83.68 | 0.00 | 24/24 |
| Paired readout reassignment | 84.54 | 0.00 | 24/24 |
| Matched ablation | 85.45 | 0.00 | 24/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -13.44 [-27.72, -2.28] | +0.00 [+0.00, +0.00] |
| Availability-matched nominal input | -1.68 [-7.57, +2.77] | +0.00 [+0.00, +0.00] |
| Paired readout reassignment | -0.81 [-4.03, +1.74] | +0.00 [+0.00, +0.00] |
| Matched ablation | +0.09 [-3.22, +2.99] | +0.00 [+0.00, +0.00] |

The measured arm changed 192 same-history decisions against composition EI and 22 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 0/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

[Numerical assessment](../studies/p5-repeat-avoidance-fresh-transfer/assessment.json) · [Independent post-run review](../studies/p5-repeat-avoidance-fresh-transfer/POST_RUN_REVIEW.md) · [Exact replay audit](../studies/p5-repeat-avoidance-fresh-transfer/independent_audit.json)
