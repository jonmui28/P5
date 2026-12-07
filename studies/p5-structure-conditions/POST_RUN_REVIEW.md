# Experiment 60: Independent post-run review: controlled structural information

<!-- research-factory:report-numbering -->
**Report coverage:** Experiment 60. Labels 56–63 were assigned retrospectively on 6 December 2026; this is not a new execution.
[Open the numbered experiment report](../../experiments/0060-p5-structure-conditions.md).
<!-- /research-factory:report-numbering -->

The study verifies a clean distinction between correlation and additional
conditional information. It does **not demonstrate a mean terminal optimization
benefit** from that additional information at the registered twenty-experiment
horizon. Both informative-regime primary intervals cross zero. These are
unresolved efficacy comparisons, not equivalence results and not evidence that
the auxiliary channel contains no information.

## Independent audit and preserved endpoint

Slurm job 182736 completed successfully. The exact approved frozen verifier
(`369fb593cb826f7ab4b1cc044d3042f944977109f3f8f6d90840f7302834efa8`)
passed all 768 complete episodes: 15,360 counted property observations, 7,680
paired scalar structural observations and 10,752 adaptive decisions. The
certificate is `trajectory_audit.json`, outside immutable worker output.

The audit independently reconstructed full-block known-Gaussian posteriors and
EI, checked exact stored-vector argmaxes and pre-query commitments, actual
source receipts, every count-curve point, source construction from sealed
innovations, all conditional-null trajectories and the registered whole-library
bootstrap. Maximum absolute reconstruction differences were approximately
1.94e-12 in mean, 7.78e-14 in variance and 6.43e-14 in EI. No adaptive decision
had zero maximum EI, an exact argmax tie or a registered numerical near-tie.
No scientific GP field was redrawn locally and no hyperparameters were fitted.

The endpoint remains confirmed finite-pool simple regret after **twenty**
synthesis/property experiments, including six initial observations. No horizon,
seed, cohort, endpoint, contrast family or success threshold changed after
outcomes. Posterior recommendations remain separate from confirmed outcomes.

## Registered primary comparisons

Raw dimensionless GP-property units; negative joint-minus-composition regret
favors joint EI. Two starts are averaged within each of 32 independent field
libraries. Intervals use the registered 20,000 shared whole-library resamples
and Bonferroni-adjusted percentile quantiles for the two-contrast family.

| Distinct-scale condition | Composition mean regret | Joint mean regret | Joint minus composition | Approximate simultaneous 95% interval | Better / tied / worse libraries |
|---|---:|---:|---:|---:|---:|
| rho=0.5 | 0.145212 | 0.160459 | +0.015247 | [-0.058228, +0.092127] | 6 / 20 / 6 |
| rho=1 | 0.145212 | 0.134342 | -0.010869 | [-0.103643, +0.070587] | 7 / 17 / 8 |

Direction counts use the saved 1e-12 reporting tolerance, not an efficacy
threshold. Outcomes vary across libraries; the intervals allow both benefit
and harm of meaningful size in these units. The study does not establish a
monotonic realized optimization benefit as rho increases.

The complete saved curves provide useful descriptive context: rho=1 joint EI
has lower mean regret throughout the adaptive portion; rho=0.5 has an
intermediate advantage that reverses by the final measurements. These patterns
do not replace the registered terminal comparisons or justify selecting a more
favorable horizon retrospectively.

## What the controls and information calculation establish

At rho=0, the auxiliary variable is independent of the property process. In the
proportional regime, even rho=1 gives no extra property information once the
co-located properties are known. The same-location correlation can reach
1/sqrt(2), yet the conditional cross-covariance is zero. Every proportional
joint trajectory at every rho, and both regimes' rho-zero joint trajectories,
exactly match their composition baselines; full stored forecast objects also
match. Composition trajectories are identical across rho with exactly fixed Y.
Generic unsimplified block conditioning confirms these identities, rather than
merely trusting the implementation's symbolic shortcut.

The distinct-scale regime genuinely supplies additional predictive information.
At the two fixed initial designs, rho=0.5 reduces mean unobserved property
variance by about **2.28–2.37%**, and rho=1 by **14.52–15.01%**, relative to
conditioning only on the same six properties. These are fixed-prior/geometry
algebraic diagnostics, not isolated-measurement optimizer performance metrics.
Thus an absence of demonstrated terminal gain here cannot be explained by
accidentally constructing another exact information-null control.

This establishes that raw structure–property correlation is insufficient under
this observation model, and that nonredundant conditional information does not
by itself guarantee improved finite-horizon EI performance. It does not prove
that distinct lengthscales are a universal dataset requirement. The exact
redundancy identity assumes known proportional covariances, noiseless
co-located observations and this Gaussian law; hyperparameter learning and
other observation locations are excluded mechanisms.

## Ceilings, dependence and scope

Initial optima occur in 3/64 proportional and 1/64 distinct-scale
library/start schedules. Repeating conditions/arms expands these four schedules
to 24/768 episode entries; these are not 24 independent initial successes.
Terminal optima occur in 25/64 proportional baseline cases, 42/64 distinct-scale
composition cases, and 41/64 cases for each informative joint condition.
The pooled 400/768 terminal successes likewise include repeated control traces.
Ceilings contribute many ties, but this is not an all-ceiling experiment: many
terminal regrets remain positive, and all cases stay in the registered analysis.

Inference concerns 32 independent generated libraries conditional on two
globally fixed initial schedules and the registered 351-point geometry.
Regimes, rho values, starts and arms share fields/innovations within library;
they are not independent replicates. The bootstrap preserves this dependence
and has approximate, not exact finite-sample, coverage. Changing regimes also
changes the spatial law of Y, so the lower distinct-scale baseline regret is
not itself an information effect.

This scalar, correctly specified, noiseless, known-prior bridge identifies a
mechanism and its limits. It supplies no calibrated XRD simulator, learned
representation result, real-material transfer evidence or universal conditions
for structural usefulness. The one authorized study block is complete. No
automatic follow-up, economic study, physical measurement or efficacy-rescue
run is authorized by this review.
