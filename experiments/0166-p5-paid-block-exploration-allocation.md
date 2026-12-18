# Experiment 166: Can completed assay blocks guide the allocation of structure-aware exploration?

- Experiment number: **166**
- Experiment key: `study:p5-paid-block-exploration-allocation`
- Status: `science_complete`
- [Original report](../studies/p5-paid-block-exploration-allocation/FINDINGS.md)
- Original report SHA-256: `af07fdded0647ca18e8048d763d60d4a50af1ef57141636a2f83cc4690ee1662`

The completed-block policy did not meet the registered improvement criterion. On the fresh full AFLOW starts, it gained 144.85 meV/atom [−83.34, 430.40] at assay 40 over standard EI and 75.72 [−101.94, 320.32] over the matched adaptive property-only policy. The comparison with reassigned structure was −19.50 [−216.55, 198.08]. On the AFLOW d-block and main-group stratum, the measured policy increased terminal regret relative to the matched adaptive control by 60.39 [19.43, 117.24]. The FCC terminal paths tied in regret, and early gain over recipe EI was 0.20 [−5.88, 6.92]. Reassignment was sufficiently active on 18 of 24 starts in each AFLOW bank and on no FCC start.

The registered descriptive comparison pairs exact E165 and E166 starting sets and baseline paths. Relative to the fixed E165 schedule, the measured E166 policy lowered early mean regret by 6.80 meV/atom in full AFLOW, 62.30 in the d-block and main-group stratum, and 13.64 in FCC alloys. Those early differences occur before adaptation begins at assay 21 and concern the forced assay order. At assay 40, the adaptive policy was 28.34 meV/atom worse than the fixed policy in full AFLOW and averaged the same terminal regret in the other two banks. [Experiment 165](https://github.com/jonmui28/P5/blob/main/experiments/0165-p5-repeat-avoidance-fresh-transfer.md) · [Comparison data](../studies/p5-paid-block-exploration-allocation/independent_fixed_e165_comparison.json) · [Reproduction script](../studies/p5-paid-block-exploration-allocation/independent_e166_comparison.py)

This completes the ten-experiment series. Every independently approved campaign ran with forecasts and pilot scores treated as diagnostics. The series found large gains over ordinary composition EI in particular AFLOW replays, with incremental gains from correctly paired structure remaining unresolved against matched property-only policies. [Researcher guidance](../studies/p5-paid-block-exploration-allocation/STEERING.md)

## Campaign design

Experiment 165's frozen schedule had positive terminal point effects in the full AFLOW archive but higher early regret against its matched control, with adverse comparisons in the d-block and main-group stratum and FCC alloys. Every campaign here runs ordinary EI for assays 13–16 and its allocated diversity rule for assays 17–20. Later four-assay blocks are chosen from past confirmed incumbent gains using the same optimism rule in the measured and property-residual variants. The underlying diversity scorer is imported unchanged from Experiment 159. No pilot or forecast score can block either warmup block or the campaign. The fixed E165 paths for these identical starts are a registered descriptive comparator. Efficacy remains controlled campaign regret at assays 13–20 and 40.

All policies use the same 12 initial measured compositions, counted within the maximum of 40.
The earlier summary averages confirmed regret over assays 13–20. The terminal summary uses assay 40.
Fixed composition EI is independently audited on the registered starts. Intervals describe variation across starts within the registered calculated archives. The registered alpha adjustment covers all reported controlled gains and both endpoints across the included banks. [Registration](../studies/p5-paid-block-exploration-allocation/registration.json) · [Execution receipt](../studies/p5-paid-block-exploration-allocation/execution_receipt.json)

## Confirmed simple regret

Values are in meV/atom. Positive paired gains favor the measured-structure arm.

### AFLOW B1/B2, fresh full-roster starts

1036 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 1,030.77 | 720.28 | 1/24 |
| Measured structure | 1,036.09 | 575.43 | 1/24 |
| Availability-matched nominal input | 1,033.78 | 684.59 | 1/24 |
| Paired readout reassignment | 1,029.11 | 555.94 | 1/24 |
| Matched ablation | 1,033.16 | 651.15 | 1/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -5.31 [-33.66, +14.35] | +144.85 [-83.34, +430.40] |
| Availability-matched nominal input | -2.31 [-33.43, +16.14] | +109.15 [-146.78, +390.80] |
| Paired readout reassignment | -6.97 [-39.30, +7.35] | -19.50 [-216.55, +198.08] |
| Matched ablation | -2.93 [-15.70, +6.07] | +75.72 [-101.94, +320.32] |

The measured arm changed 282 same-history decisions against composition EI and 166 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 18/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### AFLOW, d-block and main-group pairs

221 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 326.18 | 80.39 | 2/24 |
| Measured structure | 346.84 | 83.06 | 4/24 |
| Availability-matched nominal input | 345.01 | 64.20 | 7/24 |
| Paired readout reassignment | 343.59 | 66.79 | 9/24 |
| Matched ablation | 352.09 | 22.67 | 17/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | -20.66 [-82.38, +18.97] | -2.67 [-60.79, +59.26] |
| Availability-matched nominal input | -1.83 [-20.43, +13.48] | -18.86 [-68.41, +0.00] |
| Paired readout reassignment | -3.25 [-43.55, +25.74] | -16.27 [-75.49, +46.57] |
| Matched ablation | +5.25 [-13.62, +27.27] | -60.39 [-117.24, -19.43] |

The measured arm changed 278 same-history decisions against composition EI and 169 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 18/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

### FCC alloy displacement

975 eligible recipes and 24 matched starts. [Published parent](https://github.com/jonmui28/P5/blob/main/experiments/0140-p5-sqs-observation-leverage.md)

| Policy | Early regret | Assay 40 | Exact optimum at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 71.91 | 0.00 | 24/24 |
| Measured structure | 71.71 | 0.00 | 24/24 |
| Availability-matched nominal input | 71.71 | 0.00 | 24/24 |
| Paired readout reassignment | 72.47 | 0.00 | 24/24 |
| Matched ablation | 74.48 | 0.00 | 24/24 |

| Measured structure versus | Early paired gain | Assay-40 paired gain |
| --- | ---: | ---: |
| Composition EI | +0.20 [-5.88, +6.92] | +0.00 [+0.00, +0.00] |
| Availability-matched nominal input | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Paired readout reassignment | +0.75 [+0.00, +3.77] | +0.00 [+0.00, +0.00] |
| Matched ablation | +2.77 [+0.00, +9.81] | +0.00 [+0.00, +0.00] |

The measured arm changed 224 same-history decisions against composition EI and 10 against reassignment out of 672. The reassignment had at least five adequately perturbed steps in 0/24 starts. These counts qualify structural attribution. Campaign regret supplies the efficacy comparison.

[Numerical assessment](../studies/p5-paid-block-exploration-allocation/assessment.json) · [Independent post-run review](../studies/p5-paid-block-exploration-allocation/POST_RUN_REVIEW.md) · [Exact replay audit](../studies/p5-paid-block-exploration-allocation/independent_audit.json)
