# Experiment 119: Does fitted Li₃YCl₆ phase fraction explain or predict conductivity?

- Experiment number: **119**
- Experiment key: `study:p5-gpss-li3ycl6-mechanism`
- Status: `science_complete`
- [Original report](../studies/p5-gpss-li3ycl6-mechanism/FINDINGS.md)
- Original report SHA-256: `630558c1eb52fc42581e1f4303a681c49e48daea8c10a2af02b1283506576769`


In the measured GPSS comparison, the named Li₃YCl₆ phase fraction did not improve mean held-batch conductivity prediction. In the synthetic parallel-path case, supplying the specimen's own phase fraction reduced mean error by **0.311 log₁₀(S/cm)**. Replacing that fraction with a recipe-based estimate removed the gain. The paired simulations separate a weak phase-amount effect from loss of a strong effect when structure must be forecast. [Complete results](../studies/p5-gpss-li3ycl6-mechanism/summary.json)

## Measured GPSS cohort

The GPSS paper identified a conducting Y-rich secondary chloride as a possible contributor to the conductivity of some nominal spinel samples. This analysis joined nominal formula, reported phase fraction and corrected room-temperature conductivity in the authors' same-lot table. It fixed annealing temperature at 400 °C and used yttrium-bearing compositions only. The published listing identified Li₃YCl₆ in 15 of the 28 retained lots. One other Y-bearing specimen lacked a reported batch code. The experiment held out each of the 10 batch groups in turn. [GPSS study](https://arxiv.org/html/2604.11957v1#S2.SS3) · [Pinned data](https://github.com/CederGroupHub/alab_gpss_public/blob/1be61e7751553d6725d9bd1825dabf7ced186101/data/dataset.json) · [Frozen plan](../studies/p5-gpss-li3ycl6-mechanism/PREREGISTRATION.md)

| Formation of the conductivity prediction | Mean absolute error, log₁₀(S/cm) | Batches with lower error than composition |
| --- | ---: | ---: |
| Composition alone | 0.21372 | — |
| Composition and the specimen's own fitted phase fraction | 0.23079 | 6 of 10 |
| Composition and the forecast phase fraction, own scan hidden | 0.21446 | 4 of 10 |

The phase forecast's mean absolute error was 0.12194 of fitted phase fraction. The mean fraction of the training batches gave 0.12113. Removing the single specimen that overlapped the E114 counted-start audit preserved the direction of both mean conductivity comparisons. E114 used the authors' broader spinel-family descriptor and held out composition neighborhoods within overlapping 12-lot starts. The present analysis isolates a named secondary phase and leaves entire reported batches out. [E114 counted-start audit](https://github.com/jonmui28/P5/blob/main/studies/p5-phase-informed-pima-campaign/counted-start-audit/AUDIT.md)

## Synthetic mechanism comparison

The simulations reused the measured compositions, phase fractions and holdout groups. Each of 128 draws supplied the same smooth matrix conductivity, batch offsets, and specimen noise to all three cases. Only the relationship between phase amount and effective conductivity varied. Fitted weight fraction served as a synthetic volume-fraction proxy under an equal-density assumption. The harmonic and arithmetic mixing limits represent different current paths. [Li₃YCl₆ conductivity](https://doi.org/10.1002/adma.201803075) · [Series and parallel mixing limits](https://web.mit.edu/bazant/www/papers/pdf/Ferguson_Thesis.pdf#page=44)

| Synthetic case | Mean gain with own fraction, log₁₀(S/cm) | Mean gain with forecast fraction, log₁₀(S/cm) | Draws where own fraction improved prediction |
| --- | ---: | ---: | ---: |
| Matrix alone | −0.00172 | +0.000001 | 17 of 128 |
| Series-like bottleneck | +0.00418 | −0.00182 | 66 of 128 |
| Parallel-like conducting path | +0.31062 | −0.00992 | 128 of 128 |

Positive gain means lower error than composition alone. In the parallel case, gains with the observed fraction ranged from **0.145 to 0.461** log₁₀(S/cm) at the 5th and 95th percentiles of draws. The fraction forecast was the same across all three cases because they shared the same structural records. Predictions using the forecast failed to preserve the parallel case's strong own-fraction signal.

## Interpretation

The measured archive did not pass the prediction check for this specific secondary-phase descriptor and model. The synthetic positive control shows that the analysis can detect a strong effect of phase amount when a conducting path gives that amount a large role. The measured result leaves the physical cause open. A bulk phase fraction can miss connectivity, and the measured sample is small, adaptively selected and drawn from one laboratory campaign. Batch holdouts test transfer within that campaign. The study used archived measurements and synthetically generated outcomes for the controlled comparison. It ended at the conductivity prediction check, with no optimization claim. [Verification](../studies/p5-gpss-li3ycl6-mechanism/VERIFICATION.md) · [Full mechanism evidence](../artifacts/p5-experiment-0119-p5-gpss-li3ycl6-mechanism.zip)
