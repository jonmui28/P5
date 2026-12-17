# Experiment 137: Can acquired bond geometry guide composition substitutions in layered carbides?

- Experiment number: **137**
- Experiment key: `study:p5-max-a-direction`
- Status: `science_complete`
- [Original report](../studies/p5-max-a-direction/FINDINGS.md)
- Original report SHA-256: `8e537d2bdd7b74a0217e179ffe2b08aaa407a2625864c297c1c53c6e8c96e5a4`


The paid Al-interface bond did not improve confirmed regret. Its directional correction could address only families with an assayed Al reference. On the intact policy's paid histories it could reach about 55 remaining recipes on average, including 0.67 of the eight with the highest composition-only expected improvement. The pairing control met its registered adequacy criterion on five of 24 starts.

## Design

The archive comprises 1,298 publicly calculated layered carbide compositions. Twelve counted initial assays created six within-family substitution contrasts. A family holds both ordered metal identities fixed while changing the A-site element. The structure policy used the paid relaxed M1–Al interface bond to modify the expected value of a substitution in a family with an assayed Al reference. It learned contrasts from other paid families and could still choose any recipe. The two directional controls used a matched paid-property modifier and reassigned paid structural modifiers. Global composition-only expected improvement provided a second baseline.

In the separate qualification panel, both composition controls left at least 20 meV/atom at both endpoints. Global recipe EI left 146.56 early and 44.11 at assay 40. The paid-property directional control left 175.08 early and 47.76 at assay 40. [Plan review](../studies/p5-max-a-direction/PLAN_REVIEW.md) · [Source qualification](../studies/p5-max-a-direction/SOURCE_QUALIFICATION.md) · [Baseline gate](../studies/p5-max-a-direction/headroom_gate.json)

## Confirmed simple regret

Lower is better. Units are meV/atom. Each reserved comparison used identical starting sets and charged the initial assays.

| Policy | Assays 13–20 | Assay 40 |
| --- | ---: | ---: |
| Global composition EI | 90.48 | 17.37 |
| Paid-property directional EI | 90.53 | 17.37 |
| Intact bond-direction EI | 90.84 | 18.11 |
| Reassigned bond-direction EI | 96.42 | 18.11 |

Intact structure's early gain over the matched property-direction policy was −0.30 meV/atom with adjusted 95% interval [−2.44, 1.22]. At assay 40 it was −0.74 [−2.96, 0.00]. The intact policy's early gain over the reassigned structure control was 5.58 [0.00, 21.73]. At 40 those two policies tied on all 24 starts. The reserved-panel recipe controls each left 17.37 meV/atom at assay 40, below the 20 meV/atom practical margin despite qualification on the separate starts. [Numerical results](../studies/p5-max-a-direction/summary.json) · [Independent audit](../studies/p5-max-a-direction/POST_RUN_REVIEW.md)

The mean range of normalized paid bond modifiers was 1.045, and no modifier reached the clipping limit. Across 672 same-history decisions, intact selection differed from plain composition EI 77 times, from the paid-property direction 19 times, and from the reassigned structure control 18 times. At least one eligible candidate appeared in the composition EI top eight on 164 of 672 decisions. Within those 164 decisions, intact selection differed from the matched property direction five times and from the reassigned control six times. Both limited reach and weak decision changes within reach contributed to the outcome.

The next design can ask whether paid structural contrasts transfer between nominally related families without requiring a paid reference in the family being queried. This result applies to one acquired bond descriptor and calculated formation energy within the archive's fixed prototype. [Execution receipt](../studies/p5-max-a-direction/execution_receipt.json)
