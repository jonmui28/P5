# P5 optimization evaluation policy

## Research objective and evidence, 2026-12-14

P5 aims to develop a structure-aware optimizer that improves real experimental campaigns. If the benefit is conditional, establish a criterion that an experimenter can measure before or early in a new campaign, and explain why it matters where the evidence allows. Use synthetic data that reflect real experimental measurements and acquisition timing to test mechanisms and stress-test the method. Validate any method or condition on held-out measured campaigns.

## Campaign budget and earlier performance, 2026-12-13

Use at most 40 matched synthesis/property observations per policy trajectory,
including initialization and final property confirmations. Register the
campaign endpoint before execution. A shorter budget may suit the dataset or
research question.

Report terminal confirmed simple regret and show how the best confirmed
property or simple regret changes over the full sequential campaign. The
early checkpoints or windows can vary with the dataset, starting sample
count and expected time to find strong candidates. Predeclare the early
checkpoints, targets and comparisons used for confirmatory claims. Mark
patterns selected after inspecting outcomes as exploratory and show the full
curves for context.

If the structure-aware and composition-only policies reach the same best
value by the endpoint, report whether either had lower regret earlier and
whether it reached a prespecified practical target or the known archive
optimum in fewer observations. Use matched starts and quantify the size
and uncertainty of early effects. Report target attainment across all
matched starts, including campaigns that have yet to reach the target at
the cap. Keep any matched structural controls in the early comparison.
These are cumulative outcomes from complete sequential campaigns.

## Research priority correction, 2026-12-05

The researcher does not want further investigation of economic advantage:
synthesis and property measurement of prospective materials are significantly
more expensive than characterization. Treat this as the operating premise,
not a cost-ratio hypothesis to investigate. Stop proposing characterization-price
sweeps, economic break-even studies, or scan-versus-property spending allocation
as P5 research objectives.

The scientific question is whether structural characterization improves
optimization of the property and under which dataset/model conditions it does
so. Future primary comparisons use a matched, predeclared number of expensive
synthesis/property experiments. Characterization is a comparatively cheap
supporting observation, not the scarce resource to optimize. Record which
observations were available and their acquisition order; do not assume spectra
of unsynthesized materials are available. Plans must specify whether spectra
come from previously synthesized materials, the new experiment, or an explicit
archive/oracle diagnostic. This correction does not authorize a scientific run.

## Researcher correction, 2026-12-04

The researcher asked: “does any other optimization paper use one-step
measurements? If not, stop using it as a metric”. This policy supersedes earlier
recommendations to use a single additional measurement or selected-candidate
one-step improvement as the performance metric or advancement gate for P5.

One-step lookahead is a way to define an acquisition function. It is not a
substitute for evaluating a complete sequential optimizer. No claim is made
that no optimization paper ever analyzes a one-measurement horizon. The
literature checked does not justify replacing P5's budgeted sequential
comparison with the isolated one-additional-measurement gate used in the
recent diagnostic.

## Future primary evaluation

- Run complete closed-loop optimization episodes: select the next permitted
  experiment, reveal only information available under the declared workflow,
  update the model, and repeat through the predeclared number of expensive
  synthesis/property experiments.
- Compare terminal confirmed best-observed property / simple regret at matched
  expensive-experiment counts. Include best-so-far or regret curves against
  cumulative expensive-experiment count so
  that early and delayed gains remain visible.
- Match initialization, candidate sets, objective direction, experiment counting,
  and permitted information. Count initialization and any final property
  confirmation within the expensive-experiment budget. Declare how synthesis
  and property measurements map to an experiment; no uncounted prospective
  syntheses or property assays. Characterization availability must respect
  the material's synthesis history in a deployable-policy comparison.
- If a method returns an unmeasured recommendation, report recommendation
  quality separately from confirmed performance. Any conversion to a confirmed
  outcome must count the confirmation within the registered experiment budget.
- Use complete repeated episodes and disclose dependence among starts or source
  libraries. Do not call reused starts independent physical validation.
- Predeclare the full experiment budget(s), primary terminal endpoint, policy
  updates, controls and aggregation before execution. Experiments-to-target or trajectory area
  may be secondary when preregistered; they do not replace the primary endpoint.

Do not propose another frozen-posterior, one-additional-measurement audit as an
optimizer benchmark, adoption gate, evidence that a sequential policy works,
or evidence that it cannot work. Isolated state/receipt checks may be used for
implementation debugging when necessary, without promoting their next-action
outcomes to optimization-performance claims.

## Historical evidence and authority

Preserve the E54 and representation-diagnostic sources, registered gates,
outcomes, audits and published-to-this-workspace bundles unchanged. They remain
historical mechanism diagnostics. The registered failures are not retroactively
converted to passes, but their gates do not determine future optimizer
advancement under this corrected policy. In particular, an exploratory
one-step gain is not evidence of full-budget BO superiority.

Likewise preserve completed cost-aware studies and their registered cost-based
endpoints unchanged. The 2026-12-05 priority applies prospectively; it does not
relabel old outcomes or retrospectively replace their primary endpoints.

This correction cancels the latest recommendation for another one-step utility
audit as the next optimization evaluation. It does not authorize any new
scientific start, reopen exhausted ledgers, or launch a full-budget campaign.

## Checked primary sources

- Frazier, Powell and Dayanik (2008), *A Knowledge-Gradient Policy for Sequential
  Information Collection*: single-step optimality/lookahead is analyzed within
  a sequential finite-budget decision problem.
  https://doi.org/10.1137/070693424
- Merrill et al. (2021), *An Empirical Study of Bayesian Optimization: Acquisition
  Versus Partition*: empirical regret is defined after successive objective
  observations, using the best point observed so far.
  https://jmlr.org/papers/v22/18-220.html
- Buathong et al. (2024), *Bayesian Optimization of Function Networks with Partial
  Evaluations*: sequential cost-aware partial evaluations are compared over a
  total evaluation budget; recommendation performance is plotted against cost.
  This recommendation endpoint must remain distinct from confirmed assays.
  https://arxiv.org/html/2311.02146v2
