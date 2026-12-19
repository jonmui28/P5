# Experiment 181: Can paid element-pair relaxation guide alloy composition search?

- Experiment number: **181**
- Experiment key: `study:p5-element-pair-relaxation`
- Status: `science_complete`
- [Original report](../studies/p5-element-pair-relaxation/FINDINGS.md)
- Original report SHA-256: `4dea253048c79fc9f11d0258bc0ea76c6de2386fdc8ff3f7892230925a8fe523`

Experiment 181 used local bond-length changes from selected alloys to inform the ranking of unmeasured compositions. It reduced mean confirmed regret over evaluations 13–20 by **3.54 meV/atom** versus the same-capacity composition-only optimizer. The adjusted 95% interval was **[−10.40, 17.19]**, with an upper bound below the registered 20 meV/atom practical target. At evaluation 40 the gain was **2.04 [0.00, 8.15] meV/atom**. The result applies to these matched starts on the fixed calculated FCC archive.

## Closed-loop comparison

The 975 compositions came from the same public calculated source and frozen roster as [Experiment 140](0140-p5-sqs-observation-leverage.md). Each of the 24 trials shared an unordered set of 12 paid compositions and ran to 40 distinct recipes. Both Gaussian-process policies learned from paid formation energies and used the same interaction-kernel capacity. For each selected recipe, the intact policy also received 15 bond-length relaxation features grouped into three element pairs. The rotation control received the same profiles with the pair labels cycled within each selected recipe. The ordinary composition-EI paths came from Experiment 140. Lower regret is better.

| Policy | Mean regret 13–20 (meV/atom) | Regret at 40 (meV/atom) | Optimum at 40 |
| --- | ---: | ---: | ---: |
| Matched composition-only | 70.43 | 2.04 | 23/24 |
| Intact pair geometry | 66.89 | 0.00 | 24/24 |
| Rotated pair geometry | 71.99 | 2.04 | 23/24 |
| Ordinary composition EI | 71.91 | 0.00 | 24/24 |

[Full campaign curves](../studies/p5-element-pair-relaxation/regret_curves.csv) · [Adjusted paired comparisons](../studies/p5-element-pair-relaxation/summary.json) · [Plan review](../studies/p5-element-pair-relaxation/PLAN_REVIEW.md)

## Attribution

The rotation changed 118 of 192 early choices on identical intact histories and was active on all 24 panels. The early gain over rotation was 5.10 [−11.02, 21.41] meV/atom, so the campaign did not establish a positive gain from correct pair labels. Among choices changed by rotation, all 118 shared a paid pair with a different third element. An average of 97.8% of the early candidate set also met this condition. The changed-choice counts therefore offer little ability to isolate cross-ternary transfer as a mechanism. The direct early comparison against ordinary composition EI was 5.02 [−9.49, 18.05] meV/atom. Both arms reached the optimum on all 24 starts by evaluation 40.

The same calculated source supplied related data in Experiments 140, 144 and 163. Reusing these calculations tests a different representation and transfer mechanism within the source lineage. The result does not supply independent validation on a new material source. [Factory review](../studies/p5-element-pair-relaxation/factory_review.json) · [Input provenance](../studies/p5-element-pair-relaxation/source_receipt.json) · [Locust receipt](../studies/p5-element-pair-relaxation/execution_receipt.json) · [Post-run audit](../studies/p5-element-pair-relaxation/POST_RUN_REVIEW.md)
