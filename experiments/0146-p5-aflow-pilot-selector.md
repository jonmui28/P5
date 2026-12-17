# Experiment 146: Does a pilot structure-coverage rule transfer to AFLOW binary alloys?

- Experiment number: **146**
- Experiment key: `study:p5-aflow-pilot-selector`
- Status: `science_complete`
- [Original report](../studies/p5-aflow-pilot-selector/FINDINGS.md)
- Original report SHA-256: `6c101610c325613b544ece245d1ca3255f3e50224a99ce1bf706e0acf2470255`

Experiment 146 evaluated the provisional pilot selection rule on a separate public AFLOW archive. The 1,036 eligible recipes vary the two elements at a fixed 1:1 ratio. Each has two published relaxations from rock-salt B1 and cesium-chloride B2 starting templates. A counted assay returns the negative of the lower archived formation enthalpy per atom, converted to meV/atom. Paid recipes with different identifiable relaxed geometries and different formation enthalpies also yield the winning coordination label. Models receive public composition descriptors and paid observations. [AFLOW methods](https://arxiv.org/abs/1506.00303)

The original nominal roster included 1,037 recipes. The two Ce–Mg records have missing formation enthalpies in both official units. Independent review verified that the published fields were complete on the other 1,036 pairs. The technical amendment excluded only Ce–Mg and preserved every originally frozen starting recipe and its order, the retained public descriptors, both cutoffs, and the evaluation. [Technical amendment](../studies/p5-aflow-pilot-selector/SOURCE_COMPLETENESS_AMENDMENT.md) · [Independent plan review](../studies/p5-aflow-pilot-selector/PLAN_REVIEW.md)

Forty-eight matched starts use 12 counted initial compositions within a 40-assay campaign. At the end of the pilot, the weighted-coverage selector commits to measured-phase optimization if its score is at least 0.2576911027528043. The support-only selector uses a 0.375 readable fraction, equivalent to at least five readable pilot assays. Both thresholds came from initial observations in the earlier Li archive. The test covers a separate publisher and equiatomic binary library. A further dataset would be needed to test choosing compositions at varying fractions within one fixed chemistry. [Test protocol](../studies/p5-aflow-pilot-selector/TEST_PROTOCOL.md) · [Frozen thresholds](../studies/p5-aflow-pilot-selector/cutoff_receipt.json) · [Independent geometry review](../studies/p5-aflow-pilot-selector/GEOMETRY_STAGE_REVIEW.md)

## Confirmed campaign performance

Regret is in meV/atom. The early column averages assays 13–20.

| Policy | Early regret | Assay-40 regret | Exact archive optima at 40 |
| --- | ---: | ---: | ---: |
| Always composition EI | 1,001.16 | 690.97 | 2/48 |
| Always measured-phase | 1,025.35 | 731.86 | 2/48 |
| Frozen weighted-coverage selector | 1,025.35 | 731.86 | 2/48 |
| Frozen readable-fraction selector | 1,025.35 | 731.86 | 2/48 |

Every initial set yielded 12 usable readouts. The weighted score ranged from 0.6324 to 0.6504, above the frozen 0.2577 cutoff on all 48 starts. The readable fraction was one on every start, also above its cutoff. Both selectors therefore chose the phase continuation 48 times and reproduced every always-phase trajectory. Assuming every pilot readout was readable left the choices identical. A random switch at the same observed 100% adoption yields the same result. [Paired assessment](../studies/p5-aflow-pilot-selector/assessment.json)

Relative to always using composition EI, choosing phase increased early regret by 24.19 meV/atom, with an adjusted interval of [3.65, 53.07]. It increased terminal mean regret by 40.89 meV/atom, with an adjusted interval of [−110.09, 186.04]. Phase finished with lower regret in 10 starts and higher regret in 13, with 25 ties. Neither selector improved on always using phase because their decisions were identical. The preregistered practical-gain and early-harm requirements failed. [Independent post-run review](../studies/p5-aflow-pilot-selector/POST_RUN_REVIEW.md)

The outcome distinguishes a failed cutoff from an absence of possible selection value in this archive. Choosing the better continuation in hindsight would have reduced mean terminal regret by 69.59 meV/atom relative to always using composition EI. That calculation uses both future paths and serves only as an upper bound for this two-policy portfolio. The pilot's readout availability was constant. With all readouts available, differences in the weighted score came from public recipe descriptors and the pilot-based composition model. The tested thresholds did not translate those differences into distinct choices. The frozen selector therefore failed this external test. The evidence covers one independent publisher and an equiatomic binary library. [Locust execution receipt](../studies/p5-aflow-pilot-selector/execution_receipt.json)
