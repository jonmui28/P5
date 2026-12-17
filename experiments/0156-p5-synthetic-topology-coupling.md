# Experiment 156: Does known reward–topology coupling make acquired structure useful to the joint GP?

- Experiment number: **156**
- Experiment key: `study:p5-synthetic-topology-coupling`
- Status: `science_complete`
- [Original report](../studies/p5-synthetic-topology-coupling/FINDINGS.md)
- Original report SHA-256: `5cef0bce424633708324ecdde0a62e391f90d9b6c95712450525db63c9cef311`

The coupled GP did not meet the registered improvement criterion on any of the six simulated landscapes. On shared map 02 it lowered early regret against the uncoupled GP by 5.05 synthetic reward units [0.11, 21.68]. That gain fell short of the 20-unit practical threshold, and the mean early regret was 0.10 units higher than standard composition EI on the same map.

The table shows the change in the coupled GP’s gain against the uncoupled GP when the topology field contributes to reward. Each entry compares the shared and null cases across the same eight starts. Positive values mean that the presence of shared structure improved the relative performance of the coupled GP.

| Matched map | Assays 13–20 | Assay 40 |
| --- | ---: | ---: |
| 01 | +2.39 | −7.24 |
| 02 | +5.56 | −5.87 |
| 03 | −7.60 | +12.89 |

The direction changed across maps and between the early and terminal windows. In these simulations, a known shared reward component was insufficient to produce a consistent campaign gain for this GP. The three independent maps limit the inference, and the public AFLOW compositions supply only the recipe geometry and starting sets. The reward and topology observations are synthetic. [Generation review](../studies/p5-synthetic-topology-coupling/GENERATION_REVIEW.md) · [Exact synthetic receipt](../studies/p5-synthetic-topology-coupling/synthetic_topology_receipt.json)

## Campaign design

Experiment 155 held the model fixed across three calculated archives whose true coupling is unknown. Here each of three independent simulated map pairs shares the 351-recipe AFLOW d-block composition grid, eight fixed 12-assay starts, one noisy binary topology map and the short-range reward field. Only the identity of the long-range reward field changes between conditions. For each map pair and each regret window the planned interaction is the measured-versus-uncoupled gain in the shared condition minus that gain in the null condition, using the same start in both. The three maps are the landscape replicates. The 20-unit practical threshold is in synthetic reward units.

All policies use the same 12 initial measured compositions, counted within the maximum of 40.
The earlier summary averages confirmed regret over assays 13–20. The terminal summary uses assay 40.
Fixed composition EI is independently audited on the registered starts. Intervals describe variation across starts on each fixed simulated map. The registered alpha adjustment covers all reported controlled gains and both endpoints across the included banks. [Registration](../studies/p5-synthetic-topology-coupling/registration.json) · [Execution receipt](../studies/p5-synthetic-topology-coupling/execution_receipt.json)

## Confirmed simple regret

Values are in synthetic reward units. Positive paired gains favor the measured-structure arm.

### Simulated map 01, null coupling

351 eligible recipes and 8 matched starts.

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 48.60 | 20.29 | 2/8 |
| Measured structure | 48.93 | 12.39 | 4/8 |
| Availability-matched nominal input | 50.37 | 16.51 | 3/8 |
| Paired readout reassignment | 46.84 | 25.08 | 1/8 |
| Matched ablation | 48.67 | 19.95 | 2/8 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -0.33 [-4.00, +2.36] | +7.89 [+0.00, +24.36] |
| Availability-matched nominal input | +1.44 [-6.01, +16.91] | +4.12 [+0.00, +19.23] |
| Paired readout reassignment | -2.08 [-6.87, +1.89] | +12.68 [+0.00, +32.93] |
| Matched ablation | -0.26 [-3.64, +2.36] | +7.56 [+0.00, +22.67] |

The measured arm changed 67 same-history decisions against composition EI and 74 against reassignment out of 224. The reassignment had at least five adequately perturbed steps in 5/8 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### Simulated map 01, shared coupling

351 eligible recipes and 8 matched starts.

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 34.39 | 0.32 | 7/8 |
| Measured structure | 33.38 | 0.00 | 8/8 |
| Availability-matched nominal input | 33.30 | 0.00 | 8/8 |
| Paired readout reassignment | 34.27 | 0.00 | 8/8 |
| Matched ablation | 35.52 | 0.32 | 7/8 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | +1.01 [-5.23, +10.78] | +0.32 [+0.00, +1.60] |
| Availability-matched nominal input | -0.08 [-5.62, +7.98] | +0.00 [+0.00, +0.00] |
| Paired readout reassignment | +0.89 [-6.52, +10.63] | +0.00 [+0.00, +0.00] |
| Matched ablation | +2.14 [-1.60, +11.30] | +0.32 [+0.00, +1.60] |

