# P5 Experiment 175 independent post-run review

**Verified Locust job 193244.** The collected campaign SHA-256 is `c9c5c7c2ccee158c1f0682550ebc66c85100151e60ce9355362ffba148cf7922`. The independent reconstruction verified all 42 retained cases, both endpoint classifications, the four comparator mean regrets per endpoint, and the match to the frozen E168 bounds. [Execution receipt](execution_receipt.json) · [Independent audit](independent_audit.json)

The table counts cases against all four controls at a 20 meV/atom practical margin.

| Verified case classification | Assays 13–20 | Assay 40 |
| --- | ---: | ---: |
| Ideal zero-regret cap below 20 | 0 | 13 |
| Ideal cap at least 20, archived relaxed bound below 20 | 38 | 18 |
| Feasible archived binary activation gains at least 20 | 4 | 11 |
| Bounds bracket 20 without a feasible witness | 0 | 0 |

An ideal zero-regret policy had enough room in every early case, whereas only four saved-continuation cases reached the margin under common activation and the companion-harm limit. At assay 40, baseline saturation accounts for 13 cases. A further 18 cases still had theoretical room but fell below the margin for the available continuations under the same constraints. These are retrospective limits for fixed baselines and archived paths. The feasible witnesses use hindsight. [Numerical results](campaign.json) · [E168 continuation reference](published_e168.json)
