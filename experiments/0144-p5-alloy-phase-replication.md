# Experiment 144: Does availability-aware phase optimization transfer to a larger paired alloy roster?

- Experiment number: **144**
- Experiment key: `study:p5-alloy-phase-replication`
- Status: `science_complete`
- [Original report](../studies/p5-alloy-phase-replication/FINDINGS.md)
- Original report SHA-256: `5be983790062bb4ab0e421f2a2f963a5144c8d0d041c055e9a9df771b9d1b3ba`

Experiment 144 transferred the five frozen phase and composition policies to 968 fixed 27-ion ternary recipes from the Li and Hattrick-Simpers archive. Each recipe contributes a BCC-start and an FCC-start relaxation at the same recorded 4 × 4 × 4 mesh. Every policy receives the negative of the lower signed formation energy per atom after paying for that recipe. The full schedule counts twelve initial compositions within the forty-composition maximum. The paired objective and BCC calculations are new relative to Experiment 140, which used the same 968 FCC calculations. The exact recipes and relaxation IDs are distinct from Experiment 141, though the alloy experiments share one publisher and ten ternary element systems. [Source qualification](../studies/p5-alloy-phase-replication/SOURCE_QUALIFICATION.md) · [Nominal overlap audit](../studies/p5-alloy-phase-replication/cohort_overlap_receipt.json)

The parent-blind geometry classifier recognized opposite relaxed coordination in 222 of 968 recipes, with every recipe retained in the search pool. The 24 reserved starts contained two to six potentially readable recipe pairs at initialization. The actual label available after paying depends on the two geometries and an untied reward. Policies never receive unmeasured geometry or the alternate relaxation energy. [Geometry review](../studies/p5-alloy-phase-replication/GEOMETRY_STAGE_REVIEW.md)

The composition-only qualification passed for mean confirmed regret across assays 13–20. The actual development baselines had 157.39 meV/atom mean early regret with recipe EI and 160.48 with nominal two-surface EI. Their corresponding assay-40 regrets were 9.45 and 2.13, below the registered 20 meV/atom margin. The early result is the headroom-qualified efficacy endpoint. Assay 40 is reported as a companion. [Baseline gate](../studies/p5-alloy-phase-replication/headroom_gate.json) · [Independent baseline audit](../studies/p5-alloy-phase-replication/independent_headroom_audit.json)

The first assembly stopped before reading energies because a redundant recomputation of a nominal radius descriptor differed by at most 1.67 × 10⁻¹⁶. The corrected assembly checks the redundant result within an absolute tolerance of 10⁻¹⁴ and passes the exact originally registered features to every policy. Composition fractions, VEC, source IDs, starting sets, the geometry tape and scientific rules all remained fixed through the second review. [Revised plan review](../studies/p5-alloy-phase-replication/PLAN_REVIEW.md)

## Reserved campaigns

Regret is in meV/atom. Lower is better.

| Policy | Mean confirmed regret, assays 13–20 | Mean confirmed regret at 40 | Exact optima at 40 / 24 |
| --- | ---: | ---: | ---: |
| Composition EI | 155.08 | 0.00 | 24 |
| Two-surface EI with public VEC at all paid recipes | 165.26 | 3.24 | 23 |
| Public VEC only where classified geometry is available | 154.77 | 9.73 | 21 |
| Measured phase identity | 154.90 | 9.73 | 21 |
| Stronger phase reassignment | 154.49 | 9.73 | 21 |

The measured-phase policy gained 0.18 [−7.76, 8.28] meV/atom and availability-matched nominal labels gained 0.31 [−7.63, 8.43] over composition EI in the early window. The adjusted intervals rule out the registered 20 meV/atom gain against this baseline on the frozen starts. Compared with all-paid nominal VEC, the early gains were 10.36 [−3.90, 26.58] and 10.49 [−3.77, 26.73], respectively. The terminal comparison is descriptive. The composition policy found the optimum in all 24 reserve starts by assay 40. [Paired analysis](../studies/p5-alloy-phase-replication/assessment.json) · [Independent campaign audit](../studies/p5-alloy-phase-replication/POST_RUN_REVIEW.md)

The stronger control changed 22 of 672 proposals on the same intact histories, and availability-matched labels changed 18. The median paid prefix had four usable labels and none had more than seven, so no prefix could make four effective label changes after allowing a global swap of class names. Stronger reassignment passed in zero starts. This leaves any specific effect of exact structure labels unresolved on these histories. It also shows that a pool with 222 classifiable pairs can still provide sparse usable phase information along actual optimization trajectories. [Independent result audit](../studies/p5-alloy-phase-replication/POST_RUN_REVIEW.md) · [Locust execution receipt](../studies/p5-alloy-phase-replication/execution_receipt.json)
