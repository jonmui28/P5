# Experiment 161: Can similar paid structures identify a transferable trend in property differences?

- Experiment number: **161**
- Experiment key: `study:p5-structure-weighted-property-contrasts`
- Status: `science_complete`
- [Original report](../studies/p5-structure-weighted-property-contrasts/FINDINGS.md)
- Original report SHA-256: `9f841836214b8bad76d3567de99fed9c2ee0589180bdb946ace6edd0546c997b`

Using structural similarity to weight paid reward contrasts did not establish a practical gain. At assay 40 the gains against the matched property-residual trend were +5.93 meV/atom [0.00, 21.28] in MAX carbides, −3.83 [−13.33, 3.33] in oxynitrides and −11.24 [−58.66, 29.88] in AFLOW. The assay-40 AFLOW estimate against global EI was +47.47 [−71.05, 198.53]. All point effects against the matched model across assays 13–20 were within 1.36 meV/atom of zero.

The reassignment threshold was met on 0, 0 and 2 starts in the three archives. In MAX, correctly paired and reassigned readouts led to equal terminal regret on every start. Following the modest action differences in this mean adjustment and the earlier confidence adjustment, the next experiment changes the surrogate family to shallow regression trees that can use paid structure when learning composition splits. [Researcher guidance](../studies/p5-structure-weighted-property-contrasts/STEERING.md)

## Campaign design

Experiment 160 changed confidence alone and typically preserved confirmed regret. Experiment 161 fits an explicit bounded reward mean trend from paid pair differences, giving structurally similar paid pairs more weight and retaining the total chemistry-based pair weight. The identical trend model uses paid leave-one-out property residual similarities in the structure-free comparator. Both continue to use the same fixed composition covariance and expected improvement around the confirmed best paid reward. The method uses no candidate structural forecast and no pilot prediction score as a prerequisite. It differs from the donor-specific chemistry transfer in Experiments 137–138 and the composition metric fits in 151 and 153.

All policies use the same 12 initial measured compositions, counted within the maximum of 40.
The earlier summary averages confirmed regret over assays 13–20. The terminal summary uses assay 40.
Fixed composition EI is independently audited on the registered starts. Intervals describe variation across starts within the registered calculated archives. The registered alpha adjustment covers all reported controlled gains and both endpoints across the included banks. [Registration](../studies/p5-structure-weighted-property-contrasts/registration.json) · [Execution receipt](../studies/p5-structure-weighted-property-contrasts/execution_receipt.json)

## Confirmed simple regret

Values are in meV/atom. Positive paired gains favor the measured-structure arm.

### Layered MAX carbides

1298 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0138-p5-max-donor-transfer.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 90.48 | 17.37 | 17/24 |
| Measured structure | 85.55 | 21.75 | 16/24 |
| Availability-matched nominal input | 84.32 | 18.00 | 17/24 |
| Paired readout reassignment | 81.86 | 21.75 | 16/24 |
| Matched ablation | 84.20 | 27.68 | 16/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | +4.92 [-25.64, +28.86] | -4.37 [-19.16, +2.86] |
| Availability-matched nominal input | -1.23 [-6.15, +0.00] | -3.74 [-18.72, +0.00] |
| Paired readout reassignment | -3.69 [-18.46, +0.00] | +0.00 [+0.00, +0.00] |
| Matched ablation | -1.35 [-9.18, +2.92] | +5.93 [+0.00, +21.28] |

The measured arm changed 238 same-history decisions against composition EI and 33 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 0/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### Cubic oxynitride alloys

1378 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0139-p5-oxynitride-strain-observation.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 57.04 | 26.50 | 7/24 |
| Measured structure | 58.23 | 32.33 | 4/24 |
| Availability-matched nominal input | 58.23 | 32.33 | 4/24 |
| Paired readout reassignment | 58.25 | 32.50 | 4/24 |
| Matched ablation | 58.19 | 28.50 | 7/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -1.19 [-7.19, +3.56] | -5.83 [-16.17, +4.00] |
| Availability-matched nominal input | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Paired readout reassignment | +0.02 [+0.00, +0.10] | +0.17 [+0.00, +0.83] |
| Matched ablation | -0.04 [-4.88, +3.05] | -3.83 [-13.33, +3.33] |

The measured arm changed 164 same-history decisions against composition EI and 24 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 0/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### AFLOW B1/B2 pairs

1036 eligible recipes and 48 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 1,001.16 | 690.97 | 2/48 |
| Measured structure | 1,014.27 | 643.51 | 4/48 |
| Availability-matched nominal input | 1,009.48 | 627.57 | 4/48 |
| Paired readout reassignment | 1,011.52 | 648.24 | 3/48 |
| Matched ablation | 1,014.46 | 632.26 | 4/48 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -13.10 [-57.01, +26.91] | +47.47 [-71.05, +198.53] |
| Availability-matched nominal input | -4.79 [-18.03, +3.85] | -15.93 [-53.16, +7.60] |
| Paired readout reassignment | -2.75 [-18.63, +12.59] | +4.73 [-47.38, +87.21] |
| Matched ablation | +0.19 [-16.01, +18.50] | -11.24 [-58.66, +29.88] |

The measured arm changed 669 same-history decisions against composition EI and 98 against reassignment out of 1344. The reassignment had at least five adequately perturbed steps in 2/48 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

[Numerical assessment](../studies/p5-structure-weighted-property-contrasts/assessment.json) · [Independent post-run review](../studies/p5-structure-weighted-property-contrasts/POST_RUN_REVIEW.md) · [Exact replay audit](../studies/p5-structure-weighted-property-contrasts/independent_audit.json)
