# Experiment 64: fixed-F1024 planning on Locust

## Authority and prospective question

The researcher explicitly asked the factory to execute the latest recommendation. The exact scope is in `AUTHORIZATION.md`: at most **one combined target-hardware profiling/numerical-validation/fabricated-rehearsal Locust job**, followed by at most **one fresh scientific-comparison job** if its gates pass. Each stage permits at most three formal review passes. A submitted or uncertain start consumes that stage; there is no automatic replacement. Root owns factory orchestration, repository synchronization, independent review and numbered reporting. The exhausted historical factory connector is not restarted. Subsequent dataset-condition work is to be proposed from these results, not automatically executed.

This is a new prospective experiment. Experiment 63 remains unchanged: its F1024 setting passed one development context but was excluded by the registered local/target resource intersection; its held-out contexts and scientific comparison did not run. That motivates fixing F1024 here, but supplies no fresh validation or efficacy evidence. Removing local timing requirements and changing target resource limits does not retroactively change Experiment 63's outcome.

The question is whether a sufficiently validated, repeatedly updated finite-horizon planner and supporting structure improve confirmed property optimization over twenty experiments. The comparison can establish benefits conditional on this generator, prior, observation timing, initialization, horizon and approximate policies. It cannot identify universal dataset conditions, physical XRD transfer or a Bayes-optimal information ceiling.

## Fixed scientific mechanism and fresh worlds

Keep the 702-candidate domain: two independent regions A/B, each the full 351-row ternary grid of denominator 25, with exact zero cross-region covariance. Every arm knows means A=+1 and B=0. Within each region, independent unit-variance Matérn-5/2 components z and u have length scales 0.12 and 0.45. The latent diagonal is 1e-10; observation noise is zero. Let v be an independent copy of z, independently in each region. Define

`Y=[1+z_A+u_A,z_B+u_B]`, `S_near=[z_A,v_B]`.

Y is fixed across the four arms within a library. The correct common property prior is `Ky=blockdiag(Kz+Ku,Kz+Ku)`, with the stated mean; the near joint model additionally knows `Ks=blockdiag(Kz,Kz)` and `Kys=blockdiag(Kz,0)`. There is no encoder, fitted hyperparameter, empirical centering/scaling, new mean gap, altered coupling or target-dependent pool selection. Retain B-optimum, initial-optimum, ceiling, tie and adverse cases.

The initialization is exactly the previous globally fixed mirrored/interleaved three A plus three B schedule, start seed **2026120509**. Each actual episode performs exactly **20 distinct synthesis/property experiments**, including those six initial experiments. A structured arm receives its selected material's S only after committing its counted synthesis/property experiment. No unselected actual Y or S enters a model, acquisition, shortlist or fantasy. There are no standalone scans, uncounted closing assays, economic objectives or isolated additional-measurement efficacy gates.

Fresh scientific master is **2026120601**, with the selected prefix of library seeds **202612064000..202612064063**. Fresh fabricated master is **9026120601**, with library seeds **902612064000..902612064063**. Scientific fields and scientific episodes are generated only on Locust. Local checks use fabricated algebra/fixtures only; no local full-cohort timing prerequisite exists. Preserve the field stream construction: SHA-256 of UTF-8 `location|master|library|region/component`, first eight bytes as little-endian uint64, followed by PCG64. Planner seed is **2026120602**; scientific bootstrap seed is **2026120603**.

The prospective I/O admission below limits the actual scientific cohort and same-job fake rehearsal to the first **32 libraries**, ending at scientific seed **202612064031** and fake seed **902612064031**. The wider reserved namespace does not authorize extra cases.

## Four full policies and fixed fidelity

The four matched arms are `composition_ei`, `joint_near_ei`, `composition_rollout` and `joint_near_rollout`. The sole production fidelity is **F=1024**, fixed before fresh DEV or held-out access. There is no fidelity ladder or lower-fidelity rescue.

