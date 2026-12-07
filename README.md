# P5 — Structural information for Bayesian optimization

P5 asks when structural characterization improves sequential property
optimization, beyond composition-only models and matched controls.

## Current status

Historical numbered experiments through55 and subsequent mechanism studies
are preserved. A reliable general optimization advantage on measured materials
has not been established. Current work tests whether finite-horizon planning
can exploit structural information more effectively than EI.

**No planning fidelity met both registered numerical accuracy and resource requirements; no scientific comparison was launched. Validation job 183012.**

- [Numbered experiment reports 1–63](experiments/INDEX.md)
- [Illustrated project results summary — 6 December 2026](reports/0001-0063-P5-results-summary-2026-12-06.md)
- [Current conclusions and workflow](reports/current-state-2026-12-05.md)
- [Revised validation and experiment design](studies/p5-planning-validation-v2/DESIGN.md)
- [Verified result archives and checksums](artifacts/manifest.json)
- [Information-location findings](studies/p5-information-location/FINDINGS.md)
- [Controlled information-condition findings](studies/p5-structure-conditions/FINDINGS.md)
- [Preserved planning preflight stop](studies/p5-policy-planning/FINDINGS.md)
- [Evaluation policy](docs/p5-evaluation-policy.md)
- [Program history and provenance](docs/p5-locust-program.md)

## Project records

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

## Latest revised workflow result

No planning fidelity met both registered numerical accuracy and resource requirements; no scientific comparison was launched.

[Final findings and validation outcome](studies/p5-planning-validation-v2/FINDINGS.md).
