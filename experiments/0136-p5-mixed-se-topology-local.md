# Experiment 136: Does acquired topology improve optimization in mixed-cation selenium oxides?

- Experiment number: **136**
- Experiment key: `study:p5-mixed-se-topology-local`
- Status: `science_complete`
- [Original report](../studies/p5-mixed-se-topology-local/FINDINGS.md)
- Original report SHA-256: `a032778f9356ea41e8cc7ad94135b1a51a513815bf8afe4b849e09b1cb986df3`


Acquired topology changed the optimizer's decisions, and the pairing control was active. It did not improve confirmed regret. At assay 40 the intact policy averaged 19.19 meV/atom more regret than the matched composition-only local policy. This closes the practical efficacy test of this topology allocator on this cohort.

## Design

We replayed optimization of signed decomposition enthalpy on 3,526 publicly calculated mixed-A, mixed-B Se(IV) oxides. A paid assay revealed the reward and, for the structure arms, whether the relaxed oxide retained its corner-sharing network. All policies began from 12 counted recipes and used the same 40-assay limit. The four reserved-panel policies shared the same 24 starting sets. The matched composition-only local policy used the same expected-improvement model, local scope and shortlist size. The pairing control reassigned paid topology labels while preserving class counts, the incumbent label and a nominal chemistry constraint.

The separate baseline panel qualified both windows against the registered 20 meV/atom minimum. The global and local composition controls left 141.06 and 133.02 meV/atom mean regret over assays 13–20 and 82.53 and 86.25 meV/atom at assay 40. [Plan review](../studies/p5-mixed-se-topology-local/PLAN_REVIEW.md) · [Source qualification](../studies/p5-mixed-se-topology-local/SOURCE_QUALIFICATION.md) · [Baseline gate](../studies/p5-mixed-se-topology-local/headroom_gate.json)

## Confirmed simple regret

Lower is better. Units are meV/atom. The first window averages the eight cumulative post-assay regrets for each start.

| Policy | Assays 13–20 | Assay 40 |
|---|---:|---:|
| Global composition EI | 146.32 | 109.72 |
| Matched composition-only local EI | 138.96 | 84.90 |
| Intact topology local EI | 139.92 | 104.10 |
| Reassigned topology local EI | 143.01 | 103.83 |

Intact topology's early mean gain over the matched composition-only local policy was −0.96 meV/atom, with simultaneous 95% interval [−13.49, 11.44]. At assay 40 the gain was −19.19 [−41.36, −1.35]. On that endpoint it tied on 17 starts and lost on seven. Against the reassigned topology control the gains were 3.09 [−9.93, 16.81] early and −0.27 [−19.19, 18.65] at 40. The paired whole-start intervals cover all six registered contrasts, conditional on this one calculated archive. [Numerical results](../studies/p5-mixed-se-topology-local/summary.json) · [Independent audit](../studies/p5-mixed-se-topology-local/POST_RUN_REVIEW.md)

## What the control establishes

The intact allocator engaged on 330 of 336 local decisions, including 90 of 96 in the early window. On identical paid histories its selection differed from the matched recipe policy 198 times and from the reassigned topology policy 267 times. The reassignment met the registered adequacy threshold on all 24 starts, with 295 qualifying local decisions. Both topology conditions lost to the matched composition-only local policy on mean terminal regret. This suggests the way the policy spent its local search budget mattered more than the exact topology pairing here.

Availability of both states and strong decision sensitivity are insufficient screening conditions for a benefit from this allocator. The tested structural information was a binary connectivity label after a calculated relaxation, and both cohorts in the follow-up used the same archive. The next test can shift to a physically directed use of continuous acquired structure on an independent calculated source. [Control protocol](../studies/p5-mixed-se-topology-local/CONTROL_PROTOCOL.md) · [Execution receipt](../studies/p5-mixed-se-topology-local/execution_receipt.json)