EI is analytic Gaussian expected improvement over every eligible candidate, with the known mean restored and the actual observed incumbent. Rollout is receding-horizon EI-base planning, recomputed after every actual receipt. Each hypothetical first experiment is followed by legitimate EI updates through the full remaining twenty-experiment budget, searching all eligible rows of the complete domain. Simulate hypothetical receipts through count 19, then return `b + max(EI_final)` from the count-19 posterior: exact conditional integration of the final hypothetical assay. This Rao–Blackwell estimator retains the expected confirmed-best objective after twenty experiments by iterated expectation. Every actual episode still performs and counts its twentieth assay; its final action is analytic EI. No unmeasured recommendation receives confirmed-performance credit. Reduced per-action variance need not reduce paired difference variance.

Keep the fixed 24-action first-action shortlist: eight global top-EI candidates; four highest target-posterior variances in each region; four highest total target IVRs in each region. IVR uses the current legitimate receipt covariance, Y alone or joint Y,S, summed over target rows; acquired Y rows have zero covariance. Deduplicate, fill to 24 from the global EI ranking, and break score ties by lowest global ID. Production chooses the largest estimated mean full-horizon terminal utility, exact ties by lowest global ID. No independent EI-confirmation phase or conservative EI fallback exists. Including the EI candidate does not remove finite-Monte-Carlo maximization bias or guarantee exact policy improvement. The shortlist is approximate, not exhaustive planning.

Use block-addressed antithetic integration: 32 independent normal vectors per block, followed by their negatives, pairing j with j+32. F1024 uses 16 blocks. A phase seed is the first eight SHA-256 bytes, interpreted little-endian, of `planning-v2|2026120602|library|model|observed_count|phase`; a block seed similarly hashes `planning-v2-block|phaseSeed|block_id`. PCG64(blockSeed) generates each block. Model keys are `composition` and `near`; phases are `production`, `broad`, `fine`, `validation`. Alternative first actions share conditional worlds within a phase; phases are independent. Merge results in block-ID order. Computational bundling may group at most four blocks without changing stream identities, antithetic units or arithmetic semantics. Never allocate all 262144 worlds at once.

## Target-only resource selection before DEV

The combined validation/rehearsal job has **8 CPUs, 16 GiB, 135 Slurm minutes and 7200 worker seconds**. The conditional scientific job has **8 CPUs, 16 GiB, 90 Slurm minutes and 4800 worker seconds**. Each worker uses one BLAS/OpenMP thread. These new prospective allocations do not rewrite earlier studies.

On Locust, use fake library **902612064003** to measure **eight complete timing copies of every arm at F1024** concurrently. Every copy completes all twenty experiments. Define each arm's service time as its eight-copy batch wall time divided by eight. Profile wall time, memory and I/O only; do not inspect efficacy to choose resources. Local benchmark timing is not an eligibility criterion.

**Prospective combined-I/O admission:** before fresh DEV access or formal approval, literal evidence-shape bounds showed that the 64-library combined validation/rehearsal output would exceed the unchanged **256-MiB raw-output cap**, while the 32-library bound fits the existing raw/ZIP limits. Therefore pin **max_science_libraries_by_io=32**. The 64-library candidate is excluded by this prospective I/O bound, **not** by observed target runtime, local timing, numerical accuracy or optimization outcomes. No raw-output, ZIP, HOME-quota or other storage guard is increased. The source-bound proof carries cohort-specific I/O bounds and the explicit cap; any displayed P(64) is not a runtime failure or an admissible cohort choice.

For the sole admissible cohort **L=32**, define `P(L)=120+1.25*L*sum(four arm service times)`. Before any DEV field is opened, seal this cohort only if its source-bound combined-I/O proof and BOTH timing gates pass:

- `P(L)<=4200 seconds` for the scientific allocation and subsequent complete fake rehearsal.
- `elapsed target profile + fixed conservative remaining numerical bound + P(L)<=6600 seconds`, including all ten maximum-look numerical checks, both rollout-history contexts and evidence I/O. The remaining 600 seconds protects the 7200-second process-group cap. Do not assume early passes to fit the maximum-work plan.

If 32 fails any admission gate, stop before DEV. No smaller cohort, later cohort/fidelity change, or extra profiling job is allowed. Target performance is measured before numerical accuracy outcomes; a resource estimate is not a runtime guarantee. The independently tested 0.01 accuracy requirement remains mandatory at fixed F1024.

## Fresh fixed numerical checks

