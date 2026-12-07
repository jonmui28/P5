# Experiment 65: Bounded candidate-selection repair study

- Experiment number: **65**
- Experiment key: `study:p5-candidate-selection-repair`
- Status: `science_complete`
- [Original report](../studies/p5-candidate-selection-repair/FINDINGS.md)
- Original report SHA-256: `06394b52904f887fd3df79901fdf1f0318cace800bdd4007e34ecefbac7c3299`


Combined validation/rehearsal job 184287 was followed by scientific job 184374. The study completed 128 full episodes across 32 independent generated libraries and 702 candidates, with the repaired coarse-F64/fine-F2048 policy. Each episode performed twenty distinct synthesis/property experiments including six common initialization experiments.
The 32-library size was fixed by prospective combined-I/O bounds before outcomes; 64 was excluded by output volume, not by target timing or accuracy.
Delivery chronology: original whole128MiB admission remains NONPASS (padded estimate 207,191,694bytes). Before fresh contexts a separately reviewed delivery-only amendment allowed at most5 parts, each<=128MiB and aggregate<=256MiB, logical groups<=64MiB and HOME headroom384MiB. The amended estimate217,677,454bytes includes the registered multipart metadata allowance. Actual part/aggregate/inventory guards still apply. Inner rehearsal ZIP bound is256MiB; raw256MiB/RSS12GiB, policy, seeds, cohort, compute caps and0.01 tolerance are unchanged. This is prospective transport admission, not a retrospective pass or scientific result. The exact two-file I/O/lineage whitelist preserves the original diagnostic producer; six runtime files remain byte-identical. See STORAGE_AMENDMENT.md and versioned receipts.
Validation's actual independently audited return was102,370,240bytes across2 parts. The original 128MiB estimate nonpass remains preserved; a smaller realized return does not convert that historical prospective decision into a pass.

**The worthwhile combined claim and additional EI-specific interaction claim were not established at the registered count-20 endpoint.**

Near structure + repaired rollout had the lowest observed mean terminal regret. That ordering is descriptive; it does not establish worthwhile benefit, an EI-specific interaction or superiority to every baseline.

| Policy | Mean terminal confirmed simple regret | Finite-pool optima found |
|---|---:|---:|
| Composition EI | 0.481136 | 12/32 |
| Near structure + EI | 0.317097 | 16/32 |
| Composition repaired rollout | 0.369175 | 14/32 |
| Near structure + repaired rollout | 0.206278 | 20/32 |

The endpoint is R=max(Y_pool)-max(Y_acquired_after20), lower better. A/B require upper<-0.05; J requires upper<0. The worthwhile combined claim requires A AND B; the additional EI-specific structural increment requires A AND B AND J.

Saved whole-library paired bootstrap intervals use 20000 shared resamples, linear percentile limits 1/120 and 119/120, and Bonferroni-adjusted approximate simultaneous 95% coverage for the **three-comparison family**. This report performs no bootstrap resampling.

| Registered comparison | Mean | Approximate simultaneous interval | Threshold | Supported |
|---|---:|---|---:|---|
| A: Near rollout - composition rollout | -0.162897 | [-0.415097, 0.078484] | -0.05 | no |
| B: Near rollout - Near EI | -0.110820 | [-0.290805, 0.060255] | -0.05 | no |
| J: Structure-by-planning interaction | 0.001142 | [-0.332189, 0.379676] | 0.00 | no |

Both practical-effect intervals span the registered−0.05 threshold: neither worthwhile gain is established or excluded. Their uncertainty also spans zero. The interaction interval spans zero, so the study does not establish that EI specifically fails to exploit structure.


Descriptive baseline context (saved arm-mean differences, not additional primary gates):

| Difference from composition EI | Mean regret difference |
|---|---:|
| joint_near_ei-minus-composition_ei | -0.164039 |
| composition_rollout-minus-composition_ei | -0.111961 |
| joint_near_rollout-minus-composition_ei | -0.274859 |

J=(Near rollout-composition rollout)-(Near EI-composition EI). Negative J alone does not show worthwhile Near-rollout performance or superiority to the best baseline; harm in another arm can produce it. Even all gates passing is a registered policy interaction, not a unique causal explanation. Interpret all four absolute results and curves.

An interval spanning its threshold leaves that claim unresolved. Crossing zero is not equivalence; the 0.05 engineering threshold is not calibrated physical benefit. No earlier favorable checkpoint rescues count 20.

The actual pool optimum is in A for 22 libraries and B for 10; all were retained. 2/32 unique initial contexts already contained it. Arms and simulated futures do not increase the independent scientific sample count.

![Experiment 65 complete curves and three terminal comparisons](../studies/p5-candidate-selection-repair/planning_results.png)

Complete count curves are secondary. All arms share exact realized Y and the correct known property prior; structure arrives only after committing each counted material. No unselected actual Y/S enters planning. Target-only admission and the same-job full fake proof are in VALIDATION_FINDINGS.md.

This noiseless scalar-information Gaussian mechanism has a fixed mean gap, geometry, start and known hyperparameters. It does not establish universal dataset conditions, raw-spectrum encoder performance or physical XRD transfer. Negative approximate rollout does not provide an information-theoretic ceiling. Do not claim best-baseline superiority if Near rollout loses to composition EI. Experiment 64 and older failed gates remain unchanged.

The result informs a proposed next dataset-condition question, not automatic execution. No extra cohort, changed threshold, economics study or additional job follows.

Auditor provenance is retained in DIAGNOSTIC_AUDITOR_CORRECTION.md, VALIDATION_AUDITOR_CORRECTION.md, VALIDATION_CERTIFICATE_POLICY_EXPORT.md and the final independent certificates. Original failed auditor receipts, exact adapter/export corrections and unaugmented successful certificates remain preserved. These reporting/metadata corrections changed no experiment, recorded observation, acquisition, seed, statistical rule or scientific threshold.

Commitment storage is lossless: original full pre-query JSONL payloads are retained once, and history decisions reference their 1-based line and hash. Receipt events remain literal. The frozen independent audit checks expansion/roundtrip and all source hashes; this report does not resolve commitments into a new model or redraw any field. The 32-library cap and raw hard cap remains unchanged; the separate prospective multipart amendment is recorded above rather than attributed to lossless deduplication.

Exact-byte aliases are confined to the earlier timing-profile evidence, with logical inventory and hashes checked by the independent audit. The scientific/full-fake episode trees are not byte-aliased; their decision payload references are the separate lossless canonical-JSONL layout.

Evidence: frozen_validation/, frozen_science/, both independent audits and final source/artifact/scheduler audits, and complete saved records, histories, trajectories, source innovations and the retained raw-pair fantasy witnesses. Full-block hashes do not constitute independent arithmetic replay of every branch.

Actual scientific delivery: 2 independently audited ZIP parts, 85,552,180 aggregate bytes, reconstructing2,222 logical files. Delivery integrity is separate from the scientific effect gates above.
