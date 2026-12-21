# Experiment 202: Does paid AFLOW volume help select composition interactions for optimization?

- Experiment number: **202**
- Experiment key: `study:p5-aflow-paid-volume-interaction-selection`
- Status: `science_complete`
- [Original report](../studies/p5-aflow-paid-volume-interaction-selection/FINDINGS.md)
- Original report SHA-256: `a09320bc5b12bafc0160ed3eee1d72bf7d4fa9be702fbdf8ada9ea073515ce13`


The paid-volume interaction selector did not improve optimization on the previously used AFLOW archive. At evaluation 40, mean regret was 926.62 meV/atom with intact volumes, 872.43 with matched reward-only selection, 672.09 with ordinary composition expected improvement, and 420.08 with the property-only forest. The matched reward-only interval still allows a 20 meV/atom incremental improvement from volume, while the overall claim across all three composition-only controls was excluded.

## What changed

After each selected composition, the structural policy received the signed log ratio of the relaxed B2 and B1 volumes. It used that readout to help select two interactions among four nominal recipe descriptors. Paid formation enthalpies determined the coefficients of the reward model, and the residual Gaussian process scored the next unmeasured composition. The matched reward-only policy selected the same number of terms from paid properties alone. The shuffled-volume policy reassigned only volumes already paid for on its own path.

All five policies reused the same 48 E197 panels with 12 counted starting recipes and 40 total recipe evaluations. AFLOW supplied 1,036 eligible compositions and both calculated relaxations for each. Locust job 194265 completed one replay block. The independent audit checked every paid record, regret curve and same-history reassignment against the sealed source data. A separate preflight reproduced all 1,344 previously published ordinary-EI choices.

## Development headroom

| Control | Mean regret at counts 13–20 | Mean regret at count 40 |
| --- | ---: | ---: |
| forest | 941.12 | 433.96 |
| ordinary | 1001.16 | 690.97 |
| reward_only | 1028.09 | 885.64 |

All regrets and gains use meV/atom.

## Matched efficacy panels

Positive gain favors the interaction selector with correctly paired paid volumes. Intervals use 30,000 paired panel resamples with the registered Bonferroni percentile bounds.

| Endpoint | Comparator | Mean gain | Adjusted interval | Wins / ties / losses |
| --- | --- | ---: | ---: | ---: |
| early | ordinary | -34.38 | [-85.83, +8.02] | 3 / 32 / 13 |
| early | reward_only | -5.98 | [-43.47, +27.30] | 3 / 41 / 4 |
| early | forest | -98.99 | [-179.28, -35.45] | 2 / 25 / 21 |
| early | reassigned | -1.00 | [-13.38, +12.55] | 3 / 40 / 5 |
| terminal | ordinary | -254.53 | [-420.87, -109.05] | 5 / 18 / 25 |
| terminal | reward_only | -54.19 | [-149.35, +22.59] | 7 / 32 / 9 |
| terminal | forest | -506.53 | [-705.83, -332.71] | 3 / 6 / 39 |
| terminal | reassigned | -65.55 | [-150.76, +4.56] | 5 / 30 / 13 |

- Early joint practical gain of 20 meV/atom was excluded. Matched-history reassignment met the activity requirement in 30 of 48 panels. Attribution to correctly paired volume was unconfirmed.
- Terminal joint practical gain of 20 meV/atom was excluded. Matched-history reassignment met the activity requirement in 48 of 48 panels. Attribution to correctly paired volume was unconfirmed.

The estimates describe starting-panel variation on the fixed calculated AFLOW archive. Prediction diagnostics evaluate each arm's recorded forecasts on its own proposed recipes. The forest emitted no forecasts.

The audit covered 1,920 development payments and 9,600 efficacy payments. The replay used existing outcomes for every payment.
