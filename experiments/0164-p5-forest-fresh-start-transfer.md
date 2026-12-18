# Experiment 164: Does the structure-supervised forest gain survive fresh AFLOW starts and other archives?

- Experiment number: **164**
- Experiment key: `study:p5-forest-fresh-start-transfer`
- Status: `science_complete`
- [Original report](../studies/p5-forest-fresh-start-transfer/FINDINGS.md)
- Original report SHA-256: `619bee07e24167b1097eaeec09219ff014a574467606c5f965ec8929c72bfce5`

The large terminal advantage over standard EI on AFLOW remained positive on the 24 fresh starts, at +226.08 meV/atom [−31.31, 467.04]. Against the same-capacity property-only forest it was −14.75 [−281.74, 322.13], and against reassigned structure it was −30.82 [−239.52, 187.60]. The early point gain against standard EI was −30.53. This full-roster comparison checks stability to new starting panels within the same archive.

On the separate MAX carbide and oxynitride archives, the measured forest's terminal gains over the matched property-only forest were −1.74 and −3.67 meV/atom, respectively. Reassignment passed the activity check on all 24 starts in each of the three archives. No archive met the registered efficacy criterion. The results support further scrutiny of the property-only forest's AFLOW performance and leave the incremental value of structural split supervision unresolved. Experiment 165 checks the separate direct AFLOW improvement from Experiment 159's diversity policy. [Researcher guidance](../studies/p5-forest-fresh-start-transfer/STEERING.md)

## Campaign design

Experiment 162 produced a strong terminal AFLOW advantage over standard EI, uncertain against the matched forest, and increased FCC regret. The forest, random seed, capacity, and controls are exact repeats. All 24 AFLOW starting memberships are fresh on the same original 1,036-recipe public bank and are selected from nominal inputs only. MAX and Castelli supply two separate calculated lineages and their archived original starts as first tests of this forest. They have early headroom under their prior composition benchmarks. The campaign proceeds irrespective of all pilot forecast scores.

All policies use the same 12 initial measured compositions, counted within the maximum of 40.
The earlier summary averages confirmed regret over assays 13–20. The terminal summary uses assay 40.
Fixed composition EI is independently audited on the registered starts. Intervals describe variation across starts within the registered calculated archives. The registered alpha adjustment covers all reported controlled gains and both endpoints across the included banks. [Registration](../studies/p5-forest-fresh-start-transfer/registration.json) · [Execution receipt](../studies/p5-forest-fresh-start-transfer/execution_receipt.json)

## Confirmed simple regret

Values are in meV/atom. Positive paired gains favor the measured-structure arm.

### AFLOW B1/B2, fresh full-roster starts

1036 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 1,030.77 | 720.28 | 1/24 |
| Measured structure | 1,061.30 | 494.20 | 2/24 |
| Availability-matched nominal input | 1,036.60 | 513.10 | 2/24 |
| Paired readout reassignment | 979.76 | 463.38 | 2/24 |
| Matched ablation | 1,057.15 | 479.45 | 3/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -30.53 [-197.78, +120.34] | +226.08 [-31.31, +467.04] |
| Availability-matched nominal input | -24.70 [-150.82, +106.77] | +18.90 [-155.68, +196.53] |
| Paired readout reassignment | -81.53 [-270.86, +61.55] | -30.82 [-239.52, +187.60] |
| Matched ablation | -4.15 [-139.51, +130.20] | -14.75 [-281.74, +322.13] |

The measured arm changed 656 same-history decisions against composition EI and 432 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 24/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### Layered MAX carbides

1298 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0138-p5-max-donor-transfer.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 90.48 | 17.37 | 17/24 |
| Measured structure | 122.17 | 9.57 | 18/24 |
| Availability-matched nominal input | 141.59 | 5.20 | 22/24 |
| Paired readout reassignment | 129.89 | 14.09 | 19/24 |
| Matched ablation | 128.43 | 7.83 | 20/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -31.70 [-108.33, +34.02] | +7.80 [-18.35, +39.17] |
| Availability-matched nominal input | +19.42 [-3.90, +62.66] | -4.37 [-18.01, +3.87] |
| Paired readout reassignment | +7.71 [-31.30, +54.53] | +4.52 [-16.37, +34.36] |
| Matched ablation | +6.25 [-47.96, +56.69] | -1.74 [-22.09, +16.95] |

The measured arm changed 564 same-history decisions against composition EI and 347 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 24/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### Cubic oxynitride alloys

1378 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0139-p5-oxynitride-strain-observation.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 57.04 | 26.50 | 7/24 |
| Measured structure | 56.12 | 17.50 | 11/24 |
| Availability-matched nominal input | 52.33 | 16.17 | 11/24 |
| Paired readout reassignment | 51.44 | 17.50 | 11/24 |
| Matched ablation | 54.33 | 13.83 | 12/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | +0.92 [-19.54, +17.96] | +9.00 [-0.86, +20.67] |
| Availability-matched nominal input | -3.79 [-14.04, +5.09] | -1.33 [-10.50, +6.83] |
| Paired readout reassignment | -4.69 [-14.09, +3.40] | +0.00 [-9.50, +9.00] |
| Matched ablation | -1.79 [-12.04, +7.99] | -3.67 [-14.19, +5.00] |

The measured arm changed 610 same-history decisions against composition EI and 315 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 24/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

[Numerical assessment](../studies/p5-forest-fresh-start-transfer/assessment.json) · [Independent post-run review](../studies/p5-forest-fresh-start-transfer/POST_RUN_REVIEW.md) · [Exact replay audit](../studies/p5-forest-fresh-start-transfer/independent_audit.json)
