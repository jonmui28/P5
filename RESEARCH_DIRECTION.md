# P5 current research direction

Updated 7 December 2026 following the researcher's instruction:

> I would like to shift my goal to identifying when a dataset can be improved with using structure, and ideally why.

## Objective

Identify when structural characterization improves sequential target-property
optimization relative to composition-only models, and explain why it helps,
does nothing or harms performance. The intended output is a validated account
of dataset and observation conditions, including its limits of applicability.
No particular representation or acquisition function must win.

Here, improvement means improved optimization outcomes at matched synthesis
and property-measurement counts, using the registered terminal confirmed
regret and complete episodes. Prediction, reconstruction and uncertainty
reduction are explanatory diagnostics, not substitutes for optimization.

## Questions proposals should distinguish

1. **Information:** Does acquired structure contain information about untested
   properties beyond composition and already observed properties?
2. **Learnability:** Can a model recover that relation with the labels,
   characterization, noise and coverage available during optimization?
3. **Decision relevance:** Does the information affect promising candidates
   and useful rankings at the remaining synthesis budget?
4. **Exploitation:** Can the chosen policy use that information accurately
   enough to improve the full-budget result?

These are research questions, not established sufficient conditions. Dataset
characteristics interact with the model, observation process, policy and
horizon. State which of those are fixed when describing a condition.

## Evidence standard

- Separate established findings, candidate mechanisms and untested hypotheses.
- Use controlled interventions and matched negative/redundant controls to
  distinguish a proposed mechanism from a retrospective association.
- Label which diagnostics can be estimated using query-time available data,
  which require a preliminary characterization sample, and which require
  hidden evaluator truth. Do not use hidden truth in an operational selector.
- Specify candidate criteria before confirmatory outcomes; test them on
  held-out independent libraries or datasets and retain failures and adverse
  cases. Report uncertainty and boundary cases, not only favorable means.
- Distinguish oracle known-prior synthetic mechanisms from learned spectral
  representations and measured-material transfer.
- Separate the effect of changing information available to an optimizer from
  physical causal claims about structure and material properties. An identified
  information-to-decision pathway does not by itself establish physical causation.

## Current evidence and constraints

Earlier synthetic studies showed benefits within their particular generators.
Experiment60 demonstrated conditional redundancy and a distinct-scale
information mechanism, without an established terminal optimization gain.
Experiment61 left information-location benefits unresolved. Experiment65
passed its registered finite-context numerical checks and full rehearsal, then
completed the scientific comparison without establishing its worthwhile combined
advantage or additional policy-information interaction. These results do not yet
yield a validated dataset-selection rule. Reliable measured-material transfer
has not been established; repeated starts or semisynthetic descendants of one
archive are not independent physical datasets.

Keep the current full-budget synthesis/property endpoint and reveal a selected
material's structure only after selection. Preserve appropriate association
and representation controls. Do not reintroduce characterization economics or
isolated additional-measurement efficacy endpoints.

This update authorizes communicating the direction and preparing research
framing. It does not start a new experiment, reopen Experiment65, allocate an
additional budget or alter any historical frozen protocol or result.
