# Experiment 142: Does phase identity explain the terminal search improvement?

- Experiment number: **142**
- Experiment key: `study:p5-phase-attribution`
- Status: `science_complete`
- [Original report](../studies/p5-phase-attribution/FINDINGS.md)
- Original report SHA-256: `a9ff5a8b79c2db0f3f75d390c80b8883e212e6b8be0592566ba668d7d8e4a6e0`

Experiment 142 replayed the 281 alloy compositions and 24 starting panels from Experiment 141 on Locust. The four original campaign paths matched all 96 published trajectories exactly. Two new controls tested whether the terminal gain required the exact phase assigned to a paid composition. Each recipe still counted as one composition assay containing two archived relaxations. All policies observed the same confirmed reward, defined by the lower of the two archived formation energies.

| Policy | Mean confirmed regret, assays 13–20 | Mean confirmed regret, assay 40 | Exact optima / 24 | Assay 40 regret >100 / 24 |
| --- | ---: | ---: | ---: | ---: |
| Composition EI | 135.30 | 47.04 | 17 | 7 |
| Two-surface EI with public VEC labels at all paid recipes | 136.92 | 60.69 | 13 | 8 |
| Public VEC labels only where geometry was usable | 128.18 | 4.00 | 13 | 0 |
| Measured phase labels | 129.36 | 1.43 | 15 | 0 |
| Original local reassignment | 128.60 | 4.16 | 14 | 0 |
| Stronger phase reassignment | 124.35 | 6.86 | 16 | 0 |

Regret is in meV/atom. Positive paired gains favor the measured-label policy. At assay 40, gains were 45.61 [7.91, 87.33] against composition EI, 59.25 [19.20, 104.22] against the all-paid nominal labels, 2.57 [−0.03, 12.74] against availability-matched VEC, and 5.42 [−0.03, 13.58] against stronger reassignment. Intervals use the registered paired bootstrap and adjustment over ten comparisons. The stronger reassignment had 5.01 meV/atom lower early regret than the measured policy on these starts [0.03, 13.46]. The terminal benefit came from fewer large misses on this archive.

The stronger control reassigned paid observations across opposite classes while preserving the paid rewards, the availability mask, and the number of labels in each class. It maximized label changes after allowing a global swap of phase names, then minimized nominal transport for that number of edges. It changed 128 of 672 proposals on the same intact history. A total of 830 of 1,428 matched edges were outside the historical locality rule. It passed the new adequacy criterion in 11 of 24 starts, below the registered requirement of 18. Comparing both controls under the historical criterion gives 16 adequate starts for the stronger procedure and six for the original reassignment. Availability-matched VEC changed 71 same-history proposals.

The paid availability indicator was sufficient for the nominal-label variant to recover most of the observed mean terminal gain on this fixed archive. The data leave the value of exact phase identity unresolved. The intervals allow some additional benefit from exact labels, and the perturbation fell short of its activity criterion. The available geometry here comes from comparing two archived relaxed structures, so an ordinary single-synthesis or single-XRD workflow would need an observable with comparable meaning. The source and all starting memberships are shared with Experiment 141. An independent public archive and a direct test of the two-surface likelihood are the remaining checks for transfer and mechanism.

The [parent input audit](../studies/p5-phase-attribution/PARENT_INPUT_AUDIT.md) binds the frozen E141 materials. See the [independent post-run review](../studies/p5-phase-attribution/POST_RUN_REVIEW.md), [paired assessment](../studies/p5-phase-attribution/assessment.json) and [Locust execution receipt](../studies/p5-phase-attribution/execution_receipt.json).
