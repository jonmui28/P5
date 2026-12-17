# Experiment 141: Can measured phase identity improve search across competing alloy structures?

- Experiment number: **141**
- Experiment key: `study:p5-censored-phase-ei`
- Status: `science_complete`
- [Original report](../studies/p5-censored-phase-ei/FINDINGS.md)
- Original report SHA-256: `f3f89271079ee820dab021a9af5a40786f7b03a1b86ca10e0a525a8afe8cfec7`


At assay 40 the intact model averaged 1.43 meV/atom regret versus 47.04 for composition EI and 4.16 for reassigned labels. Its adjusted gain over composition EI was 45.61 meV/atom [10.64, 87.27]. The gain over reassigned labels was 2.72 [−0.03, 8.19], and that control did not meet the registered perturbation requirement. The terminal gain over both nonstructural baselines was clear on this archive. The contribution of correctly pairing each measured label remains unresolved.

## Design

All 281 nominal compositions had one archived FCC-parent and one BCC-parent SQS calculation using 64-site cells and a 3 × 3 × 3 mesh. Forty counted recipes represent 80 precomputed relaxations under the same fixed procedure for each policy. The paid reward was negative signed formation energy for the lower-energy relaxation. Only when the two relaxed geometries resolved as distinct BCC-like and FCC-like classes and the energies differed, the structural policy also received the winning geometry's label. The losing energy and the winning initial parent remained sealed. The two-surface model used the winning reward and the implied upper bound for the alternate surface. The nominal control used a valence-electron-count label on every paid row. The reassigned control retained the intact label-availability mask.

The geometry-only audit found 170 potentially resolved pairs. Global composition EI and the nominal two-surface control both passed the headroom requirement on the separate 24-start panel, with early regret 147.71 and 148.32 and terminal regret 37.70 and 85.75 meV/atom. [Plan review](../studies/p5-censored-phase-ei/PLAN_REVIEW.md) · [Geometry review](../studies/p5-censored-phase-ei/GEOMETRY_STAGE_REVIEW.md) · [Source qualification](../studies/p5-censored-phase-ei/SOURCE_QUALIFICATION.md)

## Confirmed simple regret

Lower is better. Units are meV/atom. Reserved policies used 24 matched starts and counted all 12 initial recipes.

| Policy | Assays 13–20 | Assay 40 | Within 20 meV/atom at 40 |
| --- | ---: | ---: | ---: |
| Global composition EI | 135.30 | 47.04 | 17/24 |
| Nominal two-surface EI | 136.92 | 60.69 | 13/24 |
| Intact measured-phase EI | 129.36 | 1.43 | 23/24 |
| Reassigned measured-phase EI | 128.60 | 4.16 | 21/24 |

The terminal improvement came from avoiding large misses. Composition EI reached the exact optimum in 17 starts versus 15 for intact structure, but left more than 100 meV/atom regret in seven starts. The intact and reassigned policies had zero such starts. The archive optimum itself had no resolved phase label. The early comparisons had intervals containing zero. [Numerical results](../studies/p5-censored-phase-ei/summary.json) · [Independent audit](../studies/p5-censored-phase-ei/POST_RUN_REVIEW.md)

The reassignment passed its adequacy criterion on six of 24 starts. Intact structure changed 477 of 672 same-history choices relative to recipe EI and 80 relative to reassigned phase. Intact and reassigned arms both used the phase-availability mask that the all-paid nominal control lacked. A matched availability control and a stronger label reassignment can test the origin of the terminal gain. These replays use a fixed computational winner-only interface. [Execution receipt](../studies/p5-censored-phase-ei/execution_receipt.json)