F1024 is already fixed, so the two named DEV contexts are **first preflight gates, not tuning or efficacy screens**. Use fake library **902612064000**, composition then near, each on its own legitimate EI history at observed count 6. Both must pass before held-out access.

Held out, use fake library **902612064001** on own EI histories at counts 6,12,18, with composition then near at each count: six contexts. Then use fake library **902612064002**, composition then near on their own fixed-F1024 rollout histories at count 12: two contexts. These eight remain unopened until the two earlier gates pass. The fixed state order is therefore two DEV checks followed by these eight held-out checks. No setting or cohort is selected from their outcomes; any final nonpass stops the workflow.

At each context, independently evaluate all eligible first actions with **512 fantasies**, retain the top 16, then use an independent **4096-fantasy** fine search on their union with the **one fixed-F1024 production nominee**. Exact ties use lowest global ID. Nominate one reference action before validation. The broad finite-sample screening can omit a better action; this is a stronger approximate reference, not an exact optimizer oracle.

Use a separate paired validation stream at exactly three possible looks: **16384,65536,262144 worlds**, or **8192,32768,131072 independent antithetic-pair averages**. For each pair let d be reference-minus-production Rao–Blackwell utility, averaged across its two members. With n complete pairs, the upper bound is

`mean(d)+t.ppf(1-0.05/(10*3),df=n-1)*sd(d,ddof=1)/sqrt(n)`.

The numerical family is all **ten fixed contexts times three looks**, with unchanged native tolerance **0.01**. Early PASS is permitted only at a registered complete prefix when this upper bound is at most 0.01. Otherwise append new blocks through the next look, without replacing or dropping earlier pair IDs. There is no early futility rule, unadjusted repeated testing or extra sampling after the maximum. Identical production/reference actions have exactly zero difference and uncertainty. A final nonpass stops; later states are explicitly listed unrun. Preserve every performed prefix, pair count, estimate, uncertainty and first certificate. The Student-t/Bonferroni screen is approximate finite-context numerical evidence, not a uniform policy-error bound or an isolated-measurement optimization endpoint.

## Complete fake cohort in the same Locust job

After all ten checks pass, confirm the live remaining phase-one worker budget is at least `P(sealed L)+600 seconds`. Otherwise stop without beginning the fake cohort. Run the **entire sealed L-library, four-arm fake cohort on Locust inside this same job**, with the same F1024, initialization and twenty-count policies. The registered fabricated namespace may be reused only after the numerical selection/gates are sealed: this is timing/memory/I/O verification, not further tuning. There is no local timing prerequisite or post-outcome cohort fallback.

Require complete fake-cohort wall time at most **4200 seconds**, all expected episodes and receipts, and completion inside the overall **7200-second** process-group deadline. A subdeadline may be the smaller of 4200 and live remaining time minus 600. A timeout, incomplete cohort or resource nonpass stops before science. No replacement job follows. The next scientific job requires an independently audited complete numerical pass AND this complete target-hardware rehearsal, with exact source/config bindings and separate formal approval.

## Scientific endpoints and three-comparison family

The scientific cohort, if all gates pass, is the resource-sealed **32 libraries and 128 episodes**, each library with one globally fixed start and all four arms. Its size was restricted prospectively by combined I/O before outcomes, not chosen from effects. The endpoint is **terminal confirmed best-observed finite-pool simple regret after twenty experiments**, `R=max(Y_pool)-max(Y_acquired_after20)`; lower is better. Complete count-indexed regret/best-so-far curves are secondary; no earlier favorable horizon replaces the endpoint. Whole-library paired comparisons use native abstract GP units; optimum-region and ceiling cases are retained without filtering.

Let CE,NE,CR,NR denote terminal regret for composition EI, near EI, composition rollout and near rollout. Register:

1. **A=NR−CR**, worthwhile threshold −0.05.
2. **B=NR−NE**, worthwhile threshold −0.05.
3. **J=(NR−CR)−(NE−CE)**, interaction threshold 0; negative favors a larger structural benefit under rollout.

