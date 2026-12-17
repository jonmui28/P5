# Experiment 143: Does availability-aware phase optimization transfer to dichalcogenides?

- Experiment number: **143**
- Experiment key: `study:p5-tmd-phase-replication`
- Status: `science_complete`
- [Original report](../studies/p5-tmd-phase-replication/FINDINGS.md)
- Original report SHA-256: `6eba512d413e327f6d260fd2751c51db7a25e4945cfa97dd142dd9f8e7e6999f`

Experiment 143 tested whether the independent MXY_DB dichalcogenide archive could evaluate the availability-aware phase policy. The frozen pool contains 126 ternary recipes across 21 transition-metal/chalcogen-pair systems. Each counted composition has two archived 48-atom relaxations under the same study protocol. The confirmed reward is the negative of the lower per-atom formation energy. All 12 initial recipes count toward the assay budget. Geometry showed distinct T-like and H-like coordination in 84 pairs. The remaining 42 pairs had an unresolved call on at least one structure and remained in the composition pool. [Source qualification](../studies/p5-tmd-phase-replication/SOURCE_QUALIFICATION.md) · [Independent geometry review](../studies/p5-tmd-phase-replication/GEOMETRY_STAGE_REVIEW.md)

| Baseline | Mean regret, assays 13–20 (meV/atom) | Mean regret at assay 40 (meV/atom) | Exact optima by assay 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 5.06 | 0.00 | 24/24 |
| Two-surface EI with all-paid public VEC labels | 5.06 | 0.00 | 24/24 |

Both baseline runs fell below the prespecified 20 meV/atom mean regret requirement at both endpoints. They obtained the archive optimum from every qualification start by assay 15. The registered structural campaign was therefore skipped. This gives a clear scope limit for this benchmark, which leaves little early room for the registered practical gain. It does not measure efficacy of the structure-aware method or its transfer to dichalcogenides. The larger 27-site paired-alloy cohort provides the next comparison under the same assay budget.

The first preparation attempt stopped before reading coordinates because the compact ASE archives include additional copies of seven binary sulfides and 21 equimolar ternaries outside the frozen roster. The revised independent review verified those counts in both branches and exactly one table entry and one geometry record for every selected branch. The recipe roster, inputs, classifier, acquisition policies and statistical rules remained fixed through the two review rounds. [Original review](../studies/p5-tmd-phase-replication/PLAN_REVIEW_ROUND1.md) · [Revised review](../studies/p5-tmd-phase-replication/PLAN_REVIEW.md) · [Locust qualification](../studies/p5-tmd-phase-replication/headroom_gate.json) · [Independent result audit](../studies/p5-tmd-phase-replication/POST_RUN_REVIEW.md) · [Execution receipt](../studies/p5-tmd-phase-replication/execution_receipt.json)
