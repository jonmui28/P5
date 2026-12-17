# Experiment 151: Can measured geometry identify the elemental substitutions that matter for optimization?

- Experiment number: **151**
- Experiment key: `study:p5-geometry-chemistry-metric`
- Status: `science_complete`
- [Original report](../studies/p5-geometry-chemistry-metric/FINDINGS.md)
- Original report SHA-256: `fbf341122c722827c861768c6ecdbc526d76cc6ccfbee4ab80083f8bfd1647e8`

Paid continuous geometry may identify directions of elemental substitution along which the reward model should distinguish compositions.

E149 changed the scalar local length scale using the spatial volume gradient. E151 learns anisotropic element weights using paid geometry while preserving the global squared-distance scale and the widths of both frozen kernels. Its matched capacity control learns the same chemistry metric directly from paid rewards.

All policies use the same 12 initial measured compositions, counted within the maximum of 40.
The earlier summary averages confirmed regret over assays 13–20. The terminal summary uses assay 40.
The fixed policy replays agree with all corresponding archived composition-only histories. The two Li rosters come from one source family. Pairwise intervals describe variation across starts within these previously studied archives. The registered alpha adjustment covers all reported controlled gains and both endpoints across the included banks. [Registration](../studies/p5-geometry-chemistry-metric/registration.json) · [Execution receipt](../studies/p5-geometry-chemistry-metric/execution_receipt.json)

On AFLOW, the geometry-derived metric gained 82.70 meV/atom at assay 40 versus frozen composition EI, with adjusted limits of −19.88 to 214.75. The same-capacity metric learned from paid rewards had a stronger terminal point estimate than the geometry-derived metric, differing by 84.73 meV/atom. Active reassignment passed on all 48 AFLOW starts, but the measured-versus-reassigned contrast remained uncertain. This comparison supports further study of the metric family and leaves incremental value from geometry open.

On Li64, the geometry metric improved early regret by 7.29 meV/atom [0.73, 23.32] relative to the matched property-only metric. The Li64 terminal point gain versus composition EI was 13.46 meV/atom and the Li27 difference was −5.44. No roster satisfied the prespecified practical comparisons. The next experiment changes the exploration rule to coherent posterior sampling of both possible phase assignments and attained reward.

## Confirmed simple regret

Values are in meV/atom. Positive paired gains favor the measured-structure arm.

### Li 64-ion pairs

281 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0142-p5-phase-attribution.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 135.30 | 47.04 | 17/24 |
| Measured structure | 125.46 | 33.59 | 19/24 |
| Availability-matched nominal input | 130.43 | 29.47 | 17/24 |
| Paired readout reassignment | 128.59 | 28.24 | 19/24 |
| Matched ablation | 132.75 | 45.04 | 15/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | +9.84 [-1.04, +32.23] | +13.46 [+0.00, +47.04] |
| Availability-matched nominal input | +4.97 [-10.84, +29.35] | -4.12 [-36.72, +26.95] |
| Paired readout reassignment | +3.13 [-5.81, +20.59] | -5.35 [-33.59, +5.47] |
| Matched ablation | +7.29 [+0.73, +23.32] | +11.45 [-17.10, +47.44] |

The measured arm changed 322 same-history decisions against composition EI and 196 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 20/24 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

### Li 27-ion pairs

968 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0144-p5-alloy-phase-replication.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 155.08 | 0.00 | 24/24 |
| Measured structure | 158.38 | 5.44 | 22/24 |
| Availability-matched nominal input | 151.96 | 7.97 | 22/24 |
| Paired readout reassignment | 162.78 | 4.72 | 23/24 |
| Matched ablation | 156.87 | 0.00 | 24/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -3.30 [-10.74, +3.43] | -5.44 [-19.61, +0.00] |
| Availability-matched nominal input | -6.42 [-22.10, +14.03] | +2.53 [-17.06, +26.86] |
| Paired readout reassignment | +4.40 [-11.45, +22.79] | -0.71 [-18.44, +20.51] |
| Matched ablation | -1.51 [-21.28, +14.82] | -5.44 [-19.61, +0.00] |

The measured arm changed 300 same-history decisions against composition EI and 179 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 21/24 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

### AFLOW B1/B2 pairs

1036 eligible recipes and 48 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 1,001.16 | 690.97 | 2/48 |
| Measured structure | 968.97 | 608.28 | 2/48 |
| Availability-matched nominal input | 1,017.02 | 702.14 | 5/48 |
| Paired readout reassignment | 1,000.12 | 636.06 | 3/48 |
| Matched ablation | 963.05 | 523.55 | 3/48 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | +32.19 [-24.96, +142.34] | +82.70 [-19.88, +214.75] |
| Availability-matched nominal input | +48.05 [-9.51, +158.23] | +93.87 [-93.99, +306.17] |
| Paired readout reassignment | +31.15 [-26.51, +135.74] | +27.78 [-104.69, +161.69] |
| Matched ablation | -5.92 [-83.38, +94.31] | -84.73 [-241.74, +37.27] |

The measured arm changed 717 same-history decisions against composition EI and 764 against reassignment out of 1344. The reassignment had at least five adequately perturbed steps in 48/48 starts. These counts qualify phase-specific attribution. Campaign regret supplies the efficacy comparison.

[Numerical assessment](../studies/p5-geometry-chemistry-metric/assessment.json) · [Independent post-run review](../studies/p5-geometry-chemistry-metric/POST_RUN_REVIEW.md) · [Exact replay audit](../studies/p5-geometry-chemistry-metric/independent_audit.json)
