# P5 problem definition

## Current research objective

How can a composition-controlled materials campaign use structure or another high-dimensional characterization readout acquired during the campaign to find higher values of one target property in fewer counted evaluations than a strong composition-only optimizer?

Use nominal composition as the synthesis control and hold processing conditions fixed. Compare matched campaigns that start from the same counted set and learn from their paid target-property observations. The characterization-aware policy may also learn from readouts acquired at selected compositions. Choose unmeasured compositions during the campaign. Models may allow for within-composition variability.

Measure benefit through the full confirmed simple regret curves, including the early window at evaluations 13–20 and the endpoint at 40 where reached. An early gain counts even if both policies reach the same best value by the cap. Test conditions for benefit and explain their mechanisms when the evidence supports them.

See the [current research direction](RESEARCH_DIRECTION.md) for data and planning guidance.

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
