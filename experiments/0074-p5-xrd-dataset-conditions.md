# Experiment 74: Can six initial measurements predict when acquired XRD helps?

- Experiment number: **74**
- Experiment key: `study:p5-xrd-dataset-conditions`
- Status: `science_complete`
- [Original report](../studies/p5-xrd-dataset-conditions/FINDINGS.md)
- Original report SHA-256: `a196842422d20e7f2656dbbe772e5da6591aa19c3bf13c80388c0dfed5db4e6f`

Experiment 74 tested two early XRD diagnostics on archived results from 31 HTEM wafers. Training on 18 wafers from 2010 and evaluating on 13 from 2012, adding the XRD information score lowered mean absolute error versus headroom alone for 0 of the two terminal comparisons and versus the training mean for 0 of two. Composition-only EI had zero terminal regret on 14 of the 31 designated starts.

This retrospective analysis used independently audited, complete 20-measurement optimization replays. One designated start per wafer supplied the early diagnostics and terminal outcomes. The seven other starts per wafer describe within-wafer variation. Both calendar groups share a provider and chemistry. No new optimization replay or material measurement was started.

[Prespecified analysis](../studies/p5-xrd-dataset-conditions/AUDIT_PLAN.md) · [Independent review](../studies/p5-xrd-dataset-conditions/POST_RUN_REVIEW.md) · [All wafer rows and diagnostics](../studies/p5-xrd-dataset-conditions/result/conditions_results.json)

![Forward predictions, observed effects, and estimation errors](../studies/p5-xrd-dataset-conditions/e74_results.png)

## Transfer from 2010 to 2012

The information score is the change in held-out property predictive log density from adding acquired XRD. The headroom score is the composition GP’s estimated improvement opportunity across the unmeasured pool. Both use the same six initial measured pairs. The ridge regressions use a fixed penalty and fit their standardization on the training wafers. The constant predicts the mean training effect.

| Terminal comparison | Predictor | Mean absolute error (eV) | Mean squared error (eV²) |
|---|---|---:|---:|
| Intact XRD vs. composition EI | Training mean | 0.1003 | 0.01101 |
| Intact XRD vs. composition EI | Headroom only | 0.1016 | 0.01134 |
| Intact XRD vs. composition EI | Information + headroom | 0.1024 | 0.01153 |
| Intact XRD vs. shuffled XRD | Training mean | 0.0982 | 0.01124 |
| Intact XRD vs. shuffled XRD | Headroom only | 0.0985 | 0.01133 |
| Intact XRD vs. shuffled XRD | Information + headroom | 0.0996 | 0.01144 |

The two responses are intact XRD minus composition EI and intact XRD minus locally shuffled XRD terminal regret. A negative response favors intact XRD. The archive includes every held-era prediction and the reverse-era sensitivity. These public historical outcomes support a retrospective test. Fresh independent campaigns would be needed to validate a deployment rule.

## Opportunity at measurement 20

The greatest possible terminal improvement over composition-only EI equals that policy’s remaining regret. This follows because regret cannot go below zero. The bound uses the known archive optimum and is available for evaluation after replay. The early six-measurement headroom estimate is a model-based pool opportunity score.

| Replay group | Cases | Baseline at the recorded optimum | Baseline regret above 0.05 eV | Mean maximum possible gain (eV) |
|---|---:|---:|---:|---:|
| HTEM E72 designated starts | 31 | 14 | 14 | 0.2579 |
| HTEM E72 all eight starts per wafer | 248 | 125 | 101 | 0.2204 |
| E71 6701 | 16 | 11 | 5 | 0.3272 |
| E71 7269 | 16 | 15 | 1 | 0.0110 |
| E73 KIT_106 | 32 | 32 | 0 | 0.0000 |

The extra starts overlap within each library. The E71 and E73 rows illustrate baseline ceilings on other libraries. They had no compatible archived initial-six scores for the transfer test.

## How stable were the early scores?

For 15 of 31 wafers, omitting at least one of the six saved predictive comparisons changed whether the mean information score was positive. The folds overlap, so this describes score sensitivity. The headroom score’s saved Monte Carlo error measures numerical integration uncertainty. The archive also records the initial points’ coverage in composition space.

A terminal gain needs both sufficient room left by the baseline and structural observations that inform choices among the remaining candidates. This analysis tests specific early proxies under one fixed model and budget. It does not establish a sufficient condition or identify a physical mechanism.

[Experiment 71](0071-p5-htem-xrd-bridge.md) · [Experiment 72](0072-p5-fresh-wafer.md) · [Experiment 73](0073-p5-kit-xrd-representation.md)
