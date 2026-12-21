# Experiment 203: Does retraining PIMA after every measurement improve composition optimization?

- Experiment number: **203**
- Experiment key: `study:p5-adaptive-pima-retraining`
- Status: `science_complete`
- [Original report](../studies/p5-adaptive-pima-retraining/FINDINGS.md)
- Original report SHA-256: `cb38131c9ce2e4a13e048f21a843cf212f3199d1593e9df9c7db7d324d9368ee`


The difference between retraining and freezing was unresolved across counts 13–20. The comparator-minus-retrained gain was **-0.02739 [-0.06628, +0.00145]** of the target range. The difference between retraining and freezing was unresolved at count 40. The comparator-minus-retrained gain was **-0.01748 [-0.09216, +0.02861]** of the target range.

Two independent audits verified 128 replayed campaigns on eight archived Synthetic D libraries from Locust job `194302`. Each matched start used the same twelve recipes from E125 in every arm. Each campaign counted forty evaluations and received the archived scan and target only after selecting a recipe. Retrained PIMA refit both the joint model and composition-only encoder on all paid composition–XRD pairs without target values. The property GP used the paid assays. The count-40 refit incorporates the last scan and makes no further selection.

Adaptive versus frozen PIMA isolates the effect of refitting. The live shuffled arm refit on reassigned paid scan pairs throughout its own campaign and tests pairing over the whole trajectory. The same-history shuffle tests whether pairing alters the next choice under the identical acquired record. Both shuffled checks reproduced E125's archived starting assignment at count 12 and used canonical recipient order to resolve composition ties from count 13 onward.

## Campaign results

Regret is a fraction of the library's target range. Each library receives equal weight.

![Full regret trajectories and adjusted paired gains](../studies/p5-adaptive-pima-retraining/regret_curves.png)

The shaded region marks counts 13–20. Positive gain favors retrained PIMA. The dashed vertical reference marks the 0.02 practical margin.

| Policy | Mean regret 13–20 | Mean regret at 40 | Hits at 12 | Hits at 20 | Hits at 40 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Composition EI | 0.39187 | 0.05940 | 0/32 | 5/32 | 25/32 |
| Frozen PIMA | 0.31398 | 0.03228 | 0/32 | 13/32 | 28/32 |
| Retrained PIMA | 0.34137 | 0.04976 | 0/32 | 10/32 | 26/32 |
| Retrained PIMA with reassigned XRD | 0.44549 | 0.13024 | 0/32 | 2/32 | 17/32 |

Positive paired gain favors retrained PIMA. The adjusted interval uses 30,000 resamples of the eight whole libraries and adjusts across six registered estimates. The practical margin is 0.02 of the target range.

| Endpoint | Comparator | Gain | Adjusted interval | Practical result |
| --- | --- | ---: | --- | --- |
| early | Composition EI | +0.05050 | [-0.01744, +0.11860] | Practical gain unresolved |
| early | Frozen PIMA | -0.02739 | [-0.06628, +0.00145] | A gain of 0.02 is excluded |
| early | Retrained PIMA with reassigned XRD | +0.10413 | [+0.03690, +0.17131] | Point gain meets margin and interval excludes zero |
| terminal | Composition EI | +0.00963 | [-0.02106, +0.04583] | Practical gain unresolved |
| terminal | Frozen PIMA | -0.01748 | [-0.09216, +0.02861] | Practical gain unresolved |
| terminal | Retrained PIMA with reassigned XRD | +0.08048 | [-0.00806, +0.18968] | Practical gain unresolved |

| Registered endpoint | Positive against all three comparators | Point gain ≥ 0.02 against composition EI with positive interval | Active reassignment starts | Practical result |
| --- | --- | --- | ---: | --- |
| early | No | No | 32/32, needs 24 | Criterion unmet |
| terminal | No | No | 32/32, needs 24 | Criterion unmet |

The numerical results include each leave-one-library-out gain, exact ties and per-library effects.

## Archived E125 contextual policies

The historical composition EI and frozen PIMA paths reproduced on all 32 starts. Two additional E125 policies are shown for context, outside the registered contrasts.

| Historical policy | Mean regret 13–20 | Mean regret at 40 | Hits at 40 |
| --- | ---: | ---: | ---: |
| Frozen PCA | 0.26473 | 0.00439 | 31/32 |
| Frozen composition autoencoder | 0.38407 | 0.05435 | 26/32 |

## Means for each library

All paired starting sets enter equally, including duplicate memberships registered in E125.

| Library | Composition EI | Frozen PIMA | Retrained PIMA | Retrained PIMA with reassigned XRD |
| --- | ---: | ---: | ---: | ---: |
| 1 | 0.72351 / 0.33045 | 0.56539 / 0.17975 | 0.62003 / 0.36406 | 0.69876 / 0.30140 |
| 2 | 0.39921 / 0.00000 | 0.39782 / 0.06147 | 0.40946 / 0.00000 | 0.55540 / 0.06922 |
| 3 | 0.45265 / 0.07398 | 0.23365 / 0.00000 | 0.33816 / 0.00000 | 0.57260 / 0.07398 |
| 4 | 0.26180 / 0.01072 | 0.11639 / 0.00000 | 0.10910 / 0.00000 | 0.25858 / 0.00000 |
| 5 | 0.32934 / 0.00000 | 0.33188 / 0.00000 | 0.32853 / 0.00000 | 0.31336 / 0.04912 |
| 6 | 0.31672 / 0.06003 | 0.37283 / 0.00000 | 0.36677 / 0.00000 | 0.48306 / 0.27668 |
| 7 | 0.11587 / 0.00000 | 0.13777 / 0.00000 | 0.14828 / 0.00000 | 0.16566 / 0.00000 |
| 8 | 0.53583 / 0.00000 | 0.35611 / 0.01702 | 0.41061 / 0.03405 | 0.51654 / 0.27153 |

Cells give mean early regret followed by terminal regret.

## Audit and acquisition behavior

On the retrained PIMA paths, using the frozen initial embedding instead changed 656 of 896 choices on identical paid histories (143 of 256 at early choices). The directly observed trajectory divergences for all other arms are recorded separately and can combine differences in decisions and the observations those decisions acquired. Reassignment moved at least one-third of scan rows materially in 928 of 928 reassigned-arm paid-prefix fits. On the intact policy's same histories, an active reassignment changed 830 of 896 choices. The outcome applies to the reused simulated libraries.

[Numerical results](../studies/p5-adaptive-pima-retraining/summary.json) | [Independent arithmetic and trajectory audit](../studies/p5-adaptive-pima-retraining/independent_audit.json) | [Regret curves as CSV](../studies/p5-adaptive-pima-retraining/regret_curves.csv)

[Registered design](../studies/p5-adaptive-pima-retraining/registration203.json) | [Standalone implementation audit](../studies/p5-adaptive-pima-retraining/audit203.json) | [Locust receipt](../studies/p5-adaptive-pima-retraining/sacct203.txt) | [Factory analyst record](../studies/p5-adaptive-pima-retraining/post-run-analysis.json)
