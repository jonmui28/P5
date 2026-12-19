# Experiment 182: Can atomic displacement directions guide alloy composition search?

- Experiment number: **182**
- Experiment key: `study:p5-site-relaxation`
- Status: `science_complete`
- [Original report](../studies/p5-site-relaxation/FINDINGS.md)
- Original report SHA-256: `485ccc0d97bda0841c50caf08e7b7611df5d71c5a335f659222227c3bcc15916`

Site-resolved atomic displacement reduced mean early confirmed regret by **8.36 [-12.64, 28.38] meV/atom** versus the matched property-only policy. The gain at evaluation 40 was **-2.34 [-15.77, 10.62] meV/atom**. Intervals are adjusted across the two controls and two registered endpoints.

## Confirmed campaign regret

The 24 paired starts each count 12 unordered initial compositions and 28 later distinct compositions
from the existing 975-recipe calculated FCC archive. The structural policy fits directions from paid
atomic displacements and uses nominal counts to estimate the descriptor for unmeasured candidates.
The matched policy fits the same descriptor form from paid properties. The reassigned arm moves
displacement vectors only among sites with the same central species inside a paid recipe.

| Policy | Evaluations 13–20 | Evaluation 40 |
| --- | ---: | ---: |
| Site displacement | 74.77 | 7.76 |
| Matched property-only | 83.13 | 5.42 |
| Reassigned displacement | 82.99 | 2.04 |
| E140 ordinary EI | 71.91 | 0.00 |
| E181 matched property-only | 70.43 | 2.04 |
| E181 bond geometry | 66.89 | 0.00 |
| E181 rotated bond geometry | 71.99 | 2.04 |

The reassignment check qualified on 24 of 24 early panels and
24 of 24 panels over the full adaptive window.
It changed 125 of 192 early choices on identical paid histories.
The comparison left a 20 meV/atom gain attributable to correct pairing unresolved at evaluations 13–20. The upper limit excluded the registered 20 meV/atom gain over the matched control at evaluation 40. The nominal fit used its registered ordinary-EI fallback on 14 of 192 early decisions and 31 of 672 adaptive decisions. Report this numerical behavior alongside the archived, strong E181 matched property-only reference when attributing any improvement.

The inference concerns variation across starts within the one calculated archive.
[Full regret trajectories](../studies/p5-site-relaxation/regret_curves.csv) · [Paired contrasts and fallback counts](../studies/p5-site-relaxation/summary.json) ·
[Scientific plan](../studies/p5-site-relaxation/PLAN_REVIEW.md) · [Execution and audit](../studies/p5-site-relaxation/POST_RUN_REVIEW.md)
