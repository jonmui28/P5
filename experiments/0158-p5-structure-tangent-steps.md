# Experiment 158: Can measured lattice direction guide composition steps around a promising recipe?

- Experiment number: **158**
- Experiment key: `study:p5-structure-tangent-steps`
- Status: `science_complete`
- [Original report](../studies/p5-structure-tangent-steps/FINDINGS.md)
- Original report SHA-256: `7753256b33c2a6a853680ef6fe79de1a0cb99e64fe104cffdce3171879cad2bb`

Keeping the next composition step locally flatter in measured structure did not establish a practical gain. Confirmed regret over assays 13–20 increased by 3.02 meV/atom versus the matched residual-based rule in oxynitrides and by 15.97 meV/atom in AFLOW. At assay 40 the corresponding gains were −1.83 and +2.05 meV/atom. Adjusted intervals included zero at both horizons in both archives. Global recipe EI left 57.04 meV/atom of average early regret and 26.50 at assay 40 in the oxynitrides, so a 20 meV/atom gain remained possible at both endpoints.

The measured readout was reassigned with adequate activity on 16 of 24 oxynitride starts and 29 of 48 AFLOW starts under the registered check. The comparison evaluates a structural stability preference. Experiment 159 asks whether using paid structure to seek diversity instead changes the result, with matched property-only exploration and an additional calculated carbide source. [Researcher guidance](../studies/p5-structure-tangent-steps/STEERING.md)

## Campaign design

Experiment 157 used a binary state to choose the paid anchor. This design keeps the anchor and the property GP fixed and uses a paid local structural slope to screen the direction of a step. On nine fixed assays it chooses using ordinary composition EI among the flatter half of twelve shortlisted public substitutions. The matched property-only method uses exactly the same rule with leave-one-out paid property residuals. A weak or absent forecast never blocks the campaign. The study includes a recertified public oxynitride source previously used in Experiment 139, where the intervention was a lattice-mismatch reward penalty.

All policies use the same 12 initial measured compositions, counted within the maximum of 40.
The earlier summary averages confirmed regret over assays 13–20. The terminal summary uses assay 40.
Fixed composition EI is independently audited on the registered starts. Intervals describe variation across starts within the registered calculated archives. The registered alpha adjustment covers all reported controlled gains and both endpoints across the included banks. [Registration](../studies/p5-structure-tangent-steps/registration.json) · [Execution receipt](../studies/p5-structure-tangent-steps/execution_receipt.json)

## Confirmed simple regret

Values are in meV/atom. Positive paired gains favor the measured-structure arm.

### Cubic oxynitride alloys

1378 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0139-p5-oxynitride-strain-observation.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 57.04 | 26.50 | 7/24 |
| Measured structure | 60.15 | 27.67 | 5/24 |
| Availability-matched nominal input | 57.67 | 27.00 | 7/24 |
| Paired readout reassignment | 54.85 | 29.50 | 5/24 |
| Matched ablation | 57.12 | 25.83 | 7/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -3.10 [-11.36, +1.06] | -1.17 [-6.50, +6.63] |
| Availability-matched nominal input | -2.48 [-9.37, +3.90] | -0.67 [-6.83, +7.17] |
| Paired readout reassignment | -5.29 [-14.64, +2.44] | +1.83 [-5.50, +11.00] |
| Matched ablation | -3.02 [-12.03, +3.21] | -1.83 [-10.83, +7.17] |

The measured arm changed 111 same-history decisions against composition EI and 119 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 16/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### AFLOW B1/B2 pairs

1036 eligible recipes and 48 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 1,001.16 | 690.97 | 2/48 |
| Measured structure | 1,024.05 | 697.48 | 2/48 |
| Availability-matched nominal input | 1,016.26 | 703.39 | 2/48 |
| Paired readout reassignment | 987.68 | 652.00 | 2/48 |
| Matched ablation | 1,008.08 | 699.53 | 2/48 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -22.88 [-56.48, +3.10] | -6.51 [-117.96, +89.60] |
| Availability-matched nominal input | -7.78 [-42.31, +18.01] | +5.92 [-115.91, +120.90] |
| Paired readout reassignment | -36.37 [-98.83, +4.08] | -45.48 [-151.23, +53.24] |
| Matched ablation | -15.97 [-41.89, +4.94] | +2.05 [-95.37, +92.82] |

The measured arm changed 229 same-history decisions against composition EI and 234 against reassignment out of 1344. The reassignment had at least five adequately perturbed steps in 29/48 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

[Numerical assessment](../studies/p5-structure-tangent-steps/assessment.json) · [Independent post-run review](../studies/p5-structure-tangent-steps/POST_RUN_REVIEW.md) · [Exact replay audit](../studies/p5-structure-tangent-steps/independent_audit.json)
