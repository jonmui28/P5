# P5 current state — 2026-12-05

P5 investigates when structural characterization improves complete sequential
property optimization. Current evaluation uses terminal confirmed best-observed
simple regret at matched synthesis/property experiment counts, with complete
count trajectories. Characterization is supporting information revealed after
synthesis; economics and isolated additional-measurement performance gates are
not current research objectives.

## Current workflow

implementation and independent review in progress; no revised validation or scientific job has been submitted. The researcher authorized revised streamed numerical validation
followed by the reviewed four-arm comparison if validation/resource gates pass.
Each stage uses8CPUs and16GiB. Validation is bounded by135Slurm minutes and7200
worker seconds; the scientific comparison by45Slurm minutes and2400seconds. This
is not a restart of old numbered-program budgets.

See [authorization](../studies/p5-planning-validation-v2/AUTHORIZATION.md) and
[design](../studies/p5-planning-validation-v2/DESIGN.md).

## Conclusions retained from completed work

- Historical numbered experiments through55 and later custom study blocks are
  preserved. They have not established a general real-material optimization gain.
- Same-point structure/property correlation can be redundant after property
  observations. Additional predictive information and changed EI decisions do
  not by themselves establish a finite-budget optimization benefit.
- The controlled conditions study's registered terminal comparisons remained
  inconclusive. The information-location study favored Near in its point means
  (regret0.3169 versus0.4001 composition and0.3539 Far), while both simultaneous
  comparison intervals included zero.
- The first planning attempt stopped before science: its numerical uncertainty
  upper bound0.0281 exceeded0.01. This is a preserved precision-screen failure,
  not a negative optimizer-efficacy result. The revised workflow is separate.

## Evidence and preservation

The [archive manifest](../artifacts/manifest.json) lists standalone result
bundles with exact SHA256 values and sizes. Each ZIP includes the retained
scientific sources/configuration, results and verification evidence described
in its package notes. [Study snapshots](../studies/) provide readable reports.

Verified duplicate remote outputs were cleaned up after matching retained
local/remote archives; [receipt](../studies/p5-storage-cleanup-20261205/README.md).
No unique result archive was deleted. Old remote unpacked sources must be
restored/staged from their archived members when needed.

This repository update does not relabel historical nulls, failed gates or
endpoints. Latest source/report versions and new workflow outcomes will be
committed as the workflow progresses.
