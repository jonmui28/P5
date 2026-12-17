# Experiment 147: Can a shared phase Gaussian process improve composition search?

- Experiment number: **147**
- Experiment key: `study:p5-shared-phase-mixture`
- Status: `science_complete`
- [Original report](../studies/p5-shared-phase-mixture/FINDINGS.md)
- Original report SHA-256: `372b20f8d5a5c884f7ce978b7dc96e4b5665d6bd867eaf1266f75911c9891308`

A GP with a shared composition signal and a bounded phase contrast can preserve shared learning while using paid phase labels where candidate winner probabilities vary.

Previous paired-archive phase models fit independent surfaces then acquired on their maximum. This jointly fits achieved winning reward, shrinks between phase contexts and mixes expected improvement by kernel-smoothed paid-label occupancy. Flat occupancy isolates that last change.

All policies use the same 12 initial measured compositions, counted within the maximum of 40.
The earlier summary averages confirmed regret over assays 13–20. The terminal summary uses assay 40.
The fixed policy replays agree with all corresponding archived composition-only histories. The two Li rosters come from one source family. Pairwise intervals describe variation across starts within these previously studied archives. The registered alpha adjustment covers all reported controlled gains and both endpoints across the included banks. [Registration](../studies/p5-shared-phase-mixture/registration.json) · [Execution receipt](../studies/p5-shared-phase-mixture/execution_receipt.json)

The shared GP with local phase probabilities missed the registered practical margin on all three rosters. Its terminal regret exceeded composition EI by 9.00 meV/atom on the 64-ion Li roster, 26.97 on the 27-ion roster, and 27.58 on AFLOW. The terminal increase on the 27-ion roster persisted after simultaneous adjustment, with composition EI already reaching the exact optimum on all 24 starts.

On AFLOW, reassigned phase labels reduced terminal regret by 99.60 meV/atom relative to the measured labels, with adjusted limits of 10.43–220.97. Opposite-label reassignment was active in all 48 AFLOW starts. The AFLOW result argues against treating true phase identity as an automatic modeling gain in this approach. The next design changes the role of structure to information acquisition during the campaign.

## Confirmed simple regret

Values are in meV/atom. Positive paired gains favor the measured-structure arm.

### Li 64-ion pairs

281 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0142-p5-phase-attribution.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 135.30 | 47.04 | 17/24 |
| Measured structure | 131.51 | 56.04 | 13/24 |
| Availability-matched nominal labels | 129.70 | 59.59 | 11/24 |
| Paired label reassignment | 131.47 | 60.69 | 12/24 |
| Matched ablation | 132.41 | 79.93 | 8/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | +3.79 [-3.37, +23.78] | -9.00 [-34.80, +0.08] |
| Availability-matched nominal labels | -1.81 [-8.74, +2.95] | +3.54 [-19.01, +28.98] |
| Paired label reassignment | -0.04 [-3.99, +3.56] | +4.64 [-7.01, +27.98] |
| Matched ablation | +0.91 [-0.33, +3.83] | +23.89 [-6.77, +62.94] |

The measured arm changed 384 same-history decisions against composition EI and 316 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 20/24 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

### Li 27-ion pairs

968 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0144-p5-alloy-phase-replication.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 155.08 | 0.00 | 24/24 |
| Measured structure | 170.20 | 26.97 | 18/24 |
| Availability-matched nominal labels | 167.51 | 22.25 | 19/24 |
| Paired label reassignment | 168.12 | 15.13 | 20/24 |
| Matched ablation | 169.35 | 22.54 | 17/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -15.12 [-30.57, +0.11] | -26.97 [-67.31, -2.13] |
| Availability-matched nominal labels | -2.70 [-14.09, +0.65] | -4.72 [-23.62, +0.00] |
| Paired label reassignment | -2.09 [-11.91, +1.75] | -11.84 [-34.90, +0.00] |
| Matched ablation | -0.85 [-7.05, +5.49] | -4.43 [-28.43, +8.76] |

The measured arm changed 514 same-history decisions against composition EI and 38 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 0/24 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

### AFLOW B1/B2 pairs

1036 eligible recipes and 48 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 1,001.16 | 690.97 | 2/48 |
| Measured structure | 1,013.73 | 718.56 | 2/48 |
| Availability-matched nominal labels | 1,008.81 | 625.12 | 2/48 |
| Paired label reassignment | 984.45 | 618.95 | 2/48 |
| Matched ablation | 1,014.29 | 707.56 | 2/48 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -12.57 [-43.58, +6.91] | -27.58 [-131.68, +42.44] |
| Availability-matched nominal labels | -4.93 [-39.76, +24.33] | -93.44 [-233.77, +7.15] |
| Paired label reassignment | -29.28 [-84.68, +5.60] | -99.60 [-220.97, -10.43] |
| Matched ablation | +0.56 [-13.81, +14.36] | -10.99 [-101.42, +55.22] |

The measured arm changed 621 same-history decisions against composition EI and 731 against reassignment out of 1344. The reassignment had at least five adequately perturbed steps in 48/48 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

[Numerical assessment](../studies/p5-shared-phase-mixture/assessment.json) · [Independent post-run review](../studies/p5-shared-phase-mixture/POST_RUN_REVIEW.md) · [Exact replay audit](../studies/p5-shared-phase-mixture/independent_audit.json)
