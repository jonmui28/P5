# Experiment 172: Could the archived opportunity be captured if structure were used only on a small fraction of starts?

- Experiment number: **172**
- Experiment key: `study:p5-switch-opportunity-activation-quota`
- Status: `science_complete`
- [Original report](../studies/p5-switch-opportunity-activation-quota/FINDINGS.md)
- Original report SHA-256: `9a3cc3d3f1c7ea5549a830897cfe34ee0a087ac3adde2d509e094b87ba9c24d6`

The strongest controlled hindsight opportunities did not require activating structure on most archived starts. A cap of roughly one in ten, rounded up to 3 of 24 or 5 of 48 starts, retained all four practical early opportunities and all eleven practical terminal opportunities found without a cap. The other cases remained below the 20 meV/atom threshold even with no quota. [Detailed results](../studies/p5-switch-opportunity-activation-quota/campaign.json) · [Independent review](../studies/p5-switch-opportunity-activation-quota/POST_RUN_REVIEW.md)

| Maximum activations per case | Early cases reaching 20 | Terminal cases reaching 20 |
| --- | ---: | ---: |
| Zero | 0 | 0 |
| One | 0 | 3 |
| Rounded-up 10% | 4 | 11 |
| No restriction | 4 | 11 |

One additional terminal case at the single-activation limit remained unresolved between the feasible and relaxed bounds. The three certified single-start examples are E155 full AFLOW, E165 fresh full AFLOW and E166 fresh full AFLOW. Every case remained in the original denominator, including starts that used ordinary EI as the shared fallback. The confidence and pairing limitations of the recorded comparisons continue to apply. [Registration](../studies/p5-switch-opportunity-activation-quota/registration.json) · [Analysis code](../studies/p5-switch-opportunity-activation-quota/ceiling_extensions.py)

This provides a finite-archive description of selective opportunity. The reported quotas are optimistic because the analysis can select favorable starts using their complete realized trajectories. They do not estimate whether a paid pilot can recognize those starts. The next report will evaluate a fixed routing procedure on disjoint starting memberships on full AFLOW. [Execution receipt](../studies/p5-switch-opportunity-activation-quota/execution_receipt.json)
