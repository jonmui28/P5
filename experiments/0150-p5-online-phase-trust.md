# Experiment 150: Can prospective forecast feedback control when phase information influences optimization?

- Experiment number: **150**
- Experiment key: `study:p5-online-phase-trust`
- Status: `science_complete`
- [Original report](../studies/p5-online-phase-trust/FINDINGS.md)
- Original report SHA-256: `76646a300d95a37b5325ad4bf0fccab5cddff11092ca2eb270bff24745c055dd`

A cautious, online combination of composition and phase EI may avoid committing to an initially misleading structural model.

After each actual composition choice, record the two previously computed probabilities of improving on the paid incumbent. Discount earned differences in squared prediction error over the last six assays to update the structural EI weight. The fixed ablation uses the same experts with structural weight .25 throughout. The AFLOW pilot gate of E146 made only one commitment after the pilot.

All policies use the same 12 initial measured compositions, counted within the maximum of 40.
The earlier summary averages confirmed regret over assays 13–20. The terminal summary uses assay 40.
The fixed policy replays agree with all corresponding archived composition-only histories. The two Li rosters come from one source family. Pairwise intervals describe variation across starts within these previously studied archives. The registered alpha adjustment covers all reported controlled gains and both endpoints across the included banks. [Registration](../studies/p5-online-phase-trust/registration.json) · [Execution receipt](../studies/p5-online-phase-trust/execution_receipt.json)

At assay 40, online phase trust gained 15.92 meV/atom over composition EI on AFLOW, with adjusted limits from −17.25 to 76.21. It increased mean terminal regret by 9.16 on Li64 and 6.85 on Li27. Terminal confirmed regret was exactly equal to the fixed-weight control on all 48 AFLOW and all 24 Li27 starts. The small difference on Li64 was insufficient to establish value from updating the trust weight.

The local analysis recomputed all 10,752 recorded improvement events exactly. The Brier-score subtraction differed between Windows and Locust by at most 1.09 × 10⁻¹⁹. The local arithmetic check accepted an absolute tolerance of 10⁻¹⁵ after preserving its prior version. Campaign choices and raw results were unchanged. The next design uses structure to learn directions of chemical substitution and compares it with the same metric learned from paid rewards alone.

## Confirmed simple regret

Values are in meV/atom. Positive paired gains favor the measured-structure arm.

### Li 64-ion pairs

281 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0142-p5-phase-attribution.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 135.30 | 47.04 | 17/24 |
| Measured structure | 135.86 | 56.20 | 14/24 |
| Availability-matched nominal input | 135.86 | 49.82 | 15/24 |
| Paired readout reassignment | 135.86 | 54.86 | 15/24 |
| Matched ablation | 135.86 | 57.39 | 14/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -0.56 [-1.45, +0.01] | -9.16 [-34.98, +0.09] |
| Availability-matched nominal input | +0.00 [+0.00, +0.01] | -6.38 [-37.92, +22.46] |
| Paired readout reassignment | +0.01 [+0.00, +0.03] | -1.34 [-6.83, +0.11] |
| Matched ablation | +0.00 [+0.00, +0.01] | +1.19 [+0.00, +5.95] |

The measured arm changed 196 same-history decisions against composition EI and 141 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 11/24 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

### Li 27-ion pairs

968 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0144-p5-alloy-phase-replication.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 155.08 | 0.00 | 24/24 |
| Measured structure | 160.64 | 6.85 | 22/24 |
| Availability-matched nominal input | 160.02 | 5.37 | 22/24 |
| Paired readout reassignment | 160.68 | 6.85 | 22/24 |
| Matched ablation | 160.16 | 6.85 | 22/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -5.55 [-14.47, +1.81] | -6.85 [-27.88, +0.00] |
| Availability-matched nominal input | -0.62 [-3.10, +0.00] | -1.48 [-7.40, +0.00] |
| Paired readout reassignment | +0.04 [-0.48, +0.60] | +0.00 [+0.00, +0.00] |
| Matched ablation | -0.48 [-3.10, +0.70] | +0.00 [+0.00, +0.00] |

The measured arm changed 295 same-history decisions against composition EI and 15 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 0/24 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

### AFLOW B1/B2 pairs

1036 eligible recipes and 48 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 1,001.16 | 690.97 | 2/48 |
| Measured structure | 1,003.98 | 675.05 | 2/48 |
| Availability-matched nominal input | 999.96 | 667.98 | 2/48 |
| Paired readout reassignment | 1,012.89 | 708.87 | 2/48 |
| Matched ablation | 1,003.98 | 675.05 | 2/48 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -2.82 [-15.40, +1.39] | +15.92 [-17.25, +76.21] |
| Availability-matched nominal input | -4.02 [-18.19, +5.65] | -7.07 [-110.28, +61.92] |
| Paired readout reassignment | +8.91 [-1.84, +37.94] | +33.82 [-15.14, +117.94] |
| Matched ablation | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |

The measured arm changed 211 same-history decisions against composition EI and 294 against reassignment out of 1344. The reassignment had at least five adequately perturbed steps in 33/48 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

[Numerical assessment](../studies/p5-online-phase-trust/assessment.json) · [Independent post-run review](../studies/p5-online-phase-trust/POST_RUN_REVIEW.md) · [Exact replay audit](../studies/p5-online-phase-trust/independent_audit.json)