The measured arm changed 75 same-history decisions against composition EI and 94 against reassignment out of 224. The reassignment had at least five adequately perturbed steps in 7/8 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### Simulated map 02, null coupling

351 eligible recipes and 8 matched starts.

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 98.53 | 59.01 | 2/8 |
| Measured structure | 98.55 | 59.56 | 2/8 |
| Availability-matched nominal input | 97.63 | 59.01 | 2/8 |
| Paired readout reassignment | 95.40 | 59.01 | 2/8 |
| Matched ablation | 98.04 | 59.01 | 2/8 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -0.02 [-2.36, +2.46] | -0.56 [-2.78, +0.00] |
| Availability-matched nominal input | -0.93 [-8.48, +7.98] | -0.56 [-2.78, +0.00] |
| Paired readout reassignment | -3.16 [-13.86, +0.00] | -0.56 [-2.78, +0.00] |
| Matched ablation | -0.51 [-2.56, +0.00] | -0.56 [-2.78, +0.00] |

The measured arm changed 62 same-history decisions against composition EI and 78 against reassignment out of 224. The reassignment had at least five adequately perturbed steps in 5/8 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### Simulated map 02, shared coupling

351 eligible recipes and 8 matched starts.

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 103.46 | 52.16 | 1/8 |
| Measured structure | 103.56 | 52.16 | 1/8 |
| Availability-matched nominal input | 107.93 | 50.63 | 1/8 |
| Paired readout reassignment | 105.46 | 34.33 | 3/8 |
| Matched ablation | 108.61 | 45.74 | 2/8 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -0.10 [-24.05, +21.31] | +0.00 [+0.00, +0.00] |
| Availability-matched nominal input | +4.37 [-6.94, +22.13] | -1.53 [-4.59, +0.00] |
| Paired readout reassignment | +1.90 [-23.93, +21.68] | -17.84 [-50.43, +0.00] |
| Matched ablation | +5.05 [+0.11, +21.68] | -6.42 [-29.06, +0.00] |

The measured arm changed 64 same-history decisions against composition EI and 102 against reassignment out of 224. The reassignment had at least five adequately perturbed steps in 8/8 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### Simulated map 03, null coupling

351 eligible recipes and 8 matched starts.

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 115.22 | 50.20 | 3/8 |
| Measured structure | 110.60 | 50.20 | 3/8 |
| Availability-matched nominal input | 112.68 | 61.45 | 2/8 |
| Paired readout reassignment | 115.34 | 53.27 | 3/8 |
| Matched ablation | 115.22 | 42.89 | 3/8 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | +4.62 [+0.00, +14.55] | +0.00 [+0.00, +0.00] |
| Availability-matched nominal input | +2.07 [-10.89, +14.46] | +11.25 [+0.00, +39.01] |
| Paired readout reassignment | +4.74 [+0.00, +14.64] | +3.07 [-14.98, +35.31] |
| Matched ablation | +4.62 [+0.00, +14.55] | -7.31 [-36.56, +0.00] |

The measured arm changed 78 same-history decisions against composition EI and 106 against reassignment out of 224. The reassignment had at least five adequately perturbed steps in 8/8 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### Simulated map 03, shared coupling

351 eligible recipes and 8 matched starts.

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 83.69 | 63.34 | 0/8 |
| Measured structure | 87.21 | 54.87 | 0/8 |
| Availability-matched nominal input | 74.49 | 60.87 | 0/8 |
| Paired readout reassignment | 84.93 | 54.45 | 0/8 |
| Matched ablation | 84.23 | 60.45 | 0/8 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -3.52 [-14.18, +0.98] | +8.47 [-2.10, +29.99] |
| Availability-matched nominal input | -12.72 [-41.16, +0.00] | +6.00 [+0.00, +29.99] |
| Paired readout reassignment | -2.28 [-17.03, +4.63] | -0.42 [-2.10, +0.00] |
| Matched ablation | -2.98 [-11.79, +0.98] | +5.58 [-2.10, +29.99] |

The measured arm changed 80 same-history decisions against composition EI and 91 against reassignment out of 224. The reassignment had at least five adequately perturbed steps in 7/8 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

[Numerical assessment](../studies/p5-synthetic-topology-coupling/assessment.json) · [Independent post-run review](../studies/p5-synthetic-topology-coupling/POST_RUN_REVIEW.md) · [Exact replay audit](../studies/p5-synthetic-topology-coupling/independent_audit.json)
