# Experiment 148: Can choosing assays for phase information improve composition optimization?

- Experiment number: **148**
- Experiment key: `study:p5-structural-information`
- Status: `science_complete`
- [Original report](../studies/p5-structural-information/FINDINGS.md)
- Original report SHA-256: `423ac25f233677605e43b859d5ccbf6dd408ef6715ceb62efaa4337a90b20e2e`

A bounded acquisition bonus can prioritize queries whose paid structure may inform neighboring promising recipes, even when modeling the immediate reward directly from phase labels was unhelpful.

Experiment 147 changed the reward GP. This policy preserves the frozen composition reward GP, estimates future readable winner probabilities from paid observations, and adds expected spatial leverage weighted by composition EI. The uniform ablation removes target EI weighting. The term is a structural information proxy.

All policies use the same 12 initial measured compositions, counted within the maximum of 40.
The earlier summary averages confirmed regret over assays 13–20. The terminal summary uses assay 40.
The fixed policy replays agree with all corresponding archived composition-only histories. The two Li rosters come from one source family. Pairwise intervals describe variation across starts within these previously studied archives. The registered alpha adjustment covers all reported controlled gains and both endpoints across the included banks. [Registration](../studies/p5-structural-information/registration.json) · [Execution receipt](../studies/p5-structural-information/execution_receipt.json)

Weighting structural information by promising targets produced terminal gains over composition EI of 10.72 meV/atom on Li64 and 13.12 on AFLOW, with adjusted intervals including zero. Li27 ended 3.24 meV/atom worse. Mean early regret was higher on all three rosters. The adjusted early increase on Li64 was 0.84 meV/atom [0.04, 2.07].

The uniform-target ablation had lower mean terminal regret than the measured weighted rule on all three rosters. The reassignment changed too few decisions to satisfy the specificity check. This trial leaves open the possibility that collecting structural information helps under a different targeting rule, while the registered weighted method missed its practical criterion. The next experiment tests a continuous acquired structural descriptor as an input to the reward GP.

## Confirmed simple regret

Values are in meV/atom. Positive paired gains favor the measured-structure arm.

### Li 64-ion pairs

281 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0142-p5-phase-attribution.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 135.30 | 47.04 | 17/24 |
| Measured structure | 136.13 | 36.32 | 17/24 |
| Availability-matched nominal input | 136.13 | 43.04 | 16/24 |
| Paired readout reassignment | 136.13 | 41.15 | 15/24 |
| Matched ablation | 135.58 | 34.95 | 18/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -0.84 [-2.07, -0.04] | +10.72 [-5.47, +41.62] |
| Availability-matched nominal input | +0.00 [+0.00, +0.00] | +6.72 [+0.00, +33.59] |
| Paired readout reassignment | +0.00 [+0.00, +0.00] | +4.83 [+0.00, +18.70] |
| Matched ablation | -0.55 [-1.57, +0.00] | -1.37 [-6.83, +0.00] |

The measured arm changed 56 same-history decisions against composition EI and 21 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 0/24 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

### Li 27-ion pairs

968 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0144-p5-alloy-phase-replication.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 155.08 | 0.00 | 24/24 |
| Measured structure | 158.00 | 3.24 | 23/24 |
| Availability-matched nominal input | 158.00 | 3.24 | 23/24 |
| Paired readout reassignment | 158.00 | 3.24 | 23/24 |
| Matched ablation | 158.00 | 0.00 | 24/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -2.92 [-16.82, +2.22] | -3.24 [-16.22, +0.00] |
| Availability-matched nominal input | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Paired readout reassignment | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Matched ablation | +0.00 [+0.00, +0.00] | -3.24 [-16.22, +0.00] |

The measured arm changed 30 same-history decisions against composition EI and 0 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 0/24 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

### AFLOW B1/B2 pairs

1036 eligible recipes and 48 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 1,001.16 | 690.97 | 2/48 |
| Measured structure | 1,007.25 | 677.86 | 2/48 |
| Availability-matched nominal input | 1,010.49 | 699.26 | 2/48 |
| Paired readout reassignment | 1,009.76 | 696.19 | 2/48 |
| Matched ablation | 1,008.80 | 664.43 | 2/48 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -6.09 [-21.56, +7.06] | +13.12 [-53.28, +119.43] |
| Availability-matched nominal input | +3.24 [-8.94, +20.75] | +21.41 [-44.20, +127.72] |
| Paired readout reassignment | +2.51 [-4.12, +11.92] | +18.33 [-29.14, +119.20] |
| Matched ablation | +1.55 [-3.94, +10.67] | -13.42 [-52.19, +5.72] |

The measured arm changed 340 same-history decisions against composition EI and 83 against reassignment out of 1344. The reassignment had at least five adequately perturbed steps in 2/48 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

[Numerical assessment](../studies/p5-structural-information/assessment.json) · [Independent post-run review](../studies/p5-structural-information/POST_RUN_REVIEW.md) · [Exact replay audit](../studies/p5-structural-information/independent_audit.json)
