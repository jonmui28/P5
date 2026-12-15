# What the archived E117 replays say about structural information

E117's decoded structural signal tracked nearby property residuals in the high-relevance, high-transfer condition. With the first 12 observations, the fitted model showed little forecast gain across held-out composition neighborhoods. On the holdout, the frozen rule selected structure on 11 terminal losses and two wins across conditions. [Experiment 117](https://github.com/jonmui28/P5/blob/main/experiments/0117-p5-synthetic-structure-conditions.md) · [Registered analysis](https://github.com/jonmui28/P5/blob/main/studies/p5-synthetic-structure-conditions/ANALYSIS_PLAN.md)

## Readout and cross-recipe transfer

The published per-family residual correlations averaged +0.320 at the same recipe and −0.0003 at one hop when relevance was high and transfer was low. With both factors high, the corresponding correlations were +0.227 and +0.209. The archived noisy codes show how the initial sampling design changed the distance over which the model had to predict. [Generator notes](https://github.com/jonmui28/P5/blob/main/studies/p5-synthetic-structure-conditions/GENERATOR_NOTES.md)

| Relevance / transfer | Agreement within counted close pairs | Agreement with nearest remaining training recipe | Phase Brier gain | Property contrast MAE gain with own scan | Property contrast MAE gain with scan hidden |
| --- | ---: | ---: | ---: | ---: | ---: |
| Absent / low | 51.56% | 48.44% | −0.000748 | −0.00164 | −0.00020 |
| Absent / high | 65.89% | 55.21% | +0.000416 | −0.01269 | −0.00002 |
| High / low | 51.04% | 47.40% | −0.001157 | +0.01265 | +0.00009 |
| High / high | 67.19% | 53.52% | +0.000085 | −0.00198 | −0.00017 |

Positive gains are improvements over the published comparator. Property errors are in family target standard deviations. Median Hellinger distance was 0.047 within each withheld pair and 0.326 from a withheld specimen to the nearest of the ten remaining training recipes. In high/high, whole-bank one-hop agreement was 65.34%. Agreement over all distinct recipe pairs within families was 53.53%. On the wider validation distances, nearest-training agreement was 53.52% and agreement expected from the smoothed training-label frequency was 50.90%. Nearest-neighbor agreement is an archive diagnostic. The actual model's phase Brier gain was close to zero.

In high-relevance, low-transfer families, the own-scan gain averaged +0.02548 across 188 initial pairs whose observed phase codes differed and +0.00034 across 196 pairs that shared a code. The scan-hidden gain averaged +0.00009 over all their pairs. These descriptive slices depend on the observed pair codes. E114 also found an own-scan property prediction gain that disappeared when structure had to be forecast from recipe. The two experiments use different structural representations and target settings. [Experiment 114 counted-start audit](https://github.com/jonmui28/P5/blob/main/studies/p5-phase-informed-pima-campaign/counted-start-audit/AUDIT.md)

## What the frozen rule selected

The rule used structure when the first 12 observations included both decoded classes and the held-pair scan-hidden property-contrast gain was positive. In the 32 held-out families, it activated in 57 of 128 family-by-condition cases. Among activations the structure-aware trajectory won, lost or tied versus composition on **16 / 16 / 25** cases over observations 13–20 and **2 / 11 / 44** at observation 40. In the high/high condition, the rule activated on 11 of 32 families. At 40 those 11 produced zero wins, one loss and ten ties. The two terminal wins with structure fell among the 21 families where the rule selected composition. Equal-condition mean gains over always using composition reproduce **−0.00359 early and −0.01553 at 40**. Ties use an absolute tolerance of 10⁻¹² target SD. The published paired intervals and the registered practical threshold remain the basis for inferential claims.

Across all 64 high/high families, composition EI reached the archive optimum in 51 by observation 40. Among those 51, mean gain with structure was −0.05037 target SD, with six losses and 45 ties. Among the 13 families where composition EI missed the optimum, mean gain was +0.03904, with three wins, one loss and nine ties. This descriptive split uses the outcome at observation 40. Its membership was unavailable to the early rule.

## Verification

The audit checked SHA-256 for 16 result shards and the evaluator tape, matched the registered 496-site geometry hash and family starts, and recomputed all 1,024 regret curves from the archived target arrays and selected indices. It checked rule activations against archived starting codes and diagnostic scores. The residual correlations come from archived per-family manifests. Agreement and rule counts were derived directly from the saved tapes and paths. This is a descriptive reanalysis of the registered synthetic families. It leaves open whether a different 12-site geometry or estimator could recover the signal. [E117 evidence and report](https://github.com/jonmui28/P5/blob/main/studies/p5-synthetic-structure-conditions/FINDINGS.md)
