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

## Four full policies and fixed fidelity

The four matched arms are `composition_ei`, `joint_near_ei`, `composition_rollout` and `joint_near_rollout`. The sole production fidelity is **F=1024**, fixed before fresh DEV or held-out access. There is no fidelity ladder or lower-fidelity rescue.

EI is analytic Gaussian expected improvement over every eligible candidate, with the known mean restored and the actual observed incumbent. Rollout is receding-horizon EI-base planning, recomputed after every actual receipt. Each hypothetical first experiment is followed by legitimate EI updates through the full remaining twenty-experiment budget, searching all eligible rows of the complete domain. Simulate hypothetical receipts through count 19, then return `b + max(EI_final)` from the count-19 posterior: exact conditional integration of the final hypothetical assay. This Rao–Blackwell estimator retains the expected confirmed-best objective after twenty experiments by iterated expectation. Every actual episode still performs and counts its twentieth assay; its final action is analytic EI. No unmeasured recommendation receives confirmed-performance credit. Reduced per-action variance need not reduce paired difference variance.

Keep the fixed 24-action first-action shortlist: eight global top-EI candidates; four highest target-posterior variances in each region; four highest total target IVRs in each region. IVR uses the current legitimate receipt covariance, Y alone or joint Y,S, summed over target rows; acquired Y rows have zero covariance. Deduplicate, fill to 24 from the global EI ranking, and break score ties by lowest global ID. Production chooses the largest estimated mean full-horizon terminal utility, exact ties by lowest global ID. No independent EI-confirmation phase or conservative EI fallback exists. Including the EI candidate does not remove finite-Monte-Carlo maximization bias or guarantee exact policy improvement. The shortlist is approximate, not exhaustive planning.

Use block-addressed antithetic integration: 32 independent normal vectors per block, followed by their negatives, pairing j with j+32. F1024 uses 16 blocks. A phase seed is the first eight SHA-256 bytes, interpreted little-endian, of `planning-v2|2026120602|library|model|observed_count|phase`; a block seed similarly hashes `planning-v2-block|phaseSeed|block_id`. PCG64(blockSeed) generates each block. Model keys are `composition` and `near`; phases are `production`, `broad`, `fine`, `validation`. Alternative first actions share conditional worlds within a phase; phases are independent. Merge results in block-ID order. Computational bundling may group at most four blocks without changing stream identities, antithetic units or arithmetic semantics. Never allocate all 262144 worlds at once.

## Target-only resource selection before DEV

The combined validation/rehearsal job has **8 CPUs, 16 GiB, 135 Slurm minutes and 7200 worker seconds**. The conditional scientific job has **8 CPUs, 16 GiB, 90 Slurm minutes and 4800 worker seconds**. Each worker uses one BLAS/OpenMP thread. These new prospective allocations do not rewrite earlier studies.

On Locust, use fake library **902612064003** to measure **eight complete timing copies of every arm at F1024** concurrently. Every copy completes all twenty experiments. Define each arm's service time as its eight-copy batch wall time divided by eight. Profile wall time, memory and I/O only; do not inspect efficacy to choose resources. Local benchmark timing is not an eligibility criterion.

For L=64, then L=32, define `P(L)=120+1.25*L*sum(four arm service times)`. Before any DEV field is opened, choose and seal the first cohort satisfying BOTH:

- `P(L)<=4200 seconds` for the scientific allocation and subsequent complete fake rehearsal.
- `elapsed target profile + fixed conservative remaining numerical bound + P(L)<=6600 seconds`, including all ten maximum-look numerical checks, both rollout-history contexts and evidence I/O. The remaining 600 seconds protects the 7200-second process-group cap. Do not assume early passes to fit the maximum-work plan.

If neither cohort fits, stop before DEV. No cohort below 32, no later cohort/fidelity change, and no extra profiling job is allowed. Target performance is measured before numerical accuracy outcomes; a resource estimate is not a runtime guarantee.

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

