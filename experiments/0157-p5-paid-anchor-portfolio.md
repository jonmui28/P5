# Experiment 157: Can structural diversity across paid search anchors improve composition optimization?

- Experiment number: **157**
- Experiment key: `study:p5-paid-anchor-portfolio`
- Status: `science_complete`
- [Original report](../studies/p5-paid-anchor-portfolio/FINDINGS.md)
- Original report SHA-256: `c1dfa43bbf0c57d1bc1db02018a71f0f9336fe7dff8dce2d1aecd6f2c12265f8`

The fixed portfolio did not meet the registered regret criterion on any archive. On AFLOW it gained 16.85 meV/atom [−22.10, 65.97] against global composition EI across assays 13–20 and 8.70 [−14.46, 45.12] against the identical local schedule using property-residual anchors. At assay 40 the gains against those comparators were 0.91 and −0.25. The Se and Li64 point gains against the matched residual portfolio at assay 40 were 4.26 and 10.04 meV/atom, each with a zero lower bound and below the 20 meV/atom practical target.

All 768 scheduled measured-policy slots had a usable paid anchor. The independent audit found reassignment changed 31 of 192 local choices in Se, 53 of 384 in AFLOW, and 85 of 192 in Li64 on the same histories. The standard per-start activity requirement was unmet in all three archives. The next experiment will use the magnitude and direction of a continuous structural readout within a local composition step, with a matched property-only intervention and an additional public source. [Researcher guidance](../studies/p5-paid-anchor-portfolio/STEERING.md)

## Campaign design

On eight fixed assays the frozen composition EI seeks among the 24 nearest unmeasured recipes to a paid anchor. The remaining assays use unchanged global composition EI. Local slots alternate between the group containing the highest-reward readable paid recipe and its opposite group, each represented by its highest-reward paid recipe. Group membership comes from paid structural state or the corresponding nominal and reassignment controls. The matched property-only portfolio uses the same paid availability and splits those recipes at the median rank of leave-one-out residuals from a fixed equal-weight blend of the two composition kernels. No candidate structural state is predicted or used. One paid example suffices to represent a group, and an absent requested group uses global EI for that slot. Neither forecasts nor initial scores can veto a campaign. E134 through E136 changed the choice within matched neighborhoods of one incumbent, whereas the portfolio changes which paid anchor's neighborhood receives a scheduled assay. E148 changed scoring through future structural information and E150 changed blending through forecast feedback.

All policies use the same 12 initial measured compositions, counted within the maximum of 40.
The earlier summary averages confirmed regret over assays 13–20. The terminal summary uses assay 40.
Fixed composition EI is independently audited on the registered starts. Intervals describe variation across starts within the registered calculated archives. The registered alpha adjustment covers all reported controlled gains and both endpoints across the included banks. [Registration](../studies/p5-paid-anchor-portfolio/registration.json) · [Execution receipt](../studies/p5-paid-anchor-portfolio/execution_receipt.json)

## Confirmed simple regret

Values are in meV/atom. Positive paired gains favor the measured-structure arm.

### Mixed selenium oxides

3526 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0136-p5-mixed-se-topology-local.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 146.32 | 109.72 | 0/24 |
| Measured structure | 145.22 | 107.88 | 0/24 |
| Availability-matched nominal input | 144.43 | 107.67 | 0/24 |
| Paired readout reassignment | 146.50 | 107.88 | 0/24 |
| Matched ablation | 146.64 | 112.14 | 0/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | +1.10 [-1.23, +6.93] | +1.84 [-1.35, +10.53] |
| Availability-matched nominal input | -0.79 [-4.93, +1.90] | -0.21 [-17.80, +18.44] |
| Paired readout reassignment | +1.27 [-0.50, +7.10] | +0.00 [-1.35, +1.35] |
| Matched ablation | +1.41 [-3.50, +8.12] | +4.26 [+0.00, +19.61] |

The measured arm changed 85 same-history decisions against composition EI and 31 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 0/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### AFLOW B1/B2 pairs

1036 eligible recipes and 48 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 1,001.16 | 690.97 | 2/48 |
| Measured structure | 984.31 | 690.06 | 2/48 |
| Availability-matched nominal input | 966.72 | 641.71 | 2/48 |
| Paired readout reassignment | 985.25 | 661.83 | 2/48 |
| Matched ablation | 993.01 | 689.81 | 2/48 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | +16.85 [-22.10, +65.97] | +0.91 [-147.22, +158.96] |
| Availability-matched nominal input | -17.59 [-105.52, +12.69] | -48.35 [-184.66, +29.87] |
| Paired readout reassignment | +0.94 [-6.65, +9.33] | -28.23 [-128.86, +20.70] |
| Matched ablation | +8.70 [-14.46, +45.12] | -0.25 [-136.71, +125.03] |

The measured arm changed 255 same-history decisions against composition EI and 53 against reassignment out of 1344. The reassignment had at least five adequately perturbed steps in 0/48 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### Li 64-ion pairs

281 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0142-p5-phase-attribution.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 135.30 | 47.04 | 17/24 |
| Measured structure | 135.88 | 44.24 | 14/24 |
| Availability-matched nominal input | 136.48 | 54.75 | 10/24 |
| Paired readout reassignment | 135.76 | 46.18 | 13/24 |
| Matched ablation | 138.30 | 54.29 | 11/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -0.59 [-12.87, +10.06] | +2.80 [-10.26, +26.85] |
| Availability-matched nominal input | +0.59 [-6.40, +10.52] | +10.50 [+0.00, +29.93] |
| Paired readout reassignment | -0.12 [-12.55, +10.63] | +1.94 [-12.96, +19.05] |
| Matched ablation | +2.41 [-0.02, +10.87] | +10.04 [+0.00, +32.78] |

The measured arm changed 139 same-history decisions against composition EI and 85 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 0/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

[Numerical assessment](../studies/p5-paid-anchor-portfolio/assessment.json) · [Independent post-run review](../studies/p5-paid-anchor-portfolio/POST_RUN_REVIEW.md) · [Exact replay audit](../studies/p5-paid-anchor-portfolio/independent_audit.json)