Use 20000 whole-library paired bootstrap resamples, sorting libraries by ascending registered scientific seed, `Generator(PCG64(2026120603))`, shared `integers(0,L,size=(20000,L),dtype=int64)` indices for every contrast, and `np.quantile(...,method='linear')` at exactly **1/120 and 119/120**. These are Bonferroni-adjusted approximate simultaneous 95% percentile intervals for the three-comparison family. Libraries are the independent units; arms, states, fake timing copies, observations and the fixed start do not increase n.

A **worthwhile combined comparison claim** requires both A and B upper endpoints strictly below −0.05. The prospective **EI-specific structural increment claim additionally requires J upper<0**. J alone does not establish worthwhile NR performance or superiority to the best baseline: it could reflect harm in another arm. Report all four absolute outcomes, all contrasts, curves and adverse effects; include NE−CE, CR−CE and NR−CE as descriptive secondary context. Even A/B/J passing is evidence for this registered policy interaction, not a unique causal explanation, universal necessity/sufficiency condition or physical transfer. Do not assert best-baseline superiority if NR loses to CE.

If a relevant interval spans its threshold, that claim is unresolved at the fixed precision cap; crossing zero is not equivalence. Report actual directions and magnitudes when intervals exclude the worthwhile effect or indicate harm. The 0.05 margin is an abstract engineering threshold, not a calibrated physical benefit. No additional cohort, changed threshold or follow-on optimization is automatic.

## Evidence, storage and closeout

Freeze runtime sources, configurations, resource bounds and review receipts before each submission. Commit each actual decision's acquired-history fingerprint, eligible set, shortlist, values, seeds, selected ID and tie information before returning Y/S. Scientific truth scoring occurs only after all policy histories are sealed. Save complete actual receipts and compact paired-loss tapes, block moments/hashes and predetermined fantasy audit samples. Algorithmic fantasy replay is allowed for independent verification, without scientific truth redraws. Hidden-field invariance, block/unsimplified-Gaussian equivalence, analytic final-fantasy integration and complete prefix checks remain required.

**Prospective lossless commitment layout:** retain every full pre-query decision exactly once in the adjacent `prequery_decisions.jsonl`. The original committed UTF-8 line bytes are unchanged. Only `history.decisions` is replaced by reference headers containing `step`, `next_experiment_index`, `candidate`, `state_before_sha256`, `vectors_sha256`, `decision_sha256` and `evidence_line_1based`. The history also carries `decision_payload_storage` with `format=canonical_prequery_jsonl_v1`, the relative JSONL path, its whole-file SHA-256, line count, `line_indexing=1-based` and `line_digest=SHA256 UTF8 complete line excluding newline`. All `history.events` remain literal and unchanged.

The independent reviewer resolver reconstructs every full decision from the declared line, checks the original commitment digest and reference headers, and verifies the whole-file hash/count and complete order. A fabricated roundtrip fixture must reproduce the original expanded semantic history; tampered hashes, line IDs or headers must be rejected. Both canonical payloads and reference histories remain in the source-bound logical inventory and archive manifest. This removes duplicate serialization only: no unique commitment, receipt, loss tape, audited branch or source evidence is discarded, rounded or downsampled. The saved-only report reads literal events for receipt descriptions and relies on the independently audited decision expansion; it imports no scientific runtime.

**Exact-byte timing-profile deduplication is used.** `production_profile.json.artifact_aliases` contains objects with `path`, `canonical_path`, `sha256` and `bytes`, all paths relative to the timing-profile folder. Its marker is `deduplication=equal_bytes_only_unique_data_retained`. Store identical bytes once; canonical targets are never deleted and aliases are one hop, not chains. Preserve every logical path, content hash, byte count and unique elapsed/summary record. The independent resolver must locate a history's adjacent commitments or audits from its **original logical directory**, then resolve each logical child through the alias map; the physical canonical blob's parent is not the logical origin. A fixture covers history and its adjacent JSONL aliased to different physical parents, and full reconstruction/tamper/roundtrip checks are required.

This exact-byte aliasing is limited to timing-profile evidence. Scientific and full-fake cohort trees retain their normal logical files apart from the canonical decision-reference layout above; their receipt events remain literal. No unique evidence is dropped. The final source-bound storage proof declares the actual layout and physical-byte accounting. Storage layout changes do not alter policies, observations, random streams, numerical gates, cohort or budgets. Pre-run high-entropy ZIP estimates are empirical planning evidence, not collected scientific results or guaranteed archive sizes. Fresh source-bound raw/ZIP evidence and the actual wrapper hard caps below remain mandatory; estimates do not authorize a larger archive or quota relaxation.

