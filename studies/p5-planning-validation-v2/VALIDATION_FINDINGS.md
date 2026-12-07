# Experiment 63: Revised planning numerical validation

<!-- research-factory:report-numbering -->
**Report coverage:** Experiment 63. Labels 56–63 were assigned retrospectively on 6 December 2026; this is not a new execution.
[Open the numbered experiment report](../../experiments/0063-p5-planning-validation-v2.md).
<!-- /research-factory:report-numbering -->

Locust job 183012 completed the reviewed numerical stage. Independent outcome: **NOT PASSED**. This is numerical method validation, not a scientific optimization-efficacy result.

Chosen production fidelity: None; projected independent scientific libraries: None. Recorded stop reason: `no_resource_feasible_fidelity_certified_in_both_development_states`.

The procedure preserves the full twenty-experiment objective. It analytically integrates the last hypothetical receipt, while the actual twentieth synthesis/property experiment is still observed. Thirty-two independent antithetic pairs form each integration block. Development and held-out fields are separate, and fidelity selection precedes held-out access.

Each comparison uses independent broad/fine reference nomination and a separate paired validation stream. The allowed final-utility loss upper bound is0.01. Three predeclared sample looks use one-sided Student-t Bonferroni adjustment across comparisons and looks. Only complete registered pair/block prefixes can certify a pass.

| Set | Model / observed count | Fidelity | First certified fantasies, or final look | Mean reference loss | Adjusted upper | Certified |
|---|---|---:|---:|---:|---:|---|
| development | composition / 6 | 64 | 262144 | 0.002910 | 0.006091 | yes |
| development | composition / 6 | 256 | 262144 | 0.002910 | 0.006091 | yes |
| development | composition / 6 | 1024 | 262144 | 0.002910 | 0.006091 | yes |
| development | near / 6 | 64 | 262144 | 0.031356 | 0.034194 | no |
| development | near / 6 | 256 | 262144 | 0.028985 | 0.031842 | no |
| development | near / 6 | 1024 | 16384 | -0.007210 | 0.002285 | yes |

Completed held-out contexts: 0 of8. All failed and unrun contexts remain in the record; no alternate fidelity is tested after the held-out selection seal.

The reference is itself finite and approximate. Passing these registered contexts does not prove exhaustive action optimality, uniform accuracy over every possible history, or a full-episode policy-error bound. No measured-XRD or physical-material transfer claim follows.

Evidence: validation_audit.json, validation_final_audit.json, frozen_validation/, validation_result/output/validation_summary.json and its complete block, pair-loss, development commitments, any selection seal actually produced, and retained audited-branch records.

No selection seal was created because the workflow stopped during development; held-out contexts remained unopened.
