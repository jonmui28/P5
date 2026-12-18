# Experiment 171: How sensitive is benchmark opportunity to the practical gain and companion harm margins?

- Experiment number: **171**
- Experiment key: `study:p5-switch-opportunity-margin-sensitivity`
- Status: `science_complete`
- [Original report](../studies/p5-switch-opportunity-margin-sensitivity/FINDINGS.md)
- Original report SHA-256: `46fd2c52fb29b8a74d69ecfd7ee1e6c0d6970e3c1aef4ffabb30aa5447435cef`

At the main 20 meV/atom threshold, removing companion-window harm protection did not create additional practical hindsight opportunities. Requiring zero average harm instead of allowing up to 20 preserved all four early opportunities and ten of eleven terminal opportunities. The remaining terminal case had a feasible lower bound below 20 and a relaxed upper limit above it under zero harm. [Numerical results](../studies/p5-switch-opportunity-margin-sensitivity/campaign.json) · [Independent analysis](../studies/p5-switch-opportunity-margin-sensitivity/POST_RUN_REVIEW.md)

| Target gain in meV/atom | Early feasible case count | Assay-40 feasible case count |
| ---: | ---: | ---: |
| 5 | 11 | 16 |
| 10 | 9 | 13 |
| 15 | 6 | 11 |
| 20 | 4 | 11 |
| 30 | 3 | 10 |
| 40 | 0 | 9 |

The table holds the companion harm allowance at 20 and counts feasible binary patterns among 42 cases at each endpoint. One early case is unresolved at the 15 target. At 10 meV/atom, every feasible terminal case still came from AFLOW. At 5, two Li-lineage terminal cases entered alongside 14 AFLOW cases. In the early window, one MAX case reached 10 and two Li cases reached 5. The published main margins are unchanged. [Registration](../studies/p5-switch-opportunity-margin-sensitivity/registration.json) · [Solver](../studies/p5-switch-opportunity-margin-sensitivity/ceiling_extensions.py)

These are hindsight limits for one common decision among the saved optimizer paths. The analysis distinguishes sensitivity to the improvement attributed to structure from willingness to accept harm at the other horizon. The next report fixes the original margins and limits how often that hindsight decision may select structure. [Execution receipt](../studies/p5-switch-opportunity-margin-sensitivity/execution_receipt.json)
