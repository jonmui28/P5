# Experiment 63: Revised planning study stopped after numerical validation

<!-- research-factory:report-numbering -->
**Report coverage:** Experiment 63. Labels 56–63 were assigned retrospectively on 6 December 2026; this is not a new execution.
[Open the numbered experiment report](../../experiments/0063-p5-planning-validation-v2.md).
<!-- /research-factory:report-numbering -->

The revised Locust numerical stage completed but did not pass its fixed numerical gate. No scientific optimizer comparison was launched. See VALIDATION_FINDINGS.md for the complete registered state/fidelity outcomes, independent verification and stopping reason. This is not evidence that structure or planning cannot improve optimization. No threshold relaxation, replacement states, extra cohort or automatic further job follows.

The composition-only development case certified all three production fidelities. The structure-aware development case certified only 1024 fantasies; 64 and 256 failed. Local and Locust resource eligibility intersected at 64 and 256, so no fidelity met both accuracy and resource requirements. No held-out cases were opened, no fidelity was selected, and zero scientific optimization episodes ran.

| Production fantasies | Near final mean reference loss | Adjusted upper bound | Local resource eligible |
|---:|---:|---:|---|
| 64 | 0.031356 | 0.034194 | yes |
| 256 | 0.028985 | 0.031842 | yes |
| 1024 | -0.001675 | 0.000741 | no |

The numerical tolerance is 0.01 native property units. The positive mean losses at 64 and 256 remain about 0.03 even after 262144 validation fantasies; this is more than a wide-uncertainty issue in this context. The reference is finite and approximate. These are hypothetical full-remaining-horizon utility checks, not an isolated additional-measurement optimization endpoint. The 1024 setting passed this development case only; its held-out accuracy and full-episode benefit remain untested.
