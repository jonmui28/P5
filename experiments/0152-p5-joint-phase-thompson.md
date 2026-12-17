# Experiment 152: Does sampling paired phase and reward landscapes improve structural optimization?

- Experiment number: **152**
- Experiment key: `study:p5-joint-phase-thompson`
- Status: `science_complete`
- [Original report](../studies/p5-joint-phase-thompson/FINDINGS.md)
- Original report SHA-256: `e3fb9fa485db8e6fac03f46f4023463113ccf1ab16650bf0cca1989ff112bc72`

A coherent sampled phase map may reveal useful exploratory choices that the mean or fixed-weight structural models missed.

At the same 48-candidate public shortlist, sample one conditional phase map from paid labels and then a joint reward surface conditional on the map. Scalar recipe Thompson sampling uses the same shortlist and common deterministic noise without phase. This alters how structure informs exploratory draws, beyond the fixed covariance adjustment used by E127.

All policies use the same 12 initial measured compositions, counted within the maximum of 40.
The earlier summary averages confirmed regret over assays 13–20. The terminal summary uses assay 40.
The fixed policy replays agree with all corresponding archived composition-only histories. The two Li rosters come from one source family. Pairwise intervals describe variation across starts within these previously studied archives. The registered alpha adjustment covers all reported controlled gains and both endpoints across the included banks. [Registration](../studies/p5-joint-phase-thompson/registration.json) · [Execution receipt](../studies/p5-joint-phase-thompson/execution_receipt.json)

The joint phase-and-reward draw gained 74.12 meV/atom at assay 40 against AFLOW recipe EI and 30.01 on Li64. Both adjusted intervals included zero. AFLOW recipe-only Thompson sampling had a terminal point estimate 79.38 meV/atom lower than joint phase sampling. On Li64 the joint draw gained 0.52 over the matched recipe sampler. Li27 terminal regret increased by 21.89 meV/atom [4.26, 45.36] against recipe EI.

The outcome leaves no supported phase-specific gain for this sampling procedure. Better AFLOW point estimates against EI can arise from the exploratory acquisition even with recipe features alone. The next experiment returns to the geometry-informed metric and tests whether structure can supplement, rather than replace, the useful metric learned from paid property values.

## Confirmed simple regret

Values are in meV/atom. Positive paired gains favor the measured-structure arm.

### Li 64-ion pairs

281 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0142-p5-phase-attribution.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 135.30 | 47.04 | 17/24 |
| Measured structure | 124.39 | 17.04 | 14/24 |
| Availability-matched nominal input | 120.55 | 16.61 | 19/24 |
| Paired readout reassignment | 116.07 | 27.53 | 16/24 |
| Matched ablation | 124.34 | 17.56 | 16/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | +10.90 [-3.34, +31.94] | +30.01 [-12.10, +80.53] |
| Availability-matched nominal input | -3.84 [-22.16, +10.30] | -0.42 [-15.36, +16.75] |
| Paired readout reassignment | -8.32 [-26.54, +8.82] | +10.49 [-31.83, +56.39] |
| Matched ablation | -0.05 [-22.04, +16.62] | +0.52 [-20.06, +31.48] |

The measured arm changed 600 same-history decisions against composition EI and 176 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 16/24 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

### Li 27-ion pairs

968 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0144-p5-alloy-phase-replication.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 155.08 | 0.00 | 24/24 |
| Measured structure | 163.88 | 21.89 | 16/24 |
| Availability-matched nominal input | 175.06 | 23.69 | 15/24 |
| Paired readout reassignment | 163.83 | 31.60 | 13/24 |
| Matched ablation | 177.91 | 29.20 | 15/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -8.80 [-35.25, +15.24] | -21.89 [-45.36, -4.26] |
| Availability-matched nominal input | +11.18 [-12.24, +35.46] | +1.79 [-21.39, +22.76] |
| Paired readout reassignment | -0.05 [-20.29, +22.92] | +9.71 [-7.74, +28.65] |
| Matched ablation | +14.03 [-13.83, +43.88] | +7.30 [-17.63, +36.51] |

The measured arm changed 625 same-history decisions against composition EI and 111 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 0/24 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

### AFLOW B1/B2 pairs

1036 eligible recipes and 48 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 1,001.16 | 690.97 | 2/48 |
| Measured structure | 973.11 | 616.86 | 2/48 |
| Availability-matched nominal input | 936.47 | 636.16 | 2/48 |
| Paired readout reassignment | 936.15 | 628.63 | 2/48 |
| Matched ablation | 919.30 | 537.48 | 5/48 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | +28.06 [-55.39, +148.29] | +74.12 [-99.88, +260.80] |
| Availability-matched nominal input | -36.63 [-124.21, +37.65] | +19.31 [-101.45, +145.80] |
| Paired readout reassignment | -36.95 [-129.49, +38.87] | +11.77 [-174.17, +191.03] |
| Matched ablation | -53.80 [-130.42, +18.97] | -79.38 [-257.49, +86.09] |

The measured arm changed 1293 same-history decisions against composition EI and 280 against reassignment out of 1344. The reassignment had at least five adequately perturbed steps in 32/48 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

[Numerical assessment](../studies/p5-joint-phase-thompson/assessment.json) · [Independent post-run review](../studies/p5-joint-phase-thompson/POST_RUN_REVIEW.md) · [Exact replay audit](../studies/p5-joint-phase-thompson/independent_audit.json)
