# P5 — Structural information for Bayesian optimization

P5 aims to identify **which datasets benefit from structural characterization
during property optimization, and why**. The priority is validated dataset
conditions and mechanistic explanations, with composition-only models and
matched controls. See [the current research direction](RESEARCH_DIRECTION.md).

## Current status

Experiment 103 completed 528 measured replays comparing composition-residual XRD with raw XRD on four measured holdouts disjoint from the E102 inputs. In pool Zn–Sn–N A, composition EI regret was 0.01100 eV. Raw XRD gained +0.00933 eV over composition and +0.00946 eV over its maps. Residuals gained +0.00933 eV over composition and +0.01210 eV over their maps. Intact residuals gained +0.00000 eV over intact raw XRD, with a +0.00265 eV pairing shift and a +0.00265 eV change in mapped regret. In pool Cr–Mn–O A, composition EI regret was 0.07533 eV. Raw XRD gained -0.00267 eV over composition and -0.00033 eV over its maps. Residuals gained +0.00892 eV over composition and +0.00394 eV over their maps. Intact residuals gained +0.01158 eV over intact raw XRD, with a +0.00427 eV pairing shift and a -0.00731 eV change in mapped regret. In pool Cr–Mn–O B, composition EI regret was 0.01358 eV. Raw XRD gained +0.00367 eV over composition and +0.01202 eV over its maps. Residuals gained -0.00017 eV over composition and +0.00517 eV over their maps. Intact residuals gained -0.00383 eV over intact raw XRD, with a -0.00685 eV pairing shift and a -0.00302 eV change in mapped regret. In pool Co–Sn–Ta A, composition EI regret was 0.00017 eV. Raw XRD gained -0.00033 eV over composition and +0.00033 eV over its maps. Residuals gained -0.00042 eV over composition and +0.00021 eV over their maps. Intact residuals gained -0.00008 eV over intact raw XRD, with a -0.00012 eV pairing shift and a -0.00004 eV change in mapped regret. The joint practical criterion was met in 0 of 8 task and representation combinations. Residual XRD met the practical and incremental criteria together in 0 of four tasks. Composition regret exceeded 0.05 eV in 1 of four tasks. The preregistered source-only reconstruction score was positive in 15 of 48 starts. Within-task residual-over-raw gains were higher in the positive stratum in 3 of the 3 tasks with both strata represented. Equal-task gains for residual XRD were +0.00442 eV over composition, +0.00192 eV over raw, and +0.00535 eV over matched maps.

- [Experiment 103 report and evidence](experiments/0103-p5-residual-xrd-heldout-transfer.md)
- [Current conclusions and scope](reports/current-state-e103.md)
- [Experiment 102 report and evidence](experiments/0102-p5-composition-residual-xrd.md)
- [Experiment 101 report and evidence](experiments/0101-p5-six-vs-ten-pair-xrd-use.md)
- [Experiment 100 report and evidence](experiments/0100-p5-crmno-six-pair-xrd-use.md)
- [Experiment 99 report and evidence](experiments/0099-p5-measured-six-pair-xrd-use.md)
- [Experiment 98 report and evidence](experiments/0098-p5-znsnn-unused-peak-representation.md)
- [Experiment 97 report and evidence](experiments/0097-p5-cosnta-acquired-peak-representation.md)
- [Experiment 96 report and evidence](experiments/0096-p5-structural-signal-coverage.md)
- [Experiment 95 report and evidence](experiments/0095-p5-cosnta-unused-deposition-holdout.md)
- [Experiment 94 report and evidence](experiments/0094-p5-six-pair-prospective-scope.md)
- [Experiment 93 report and evidence](experiments/0093-p5-fixed-capacity-context-grouping.md)
- [Experiment 92 report and evidence](experiments/0092-p5-conizno-grouped-transfer.md)
- [Experiment 91 report and evidence](experiments/0091-p5-cosnta-measured-partial-pooling.md)
- [Experiment 90 report and evidence](experiments/0090-p5-partial-pooling-sign-variation.md)
- [Experiment 89 report and evidence](experiments/0089-p5-cosnta-context-transfer.md)
- [Experiment 88 report and evidence](experiments/0088-p5-znsnn-grouped-context-transfer.md)
- [Experiment 87 report and evidence](experiments/0087-p5-cuzno-context-coupling.md)
- [Experiment 86 report and evidence](experiments/0086-p5-cross-context-stationarity.md)
- [Experiment 85 report and evidence](experiments/0085-p5-bacus-peak-visibility.md)
- [Experiment 84 report and evidence](experiments/0084-p5-bacus-seven-context-search.md)
- [Experiment 83 report and evidence](experiments/0083-p5-bacus-cross-process-search.md)
- [Experiment 82 report and evidence](experiments/0082-p5-conditional-coupling-strength.md)
- [Experiment 81 report and evidence](experiments/0081-p5-batch-transfer-opportunity.md)
- [Experiment 80 report and evidence](experiments/0080-p5-coupling-learnability.md)
- [Experiment 79 report and figure](experiments/0079-p5-znsnn-cohort-replication.md)
- [Experiment 78 report and figure](experiments/0078-p5-htem-10793-pairing.md)
- [Experiment 77 report and figure](experiments/0077-p5-pairing-replication.md)
- [Experiment 76 report and figure](experiments/0076-p5-smfev-xrd.md)
- [Experiment 75 report and figure](experiments/0075-p5-structure-opportunity.md)
- [Experiment 74 report and figure](experiments/0074-p5-xrd-dataset-conditions.md)
- [Experiment 73 report and figure](experiments/0073-p5-kit-xrd-representation.md)
- [Experiment 72 report and figure](experiments/0072-p5-fresh-wafer.md)
- [Experiment 71: Acquired XRD on two HTEM wafers](experiments/0071-p5-htem-xrd-bridge.md)
- [Experiment 70: Acquired XRD and FeCoNi coercivity](experiments/0070-p5-feconi-acquired-xrd.md)
- [Experiment 69: Regional covariance patterns](experiments/0069-p5-regional-pattern-transfer.md)
- [Experiment 68: Structural information strength](experiments/0068-p5-information-strength.md)
- [Experiment 67: Six paired measurements as a diagnostic](experiments/0067-p5-six-pair-diagnostic.md)
- [Experiment 66: Shared-pattern learning](experiments/0066-p5-shared-pattern-learning.md)
- [Experiment 65: Candidate-selection repair study](experiments/0065-p5-candidate-selection-repair.md)
- [Experiment 64: Locust-only F1024 planning study](experiments/0064-p5-planning-locust-1024.md)
- [Numbered experiment reports 1–103](experiments/INDEX.md)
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