The scientific cohort is the resource-sealed 64 libraries (256 episodes), otherwise 32 (128 episodes), each with one globally fixed start and four arms. The endpoint is **terminal confirmed best-observed finite-pool simple regret after twenty experiments**, `R=max(Y_pool)-max(Y_acquired_after20)`; lower is better. Complete count-indexed regret/best-so-far curves are secondary; no earlier favorable horizon replaces the endpoint. Whole-library paired comparisons use native abstract GP units; optimum-region and ceiling cases are retained without filtering.

Let CE,NE,CR,NR denote terminal regret for composition EI, near EI, composition rollout and near rollout. Register:

1. **A=NR−CR**, worthwhile threshold −0.05.
2. **B=NR−NE**, worthwhile threshold −0.05.
3. **J=(NR−CR)−(NE−CE)**, interaction threshold 0; negative favors a larger structural benefit under rollout.

Use 20000 whole-library paired bootstrap resamples, sorting libraries by ascending registered scientific seed, `Generator(PCG64(2026120603))`, shared `integers(0,L,size=(20000,L),dtype=int64)` indices for every contrast, and `np.quantile(...,method='linear')` at exactly **1/120 and 119/120**. These are Bonferroni-adjusted approximate simultaneous 95% percentile intervals for the three-comparison family. Libraries are the independent units; arms, states, fake timing copies, observations and the fixed start do not increase n.

A **worthwhile combined comparison claim** requires both A and B upper endpoints strictly below −0.05. The prospective **EI-specific structural increment claim additionally requires J upper<0**. J alone does not establish worthwhile NR performance or superiority to the best baseline: it could reflect harm in another arm. Report all four absolute outcomes, all contrasts, curves and adverse effects; include NE−CE, CR−CE and NR−CE as descriptive secondary context. Even A/B/J passing is evidence for this registered policy interaction, not a unique causal explanation, universal necessity/sufficiency condition or physical transfer. Do not assert best-baseline superiority if NR loses to CE.

If a relevant interval spans its threshold, that claim is unresolved at the fixed precision cap; crossing zero is not equivalence. Report actual directions and magnitudes when intervals exclude the worthwhile effect or indicate harm. The 0.05 margin is an abstract engineering threshold, not a calibrated physical benefit. No additional cohort, changed threshold or follow-on optimization is automatic.

## Evidence, storage and closeout

Freeze runtime sources, configurations, resource bounds and review receipts before each submission. Commit each actual decision's acquired-history fingerprint, eligible set, shortlist, values, seeds, selected ID and tie information before returning Y/S. Scientific truth scoring occurs only after all policy histories are sealed. Save complete actual receipts and compact paired-loss tapes, block moments/hashes and predetermined fantasy audit samples. Algorithmic fantasy replay is allowed for independent verification, without scientific truth redraws. Hidden-field invariance, block/unsimplified-Gaussian equivalence, analytic final-fantasy integration and complete prefix checks remain required.

Require aggregate parent-plus-worker RSS at most **12 GiB**, raw output at most **256 MiB**, ZIP at most **128 MiB**, private scratch with at least **4 GiB free**, and fresh HOME headroom at least **256 MiB**. Whole-process-group timeouts terminate descendants before final hashing. Preserve source-bound failures, old archives and user changes; no historical cleanup, package installation, new external dataset or physical assay is authorized.

The closeout analyzes the bounded result and proposes the next dataset-condition question. It does not launch that proposal. A numerical/resource stop supplies no new full-episode efficacy evidence; a negative approximate-planner result is not an information-theoretic ceiling. Root keeps the P5 repository current with plans, exact-source receipts, outcomes and verified archives, and distinguishes GitHub issue IDs from experiment numbers.

**Status: prospective protocol, not execution approval.** Final source/config/resource pins, stage-specific orchestration checks and independent review remain required. No fresh DEV, held-out or scientific results have selected these rules.
