# P5 — Structural information for Bayesian optimization

P5 aims to identify **which datasets benefit from structural characterization
during property optimization, and why**. The priority is validated dataset
conditions and mechanistic explanations, with composition-only models and
matched controls. See [the current research direction](RESEARCH_DIRECTION.md).

## Current status

Experiment 66 is complete: 256 independent synthetic libraries and 1,024 full optimization episodes passed independent audits. Structure improved early pattern learning and changed selections, but the shared-minus-property-only terminal regret difference was -0.005367 (approximate 95% interval [-0.029920, +0.018591]). The predefined 0.05-unit worthwhile gain is excluded in this setting; smaller benefits or harms remain uncertain. The study used two preset candidate length scales, with exact Bayesian averaging; continuous MAP hyperparameter fitting and measured-material transfer remain untested by this study. No further experiment is running or authorized under this completed cycle.

- [Experiment 66: Shared-pattern learning](experiments/0066-p5-shared-pattern-learning.md)
- [Experiment 65: Candidate-selection repair study](experiments/0065-p5-candidate-selection-repair.md)
- [Experiment 64: Locust-only F1024 planning study](experiments/0064-p5-planning-locust-1024.md)
- [Numbered experiment reports 1–66](experiments/INDEX.md)
- [Illustrated project results summary — 6 December 2026](reports/0001-0063-P5-results-summary-2026-12-06.md)
- [Current conclusions, model scope and open questions — 7 December 2026](reports/current-state-2026-12-07.md)
- [Revised validation and experiment design](studies/p5-planning-validation-v2/DESIGN.md)
- [Verified result archives and checksums](artifacts/manifest.json)
- [Information-location findings](studies/p5-information-location/FINDINGS.md)
- [Controlled information-condition findings](studies/p5-structure-conditions/FINDINGS.md)
- [Preserved planning preflight stop](studies/p5-policy-planning/FINDINGS.md)
- [Evaluation policy](docs/p5-evaluation-policy.md)
- [Program history and provenance](docs/p5-locust-program.md)

## Project records

- [Publication after every experiment](PUBLICATION_POLICY.md).
- [Problem definition](problem.md) and [original protocol](protocol.md).
- [Experiment history](experiment_history.md) and [agent guidance](agent_instructions.md).
- [Historical experiment reports](reports/) and [study snapshots](studies/).
- [Original P5 proposal](https://github.com/jonmui28/P5/issues/1).

Historical protocols remain intact. Current evaluation uses full optimization
episodes, terminal confirmed regret and matched synthesis/property counts;
economics and one-additional-measurement gates are no longer research objectives.
Structural observations become available after choosing the synthesized material.

Archives under artifacts/ are standalone byte-preserved evidence bundles.
Their SHA256 values are verified locally before commit and against GitHub Git
objects after push. Local-only runs/ and caches are not required to read the
published bundles.

## Experiment 63 outcome (preserved)

No planning fidelity met both registered numerical accuracy and resource requirements; no scientific comparison was launched.

[Final findings and validation outcome](studies/p5-planning-validation-v2/FINDINGS.md).
