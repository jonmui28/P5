# Experiment 132: Can predicted cell-shape regions prioritize high-performing recipes?

- Experiment number: **132**
- Experiment key: `study:p5-predicted-structure-regions`
- Status: `science_complete`
- [Original report](../studies/p5-predicted-structure-regions/FINDINGS.md)
- Original report SHA-256: `a41676250ae381ff55da9606ae7b1395abd7ceca0481675ca9a1923223a529ad`

Predicted cell-shape regions added little to high-property recipe ranking in the Yang archive. Across 24 counted starts, the structural policy increased average precision by **0.0031** over the radius-aware recipe baseline and **0.0029** over the equally flexible property-region model. Both simultaneous intervals excluded the registered **0.05** improvement. The screen was complete and the conditional 40-assay campaign stayed closed.

## Screening design

The screen used the 76 public calculated pure-Cs recipes and the same 5 µm spectroscopic limited maximum efficiency (SLME) target as E129 and E131. At the 12 starting recipes, the structural policy could read the publisher's average deviation from cubicity, computed from five archived cell-shape summaries. It propagated a two-region deformation map along a graph built from public recipe features. An equally flexible model built its map from the 12 paid SLME values. A pairing control rotated only paid shape readings. The ranker never saw the other 64 recipes' properties or cell shapes. [Yang source](https://doi.org/10.1039/D3DD00015J) · [Plan review](https://github.com/jonmui28/P5/blob/main/studies/p5-predicted-structure-regions/PLAN_REVIEW.md)

The evaluator used the true top 16 of the 64 unmeasured recipes as positive cases. Average precision gives credit for ranking those recipes early in the list. The shortlist diagnostic uses the first eight candidates from one frozen ranking. It does not update after individual choices.

| Policy | Average precision | Precision among first 8 | Best SLME in first 8 (points) | Regret relative to best hidden recipe (points) |
| --- | ---: | ---: | ---: | ---: |
| Radius-aware composition | 0.68545 | 70.31% | 20.023 | 4.741 |
| Property-derived regions | 0.68571 | 70.31% | 20.023 | 4.741 |
| Acquired cell-shape regions | 0.68858 | 70.31% | 19.898 | 4.866 |
| Rotated cell-shape regions | 0.68090 | 70.31% | 20.194 | 4.571 |

| Comparator | Intact cell-shape AP gain | Simultaneous 95% interval |
| --- | ---: | ---: |
| Radius-aware composition | +0.00313 | [−0.00213, +0.00859] |
| Property-derived regions | +0.00287 | [−0.00288, +0.00841] |
| Rotated cell-shape regions | +0.00767 | [+0.00195, +0.01429] |

These are paired whole-start bootstrap intervals conditional on the reused candidate bank. The small gain over the rotated map shows some assignment sensitivity. Practical ranking improvement over the two property-informed baselines remained below the registered margin. All four policies averaged 135 top-16 hits in 192 shortlisted entries, with 4.741 points of hidden-best regret left by the composition shortlist.

## Why the screen did not qualify

The rotation control met the activity criterion on 23 of 24 starts. It moved 52.78% of the paid class labels on average and changed the predicted probability of region membership by 0.136 on average. Only 6 of the 192 shortlist entries changed between the intact and rotated shape policies. The hidden cell-shape labels had a mean Brier score of 0.2592 for the intact map, 0.2627 for rotation, and 0.2500 for the constant 0.5 map, where lower is better. In this implementation, starting cell-shape readings gave a weak map of the unmeasured region, and the resulting changes rarely affected the shortlist.

CAMEO used learned phase regions to focus property search. E132 tests that idea with a scalar that describes departure from a cubic cell. Its conclusions are specific to this calculated cell-shape representation, region model, and Yang cohort. Crystal phase, diffraction and experimental preparations are outside the evaluated data. The experiment measured frozen held-out rankings and provided no adaptive regret trajectory. [CAMEO paper](https://doi.org/10.1038/s41467-020-19597-w)

## Execution and reproduction

Locust reset the SSH connection before login. The reviewed worker and audit ran locally on Python 3.12, NumPy 2.3.5, and SciPy 1.16.3. The study archive bundles the checksum-pinned derived public bank, source assembler, replay worker, raw rankings, and gate receipt. After extracting the study directory, run `python worker.py . screen screen.json` and `python analyze.py . screen` to reproduce the gate. The bundled bank and receipt bind each run to the original registration. [Independent audit](https://github.com/jonmui28/P5/blob/main/studies/p5-predicted-structure-regions/POST_RUN_REVIEW.md)
