# P5 problem definition

## Current research objective — 7 December 2026

The researcher now prioritizes identifying **when structural characterization
improves property optimization for a dataset, and why**. The aim is to explain
beneficial, redundant and harmful cases, rather than advance a preferred
acquisition function or representation.

Define benefit through matched full-budget optimization outcomes relative to
composition-only baselines. Separate information supplied by structure,
whether the available observations support learning it, and whether the policy
can use it to improve decisions. A useful condition must state its dependence
on observation noise, coverage, representation/model assumptions, policy and
remaining synthesis budget; do not assume a universal dataset-only threshold.

The desired result is a set of falsifiable, prospectively testable conditions
with mechanistic explanations and explicit failure boundaries. Retrospective
oracle diagnostics may help explain results but must not be presented as
deployable criteria available before measuring hidden properties or structure.

See [the current research direction](RESEARCH_DIRECTION.md). This priority
supersedes the starting proposal below for future work. Completed protocols,
results and frozen artifacts remain unchanged. Experiments 1–110 are closed;
this objective change does not create a new execution budget. See the
[current state and model-scope clarification](reports/current-state-e112.md).

---

The original starting proposal is preserved below as historical context.

## Research question

Can active selection of paired composition, XRD, and property measurements improve property maximization under a fixed measurement budget by valuing each measurement for its expected effect on the eventual property decision, while also building a more useful PIMA representation?

P5 combines two related objectives without treating latent reconstruction as the optimization objective:

1. **Primary:** maximize the target property with fewer or equal measurements.
2. **Secondary:** determine whether the selected paired measurements improve representation utility, such as held-out cross-modal prediction and stable neighborhoods, and whether that improvement explains any optimization gain.

Judge the optimization value of latent information by confirmed simple regret across matched sequential campaigns. A latent can influence candidate scores, uncertainty, or the information gained from an assay. Held-out ranking and spectral reconstruction help explain these mechanisms. Use them as diagnostics alongside regret in a campaign comparison.

## Falsifiable hypothesis

At a matched measurement budget and on the same candidate set and starting conditions, a decision-aware acquisition policy that uses the expected value of a paired XRD-plus-property observation will achieve lower terminal property regret than composition-only expected improvement and the P4 PIMA expected-improvement baselines. If it does not improve regret, or any apparent gain is also obtained with shuffled or variance-matched random XRD features, the P5 hypothesis is not supported.

This is a hypothesis, not an expected result. P4 reported several null or adverse results for PIMA, so P5 must preserve those comparisons and report negative findings.

## Candidate decision rule

For a finite candidate set C and current data D, consider a paired knowledge-gradient acquisition:

KG_pair(x) = E[max over x' in C of mu_(D plus (x,s,y))(x')] - max over x' in C of mu_D(x')

where s and y are the as-yet-unobserved XRD and property at selected composition x, and mu is the posterior mean for the target property after updating with the simulated or measured paired observation. If query costs differ, use expected decision value per cost and state the cost model in advance. For equal-cost measurements, compare the unscaled values.

The rule must integrate uncertainty in the learned representation or mapping when that uncertainty is calibrated. PIMA's per-sample latent variance alone must not be assumed to represent uncertainty in the learned mapping. A bootstrap or ensemble over training data/model fits is a candidate approach.

This equation is a proposed design, not code currently supported by the factory. The exact posterior update and candidate discretization must be specified before implementation and frozen before the confirmatory comparison.

## Inputs and constraints

- Candidate inputs are the composition or other variables known before the query. Confirm the exact P4 schema, bounds, units, and valid domain before reuse; do not invent them in P5.
- At query time, the selected candidate's XRD and property are hidden until queried. No candidate's unmeasured XRD or property may enter acquisition, normalization, model fitting, feature selection, or stopping decisions.
- Each observation should preserve the association among composition, XRD, property, and measurement metadata. Shuffling is permitted only as a declared placebo arm.
- Reuse P4 data only after locating its source, documenting provenance, and verifying that train/test partitions and preprocessing do not leak outcomes.
- Begin with archived-data replay or simulation. Any new physical measurement requires a separately approved campaign and a validated measurement method.
- No publication, remote execution, or external write is part of this draft.

## Outcomes

**Primary outcome:** terminal simple regret at the fixed budget, in the P4 property's original units, defined as the best known feasible property in the benchmark candidate set minus the best observed property (reverse the subtraction if needed for the chosen maximize convention). Report the precise definition and direction after confirming the property.

**Secondary outcomes:** best-so-far curve and its area over the measurement budget; measurements to a preregistered target if a justified target exists; held-out XRD/property predictive quality; calibration; neighborhood stability under resampling; and compute/measurement cost. Do not use exact latent coordinates as a target because latent parameterizations can be non-identifiable under transformations that preserve their meaning.

Set the minimum practically meaningful regret improvement and statistical analysis before confirmatory replay. Report paired seed-level effects and uncertainty intervals, not only a pooled mean.