The prospectively fixed 32-library admission cap remains in place through these layout changes. Removing duplicate bytes does not reopen the excluded 64-library cohort or permit an outcome-dependent enlargement.

Require aggregate parent-plus-worker RSS at most **12 GiB**, raw output at most **256 MiB**, ZIP at most **128 MiB**, private scratch with at least **4 GiB free**, and fresh HOME headroom at least **256 MiB**. Whole-process-group timeouts terminate descendants before final hashing. Preserve source-bound failures, old archives and user changes; no historical cleanup, package installation, new external dataset or physical assay is authorized.

The closeout analyzes the bounded result and proposes the next dataset-condition question. It does not launch that proposal. A numerical/resource stop supplies no new full-episode efficacy evidence; a negative approximate-planner result is not an information-theoretic ceiling. Root keeps the P5 repository current with plans, exact-source receipts, outcomes and verified archives, and distinguishes GitHub issue IDs from experiment numbers.

## Phase-one source and resource freeze

The final prospective resource evidence is `validation_resource_profile.json`, SHA-256 **aca214e233a568b4ae363251ee1be2bd658775fe510a26b35e1765fdcfbde33a**. It binds the seven runtime sources below before/after/current and uses archived Locust E63 **timing packets only** as the initial resource bootstrap. Its fixed remaining numerical-work allowance is **2304.30729325 seconds**; its illustrative combined 32-library total is **4701.37548996 seconds**, within the 6600-second planning gate, without early-pass credit. These are source-bound estimates, not measured E64 target performance, a cohort seal or numerical certification. The actual E64 target profile and all admission gates must still pass before DEV.

The 32-library combined raw-output bound is **206262900 bytes**. The randomized high-entropy ZIP fixture with a 10% empirical cushion estimates **132171091 bytes**, below the 128-MiB hard cap; this is explicitly not a formal compression guarantee. The actual archive gate remains mandatory. The 64-library raw bound is **288523252 bytes**, above 256 MiB, so its exclusion remains prospective combined-I/O admission rather than target-runtime or accuracy evidence. The memory planning allowance is **6 GiB**, below the 12-GiB process-group bound. No storage cap was increased.

The validation configuration is `validation_config.json`, SHA-256 **4707ad9f494dca5d2b45c4e4346e307384241553194408ecf9eeb9fe0ed17bad**. The storage guard is `STORAGE_PROFILE.json`, SHA-256 **0bcaf652f53f8b45175fc871a1dadb7205a903687e716bf05f193b405537206d**. Both remain subject to fresh resource/headroom checks and separate independent stage approval.

| Runtime file | SHA-256 |
|---|---|
| generator.py | bb5bf873169fd5d5992882c7e074ef2cd38f99a01da7af6baa1fdd3d0251bf2e |
| joint_gp.py | 51b58ed6964e1744012d7774b57ab5674b22cec2458d4d3c2eae4599fa8f4c55 |
| rollout.py | bb20c3e3e6a7b32cc32115c4730b4cc6e733f8b2e0cd2bff8716ebdfc0a67830 |
| controller.py | 5d5ed100774c24460e0b469db69c8ccab57ba04bebcdda5490d6bca85048eb8f |
| worker.py | 1124d6d89f53467296d9c7fcbc47daec4c28b6bfd003e93c50b8fd35a7421587 |
| validation_worker.py | c7f41c3a5a5d0c472651a1f3bd4c2e80aecc9242cb9fc522dc672c3ac86b8ae6 |
| resource_fixture.py | 1291902c6875722685ae60dac433210866f2c01b97f6854cff92f8d604b4db4f |

**Status: finalized protocol ready for formal phase-one review, not execution approval.** No fresh DEV, held-out or scientific outcomes selected these rules. Review receipts remain separate from these files to avoid circular hashes. Conditional science still requires all ten numerical checks, the complete same-job target fake cohort, its independent audit and a separate exact-source scientific approval. No further scientific or storage-policy changes are part of this freeze.
