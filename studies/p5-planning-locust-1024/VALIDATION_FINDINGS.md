# Experiment 64: target-only fixed-F1024 validation

Locust job 184079 completed the reviewed combined stage. Audited outcome: **NUMERICAL NONPASS**.

Fixed-F1024 did not complete the held-out numerical gates. This is numerical approximation evidence, not a twenty-experiment optimizer result.

F1024 was fixed prospectively. DEV is a first preflight gate, not tuning or an efficacy screen. All fields are fresh; Experiment 63's failed gates remain unchanged.

Before DEV or formal approval, 64 libraries were excluded by the prospective combined-output I/O bound: it exceeded the unchanged 256-MiB raw cap, while 32 fit the existing raw/ZIP caps. This is not a 64-library runtime, local-timing, numerical-accuracy or efficacy result. No storage or quota guard was relaxed.

Resource admission uses Locust target timings AND the prospective combined-I/O proof. Before DEV, the only admissible 32-library cohort must pass P(L)=120+1.25*L*sum(four eight-copy service times)<=4200 seconds AND the conservative combined-job estimate<=6600 seconds. No local timing prerequisite or post-outcome cohort change is allowed.

Saved sealed cohort: **32**. Stop reason: **fixed_F1024_final_numerical_nonpass_no_replacement_or_retuning**.

| Cohort | Target P(L), seconds | Combined maximum-work estimate, seconds | I/O admission | Overall admitted |
|---:|---:|---:|---|---|
| 64 | 3745.88 | 6413.08 | excluded prospectively: combined I/O bound | no (prospective I/O exclusion) |
| 32 | 1932.94 | 4600.13 | eligible subject to saved proof | yes |

The target projection is only one admission condition; the saved seal and audit also check the remaining numerical-work budget and reserve. The 64 row remains I/O-excluded even if its target runtime would fit.

Each context uses independent all-domain F512 broad nomination, F4096 fine nomination on top 16 union the one production nominee, and separate paired validation. The loss tolerance is 0.01 native units. Three looks at 16384/65536/262144 worlds use Student-t Bonferroni adjustment across **all ten contexts times three looks**. Independent antithetic-pair averages are the uncertainty units; only complete registered prefixes can certify a pass.

| Set / history | Model / count | First certificate, or final look (worlds) | Mean reference loss | Adjusted upper | Certified |
|---|---|---:|---:|---:|---|
| development / EI | composition / 6 | 16384 | -0.001462 | 0.009816 | yes |
| development / EI | near / 6 | 16384 | 0.001921 | 0.009374 | yes |
| heldout / EI | composition / 6 | 65536 | -0.000284 | 0.006739 | yes |
| heldout / EI | near / 6 | 16384 | -0.005917 | 0.004517 | yes |
| heldout / EI | composition / 12 | 262144 | 0.012938 | 0.016164 | no |

Recorded contexts: 5/10 (DEV 2/2; held out 3/8). Missing contexts are not passes. The table preserves first certifications and actual final nonpasses.

Unrecorded contexts: heldout/EI/near/12; heldout/EI/composition/18; heldout/EI/near/18; heldout/rollout/composition/12; heldout/rollout/near/12.
These are missing screen records, not a claim that every underlying fake field was unopened.

The fantasy objective retains all twenty experiments: simulate receipts through count 19, then integrate the final assay as incumbent+maxEI. Every actual scientific episode still performs its twentieth synthesis/property assay.

No completed full-cohort fake-rehearsal proof was recorded.

The reference is finite and approximate. Passing finite contexts does not establish exhaustive action optimality or uniform policy accuracy. A resource stop, numerical nonpass or fake-rehearsal failure provides no new full-episode efficacy, physical-transfer or information-ceiling conclusion. No automatic retry or follow-on follows.

Where histories are present, complete pre-query payloads are stored once in canonical JSONL, with 1-based line/hash references in history.decisions. Literal history.events are unchanged. The independent audit reconstructs and checks the full commitments; this saved-only report reads receipts/statistics without importing scientific runtime. No unique evidence is dropped. ZIP estimates remain empirical; the actual wrapper caps are unchanged.

The timing profile declares 158 exact-byte aliases. Its logical path/content-hash inventory is independently reconstructible; relative children resolve from original logical episode directories, not physical canonical parents. This profile-only aliasing does not replace the scientific/full-fake receipt files or remove unique elapsed summaries.

Evidence: validation_audit.json, validation_final_audit.json, frozen_validation/, saved validation_summary.json, cohort seal, pair-loss tapes, retained audited fantasy blocks and any full-rehearsal proof named in that summary.

Saved failed-context detail

The failed context was heldout EI-history composition at observed count 12 (8 experiments remaining). Production nominated 572 and the independent reference nominated 416. At 262144 validation worlds (131072 independent antithetic pairs), mean reference-minus-production full-horizon utility was 0.01293809, standard error 0.00109897, and the adjusted upper bound 0.01616384, above 0.01. This is failure to certify the tolerance, not a confident finding that the true deficit exceeds it. The reference candidate was absent from the fixed 24-action production shortlist. More fantasies alone cannot make that candidate selectable under the unchanged shortlist. Coverage is implicated, but no best-of-shortlist counterfactual was evaluated, so the failure cannot be attributed solely to coverage or Monte Carlo noise. This composition-only failure does not show that structural information is harmful.

![Saved numerical gates and failed-context validation prefixes](validation_results.png)

This figure displays saved numerical-certification statistics only, not optimization performance curves or a new scientific endpoint.
