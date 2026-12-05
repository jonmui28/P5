# P5 optimization evaluation policy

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
  action, reveal only the purchased observation, update the model, and repeat
  until the predeclared total measurement-cost budget is exhausted.
- Compare terminal confirmed best-observed property / simple regret at matched
  total cost. Include best-so-far or regret curves against cumulative cost so
  that early and delayed gains remain visible.
- Match initialization, candidate sets, objective direction, cost accounting,
  and permitted information. Charge all XRD/property observations, including
  initialization and any final confirmation. No free full-candidate spectra
  in a deployable-policy comparison.
- If a method returns an unmeasured recommendation, report recommendation
  quality separately from confirmed performance. Any conversion to a confirmed
  outcome must charge the confirmation cost within the registered budget.
- Use complete repeated episodes and disclose dependence among starts or source
  libraries. Do not call reused starts independent physical validation.
- Predeclare the full budget(s), primary terminal endpoint, policy updates,
  controls and aggregation before execution. Cost-to-target or trajectory area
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
