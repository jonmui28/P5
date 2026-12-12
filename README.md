# P5 — Structural information for Bayesian optimization

P5 aims to identify **which datasets benefit from structural characterization
during property optimization, and why**. The priority is validated dataset
conditions and mechanistic explanations, with composition-only models and
matched controls. See [the current research direction](RESEARCH_DIRECTION.md).

## Current status

Experiment 102 completed 528 measured replays comparing composition-residual XRD with raw XRD on six archived Zn–Sn–N and Co–Sn–Ta pools. In pool Zn–Sn–N A, composition EI regret was 0.17425 eV. Raw XRD gained -0.08712 eV over composition and -0.01625 eV over its maps. Residuals gained -0.06825 eV over composition and +0.02250 eV over their maps. Intact residuals gained +0.01887 eV over intact raw XRD, with a +0.03875 eV pairing shift and a +0.01987 eV change in mapped regret. In pool Zn–Sn–N B, composition EI regret was 0.44337 eV. Raw XRD gained +0.08788 eV over composition and -0.04937 eV over its maps. Residuals gained +0.03300 eV over composition and -0.03309 eV over their maps. Intact residuals gained -0.05488 eV over intact raw XRD, with a +0.01628 eV pairing shift and a +0.07116 eV change in mapped regret. In pool Zn–Sn–N C, composition EI regret was 0.34987 eV. Raw XRD gained -0.06663 eV over composition and -0.06094 eV over its maps. Residuals gained -0.05200 eV over composition and -0.02397 eV over their maps. Intact residuals gained +0.01463 eV over intact raw XRD, with a +0.03697 eV pairing shift and a +0.02234 eV change in mapped regret. In pool Zn–Sn–N D, composition EI regret was 0.33650 eV. Raw XRD gained +0.00325 eV over composition and -0.00206 eV over its maps. Residuals gained +0.06225 eV over composition and +0.05137 eV over their maps. Intact residuals gained +0.05900 eV over intact raw XRD, with a +0.05344 eV pairing shift and a -0.00556 eV change in mapped regret. In pool Co–Sn–Ta A, composition EI regret was 0.47700 eV. Raw XRD gained -0.32412 eV over composition and +0.10516 eV over its maps. Residuals gained -0.32412 eV over composition and -0.12381 eV over their maps. Intact residuals gained +0.00000 eV over intact raw XRD, with a -0.22897 eV pairing shift and a -0.22897 eV change in mapped regret. In pool Co–Sn–Ta B, composition EI regret was 0.01625 eV. Raw XRD gained +0.01450 eV over composition and -0.00038 eV over its maps. Residuals gained +0.01475 eV over composition and -0.00019 eV over their maps. Intact residuals gained +0.00025 eV over intact raw XRD, with a +0.00019 eV pairing shift and a -0.00006 eV change in mapped regret. The joint practical criterion was met in 1 of 12 task and representation combinations. Residual XRD met the practical and incremental criteria together in 1 of six tasks. In Zn–Sn–N D, the residual advantage over raw survived single-start omissions. Its direct gain over composition fell as low as +0.01086 eV. The preregistered source-only reconstruction score was positive in 26 of 48 starts.

- [Experiment 102 report and evidence](experiments/0102-p5-composition-residual-xrd.md)
- [Current conclusions and scope](reports/current-state-e102.md)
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
- [Numbered experiment reports 1–102](experiments/INDEX.md)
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
