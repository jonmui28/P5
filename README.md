# P5 — Structural information for Bayesian optimization

P5 aims to identify **which datasets benefit from structural characterization
during property optimization, and why**. The priority is validated dataset
conditions and mechanistic explanations, with composition-only models and
matched controls. See [the current research direction](RESEARCH_DIRECTION.md).

## Current status

Experiment 71 completed measured HTEM and controlled spectral-readout replays with twenty matched measurements. Wafer 6701 intact-minus-composition regret -0.079813 eV and intact-minus-local-shuffle -0.159625 eV (combined descriptive criterion met). All of its mean gain over composition comes from one of sixteen starts, with 15 terminal ties. Wafer 7269 intact-minus-composition regret +0.011000 eV and intact-minus-local-shuffle +0.011000 eV (combined descriptive criterion unmet). The adverse mean difference comes from one start, with 15 terminal ties. Composition reaches the recorded optimum in 15/16 starts. In the synthetic benchmark, the worthwhile visible-source gain was excluded, its independent-readout contrast was unresolved, and its visibility contrast was unresolved. Measured conclusions describe fixed starts on two related wafers. Synthetic conclusions concern the registered generator and fitted model.

- [Experiment 71: Acquired XRD on two HTEM wafers](experiments/0071-p5-htem-xrd-bridge.md)
- [Current conclusions and scope — 11 December 2026](reports/current-state-2026-12-11.md)
- [Experiment 70: Acquired XRD and FeCoNi coercivity](experiments/0070-p5-feconi-acquired-xrd.md)
- [Experiment 69: Regional covariance patterns](experiments/0069-p5-regional-pattern-transfer.md)
- [Experiment 68: Structural information strength](experiments/0068-p5-information-strength.md)
- [Experiment 67: Six paired measurements as a diagnostic](experiments/0067-p5-six-pair-diagnostic.md)
- [Experiment 66: Shared-pattern learning](experiments/0066-p5-shared-pattern-learning.md)
- [Experiment 65: Candidate-selection repair study](experiments/0065-p5-candidate-selection-repair.md)
- [Experiment 64: Locust-only F1024 planning study](experiments/0064-p5-planning-locust-1024.md)
- [Numbered experiment reports 1–71](experiments/INDEX.md)
- [Illustrated project results summary — 6 December 2026](reports/0001-0063-P5-results-summary-2026-12-06.md)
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
