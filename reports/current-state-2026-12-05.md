# Experiments 1–63: P5 current state — 2026-12-05

<!-- research-factory:report-numbering -->
**Report coverage:** Experiments 1–63. Labels 56–63 were assigned retrospectively on 6 December 2026; this is not a new execution.
<!-- /research-factory:report-numbering -->

P5 investigates when structural characterization improves complete sequential
property optimization. Current evaluation uses terminal confirmed best-observed
simple regret at matched synthesis/property experiment counts, with complete
count trajectories. Characterization is supporting information revealed after
synthesis; economics and isolated additional-measurement performance gates are
not current research objectives.

## Current workflow

No planning fidelity met both registered numerical accuracy and resource requirements; no scientific comparison was launched. Validation job 183012. The researcher authorized revised streamed numerical validation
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

## Latest completed revised workflow

{
  "status": "validation_not_passed",
  "validation_job_id": "183012",
  "science_job_id": null,
  "episodes": 0,
  "libraries": 0,
  "conclusion": "No planning fidelity met both registered numerical accuracy and resource requirements; no scientific comparison was launched.",
  "stop_reason": "no_resource_feasible_fidelity_certified_in_both_development_states",
  "scientific_jobs_started": 0,
  "heldout_contexts_opened": 0,
  "near_final_validation": {
    "64": {
      "independent_pairs": 131072,
      "fantasies": 262144,
      "mean_reference_minus_production": 0.031356328472820286,
      "standard_error": 0.0010231957507741522,
      "student_t_df": 131071,
      "student_t_critical": 2.7729672516497237,
      "upper": 0.034193616781744166,
      "passed": false,
      "pair_loss_prefix_sha256": "add4186d9f26931c6bb06241b5660523a94107765804c6ad0cd46c304a50c200"
    },
    "256": {
      "independent_pairs": 131072,
      "fantasies": 262144,
      "mean_reference_minus_production": 0.02898481458176787,
      "standard_error": 0.0010303289696879175,
      "student_t_df": 131071,
      "student_t_critical": 2.7729672516497237,
      "upper": 0.03184188307313847,
      "passed": false,
      "pair_loss_prefix_sha256": "d7e20921d9acbd457c02750fb53fda4d9d2c95e6f0897d8136ad14917bd8c281"
    },
    "1024": {
      "independent_pairs": 131072,
      "fantasies": 262144,
      "mean_reference_minus_production": -0.0016752029156087405,
      "standard_error": 0.0008713555272259477,
      "student_t_df": 131071,
      "student_t_critical": 2.7729672516497237,
      "upper": 0.0007410374259327916,
      "passed": true,
      "pair_loss_prefix_sha256": "76022937cb0feda129e5c152237187b739f0712826e15e4a70ff836cfb859fed"
    }
  }
}

See [final findings](../studies/p5-planning-validation-v2/FINDINGS.md) and [independent review](../studies/p5-planning-validation-v2/POST_RUN_REVIEW.md).
