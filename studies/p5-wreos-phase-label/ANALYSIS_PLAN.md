# Experiment 116 — Acquired XRD phase labels for W–Re–Os hardness optimization

## Domain and observation order

Replay a public, independently collected measured library of 496 nominal W–Re–Os compositions. Maximize room-temperature Vickers hardness (HV). Recipes are the elemental feed targets. The source study held its fabrication route, laser power and travel speed fixed. The evaluation uses same-patch hardness and the source workbook's five broad XRD phase categories. Work from the pinned source intake and keep the outcome table sealed from each search policy. [Source study](https://doi.org/10.1038/s41467-025-67301-7)

Use 12 fixed geometry-selected starts. Each begins with six dispersed one-hop composition pairs, for 12 unordered counted observations shared across all policies within a start. Stop at 40 total observations. Score only the eligible recipes, using each arm's own acquired outcomes. Release hardness and any phase label after committing the recipe.

## Policies

Compare composition-only expected improvement with an additive categorical phase covariance and with two locally swapped controls of the phase policy. The phase policies integrate expected improvement over the possible unknown categories of each candidate, predicted using nominal composition and already observed labels. The model uses a shared composition Gaussian process and fits target quantities on paid observations. The maps use maximum-cardinality disjoint swaps between paid recipes one nominal grid hop apart. Resolve equal-cardinality choices by composition distance and fixed-seed jitter. A recipient without an eligible matched donor keeps its own label.

On each intact history, evaluate both counterfactual maps at every pre-acquisition count from 12 to 39. For each map require a median of at least four changed labels and a median changed fraction of at least 15% of the paid history. A start meets the convention when both maps pass. At least 9 of 12 starts must meet it before a policy difference can be interpreted as evidence about phase pairing. Evaluate this convention without using hardness in the matching or diagnostics. All matched starts contribute to the regret analysis irrespective of this convention. Report actual matching coverage and how often the two maps apply different donors or labels.

## Registered analysis

Use confirmed archive simple regret at 40 as the primary endpoint and mean confirmed regret over observations 13–20 as the early endpoint. The plot starts at observation 12, when the initial set is complete. Show exact archive optimum attainment by 20 and 40. For each endpoint, report paired improvement of the intact policy over composition only and over the mean of its two controls. The registered percentile intervals use 20,000 paired start resamples with seed 116115. Show 95% pointwise intervals and nominal simultaneous 95% intervals across all four contrasts using the 0.00625 and 0.99375 quantiles. Individual maps are descriptive.

Consider simultaneous lower bounds above zero for both contrasts, together with the control-adequacy convention, evidence of benefit attributable to phase pairing for a given endpoint in this library. Show 10 and 35 HV as descriptive reference magnitudes for comparison to rounded intermeasurement scales. Application-specific practical importance requires a threshold tied to a material use case. Uncertainty describes the matched-start variation in one library. [Vickers hardness test method](https://doi.org/10.1520/E0092-23)

## Scope

The public cases provide one fabricated library and one measured phase label per nominal recipe. The replay estimates the usefulness of these supplied phase categories for a hardness-only objective. Additional samples and per-patch spectra are needed to test repeat preparation, broad engineering suitability and whole-pattern XRD transfer on a second archive.
