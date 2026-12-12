# Experiment 79: Do frozen six-pair indicators predict when acquired XRD helps on Zn–Sn–N?

- Experiment number: **79**
- Experiment key: `study:p5-znsnn-cohort-replication`
- Status: `science_complete`
- [Original report](../studies/p5-znsnn-cohort-replication/FINDINGS.md)
- Original report SHA-256: `e3ee12dfc9f02dcd58ca9cad4c27ee27f3da23eac8a7714166eddddc9ea22261`

Experiment 79 completed 880 replays on 22 Zn–Sn–N HTEM libraries. At 20 measurements, mean intact-minus-composition regret was +0.00203 eV and intact-minus-mean-local-shuffle regret was +0.00472 eV. The frozen information-plus-headroom model did not beat both comparators.

![Wafer-level final-regret effects and frozen predictor errors](../studies/p5-znsnn-cohort-replication/e79_results.png)

| Policy | Mean final regret (eV) |
|---|---:|
| Composition EI | 0.07441 |
| Intact XRD | 0.07644 |
| Mean of eight local maps | 0.07172 |
| Local map 1 | 0.07044 |
| Local map 2 | 0.07355 |
| Local map 3 | 0.07543 |
| Local map 4 | 0.07594 |
| Local map 5 | 0.06977 |
| Local map 6 | 0.07401 |
| Local map 7 | 0.06720 |
| Local map 8 | 0.06743 |

Intact XRD had lower wafer-mean regret against both controls on 1 of 22 wafers. Composition EI reached the recorded optimum on 61 of 88 starts, leaving zero opportunity for improvement on those starts.

Against composition EI, intact XRD was better on 5 wafers, tied on 14, and was worse on 3. Against the shuffle average the counts were 5, 8, and 9. Leaving out one wafer at a time gave ranges of -2.42 to +4.58 meV versus composition and +1.53 to +6.77 meV versus the shuffle average. The primary analysis retains all 22 wafers.

## Frozen condition predictor

| Model | Mean absolute error of the final-regret effect (eV) |
|---|---:|
| Information plus headroom | 0.10909 |
| Headroom only | 0.10518 |
| Training mean | 0.10336 |

The original E74 predictors used the first six acquired property and XRD pairs on one predetermined start per wafer. They predict intact-minus-composition final regret and have no feedback into the optimizer. The nested score uses points from that fixed initial set. [Frozen coefficients](../studies/p5-znsnn-cohort-replication/E74_FROZEN_PREDICTOR.json) · [Experiment 74](0074-p5-xrd-dataset-conditions.md) · [Wafer forecasts and errors](../studies/p5-znsnn-cohort-replication/result/evidence/frozen_predictor_evaluation.json)

On the designated starts, the mean observed effect was -1.95 meV. Mean predictions were -87.62 meV with information and headroom, -86.09 meV with headroom only, and -85.94 meV with the training mean. All three frozen forecasts overestimated the mean improvement on this cohort.

## Wafer results

Within each start the foil averages eight fixed local shuffles. The four matched starts then contribute equally to each wafer result. All 22 source-qualified 44-site wafers receive equal weight. They share a provider, and apparatus, time and sample preparation may confound associations. The archive supplies the Zn/Sn cation fractions used as candidate inputs. [Source qualification](../studies/p5-znsnn-cohort-replication/SOURCE_QUALIFICATION.md) · [Reviewed design](../studies/p5-znsnn-cohort-replication/DESIGN.md) · [Independent review](../studies/p5-znsnn-cohort-replication/POST_RUN_REVIEW.md)

| HTEM library | Intact minus composition (eV) | Intact minus mean local shuffle (eV) |
|---|---:|---:|
| 6648 | +0.00000 | -0.00328 |
| 6867 | +0.00000 | +0.00000 |
| 6975 | -0.04750 | +0.01506 |
| 7002 | -0.00050 | +0.00675 |
| 7031 | -0.05150 | -0.03831 |
| 7073 | +0.00000 | +0.00475 |
| 7077 | -0.00250 | +0.02675 |
| 7086 | +0.00000 | +0.00000 |
| 7286 | +0.00000 | -0.00013 |
| 7287 | +0.00000 | -0.01625 |
| 7321 | +0.00000 | +0.00000 |
| 7363 | +0.04200 | +0.02241 |
| 7417 | +0.00000 | +0.00000 |
| 7473 | +0.00000 | +0.00000 |
| 7622 | -0.02025 | +0.00000 |
| 7708 | +0.00000 | +0.00000 |
| 7771 | +0.02950 | +0.01378 |
| 7797 | +0.00000 | +0.00444 |
| 7857 | +0.00000 | +0.00000 |
| 7906 | +0.00000 | -0.01800 |
| 8622 | +0.09550 | +0.07163 |
| 9990 | +0.00000 | +0.01425 |

Locust job `189730` completed the retrospective replays. Best-observed simple regret after 20 property measurements is the sole BO performance endpoint. [Evidence archive](../artifacts/p5-experiment-0079-znsnn-cohort-replication.zip)
