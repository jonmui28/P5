# Experiment 117 — When can acquired structure guide composition optimization?

## Study and inference unit

Use 64 independent synthetic families with four matched scenarios per family. Each family shares a nominal composition bank, one geometry-selected 12-point start, and the exact same property values and archive maximum. Hold processing and the feasible domain fixed. Keep every registered family, including starts that already contain or nearly attain the optimum. Use one dense measured composition geometry, with measured GPSS lineage for diffraction variation and objective scaling. Document the empirical calibration and synthetic stress assumptions in the generator receipt. This is a simulation study of candidate conditions for measured validation.

The cells cross absent versus strong structure–property coupling at the same specimen with low versus high transfer of structural information to unmade recipes. Include a matched independent structural sensor with the same structural marginal law as the intact readout and no coupling to the objective. Preserve nuisance variables within the matched family. Verify realized own-site coupling, fitted signal forecastability and the adequacy of the local paid-only map descriptively. An observed plateau in composition-only regret describes search headroom and does not select families or enter any policy.

## Campaigns and policy comparisons

Give all comparators the same 12 unordered counted starts and stop at 40 nominal compositions. Reveal a simulated noisy assay only after the chosen candidate is added to that policy's paid history. The shared composition model supplies expected improvement. The structural policy learns from the same property history and measured structure available to that path. Compare intact structure with recipe only, with the matched independent structure, and descriptively with the local paid-only map. Under a coupled field, advantage over recipe alone estimates practical improvement and advantage over the independent control tests whether correct structural information mattered. Use simulator truth only to compute evaluator outcomes or diagnostics.

Compute best-confirmed simple regret relative to the common finite-bank maximum. Scale by the population standard deviation of the objective over that family's candidate bank. Report primary terminal regret at 40 and mean regret over measurements 13–20. Display the entire curves from the completed starting set at 12. For each endpoint preregister four paired contrasts:

1. High coupling and high transfer, intact gain over composition only.
2. High coupling and high transfer, intact gain over the independent structural control.
3. Difference in the intact-over-independent gain between high and low transfer, holding coupling high.
4. Difference in the intact-over-independent gain between high and absent coupling, holding transfer high.

Use 24,000 whole-family paired percentile bootstrap draws with seed 117115. With eight contrasts across the two endpoints, the two-sided marginal interval uses quantiles 0.003125 and 0.996875 for nominal simultaneous 95% coverage. Report pointwise intervals for the rest of the cells and the local map descriptively. Support a practically worthwhile gain in the strong/transferable cell if the simultaneous lower bound is above 0.05 target SD over composition and above zero over the independent sensor. Exclude the joint criterion if the corresponding upper bound is below 0.05 or at most zero, respectively. Otherwise it is unresolved. To support both proposed factors, also require positive simultaneous lower bounds for both conditional contrasts. The two differences are factor comparisons with the other factor held high.

## Candidate rule from the first 12 samples

Choose six dispersed near-composition pairs using the public geometry alone. In each fold, hold out one pair and fit on the other ten initial observations. Compare composition alone with a structure-assisted predictor that must forecast the held-out structure using those ten observations. Score the mean absolute error in the within-pair property contrast across six folds. The frozen rule selects the intact policy for observations 13–40 when both categories are observed in the start and the forecast model lowers that error. It selects composition alone in the remaining cases. Compare that early rule with both always-use policies on the 32 held-out families, with families weighted equally and the four conditions balanced. The paired pointwise intervals in this rule assessment are descriptive.

As an evaluator-only diagnostic, compare the property contrast predictions again when the held-out pairs' decoded noisy structural readings are supplied. Also report structure-forecast Brier skill for the same folds. These diagnostics explain what the gate can learn and cannot change the optimizer or gate threshold.
