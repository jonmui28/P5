# P5 after Experiment 96

Experiment 96 compared uniform reliability with two fixed concentration masks in 1,024 paired synthetic worlds. Averaged across masks, concentration changed direct gain by -0.00922 target SD with known loadings, -0.00300 under full pooling, and +0.01997 under separate fits. The corresponding known-to-learned gap changes were -0.00622 and -0.02919 target SD. The joint practical criterion was supported in 0 of six profile and fitting-scope combinations, and excluded in 6.

- [Numbered report and evidence](../experiments/0096-p5-structural-signal-coverage.md)
- [Independent review](../studies/p5-structural-signal-coverage/POST_RUN_REVIEW.md)
- [Native factory closing analysis](../studies/p5-structural-signal-coverage/FACTORY_CLOSING_ANALYSIS.json)

## Experiments 87–96

The campaign used all ten authorized experiment slots. Every experiment used one Locust job, passed independent audit and report review, and was verified on GitHub. The sole optimization endpoint was confirmed simple regret after 20 property observations.

| Experiment | Locust job | Independent review |
|---|---:|---|
| [87](../experiments/0087-p5-cuzno-context-coupling.md) | 190047 | [Audited](../studies/p5-cuzno-context-coupling/POST_RUN_REVIEW.md) |
| [88](../experiments/0088-p5-znsnn-grouped-context-transfer.md) | 190052 | [Audited](../studies/p5-znsnn-grouped-context-transfer/POST_RUN_REVIEW.md) |
| [89](../experiments/0089-p5-cosnta-context-transfer.md) | 190057 | [Audited](../studies/p5-cosnta-context-transfer/POST_RUN_REVIEW.md) |
| [90](../experiments/0090-p5-partial-pooling-sign-variation.md) | 190062 | [Audited](../studies/p5-partial-pooling-sign-variation/POST_RUN_REVIEW.md) |
| [91](../experiments/0091-p5-cosnta-measured-partial-pooling.md) | 190071 | [Audited](../studies/p5-cosnta-measured-partial-pooling/POST_RUN_REVIEW.md) |
| [92](../experiments/0092-p5-conizno-grouped-transfer.md) | 190076 | [Audited](../studies/p5-conizno-grouped-transfer/POST_RUN_REVIEW.md) |
| [93](../experiments/0093-p5-fixed-capacity-context-grouping.md) | 190081 | [Audited](../studies/p5-fixed-capacity-context-grouping/POST_RUN_REVIEW.md) |
| [94](../experiments/0094-p5-six-pair-prospective-scope.md) | 190086 | [Audited](../studies/p5-six-pair-prospective-scope/POST_RUN_REVIEW.md) |
| [95](../experiments/0095-p5-cosnta-unused-deposition-holdout.md) | 190091 | [Audited](../studies/p5-cosnta-unused-deposition-holdout/POST_RUN_REVIEW.md) |
| [96](../experiments/0096-p5-structural-signal-coverage.md) | 190096 | [Audited](../studies/p5-structural-signal-coverage/POST_RUN_REVIEW.md) |

## What the campaign established

- **Opportunity for improvement matters.** Composition-only final regret exceeded 0.05 eV on nine of the 14 distinct measured search tasks. E95's held-out Co–Sn–Ta task finished within 0.000375 eV of the archive optimum on average, so a 0.05 eV gain was unattainable there. E92 had sufficient opportunity in four pools, and neither XRD fit met its practical criterion in any of them. This is a retrospective bound from these fully measured archives. [E92](../experiments/0092-p5-conizno-grouped-transfer.md) · [E95](../experiments/0095-p5-cosnta-unused-deposition-holdout.md)
- **Measured improvement from exact XRD pairing varied across starts.** On Co–Sn–Ta pool A, pooled XRD reduced mean final regret by 0.59450 eV over composition and by 0.16356 eV over composition-local shuffles in E89. On new starts on that surface in E91, full and partial pooling tied. They retained a positive mean gain over composition while local shuffles had lower regret than intact XRD. The local controls probe the contribution of correct site pairing under the registered maps. [E89](../experiments/0089-p5-cosnta-context-transfer.md) · [E91](../experiments/0091-p5-cosnta-measured-partial-pooling.md)
- **Compatible groups helped under the controlled synthetic relation.** With two loadings in every grouping, E93's sign-aligned grouping reduced regret by about 0.07 target SD versus each mixed grouping. The two grouping effects had positive lower confidence bounds. The joint practical result over composition and the independent source remained unresolved. Useful metadata for grouping measured wafers still requires prospective validation. [E93](../experiments/0093-p5-fixed-capacity-context-grouping.md)
- **The six-pair rule improved on either single fixed choice across the two synthetic regimes.** Its equal-regime gains were 0.01389 target SD over always pooling and 0.00885 over always fitting separately. Its mean regret was higher than the stronger fixed fit within each regime. Gains over composition and the independent source passed the joint margin under uniform signs. [E94](../experiments/0094-p5-six-pair-prospective-scope.md)
- **Reliability coverage changed the performance of separate fits in E96.** At the same block-average squared coupling, concentrating reliable signal in two blocks increased the mean direct gain of separate fits by 0.01997 target SD versus uniform reliability. Its paired interval was [0.00318, 0.03701]. The corresponding changes with known loadings and full pooling had intervals crossing zero. All six tested learned fit and profile combinations fell below the registered joint practical criterion. [E96](../experiments/0096-p5-structural-signal-coverage.md)

The results provide conditions to check in prospective work, including room to improve over composition EI, useful specimen-level pairing and a source–property relationship that can be learned at the acquisition budget. P5 has yet to validate a rule for identifying such measured datasets in advance.
