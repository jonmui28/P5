# Experiment 159: Can paid structural readouts help direct exploration away from repetitive neighborhoods?

- Experiment number: **159**
- Experiment key: `study:p5-structural-repeat-avoidance`
- Status: `science_complete`
- [Original report](../studies/p5-structural-repeat-avoidance/FINDINGS.md)
- Original report SHA-256: `67d1a2e67cbad5d7e2a55623a0a99214d5487933f95c6a26b445228afa6b4bc4`

On AFLOW, using paid structure to avoid repetitive exploration reduced assay-40 regret by 150.43 meV/atom [29.58, 316.67] against standard composition EI. Its gain against the same diversity policy using property residuals was 46.48 [−101.54, 208.59]. The gain against reassigned structure was 18.52 [−61.85, 100.81], and 15 of 48 starts met the reassignment activity requirement. The favorable comparison with global EI therefore leaves the additional value of correctly paired structure unresolved.

On the MAX carbide archive, early gain over ordinary EI was 15.23 [−12.61, 57.00], while the comparison with matched property diversity was −1.11 [−18.15, 11.45]. The oxynitride comparison produced no practical gain at either horizon. No bank met the full registered criterion. The next experiment tests whether structure can adjust exploration more directly by calibrating uncertainty while preserving the original composition GP's mean. [Researcher guidance](../studies/p5-structural-repeat-avoidance/STEERING.md)

## Campaign design

Experiment 158 preferred locally stable structural directions and missed its regret criteria. This experiment reserves eight fixed exploration slots and enlarges composition coverage radii around paid recipes with structurally similar observations elsewhere in the paid set. On the top twenty standard EI candidates it chooses the one farthest from the enlarged radii. The property-only variant uses the same schedule, coverage rule, and availability mask with paid leave-one-out reward residuals. This study audits the paid structural comparison without a forecast or pilot-score veto. The public MAX carbide source adds early-budget headroom and contrasts with Experiment 138's bond-weighted donor transfer.

All policies use the same 12 initial measured compositions, counted within the maximum of 40.
The earlier summary averages confirmed regret over assays 13–20. The terminal summary uses assay 40.
Fixed composition EI is independently audited on the registered starts. Intervals describe variation across starts within the registered calculated archives. The registered alpha adjustment covers all reported controlled gains and both endpoints across the included banks. [Registration](../studies/p5-structural-repeat-avoidance/registration.json) · [Execution receipt](../studies/p5-structural-repeat-avoidance/execution_receipt.json)

## Confirmed simple regret

Values are in meV/atom. Positive paired gains favor the measured-structure arm.

### Layered MAX carbides

1298 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0138-p5-max-donor-transfer.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 90.48 | 17.37 | 17/24 |
| Measured structure | 75.25 | 18.12 | 12/24 |
| Availability-matched nominal input | 78.06 | 15.57 | 17/24 |
| Paired readout reassignment | 75.30 | 16.31 | 16/24 |
| Matched ablation | 74.14 | 12.21 | 16/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | +15.23 [-12.61, +57.00] | -0.75 [-9.63, +15.51] |
| Availability-matched nominal input | +2.81 [+0.00, +10.09] | -2.55 [-8.15, +3.87] |
| Paired readout reassignment | +0.05 [-1.05, +1.73] | -1.81 [-7.41, +4.29] |
| Matched ablation | -1.11 [-18.15, +11.45] | -5.92 [-18.46, +1.48] |

The measured arm changed 192 same-history decisions against composition EI and 70 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 4/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### Cubic oxynitride alloys

1378 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0139-p5-oxynitride-strain-observation.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 57.04 | 26.50 | 7/24 |
| Measured structure | 59.67 | 27.33 | 7/24 |
| Availability-matched nominal input | 58.42 | 30.83 | 3/24 |
| Paired readout reassignment | 57.60 | 29.33 | 3/24 |
| Matched ablation | 56.50 | 31.33 | 3/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -2.62 [-9.49, +4.60] | -0.83 [-9.36, +5.83] |
| Availability-matched nominal input | -1.25 [-6.75, +3.33] | +3.50 [-5.69, +15.19] |
| Paired readout reassignment | -2.06 [-16.52, +6.12] | +2.00 [-4.83, +10.33] |
| Matched ablation | -3.17 [-17.53, +3.67] | +4.00 [-4.50, +13.00] |

The measured arm changed 165 same-history decisions against composition EI and 102 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 11/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### AFLOW B1/B2 pairs

1036 eligible recipes and 48 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 1,001.16 | 690.97 | 2/48 |
| Measured structure | 969.95 | 540.54 | 2/48 |
| Availability-matched nominal input | 1,035.73 | 597.73 | 3/48 |
| Paired readout reassignment | 965.21 | 559.07 | 2/48 |
| Matched ablation | 977.62 | 587.03 | 2/48 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | +31.21 [-36.19, +121.07] | +150.43 [+29.58, +316.67] |
| Availability-matched nominal input | +65.77 [+4.82, +158.89] | +57.19 [-113.03, +232.15] |
| Paired readout reassignment | -4.74 [-143.76, +98.90] | +18.52 [-61.85, +100.81] |
| Matched ablation | +7.67 [-109.14, +116.23] | +46.48 [-101.54, +208.59] |

The measured arm changed 367 same-history decisions against composition EI and 170 against reassignment out of 1344. The reassignment had at least five adequately perturbed steps in 15/48 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

[Numerical assessment](../studies/p5-structural-repeat-avoidance/assessment.json) · [Independent post-run review](../studies/p5-structural-repeat-avoidance/POST_RUN_REVIEW.md) · [Exact replay audit](../studies/p5-structural-repeat-avoidance/independent_audit.json)
