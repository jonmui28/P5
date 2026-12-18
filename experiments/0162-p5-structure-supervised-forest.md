# Experiment 162: Can acquired structure guide composition partitions in a reward regression forest?

- Experiment number: **162**
- Experiment key: `study:p5-structure-supervised-forest`
- Status: `science_complete`
- [Original report](../studies/p5-structure-supervised-forest/FINDINGS.md)
- Original report SHA-256: `65e68c001ca93ae8f0fa40e73c1f28a887af723712cff621a029a50cb83c001f`

On AFLOW, the structure-supervised forest reduced assay-40 regret by 288.02 meV/atom [78.08, 517.86] against ordinary composition EI. Its gain against the same-capacity property-residual forest was 31.00 [−143.50, 212.81]. Its gain against the forest using reassigned structure was 99.06 [−53.10, 252.68]. Reassignment met the activity threshold on all 48 starts.

On FCC alloys the forest increased early regret by 22.99 meV/atom [6.23, 41.86] versus recipe EI and increased terminal regret by 17.95 [1.43, 42.35]. Gains versus the matched property forest were 2.23 and 3.21, with intervals spanning zero. Reassignment was adequately active on all 24 starts. The next experiment tests paid structural compatibility for composition interpolation on FCC alloys and oxynitrides. The AFLOW result motivates confirmation with fresh starts and additional archive lineages. [Researcher guidance](../studies/p5-structure-supervised-forest/STEERING.md)

## Campaign design

Experiments 160 and 161 separately changed the frozen recipe GP variance and mean with no established gain. This campaign fits a compact bagged regression forest with joint paid reward and auxiliary split loss. Only paid rewards set leaf predictions. The matched forest uses the same bootstrap, split capacities and acquisition with paid leave-one-out reward residuals as the auxiliary. Candidates supply public composition descriptors only. No diagnostic can stop the campaign. The archived FCC displacement readout was previously used as a leverage adjustment in Experiment 140 and shares original source records with Li27. AFLOW and FCC alloys are distinct sources within this comparison.

All policies use the same 12 initial measured compositions, counted within the maximum of 40.
The earlier summary averages confirmed regret over assays 13–20. The terminal summary uses assay 40.
Fixed composition EI is independently audited on the registered starts. Intervals describe variation across starts within the registered calculated archives. The registered alpha adjustment covers all reported controlled gains and both endpoints across the included banks. [Registration](../studies/p5-structure-supervised-forest/registration.json) · [Execution receipt](../studies/p5-structure-supervised-forest/execution_receipt.json)

## Confirmed simple regret

Values are in meV/atom. Positive paired gains favor the measured-structure arm.

### FCC alloy displacement

975 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0140-p5-sqs-observation-leverage.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 71.91 | 0.00 | 24/24 |
| Measured structure | 94.90 | 17.95 | 18/24 |
| Availability-matched nominal input | 98.94 | 24.59 | 15/24 |
| Paired readout reassignment | 106.28 | 24.21 | 17/24 |
| Matched ablation | 97.13 | 21.17 | 17/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -22.99 [-41.86, -6.23] | -17.95 [-42.35, -1.43] |
| Availability-matched nominal input | +4.04 [-10.75, +20.18] | +6.64 [-10.23, +23.82] |
| Paired readout reassignment | +11.38 [-0.25, +26.70] | +6.26 [-5.90, +18.54] |
| Matched ablation | +2.23 [-13.03, +18.37] | +3.21 [-11.44, +18.29] |

The measured arm changed 622 same-history decisions against composition EI and 372 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 24/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### AFLOW B1/B2 pairs

1036 eligible recipes and 48 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 1,001.16 | 690.97 | 2/48 |
| Measured structure | 930.96 | 402.95 | 2/48 |
| Availability-matched nominal input | 952.61 | 493.42 | 2/48 |
| Paired readout reassignment | 938.33 | 502.01 | 1/48 |
| Matched ablation | 941.12 | 433.96 | 2/48 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | +70.20 [-2.02, +156.51] | +288.02 [+78.08, +517.86] |
| Availability-matched nominal input | +21.64 [-33.25, +86.48] | +90.47 [-66.29, +276.00] |
| Paired readout reassignment | +7.37 [-57.41, +73.74] | +99.06 [-53.10, +252.68] |
| Matched ablation | +10.16 [-55.10, +68.78] | +31.00 [-143.50, +212.81] |

The measured arm changed 1315 same-history decisions against composition EI and 841 against reassignment out of 1344. The reassignment had at least five adequately perturbed steps in 48/48 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

[Numerical assessment](../studies/p5-structure-supervised-forest/assessment.json) · [Independent post-run review](../studies/p5-structure-supervised-forest/POST_RUN_REVIEW.md) · [Exact replay audit](../studies/p5-structure-supervised-forest/independent_audit.json)
