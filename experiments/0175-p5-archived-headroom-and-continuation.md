# Experiment 175: Which cases are limited by baseline saturation and which by the saved structure policies?

- Experiment number: **175**
- Experiment key: `study:p5-archived-headroom-and-continuation`
- Status: `science_complete`
- [Original report](../studies/p5-archived-headroom-and-continuation/FINDINGS.md)
- Original report SHA-256: `151324966418263a954b6dd2041488a78f474ade9309114bd7f2ff866b60c2be`

Early baseline saturation cannot explain the scarcity of practical hindsight gains. All 42 early comparisons had enough headroom against every control for an ideal zero-regret policy to gain 20 meV/atom. In 38 of those cases, even the optimistic ceiling for selecting among the recorded continuations fell below 20. At assay 40, 13 cases had insufficient room even for the zero-regret ideal, and another 18 had headroom with inadequate recorded continuation opportunity. [Numerical audit](../studies/p5-archived-headroom-and-continuation/campaign.json) · [Independent review](../studies/p5-archived-headroom-and-continuation/POST_RUN_REVIEW.md)

| Reason at the 20 meV/atom threshold | Assays 13–20 | Assay 40 |
| --- | ---: | ---: |
| Too little headroom even at zero regret | 0 | 13 |
| Headroom exists and the recorded switch ceiling is below threshold | 38 | 18 |
| A feasible hindsight activation reaches the threshold | 4 | 11 |

For each case and horizon we calculate a joint upper bound by taking the smallest mean observed regret across composition EI, matched property-only, nominal and reassigned structure. A policy cannot gain more than this against all four, because confirmed regret is nonnegative and inactive starts receive the common EI fallback. E168 supplies the tighter upper bound from the observed choices, one common activation mask, and the 20 meV/atom companion-window mean harm limit. The comparison cannot assign a low recorded bound uniquely to the policy or to that constraint. [Registration](../studies/p5-archived-headroom-and-continuation/registration.json) · [Analysis code](../studies/p5-archived-headroom-and-continuation/paper_metrics.py) · [Experiment 168](https://github.com/jonmui28/P5/blob/main/experiments/0168-p5-archived-pilot-switch-ceiling.md)

The scope is the exact fixed calculated archive. This separates ceilings of the observed control rosters from limits of the saved continuations. The following report examines how frequently related rosters and lineages contribute to the headline evidence. [Execution receipt](../studies/p5-archived-headroom-and-continuation/execution_receipt.json)
