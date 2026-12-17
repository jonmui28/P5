# Experiment 149: Can paid volume gradients identify where composition should generalize less?

- Experiment number: **149**
- Experiment key: `study:p5-volume-gradient-kernel`
- Status: `science_complete`
- [Original report](../studies/p5-volume-gradient-kernel/FINDINGS.md)
- Original report SHA-256: `dc955996db3a28aa85d7deb267801244c6de6f3c6e979d243eddf0f2568c02b4`

If paired relaxed geometry changes rapidly around some compositions, measured volume gradients can map the regions where the reward GP should generalize less.

The new policy changes local GP length scales using a smoothed spatial gradient of the paid continuous B1/B2 or FCC/BCC log-volume contrast. It uses a positive semidefinite variable-length Matérn kernel. The global ablation preserves mean shortening and removes spatial placement. The labels for this test are geometry-only paired volume contrasts, without the losing energies.

All policies use the same 12 initial measured compositions, counted within the maximum of 40.
The earlier summary averages confirmed regret over assays 13–20. The terminal summary uses assay 40.
The fixed policy replays agree with all corresponding archived composition-only histories. The two Li rosters come from one source family. Pairwise intervals describe variation across starts within these previously studied archives. The registered alpha adjustment covers all reported controlled gains and both endpoints across the included banks. [Registration](../studies/p5-volume-gradient-kernel/registration.json) · [Execution receipt](../studies/p5-volume-gradient-kernel/execution_receipt.json)

The paid volume-gradient kernel had a positive terminal point estimate on AFLOW, 25.88 meV/atom versus composition EI and 24.02 versus the matched nominal input. Both adjusted intervals included zero. The same measured arm trailed reassignment by 4.76 meV/atom on AFLOW, and the reassignment passed the activity criterion in only eight of 48 starts. The gain cannot yet be attributed to the physical volumes.

The 64-ion Li estimate was +6.72 meV/atom at assay 40 and the 27-ion estimate was −3.24. The registered criterion was unmet on every roster. An alternative to committing a fixed structural modeling strength is to vary its influence using forecasts collected as the campaign unfolds.

## Confirmed simple regret

Values are in meV/atom. Positive paired gains favor the measured-structure arm.

### Li 64-ion pairs

281 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0142-p5-phase-attribution.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 135.30 | 47.04 | 17/24 |
| Measured structure | 130.16 | 40.32 | 16/24 |
| Availability-matched nominal input | 129.72 | 34.97 | 16/24 |
| Paired readout reassignment | 130.55 | 40.32 | 16/24 |
| Matched ablation | 130.61 | 39.62 | 15/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | +5.14 [-0.35, +24.55] | +6.72 [-0.05, +33.69] |
| Availability-matched nominal input | -0.44 [-2.08, +0.00] | -5.35 [-26.76, +0.03] |
| Paired readout reassignment | +0.39 [-0.09, +2.06] | +0.00 [-0.04, +0.04] |
| Matched ablation | +0.45 [-0.66, +2.29] | -0.70 [-25.39, +16.61] |

The measured arm changed 204 same-history decisions against composition EI and 72 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 5/24 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

### Li 27-ion pairs

968 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0144-p5-alloy-phase-replication.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 155.08 | 0.00 | 24/24 |
| Measured structure | 158.09 | 3.24 | 23/24 |
| Availability-matched nominal input | 153.33 | 5.37 | 22/24 |
| Paired readout reassignment | 156.73 | 10.37 | 21/24 |
| Matched ablation | 159.70 | 7.97 | 22/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -3.01 [-18.22, +8.71] | -3.24 [-16.22, +0.00] |
| Availability-matched nominal input | -4.75 [-20.30, +13.65] | +2.13 [+0.00, +10.65] |
| Paired readout reassignment | -1.36 [-6.05, +1.80] | +7.13 [+0.00, +27.13] |
| Matched ablation | +1.62 [-10.26, +16.69] | +4.72 [+0.00, +23.62] |

The measured arm changed 186 same-history decisions against composition EI and 73 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 4/24 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

### AFLOW B1/B2 pairs

1036 eligible recipes and 48 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 1,001.16 | 690.97 | 2/48 |
| Measured structure | 1,004.75 | 665.09 | 2/48 |
| Availability-matched nominal input | 1,008.70 | 689.12 | 2/48 |
| Paired readout reassignment | 1,005.42 | 660.33 | 2/48 |
| Matched ablation | 1,010.34 | 690.39 | 2/48 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -3.59 [-34.06, +14.18] | +25.88 [-34.12, +101.51] |
| Availability-matched nominal input | +3.95 [-2.91, +17.59] | +24.02 [-47.29, +111.56] |
| Paired readout reassignment | +0.68 [-1.04, +3.63] | -4.76 [-115.14, +97.27] |
| Matched ablation | +5.59 [+0.00, +19.18] | +25.30 [-30.03, +99.04] |

The measured arm changed 315 same-history decisions against composition EI and 119 against reassignment out of 1344. The reassignment had at least five adequately perturbed steps in 8/48 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

[Numerical assessment](../studies/p5-volume-gradient-kernel/assessment.json) · [Independent post-run review](../studies/p5-volume-gradient-kernel/POST_RUN_REVIEW.md) · [Exact replay audit](../studies/p5-volume-gradient-kernel/independent_audit.json)
