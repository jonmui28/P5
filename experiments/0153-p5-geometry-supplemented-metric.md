# Experiment 153: Does acquired volume add value to an elemental metric already learned from property?

- Experiment number: **153**
- Experiment key: `study:p5-geometry-supplemented-metric`
- Status: `science_complete`
- [Original report](../studies/p5-geometry-supplemented-metric/FINDINGS.md)
- Original report SHA-256: `dd17cf34b3071f02ed356ba2986cc0b27e2dcce998e62c211076c9f4ce533dbe`

Adding a bounded geometry component to a strong paid-property chemistry metric may contribute structural information without sacrificing the property signal.

E151 replaced the property-derived dimensional weights with geometry-derived weights. This test keeps 75% property weights and adds 25% variance-normalized geometry weights, conserving nominal squared distance and using the same observed-readout mask. With uninformative geometry it exactly retains the property metric.

All policies use the same 12 initial measured compositions, counted within the maximum of 40.
The earlier summary averages confirmed regret over assays 13–20. The terminal summary uses assay 40.
Fixed composition EI is independently audited on archived or newly registered public start sets. The two Li rosters come from one source family. Pairwise intervals describe variation across starts within these previously studied archives. The registered alpha adjustment covers all reported controlled gains and both endpoints across the included banks. [Registration](../studies/p5-geometry-supplemented-metric/registration.json) · [Execution receipt](../studies/p5-geometry-supplemented-metric/execution_receipt.json)

The mixed metric lowered AFLOW terminal regret by 160.30 meV/atom versus recipe EI, with adjusted limits of 36.40–334.80. Against the same property-informed metric alone, the geometry addition increased terminal mean regret by 7.13 meV/atom, with adjusted limits for the gain of −108.80 to 89.82. The strong AFLOW comparison against recipe EI therefore cannot establish an incremental structural effect.

On Li64, the geometry addition improved early regret by 0.85 meV/atom [0.01, 2.41] versus the property-only metric. Its size was well below the registered practical margin. On Li27 both metrics and recipe EI had the same terminal regret. The next experiment checks incremental value within two outcome-blind AFLOW chemistry strata and fresh, matched starting sets.

## Confirmed simple regret

Values are in meV/atom. Positive paired gains favor the measured-structure arm.

### Li 64-ion pairs

281 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0142-p5-phase-attribution.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 135.30 | 47.04 | 17/24 |
| Measured structure | 131.90 | 45.30 | 16/24 |
| Availability-matched nominal input | 132.25 | 43.78 | 16/24 |
| Paired readout reassignment | 131.98 | 41.37 | 16/24 |
| Matched ablation | 132.75 | 45.04 | 15/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | +3.40 [-2.26, +20.70] | +1.74 [-10.23, +20.83] |
| Availability-matched nominal input | +0.35 [-0.28, +1.24] | -1.52 [-19.95, +18.14] |
| Paired readout reassignment | +0.08 [-0.00, +0.34] | -3.92 [-14.86, +0.00] |
| Matched ablation | +0.85 [+0.01, +2.41] | -0.26 [-23.35, +28.08] |

The measured arm changed 285 same-history decisions against composition EI and 69 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 6/24 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

### Li 27-ion pairs

968 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0144-p5-alloy-phase-replication.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 155.08 | 0.00 | 24/24 |
| Measured structure | 156.63 | 0.00 | 24/24 |
| Availability-matched nominal input | 158.47 | 0.00 | 24/24 |
| Paired readout reassignment | 156.08 | 0.00 | 24/24 |
| Matched ablation | 156.87 | 0.00 | 24/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -1.55 [-18.94, +16.10] | +0.00 [+0.00, +0.00] |
| Availability-matched nominal input | +1.83 [-6.19, +14.64] | +0.00 [+0.00, +0.00] |
| Paired readout reassignment | -0.56 [-10.23, +8.17] | +0.00 [+0.00, +0.00] |
| Matched ablation | +0.24 [-13.88, +12.84] | +0.00 [+0.00, +0.00] |

The measured arm changed 280 same-history decisions against composition EI and 40 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 2/24 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

### AFLOW B1/B2 pairs

1036 eligible recipes and 48 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 1,001.16 | 690.97 | 2/48 |
| Measured structure | 950.22 | 530.68 | 2/48 |
| Availability-matched nominal input | 972.39 | 588.28 | 3/48 |
| Paired readout reassignment | 959.08 | 504.15 | 3/48 |
| Matched ablation | 963.05 | 523.55 | 3/48 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | +50.94 [-2.52, +120.80] | +160.30 [+36.40, +334.80] |
| Availability-matched nominal input | +22.17 [-16.91, +72.60] | +57.60 [-92.84, +213.42] |
| Paired readout reassignment | +8.86 [-17.82, +47.02] | -26.53 [-166.47, +95.89] |
| Matched ablation | +12.82 [-24.09, +57.82] | -7.13 [-108.80, +89.82] |

The measured arm changed 701 same-history decisions against composition EI and 258 against reassignment out of 1344. The reassignment had at least five adequately perturbed steps in 26/48 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

[Numerical assessment](../studies/p5-geometry-supplemented-metric/assessment.json) · [Independent post-run review](../studies/p5-geometry-supplemented-metric/POST_RUN_REVIEW.md) · [Exact replay audit](../studies/p5-geometry-supplemented-metric/independent_audit.json)
