# Experiment 140: Can local atomic relaxation guide how Bayesian optimization weighs measured alloys?

- Experiment number: **140**
- Experiment key: `study:p5-sqs-observation-leverage`
- Status: `science_complete`
- [Original report](../studies/p5-sqs-observation-leverage/FINDINGS.md)
- Original report SHA-256: `b666ebe16a3658a4322a10bca955e63ea988c97636ac44b2c549d5cf66991d86`


Weighting paid property observations by local atomic rearrangement did not yield a practical early gain. Against global composition EI, the mean improvement over assays 13–20 was 1.35 meV/atom, with a simultaneous 95% interval of [−6.13, 7.16]. This is below the registered 20 meV/atom margin. The three primary policies all found the archive optimum by assay 40 on every reserved start.

## Design

We replayed formation-energy minimization on 975 unique ternary alloy compositions from the public Li and Hattrick-Simpers archive. The exact data slice has a common 27-atom FCC starting template and 4 × 4 × 4 k-point mesh. A paid structure readout measured normalized atomic displacements from initial to relaxed geometry after removing affine deformation, periodic image changes and global translation. The structure policy used the ranking of these observed displacements to change the weights of paid formation-energy values in one common composition Gaussian process. It never received the structural descriptor of an unmeasured composition. The matched nominal policy used a composition-derived atomic size disorder statistic. A fourth policy reassigned the paid displacement ranks among compositions with the same set of elements. The archive does not establish independent replicate preparations.

The first 24 starting sets qualified the early window. Global recipe EI and matched nominal leverage left 72.11 and 76.50 meV/atom of mean early regret. Their means at assay 40 were 0.00 and 3.40, respectively. Each policy counted the first 12 recipes within its budget of 40. [Plan review](../studies/p5-sqs-observation-leverage/PLAN_REVIEW.md) · [Source qualification](../studies/p5-sqs-observation-leverage/SOURCE_QUALIFICATION.md) · [Baseline gate](../studies/p5-sqs-observation-leverage/headroom_gate.json)

## Confirmed simple regret

Lower is better. Units are meV/atom. The four reserved policies shared the same 24 starting sets.

| Policy | Assays 13–20 | Assay 40 |
| --- | ---: | ---: |
| Global composition EI | 71.91 | 0.00 |
| Nominal disorder leverage | 71.95 | 0.00 |
| Measured displacement leverage | 70.57 | 0.00 |
| Reassigned displacement leverage | 71.07 | 3.40 |

The early mean gain over nominal leverage was 1.39 meV/atom [−2.21, 6.17]. The early gain versus reassigned displacement was 0.50 [−1.15, 2.80]. At assay 40 the reassigned policy missed the optimum on one start. The matched intact-versus-nominal comparison tied exactly on the final endpoint across all 24 starts. [Numerical results](../studies/p5-sqs-observation-leverage/summary.json) · [Independent audit](../studies/p5-sqs-observation-leverage/POST_RUN_REVIEW.md)

On identical paid histories, the intact policy made 171 choices that differed from the nominal-leverage policy and 53 that differed from reassigned structure. The reassignment adequacy rule passed on 15 of 24 starts, below the required 18. Mean shifts in the leading expected-improvement candidates were about 0.011 paid-property standard deviations. The weak displacement-reassignment response limits attribution. The paired early comparisons against both composition controls exclude the registered practical gain for this weighting rule on the fixed archive. [Execution receipt](../studies/p5-sqs-observation-leverage/execution_receipt.json)
