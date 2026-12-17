# Experiment 145: Does censoring the unobserved phase improve composition search?

- Experiment number: **145**
- Experiment key: `study:p5-phase-censor-mechanism`
- Status: `science_complete`
- [Original report](../studies/p5-phase-censor-mechanism/FINDINGS.md)
- Original report SHA-256: `ade46d4b65c1932a882fced0570beff18259cda64bea5c0975cbbc687a5787c7`

Experiment 145 tested which part of the two-surface model contributed to the campaign behavior. The original phase policies use the paid winner’s reward as a Gaussian observation and treat it as an upper bound on the unobserved alternate phase reward. The two new policies remove only the alternate-phase likelihood and retain the same assigned winner observations. This changes the phase posterior while preserving the composition model, kernel scales, scalar EI blend, incumbent and expected improvement of the maximum. If a branch has no assigned observations, the equality-only fit retains its GP prior for that branch.

The paired comparison was run both with the measured phase label and with public VEC pseudo-labels used only where paid geometry supplied an availability indicator. The second condition is an algorithmic comparison because its phase labels come from composition. Every policy sees the same confirmed scalar reward for a paid recipe, using the lower-energy member of two already calculated relaxations. Only the paid winning reward and permitted phase information enter the models.

The experiment reuses the original 281-composition E142 panel and the 968-composition E144 panel, reproducing the four historical composition and phase policies on each. Each panel has 24 fixed starting sets with 12 initial compositions counted within 40. E142’s earlier qualification permitted early and terminal comparisons. E144’s actual development qualification supported the early endpoint and its assay-40 outcome is a descriptive companion. The cohorts contain distinct exact compositions but share the Li archive lineage. E143 supplied no reserved trajectories after its composition baselines hit the optimum by assay 15. [Exact parent-bank audit](../studies/p5-phase-censor-mechanism/PARENT_BANK_AUDIT.md) · [Independent plan review](../studies/p5-phase-censor-mechanism/PLAN_REVIEW.md)

## Confirmed simple regret

Values are in meV/atom. Early regret is the mean across assays 13–20. The E144 terminal column is descriptive.

| Policy | E142 early | E142 assay 40 | E144 early | E144 assay 40 |
| --- | ---: | ---: | ---: | ---: |
| Composition EI | 135.30 | 47.04 | 155.08 | 0.00 |
| Two-surface EI using all-paid nominal VEC | 136.92 | 60.69 | 165.26 | 3.24 |
| Availability-matched VEC, original upper bound | 128.18 | 4.00 | 154.77 | 9.73 |
| Availability-matched VEC, equality only | 132.89 | 15.58 | 156.05 | 7.50 |
| Measured phase, original upper bound | 129.36 | 1.43 | 154.90 | 9.73 |
| Measured phase, equality only | 130.70 | 2.83 | 157.90 | 6.39 |

Keeping the upper bound reduced E142 terminal regret by 11.58 [0.99, 25.74] meV/atom with availability-matched nominal labels and by 1.39 [−0.02, 6.83] with measured labels. The measured equality-only policy retained a terminal gain of 44.22 [2.53, 96.60] over composition EI. All four phase variants avoided the seven terminal misses above 100 meV/atom seen with composition EI on that archive. The terminal evidence supports an incremental contribution from the upper bound for availability-matched nominal labels, while most of the measured-label variant’s gain survived its removal.

On E144’s qualified early window, keeping the bound gained 1.28 [−5.64, 9.53] with availability-matched nominal labels and 3.00 [−1.82, 11.04] with measured labels. The early intervals allow small effects and exclude a 20 meV/atom censoring gain for either label source on these starts. The upper bound changed many same-history choices, 333 and 341 of 672 in E142 and 249 and 244 in E144 for the nominal and measured inputs respectively. Actual campaign regret remains the efficacy criterion. The ablation identifies what changes when a particular likelihood term is used on these archived cohorts. The contributions of posterior mean, posterior uncertainty and subsequent sampling remain unresolved.

Experiment 145 closes the authorized sequence. The favorable E141/E142 terminal result applies to its computational archive and paid observation workflow. E143 had too little baseline regret to test a practical gain. E144 ruled out the registered 20 meV/atom early gain over composition EI on a larger cohort. Baseline headroom and realized access to phase information affected what each comparison could establish. Their value as predictors of a structure-aware improvement remains open. [Paired assessment](../studies/p5-phase-censor-mechanism/assessment.json) · [Independent post-run review](../studies/p5-phase-censor-mechanism/POST_RUN_REVIEW.md) · [Locust execution receipt](../studies/p5-phase-censor-mechanism/execution_receipt.json)
