# P5 experiment history

## Current state

Multiple synthetic optimization studies have completed; they have not established a reliable general advantage on measured materials. No physical measurement has run. The latest revised planning validation completed on 2026-12-05 and stopped before its scientific comparison. See reports/current-state-2026-12-05.md and the dated records below. Earlier proposed protocols are retained as history.

## Property-free Synthetic D pilot

A local pilot assessed PIMA-style cluster stability and phase fraction fidelity using composition and XRD. See the [pilot report](experiments/synthetic-d-pima-clusters.md).

## Property-free Synthetic D Phase 1

The factory reviewer accepted the revised low-budget design (design-63d2fdfdf52c46878f9acc1ed59d52be). The eight-block local charter was approved. Six blocks were logged to MLflow. Block 7 wrote a complete worker response before the controller reported a timeout and halted the charter. The preserved ledger and a checked receipt record the recovered response. The separately approved one-block continuation completed the final 40-spectrum history on 2026-12-02 at 23:52:56 UTC (MLflow c3cf2af76c264510aaec5a25437b3a08). All 168 pipelines succeeded across the combined responses. PCA plus ridge led the 40-pair endpoint and the harder-benchmark gate passed on all four maps. See the [combined result](experiments/p5-phase1-structure-results.md). See the [Phase 1 protocol](experiments/p5-phase1-structure.md).

## Property-free follow-up program

Experiment 01 completed 144 fits. Three of four Synthetic D maps passed
the shifted-spectrum benchmark check. One passed the full PIMA advancement
gate, closing the peak-shift comparison. See the
[Experiment 01 results](experiments/p5-exp01-peak-shift-results.md).

Experiment 02 completed 48 final pipelines. Direct kernel ridge beat
PIMA K=1 and frozen PCA+ridge at both pair budgets on all four fresh maps.
The reviewed decision carries kernel ridge forward. See the
[Experiment 02 results](experiments/p5-exp02-fresh-forecast-results.md) and
[program ledger](experiments/p5-follow-up-program.md).

The [eight-slot structure program](programs/p5-structure-eight.md) uses one budget approval and carries the reviewed acquisition-policy comparison as its first experiment. Its result informs the next draft under the eight-slot remaining budget.

## Required record for each future run

Record the issue number, UTC start/completion, immutable P4 data and source revisions, artifact hashes, plan ID, MLflow run ID if applicable, Git revisions, exact method/configuration, seeds/starts, observed results, uncertainty intervals, interpretation limits, deviations, and rationale for the next method change. Link to the approval-gated charter and preserve all arms including controls.


## Current controlled studies and revised validation — 2026-12-05

Historical numbered programs through Experiment55 are preserved and are not reopened. Subsequent custom blocks include realistic synthetic generation, representation diagnostics, repeated full-budget KG, fixed synthesis-count comparisons, controlled structural-information conditions and information-location comparisons. Current summaries, exact source snapshots and verified standalone archives are indexed in reports/current-state-2026-12-05.md and artifacts/manifest.json.

The conditions study verified that correlation can be redundant and that nonredundant structure can change predictive posteriors without an established terminal20-experiment gain. The information-location study completed256episodes across64independent generated worlds; Near mean regret0.3169 versus composition0.4001 and Far0.3539, while both simultaneous intervals crossedzero. Its scientific claim remains unresolved. The initial planning attempt stopped before scientific execution because numerical precision upper0.0281 exceeded0.01; preserve that failed gate and zero-science status.

The researcher now authorized revised streamed numerical validation followed, if it passes reviewed numerical/resource requirements, by a fresh full four-arm EI/rollout with/without structure comparison. New study studies/p5-planning-validation-v2. At authorization the status was implementation and review. The completed result is recorded below. The fixed twenty-synthesis/property-experiment endpoint, characterization-after-selection rule and no-economics priority remain. New outcomes will be appended after independent verification.


## Revised planning validation completed; scientific comparison not launched — 2026-12-05

Locust job183012 completed0:0 in8m15s, with8CPUs/16GiB and aggregate process-group peak2641289216bytes. Formal validation approval passed on review2/3;48 source-bound implementation/audit fixtures passed. FreezeSHA c313703e880e90db1a308423433b079b1a6687aad4cc40a49cbb9867297aeb61. Collection/finalization passed392 artifact, source, process-group, storage and scheduler checks. Independent frozen-verifier audit reproduced the protocol stop with evidence integrity verified.

Composition development certified F64/256/1024. Near development certified only F1024; final reference-minus-production loss at F64 was0.0313563 (adjusted upper0.0341936), F2560.0289848 (upper0.0318419), exceeding tolerance0.01. F1024 passed this development case (first-look upper0.00228542), but the prospectively source-bound local full20 timing excluded it: completed-arm lower-bound projection2420.97s for32libraries exceeds2000s. Both local and Locust profiles admitted onlyF64/256 at32. No fidelity met both accuracy and resource conditions. No selected fidelity, held-out state access, scientific field generation or scientific comparison job followed.

This is a numerical-approximation/resource feasibility stop, not scientific evidence against structural information, planning or a generally useful optimizer. The low-fidelity mean loss near0.03 is not merely insufficient uncertainty precision on this context; the finite approximate reference and untested held-out/full-episode behavior still limit inference. No economic investigation, isolated-step performance endpoint, threshold relaxation, replacement run or old-grant reset follows. This bounded workflow is closed with zero scientific comparison episodes and no active stage job.

Readable reports: studies/p5-planning-validation-v2/FINDINGS.md, VALIDATION_FINDINGS.md, POST_RUN_REVIEW.md. Complete exact-source/evidence delivery is indexed by artifacts/manifest.json and the study delivery receipt. Publication covers current source, reviewed configuration, retained pair losses, audited branches, complete Locust outputs and preserved resource attempts; no scientific results were regenerated.


## Report-numbering backfill — 2026-12-06

Published a repository-wide index and numbered reports for Experiments 1–63. Numbers 1–55 preserve the historical sequence; labels 56–63 identify the eight previously unnumbered custom study records retrospectively. This is an editorial backfill with zero new scientific executions. Failed E48, diagnostic/preflight stops and unchanged archive evidence remain explicit. See experiments/INDEX.md and experiments/NUMBERING.md.


## Experiment 64 authorized — 2026-12-06

The researcher requested "have the factory do this", authorizing the new target-only fixedF1024 validation/rehearsal and conditional four-arm scientific comparison. The study preserves Experiment63 and all previous grants. Fresh namespaces, unchanged702-candidate law,20 synthesis/property counts, numerical tolerance.01 and worthwhile margin.05 are fixed prospectively. The primary family includes the policy-by-structure interaction. One combined135-minute/7200-second validation job and one conditional90-minute/4800-second science job,8CPUs/16GiB each, maximum3formalreviewpasses perstage. No automatic replacement or additional dataset-condition studies. [Numbered report](experiments/0064-p5-planning-locust-1024.md) and [authorization](studies/p5-planning-locust-1024/AUTHORIZATION.md).


## Experiment 65 authorized — 2026-12-07

The researcher requested "do this please", authorizing one bounded diagnosis and candidate-selection repair cycle following Experiment64. The saved failure is development evidence only; fresh namespaces and unchanged0.01 accuracy tolerance precede conditional four-arm full20 science. Budget: one8CPU16GiB45min/2400s diagnostic, one225min/12600s combined profile/validation/fullfake, and one conditional135min/7200s scientific job; maximum3formalreviews perstage, no automatic replacement. See [numbered report](experiments/0065-p5-candidate-selection-repair.md) and [authorization](studies/p5-candidate-selection-repair/AUTHORIZATION.md).


## Experiment 65 closed — 2026-12-07

Experiment65 completed the single authorized repair cycle: saved-state diagnostic184246, fresh numerical validation/full rehearsal184287 and scientific comparison184374. All10 numerical contexts certified the unchanged0.01 threshold;128 full20 scientific episodes across32 libraries completed. Near structure plus repaired rollout had the lowest mean final regret0.206278, but A/B intervals crossed bothzero and the registered−0.05 threshold; interactionJ was unresolved. No registered efficacy claim was established or excluded. This is a known-prior synthetic result, with no physical-transfer claim or automatic extension.


## Research objective shifted — 2026-12-07

The researcher now prioritizes identifying when datasets benefit from using structural characterization for optimization, and ideally why. Future proposals should identify testable dataset/observation conditions, mechanisms and failure boundaries, rather than require a preferred acquisition or representation to win. See [current research direction](RESEARCH_DIRECTION.md). This is an objective/planning change with zero new experiment starts or budget; Experiment65 and older grants remain closed. All historical evidence is preserved.


## Experiment 66 authorized — 2026-12-07

The researcher requested "do this please" after the agents recommended fixed-EI shared-unknown-pattern learning. One bounded prerequisite/development/resource allocation and one conditional fresh full20 science allocation are authorized, each8CPU/16GiB/90Slurmmin/4800worker seconds; max3formalreviews perstage, no replacements. Preflight fixes initial-prior identifiability, DEV64 variance-only selection128/256 orSTOP, and full256-library resource proof before confirmation. See [authorization](studies/p5-shared-pattern-learning/AUTHORIZATION.md) and [numbered report](experiments/0066-p5-shared-pattern-learning.md).


## Experiment 66 delivery-only continuation — 2026-12-07

The existing researcher instruction to carry out the shared-pattern study covers the separately reviewed operational continuation in [OPERATIONAL_AMENDMENT.md](studies/p5-shared-pattern-learning/OPERATIONAL_AMENDMENT.md). Preserve job184776 and its audited resource_nonpass: prior and maximum256-library rehearsal passed, only the combined archive projection failed; DEV and science were unopened. Replace the unused90-minute scientific allocation with DEV45 and conditionalSCI45 at8CPU16GiB each,2400worker seconds each. Together with the original90-minute/4800-second preflight, the amended maximum remains180Slurmminutes and9600worker seconds; at most3allocations total. This is a prospective operational exception to the original two-job routing, not a relabeling of its nonpass or an increase in the computing ceiling. Use the new separately bound continuation driver/admission and384MiB archive/HOME512 profile, keeping every original scientific source/SPEC/seed/variance-sizing/endpoint rule unchanged. No prior or resource field rerun, no replacement starts, no mean-based sizing, no sample extension or scientific retuning. DEV64 must be independently audited before conditionalSCI128/256; a power or execution nonpass ends continuation. Each new stage needs exact technical review, at most3passes, and fresh quota verification. Older remote result containers listed in historical_container_delete_receipt.json and the retired preflight copies listed in reclaim_e66_delete_receipt.json were reclaimed only after full GitHub member/hash verification; all original local containers remain available. Restore future historical inputs from local originals or verified GitHub evidence rather than assume those remote paths still exist.


## Experiment 66 closed — 2026-12-07

Experiment66 is complete. Jobs184776,184809 and184817 each ran once and completed successfully. The original archive-planning nonpass remains unchanged; the separately reviewed delivery-only continuation preserved all scientific code and rules within the same180-minute/9600-worker-second ceiling. DEV64 selected256 fresh scientific libraries; all1024 full20 episodes and independent audits passed. Shared-structure EI minus property-only EI mean terminal regret was−0.005367, approximate95% interval[−0.029920,+0.018591]. The registered0.05-unit worthwhile gain is excluded at this approximate precision; smaller benefit versus no benefit remains unresolved. Early parameter learning improved, while property-only learning largely caught up bycount20; this is descriptive mechanism evidence, not a unique causal explanation or universal dataset rule. All authorizations in this cycle are exhausted: do not reopen stages, add cohorts, change scientific thresholds or reset historical programs without a new researcher instruction. See studies/p5-shared-pattern-learning/CLOSURE.json and the numbered report.


## Post-Experiment 66 interpretation and GitHub update — 2026-12-07

The researcher discussion clarified that E66 uses exact posterior averaging over two preset length scales, with all property observations contributing to both component predictions and pattern learning. Continuous MAP fitting was deliberately excluded and remains untested by E66. The information pathway is built into the simulator; early learning and changed choices did not establish the predefined worthwhile terminal benefit or a real-dataset condition. The proposed frozen-learning ablation is an unexecuted, deliberately non-Bayesian mechanism diagnostic; discussion and this publication update authorize no new experiment. Updated the README, research direction, problem overview and agent guidance, and added [the current state report](reports/current-state-2026-12-07.md). Original protocols, numbered scientific reports, results and archives remain unchanged.


## Automatic experiment publication policy — 2026-12-07

The researcher requested that GitHub be updated after every experiment. Enabled the shared factory commit/push/remote-verification workflow using a publication sidecar for jonmui28/P5 branch main, with exact overview/metadata paths and explicit declarations for additional study evidence. Added [publication policy](PUBLICATION_POLICY.md) and agent guidance: finish audits, analysis, numbered reports and overview updates, synchronize before closing, retain a pending receipt on failure and retry without new measurements. This administrative change does not alter any experiment result, frozen protocol, start count or budget.

## Experiment 67 closed — 2026-12-08

Experiment 67 did not support both registered claims: the high-score structural effect was -0.010925 (simultaneous interval [-0.035007, +0.011705]) and the high-minus-low effect interaction was -0.019864 ([-0.049773, +0.007898]). The predefined 0.05-unit high-group gain was excluded; the interaction remained unresolved. Both optimizers updated continuously through twenty matched property experiments. The result concerns this fixed six-pair diagnostic, calibrated threshold and synthetic model; it does not establish a physical mechanism or a real-dataset selection rule.

The researcher authorized the six-pair diagnostic follow-up. See the [numbered report](experiments/0067-p5-six-pair-diagnostic.md), [design](studies/p5-six-pair-diagnostic/DESIGN.md) and [final review](studies/p5-six-pair-diagnostic/POST_RUN_REVIEW.md).

## Experiment 68 closed — 2026-12-09

Experiment 68 compared 0, 1 and 8 acquired structural fields across 512 fresh paired libraries. The eight-minus-zero terminal regret effect was +0.005278 (simultaneous interval [-0.015242, +0.026593]); the predefined 0.05-unit worthwhile gain was excluded. The eight-minus-one increment was +0.006151 ([-0.010916, +0.024031]), classified unresolved. All three policies completed twenty matched synthesis/property experiments. This synthetic study isolates a shared covariance mechanism under known kernels. Physical validation and applicability to other datasets remain open.

The researcher authorized the structural information-strength comparison. See the [numbered report](experiments/0068-p5-information-strength.md), [design](studies/p5-information-strength/DESIGN.md) and [final review](studies/p5-information-strength/POST_RUN_REVIEW.md).

## Experiment 69 closed — 2026-12-09

Experiment 69 compared global and regional pattern sharing across 256 paired libraries. The regional source effect after 20 measurements was -0.037419 (simultaneous interval [-0.077335, -0.000668]); the predefined 0.05-unit worthwhile gain was unresolved. The regional interval lies entirely below zero, supporting a favorable effect direction. The regional-minus-global source-effect interaction was -0.018649 ([-0.065528, +0.025939]), classified unresolved. All four policies learned continuously. This study tests regional transfer under fixed known kernels and acquired-only structure; physical relevance and broader dataset conditions remain open.

The researcher authorized the regional-pattern comparison. See the [numbered report](experiments/0069-p5-regional-pattern-transfer.md), [design](studies/p5-regional-pattern-transfer/DESIGN.md) and [final review](studies/p5-regional-pattern-transfer/POST_RUN_REVIEW.md).

## Experiment 70 closed — 2026-12-10

Experiment 70 completed 96 full twenty-measurement replays on the 921-material FeCoNi archive. Across the 32 fixed starts, intact-XRD minus composition mean regret was +0.184613 mT (strict −0.05 mT engineering criterion unmet). Intact minus local-shuffled XRD was +0.074312 mT (strict zero criterion unmet). These are descriptive outcomes for one reused archive. The study tests history-only spectral covariance evidence with repeated empirical model fitting. Independent-material transfer and a physical structural mechanism remain open.

The researcher authorized the acquired-XRD feasibility comparison. See the [numbered report](experiments/0070-p5-feconi-acquired-xrd.md), [design](studies/p5-feconi-acquired-xrd/DESIGN.md) and [final review](studies/p5-feconi-acquired-xrd/POST_RUN_REVIEW.md).

## Experiment 71 closed — 2026-12-11

Experiment 71 completed measured HTEM and controlled spectral-readout replays with twenty matched measurements. Wafer 6701 intact-minus-composition regret -0.079813 eV and intact-minus-local-shuffle -0.159625 eV (combined descriptive criterion met). All of its mean gain over composition comes from one of sixteen starts, with 15 terminal ties. Wafer 7269 intact-minus-composition regret +0.011000 eV and intact-minus-local-shuffle +0.011000 eV (combined descriptive criterion unmet). The adverse mean difference comes from one start, with 15 terminal ties. Composition reaches the recorded optimum in 15/16 starts. In the synthetic benchmark, the worthwhile visible-source gain was excluded, its independent-readout contrast was unresolved, and its visibility contrast was unresolved. Measured conclusions describe fixed starts on two related wafers. Synthetic conclusions concern the registered generator and fitted model.

The researcher authorized the HTEM replay and synthetic benchmark. See the [numbered report](experiments/0071-p5-htem-xrd-bridge.md), [design](studies/p5-htem-xrd-bridge/DESIGN.md) and [final review](studies/p5-htem-xrd-bridge/POST_RUN_REVIEW.md).

## Experiment 72 closed — 2026-12-11

Experiment 72 completed 744 matched optimization episodes across 31 fresh HTEM Co–Ni–Zn–O depositions. On the designated starts, 2 wafers met the initial XRD information and headroom condition and 29 did not. Intact-minus-composition regret averaged -0.1075 eV and intact-minus-shuffle regret averaged -0.1075 eV in the condition-positive category. One condition-positive wafer accounts for the mean difference against composition. The difference in intact-minus-composition regret between condition categories was -0.0680 eV (positive category minus negative category). The category counts limited the analysis to descriptive comparisons. The study covers one HTEM chemistry and provider lineage.

[Numbered report](experiments/0072-p5-fresh-wafer.md) · [Independent review](studies/p5-fresh-wafer/POST_RUN_REVIEW.md)


## Experiment 73 closed — 2026-12-11

Experiment 73 replayed five policies across 32 matched starts on 106 KIT oxide samples. At 20 measurements, peak XRD changed mean regret by 0.0000 eV versus composition EI, -0.0319 eV versus raw XRD, and 0.0000 eV versus locally shuffled peak XRD. The three registered criteria did not jointly pass.

[Numbered report](experiments/0073-p5-kit-xrd-representation.md) · [Independent review](studies/p5-kit-xrd-representation/POST_RUN_REVIEW.md)


## Experiment 74 closed — 2026-12-11

Experiment 74 tested two early XRD diagnostics on archived results from 31 HTEM wafers. Training on 18 wafers from 2010 and evaluating on 13 from 2012, adding the XRD information score lowered mean absolute error versus headroom alone for 0 of the two terminal comparisons and versus the training mean for 0 of two. Composition-only EI had zero terminal regret on 14 of the 31 designated starts.

[Numbered report](experiments/0074-p5-xrd-dataset-conditions.md) · [Independent review](studies/p5-xrd-dataset-conditions/POST_RUN_REVIEW.md)


## Experiment 75 closed — 2026-12-11

Experiment 75 completed 3,072 synthetic optimization episodes across 512 paired libraries. At twenty measurements, the informative source changed mean regret by -0.0498 with a flat public mean and +0.0006 with a concentrated public mean. The difference between effects was -0.0504 in synthetic property units. The registered joint claim was not established.

[Numbered report](experiments/0075-p5-structure-opportunity.md) · [Independent review](studies/p5-structure-opportunity/POST_RUN_REVIEW.md)


## Experiment 76 closed — 2026-12-11

Experiment 76 ran 160 full-budget replays on 221 matched sites of one Sm–Fe–V wafer. At 20 measurements, raw and peak XRD changed mean regret relative to composition EI by -36.894 and -36.132 kA/m. Their differences from their own locally shuffled controls were +0.633 and +0.484 kA/m.

[Numbered report](experiments/0076-p5-smfev-xrd.md) · [Independent review](studies/p5-smfev-xrd/POST_RUN_REVIEW.md)


## Experiment 77 closed

Experiment 77 completed 320 replays on one Sm–Fe–V wafer. After 20 measurements, mean intact-minus-composition regret was -36.894 kA/m and intact-minus-mean-local-shuffle regret was +0.679 kA/m. The joint descriptive criterion was not met.

[Numbered report](experiments/0077-p5-pairing-replication.md) · [Independent review](studies/p5-pairing-replication/POST_RUN_REVIEW.md)


## Experiment 78 closed

Experiment 78 completed 320 replays on the 177-site HTEM 10793 library. After 20 measurements, mean intact-minus-composition regret was -0.00106 eV and intact-minus-mean-local-shuffle regret was -0.00066 eV. The joint descriptive criterion was met. Both differences were small, and each mean changed sign in at least one leave-one-start-out check.

[Numbered report](experiments/0078-p5-htem-10793-pairing.md) · [Independent review](studies/p5-htem-10793-pairing/POST_RUN_REVIEW.md)


## Experiment 79 closed

Experiment 79 completed 880 replays on 22 Zn–Sn–N HTEM libraries. At 20 measurements, mean intact-minus-composition regret was +0.00203 eV and intact-minus-mean-local-shuffle regret was +0.00472 eV. The frozen information-plus-headroom model did not beat both comparators.

[Numbered report](experiments/0079-p5-znsnn-cohort-replication.md) · [Independent review](studies/p5-znsnn-cohort-replication/POST_RUN_REVIEW.md)


## Experiment 80 closed

Experiment 80 completed 4,096 independent synthetic worlds and 20,480 full-budget replays. With known coupling, the coupled source changed mean final regret by -0.0009 versus composition EI. Fitting coupling from acquired observations raised mean regret by 0.0026. Known capability was excluded at the registered 0.05 threshold, and learned benefit was excluded at the registered 0.05 threshold.

[Numbered report](experiments/0080-p5-coupling-learnability.md) · [Independent review](studies/p5-coupling-learnability/POST_RUN_REVIEW.md)


## Experiment 81 closed

Experiment 81 completed 4,096 independent synthetic worlds and 20,480 full-budget replays. With known coupling, the coupled source changed mean final regret by -0.0360 versus composition EI. Fitting coupling from acquired observations lowered mean regret by 0.0213. Known capability was excluded at the registered 0.05 threshold, and learned benefit was excluded at the registered 0.05 threshold.

[Numbered report](experiments/0081-p5-batch-transfer-opportunity.md) · [Independent review](studies/p5-batch-transfer-opportunity/POST_RUN_REVIEW.md)


## Experiment 82 closed

Experiment 82 compared 0.80 and 0.96 coupling on 2,048 matched synthetic worlds. The increase in coupling added +0.0231 in mean final-regret gain with known coupling and +0.0300 with learned coupling. Both paired 95% intervals excluded zero. At 0.96, gains over composition EI were +0.0586 for known coupling and +0.0531 for learned coupling. The registered joint strength and practical-gain criterion was unresolved for known coupling and unresolved for learned coupling at the 0.05 margin.

[Numbered report](experiments/0082-p5-conditional-coupling-strength.md) · [Independent review](studies/p5-conditional-coupling-strength/POST_RUN_REVIEW.md)


## Experiment 83 closed

Experiment 83 completed 640 replays on two disjoint measured Ba–Cu–S pools. At measurement 20, intact-minus-composition mean regret was -0.07728 eV in pool A and +0.00031 eV in pool B. Intact-minus-shuffled mean regret was -0.00849 and +0.00025 eV. Pool A cleared both registered margins after every single-start omission. Composition EI left insufficient room to clear the direct margin in pool B.

[Numbered report](experiments/0083-p5-bacus-cross-process-search.md) · [Independent review](studies/p5-bacus-cross-process-search/POST_RUN_REVIEW.md)


## Experiment 84 closed

Experiment 84 completed 320 replays on one 308-site Ba–Cu–S search task. Intact-minus-composition mean final regret was -0.00094 eV, and intact-minus-shuffled mean final regret was -0.00051 eV. Composition EI mean final regret was 0.00437 eV. Composition EI left too little mean final regret to reach the registered direct margin.

[Numbered report](experiments/0084-p5-bacus-seven-context-search.md) · [Independent review](studies/p5-bacus-seven-context-search/POST_RUN_REVIEW.md)


## Experiment 85 closed

Experiment 85 completed 608 matched replays comparing fixed peak descriptors and raw PCA1. In primary pool A, peak minus raw pairing gain was -0.01828 eV. The intact-search contribution was -0.00725 eV and the shuffle-control contribution was -0.01103 eV. Raw PCA1 had the larger pairing gain and lower intact final regret in pool A. In descriptive pool B, peak minus raw pairing gain was +0.00141 eV.

[Numbered report](experiments/0085-p5-bacus-peak-visibility.md) · [Independent review](studies/p5-bacus-peak-visibility/POST_RUN_REVIEW.md)


## Experiment 86 closed

Experiment 86 compared uniform and opposite-sign couplings on 2,048 matched synthetic worlds. The estimated pooled direct loss from reversal was +0.0515 target SD. Block-specific fitting changed direct gain by +0.0320 over pooling under reversal. The registered cancellation mechanism was supported. The block-specific direct gain at the 0.05 practical margin was excluded.

[Numbered report](experiments/0086-p5-cross-context-stationarity.md) · [Independent review](studies/p5-cross-context-stationarity/POST_RUN_REVIEW.md)


## Experiment 87 closed

Experiment 87 completed 608 measured replays on one 88-site Cu–Zn–O search. Contextual XRD gained +0.00000 eV versus composition, +0.00174 eV versus its shuffle mean and -0.00278 eV versus pooled intact XRD. Composition EI left 0.01391 eV of mean final regret. Composition EI left insufficient final regret to clear the practical direct-gain margin.

[Numbered report](experiments/0087-p5-cuzno-context-coupling.md) · [Independent review](studies/p5-cuzno-context-coupling/POST_RUN_REVIEW.md)


## Experiment 88 closed

Experiment 88 completed 264 measured replays on 4 disjoint Zn–Sn–N tasks. Composition regret left room above 0.05 eV in 4 of 4 pools. Contextual fitting cleared all three registered margins in 1 of 4 pools, with 0 retaining all three under every single-start omission. The equal-pool mean contextual gains were +0.01133 eV over composition, +0.02872 eV over matched shuffles and -0.02083 eV over intact pooling.

[Numbered report](experiments/0088-p5-znsnn-grouped-context-transfer.md) · [Independent review](studies/p5-znsnn-grouped-context-transfer/POST_RUN_REVIEW.md)


## Experiment 89 closed

Experiment 89 completed 352 measured replays on 2 disjoint Co–Sn–Ta tasks. Composition regret left room above 0.05 eV in 1 of 2 pools. Contextual fitting cleared all three registered margins in 0 of 2 pools, with 0 retaining all three under every single-start omission. The equal-pool mean contextual gains were -0.03803 eV over composition, +0.00127 eV over matched shuffles and -0.33547 eV over intact pooling. Pooling gained +0.29744 eV over composition on the same equal-pool scale.

[Numbered report](experiments/0089-p5-cosnta-context-transfer.md) · [Independent review](studies/p5-cosnta-context-transfer/POST_RUN_REVIEW.md)


## Experiment 90 closed

Experiment 90 compared fixed partial pooling on 1,024 paired synthetic worlds. Partial pooling gained +0.03418 target SD over separate fits with uniform signs and +0.02235 over full pooling with mixed signs. The registered compromise was supported. Its practical direct-and-pairing gain was unresolved under uniform signs and excluded under mixed signs.

[Numbered report](experiments/0090-p5-partial-pooling-sign-variation.md) · [Independent review](studies/p5-partial-pooling-sign-variation/POST_RUN_REVIEW.md)


## Experiment 91 closed

Experiment 91 completed 384 measured replays on the two reused Co–Sn–Ta pools. In primary pool A, partial pooling gained +0.18825 eV over composition, -0.07654 eV over its shuffles, +0.00000 eV over pooled XRD, and +0.22025 eV over separate fits. At least one registered primary margin fell short on the full means. The full pooled fit gained +0.18825 eV over composition on those starts.

[Numbered report](experiments/0091-p5-cosnta-measured-partial-pooling.md) · [Independent review](studies/p5-cosnta-measured-partial-pooling/POST_RUN_REVIEW.md)


## Experiment 92 closed

Experiment 92 completed 264 measured replays on 6 disjoint Co–Ni–Zn–O tasks. Composition regret left room above 0.05 eV in 4 of 6 pools. Contextual fitting cleared all three registered margins in 0 of 6 pools, with 0 retaining all three under every single-start omission. The equal-pool mean contextual gains were -0.00050 eV over composition, +0.00559 eV over matched shuffles and +0.01212 eV over intact pooling. Pooling gained -0.01262 eV over composition on the same equal-pool scale. Pooling cleared the practical direct and pairing margins in 0 of 6 pools, with 0 retaining both after every single-start and single-map omission. Contextual fitting had lower intact regret in 4, pooling in 1, and 1 tied.

[Numbered report](experiments/0092-p5-conizno-grouped-transfer.md) · [Independent review](studies/p5-conizno-grouped-transfer/POST_RUN_REVIEW.md)


## Experiment 93 closed

Experiment 93 compared three groupings with exactly two fitted loadings in 1,024 paired synthetic worlds. Aligned grouping gained +0.06744 and +0.07406 target SD over the two mixed groupings. Both gains had positive lower confidence bounds. Its mean gains over composition and its independent source were +0.05936 and +0.08865 target SD. The two aligned gains over composition and its independent source left the 0.05 target-SD joint criterion unresolved.

[Numbered report](experiments/0093-p5-fixed-capacity-context-grouping.md) · [Independent review](studies/p5-fixed-capacity-context-grouping/POST_RUN_REVIEW.md)


## Experiment 94 closed

Experiment 94 tested the six-pair scope rule in 1,024 paired synthetic worlds. With both sign regimes weighted equally, its mean gains over full pooling and separate fits were +0.01389 and +0.00885 target SD. The registered advantage over both fixed fits was supported. The joint practical criterion was supported under uniform signs and unresolved under mixed signs.

[Numbered report](experiments/0094-p5-six-pair-prospective-scope.md) · [Independent review](studies/p5-six-pair-prospective-scope/POST_RUN_REVIEW.md)


## Experiment 95 closed

Experiment 95 completed 176 measured replays on one Co–Sn–Ta holdout with 124 eligible sites. Composition EI had 0.000375 eV of mean final regret. Pooling gained -0.00037 eV over composition and +0.00009 eV over its matched shuffles. Wafer-specific fitting gained +0.00013 eV over composition, +0.00056 eV over its shuffles and +0.00050 eV over pooling. Pooling fell short of its joint practical criterion. Wafer-specific fitting fell short of its joint practical criterion. Composition-only regret capped the possible direct gain below the strict practical margin.

[Numbered report](experiments/0095-p5-cosnta-unused-deposition-holdout.md) · [Independent review](studies/p5-cosnta-unused-deposition-holdout/POST_RUN_REVIEW.md)


## Experiment 96 closed

Experiment 96 compared uniform reliability with two fixed concentration masks in 1,024 paired synthetic worlds. Averaged across masks, concentration changed direct gain by -0.00922 target SD with known loadings, -0.00300 under full pooling, and +0.01997 under separate fits. The corresponding known-to-learned gap changes were -0.00622 and -0.02919 target SD. The joint practical criterion was supported in 0 of six profile and fitting-scope combinations, and excluded in 6.

[Numbered report](experiments/0096-p5-structural-signal-coverage.md) · [Independent review](studies/p5-structural-signal-coverage/POST_RUN_REVIEW.md)


## Experiment 97 closed

Experiment 97 completed 352 measured replays comparing fixed peaks with raw XRD on both earlier Co–Sn–Ta pools. In pool A, composition EI regret was 0.25631 eV. Raw XRD gained -0.02525 eV over composition and +0.15636 eV over its maps. Peaks gained -0.04131 eV over composition and -0.03542 eV over their maps. Intact peaks gained -0.01606 eV over intact raw XRD, with a -0.19178 eV pairing shift and a -0.17572 eV change in mapped regret. In pool B, composition EI regret was 0.00238 eV. Raw XRD gained -0.00025 eV over composition and +0.00153 eV over its maps. Peaks gained +0.00025 eV over composition and +0.01459 eV over their maps. Intact peaks gained +0.00050 eV over intact raw XRD, with a +0.01306 eV pairing shift and a +0.01256 eV change in mapped regret. The joint practical criterion was met in 0 of four pool and representation combinations.

[Numbered report](experiments/0097-p5-cosnta-acquired-peak-representation.md) · [Independent review](studies/p5-cosnta-acquired-peak-representation/POST_RUN_REVIEW.md)


## Experiment 98 closed

Experiment 98 completed 176 measured replays comparing fixed peaks with raw XRD on one 156-site Zn–Sn–N task on four unused depositions. In pool A, composition EI regret was 0.04113 eV. Raw XRD gained +0.00319 eV over composition and -0.01506 eV over its maps. Peaks gained +0.01031 eV over composition and +0.00870 eV over their maps. Intact peaks gained +0.00713 eV over intact raw XRD, with a +0.02377 eV pairing shift and a +0.01664 eV change in mapped regret. The joint practical criterion was met in 0 of 2 task and representation combinations.

[Numbered report](experiments/0098-p5-znsnn-unused-peak-representation.md) · [Independent review](studies/p5-znsnn-unused-peak-representation/POST_RUN_REVIEW.md)


## Experiment 99 closed

Experiment 99 compared the six-pair XRD decision rule with fixed policies on 12 previously studied measured tasks in three material cohorts. Composition EI left more than 0.05 eV of regret in 9 tasks. The gate met all three practical margins in 0 tasks, retaining the result through every single-start omission in 0 and every single-map omission in 0. Always-use raw XRD met its own direct and pairing margins in 2 tasks. The intact gate used raw XRD in 38 of 96 starts. In Zn–Sn–N, equal-pool gains were -0.00956 eV over composition, -0.04147 eV over always-use raw and -0.01494 eV over matched gates. In Co–Sn–Ta, equal-pool gains were -0.02369 eV over composition, -0.01106 eV over always-use raw and -0.02641 eV over matched gates. In Co–Ni–Zn–O, equal-pool gains were +0.00356 eV over composition, +0.00142 eV over always-use raw and -0.00208 eV over matched gates.

[Numbered report](experiments/0099-p5-measured-six-pair-xrd-use.md) · [Independent review](studies/p5-measured-six-pair-xrd-use/POST_RUN_REVIEW.md)


## Experiment 100 closed

Experiment 100 tested the frozen six-pair XRD decision rule on two 175-site Cr–Mn–O tasks with unused depositions. Composition EI left more than 0.05 eV of regret in 1 of two tasks. The gate met all three practical margins in 0 of two tasks, retaining the result through every single-start omission in 0 and every single-map omission in 0. Always-use raw XRD met its own direct and pairing margins in 0 of two tasks. The intact gate used raw XRD in 23 of 32 starts. In Cr–Mn–O, equal-pool gains were -0.00722 eV over composition, +0.00094 eV over always-use raw and -0.00584 eV over matched gates.

[Numbered report](experiments/0100-p5-crmno-six-pair-xrd-use.md) · [Independent review](studies/p5-crmno-six-pair-xrd-use/POST_RUN_REVIEW.md)


## Experiment 101 closed

Experiment 101 compared six- and ten-pair XRD choices with the same two 10-property continuation options on 12 fixed tasks. The ten-pair rule had lower mean final regret than the six-pair rule in 2 of 12 tasks, with 1 retaining the advantage after every single-start omission. The best-of-two continuation bound exceeded 0.05 eV in 1 of 12 tasks. The six-pair and ten-pair rules met the practical criterion in 0 and 0 tasks respectively. The equal-pool ten-minus-six final gain was -0.00812 eV in Zn–Sn–N. The equal-pool ten-minus-six final gain was +0.14250 eV in Co–Sn–Ta. The equal-pool ten-minus-six final gain was -0.00060 eV in Co–Ni–Zn–O. The largest ten-over-six gain was +0.28500 eV in Co–Sn–Ta A, where the ten-pair gain over composition was +0.00600 eV.

[Numbered report](experiments/0101-p5-six-vs-ten-pair-xrd-use.md) · [Independent review](studies/p5-six-vs-ten-pair-xrd-use/POST_RUN_REVIEW.md)


## Experiment 102 closed

Experiment 102 completed 528 measured replays comparing composition-residual XRD with raw XRD on six archived Zn–Sn–N and Co–Sn–Ta pools. In pool Zn–Sn–N A, composition EI regret was 0.17425 eV. Raw XRD gained -0.08712 eV over composition and -0.01625 eV over its maps. Residuals gained -0.06825 eV over composition and +0.02250 eV over their maps. Intact residuals gained +0.01887 eV over intact raw XRD, with a +0.03875 eV pairing shift and a +0.01987 eV change in mapped regret. In pool Zn–Sn–N B, composition EI regret was 0.44337 eV. Raw XRD gained +0.08788 eV over composition and -0.04937 eV over its maps. Residuals gained +0.03300 eV over composition and -0.03309 eV over their maps. Intact residuals gained -0.05488 eV over intact raw XRD, with a +0.01628 eV pairing shift and a +0.07116 eV change in mapped regret. In pool Zn–Sn–N C, composition EI regret was 0.34987 eV. Raw XRD gained -0.06663 eV over composition and -0.06094 eV over its maps. Residuals gained -0.05200 eV over composition and -0.02397 eV over their maps. Intact residuals gained +0.01463 eV over intact raw XRD, with a +0.03697 eV pairing shift and a +0.02234 eV change in mapped regret. In pool Zn–Sn–N D, composition EI regret was 0.33650 eV. Raw XRD gained +0.00325 eV over composition and -0.00206 eV over its maps. Residuals gained +0.06225 eV over composition and +0.05137 eV over their maps. Intact residuals gained +0.05900 eV over intact raw XRD, with a +0.05344 eV pairing shift and a -0.00556 eV change in mapped regret. In pool Co–Sn–Ta A, composition EI regret was 0.47700 eV. Raw XRD gained -0.32412 eV over composition and +0.10516 eV over its maps. Residuals gained -0.32412 eV over composition and -0.12381 eV over their maps. Intact residuals gained +0.00000 eV over intact raw XRD, with a -0.22897 eV pairing shift and a -0.22897 eV change in mapped regret. In pool Co–Sn–Ta B, composition EI regret was 0.01625 eV. Raw XRD gained +0.01450 eV over composition and -0.00038 eV over its maps. Residuals gained +0.01475 eV over composition and -0.00019 eV over their maps. Intact residuals gained +0.00025 eV over intact raw XRD, with a +0.00019 eV pairing shift and a -0.00006 eV change in mapped regret. The joint practical criterion was met in 1 of 12 task and representation combinations. Residual XRD met the practical and incremental criteria together in 1 of six tasks. In Zn–Sn–N D, the residual advantage over raw survived single-start omissions. Its direct gain over composition fell as low as +0.01086 eV. The preregistered source-only reconstruction score was positive in 26 of 48 starts.

[Numbered report](experiments/0102-p5-composition-residual-xrd.md) · [Independent review](studies/p5-composition-residual-xrd/POST_RUN_REVIEW.md)


## Experiment 103 closed

Experiment 103 completed 528 measured replays comparing composition-residual XRD with raw XRD on four measured holdouts disjoint from the E102 inputs. In pool Zn–Sn–N A, composition EI regret was 0.01100 eV. Raw XRD gained +0.00933 eV over composition and +0.00946 eV over its maps. Residuals gained +0.00933 eV over composition and +0.01210 eV over their maps. Intact residuals gained +0.00000 eV over intact raw XRD, with a +0.00265 eV pairing shift and a +0.00265 eV change in mapped regret. In pool Cr–Mn–O A, composition EI regret was 0.07533 eV. Raw XRD gained -0.00267 eV over composition and -0.00033 eV over its maps. Residuals gained +0.00892 eV over composition and +0.00394 eV over their maps. Intact residuals gained +0.01158 eV over intact raw XRD, with a +0.00427 eV pairing shift and a -0.00731 eV change in mapped regret. In pool Cr–Mn–O B, composition EI regret was 0.01358 eV. Raw XRD gained +0.00367 eV over composition and +0.01202 eV over its maps. Residuals gained -0.00017 eV over composition and +0.00517 eV over their maps. Intact residuals gained -0.00383 eV over intact raw XRD, with a -0.00685 eV pairing shift and a -0.00302 eV change in mapped regret. In pool Co–Sn–Ta A, composition EI regret was 0.00017 eV. Raw XRD gained -0.00033 eV over composition and +0.00033 eV over its maps. Residuals gained -0.00042 eV over composition and +0.00021 eV over their maps. Intact residuals gained -0.00008 eV over intact raw XRD, with a -0.00012 eV pairing shift and a -0.00004 eV change in mapped regret. The joint practical criterion was met in 0 of 8 task and representation combinations. Residual XRD met the practical and incremental criteria together in 0 of four tasks. Composition regret exceeded 0.05 eV in 1 of four tasks. The preregistered source-only reconstruction score was positive in 15 of 48 starts. Within-task residual-over-raw gains were higher in the positive stratum in 3 of the 3 tasks with both strata represented. Equal-task gains for residual XRD were +0.00442 eV over composition, +0.00192 eV over raw, and +0.00535 eV over matched maps.

[Numbered report](experiments/0103-p5-residual-xrd-heldout-transfer.md) · [Independent review](studies/p5-residual-xrd-heldout-transfer/POST_RUN_REVIEW.md)


## Experiment 104 closed

Experiment 104 tested the frozen six-scan choice between raw and composition-residual XRD on ten archived tasks. The rule met the practical criterion on 2 of 10 tasks and beat both fixed fits on 0. Its incremental criterion over raw was met on 2 tasks. Composition left more than 0.05 eV of mean regret on 7 tasks, and 7 tasks showed both intact score signs across their five starting sets. Equal-task gains were -0.03606 eV over composition, +0.00070 eV over fixed raw, -0.00320 eV over fixed residual, and +0.00254 eV over independently scored matched controls. The practical tasks were Zn–Sn–N A and Zn–Sn–N C. In 1 of them the result survived all single-start and single-map omissions. The rule tied fixed raw and fixed residual in Zn–Sn–N A. The rule tied fixed residual in Zn–Sn–N C. Across the 7 mixed-sign tasks, the mean within-task difference in fixed residual-over-raw gain between positive and nonpositive scores was -0.01699 eV.

[Numbered report](experiments/0104-p5-six-scan-residual-xrd-choice.md) · [Independent review](studies/p5-six-scan-residual-xrd-choice/POST_RUN_REVIEW.md)


## Experiment 105 closed

Experiment 105 calibrated the E99 six-pair cutoff on two materials and tested it on the third in each of three folds. The frozen choices were composition only for Zn–Sn–N, composition only for Co–Sn–Ta, composition only for Co–Ni–Zn–O. Calibration improved mean final regret over zero cutoff on 6 of 12 tasks. It met its practical criterion in 0 tasks and met that criterion together with a gain over zero in 0 tasks. Across whole-material means, 0 of 3 met the joint transfer criterion. In 0 tasks the latter conclusion survived every single-start and single-map omission. Across material means weighted equally, calibration gained +0.00571 eV over zero and +0.00000 eV over composition.

[Numbered report](experiments/0105-p5-cross-material-xrd-gate-calibration.md) · [Independent review](studies/p5-cross-material-xrd-gate-calibration/POST_RUN_REVIEW.md)


## Experiment 106 closed

Experiment 106 found identical gate decisions for the informative and independent sources in all 512 pairs of panel-only worlds. With dispersed starts, the informative gate used structure in 280/512 worlds and its independent-source control did so in 156/512. The dispersed-minus-panel changes in the gate's mean terminal gains were +0.00150 target SD over composition and -0.00812 over the matched independent source. These results did not meet the joint coverage criterion. For dispersed starts, practical gain at 20 measurements was supported for the exact-covariance benchmark, excluded for the pooled learner and excluded for the gate.

[Numbered report](experiments/0106-p5-six-pair-xrd-coverage-blind-spot.md) · [Independent review](studies/p5-six-pair-xrd-coverage-blind-spot/POST_RUN_REVIEW.md)


## Experiment 107 closed

Experiment 107 compared 6, 10 and 15 paired starts within the same 20-property horizon across 96 synthetic worlds. Relative to six starts, larger starts supported lower absolute XRD-assisted final regret in 0 of 16 comparisons. The XRD advantage increased against both controls in 0 comparisons, and both conditions held in 0. XRD met the 0.05 target-SD practical margin against both controls in 0 of 24 geometry, start-size and descriptor combinations.

[Numbered report](experiments/0107-p5-six-ten-fifteen-paired-starts.md) · [Independent review](studies/p5-six-ten-fifteen-paired-starts/POST_RUN_REVIEW.md)


## Experiment 108 closed

Experiment 108 compared XRD-assisted and synthesis-only Bayesian optimization in the fixed 352-recipe GPSS archive. At 20, 40 and 60 matched property observations, mean synthesis-only regret was 0.28608, 0.01300, 0.00102 log10 S/cm, respectively. The number of XRD policies clearing the joint practical criterion was 0, 0, 0 out of two at those endpoints. The paired intervals excluded 6 of the six tested practical gains.

[Numbered report](experiments/0108-p5-gpss-long-horizon-xrd-replay.md) · [Independent review](studies/p5-gpss-long-horizon-xrd-replay/POST_RUN_REVIEW.md)


## Experiment 109 closed

Experiment 109 compared acquired XRD with composition-only EI and local mapped controls across two 175-site Cr–Mn–O pools, using 24 matched starts per pool and 40 measurements per path. The equal-pool direct gain averaged -0.0100 [-0.0208, +0.0007] eV across measurements 7–20 and was -0.0003 [-0.0031, +0.0025] eV at 40. The practical early result was excluded at the registered margin and the terminal result was excluded at the registered margin.

[Numbered report](experiments/0109-p5-crmno-early-xrd-replay.md) · [Independent review](studies/p5-crmno-early-xrd-replay/POST_RUN_REVIEW.md)


## Experiment 110 closed

Experiment 110 tested whether acquired XRD speeds discovery across two held-out HTEM pools using 24 matched starts per pool and 40 observations per path. For the exact archive optimum, intact XRD saved an equal-pool mean of -1.88 [-4.00, +0.02] observations over composition and -0.47 [-1.62, +0.70] over the local maps, with paired pointwise 95% intervals in brackets. The registered recurrence criterion was unmet for the exact optimum and unmet for the target within 0.05 eV.

[Numbered report](experiments/0110-p5-htem-xrd-timing-replication.md) · [Independent review](studies/p5-htem-xrd-timing-replication/POST_RUN_REVIEW.md)


## Experiment 111 stopped

Experiment 111 was stopped on Locust before it returned a verified result. The submitted worker still recorded both planted XRD coefficients for the synthetic one-score control. The exact implementation review required one coefficient at that boundary and a fabricated invariance check before submission.

[Numbered record](experiments/0111-p5-pca-component-dimension-replay.md)


## Experiment 112 closed

Experiment 112 compared PCA1 and PCA1+PC2 on the two fixed Cr–Mn–O pools and 16 matched synthetic worlds. Across measurements 7–20, intact PC2 gained -0.0010 [-0.0091, +0.0079] eV on measured data. The measured pairing-specific criterion was unmet. In the synthetic second-direction regime, learned PC2 gained -0.006 [-0.020, +0.006] target SD, and the known-score model gained +0.006 [-0.012, +0.025] target SD. The synthetic result did not meet the full registered criterion.

[Numbered report](experiments/0112-p5-pca-component-dimension-corrected-replay.md) · [Independent review](studies/p5-pca-component-dimension-corrected-replay/POST_RUN_REVIEW.md)



## Experiment 113 closed

Experiment 113 tested a fixed acquired-XRD optimizer in two previously unused measured hydrogen evolution archives and four historical optical-gap pools. Neither new archive showed a clear benefit over inputs-only Bayesian optimization and matched spectrum controls. The early cross-deposition rank diagnostic was zero on all 12 Au–Ir–Rh starts and unavailable on the single-deposition Ir–Pd–Pt–Rh–Ru archive. The study did not validate a dataset-selection rule.

[Numbered report](experiments/0113-p5-measured-uncertain-coupling.md)

## Experiment 114 development replay closed

Experiment 114 completed 84 measured development trajectories on the 352-recipe GPSS archive. Each policy counted 12 shared initial observations within a 40-observation budget. Intact joint PIMA had mean final regret 0.11765 log10(S/cm), versus 0.12480 for recipe-only and 0.07892 for simple phase. Its final regret tied both mapped-spectrum controls on every start. The public TEXplorer SnSe record count was below the registered start size. Independent measured validation and the repeat-based condition remain open.

[Numbered report](experiments/0114-p5-phase-informed-pima-campaign.md)


## Experiment 115 development replay closed

Experiment 115 compared composition-only Bayesian optimization with whole-pattern XRD at a fixed 400 °C firing setpoint on 167 GPSS compositions. Intact XRD reduced mean regret over observations 13–20 from 0.16504 to 0.12922 log₁₀(S/cm). The simultaneous interval on direct improvement was [−0.01139, +0.08924], below the registered 0.10 practical benchmark at its upper end. Every arm found the archive optimum on all 12 starts by observation 40. The reused archive and sparse validated phase annotations leave the dataset condition open.

[Numbered report](experiments/0115-p5-gpss-400c-whole-pattern.md)


## Experiment 116 closed

Experiment 116 replayed 496 fixed-process W–Re–Os compositions with published XRD phase labels and Vickers hardness. Intact phase-assisted BO lowered mean terminal regret from 14.83 to 11.67 HV with a simultaneous interval on improvement of [−0.50, +9.67] HV. It had higher mean regret over observations 13–20 (142.04 versus 82.49 HV). Local swaps passed the phase-change convention on 2 of 12 starts. A phase-specific benefit and a dataset selection rule remain unestablished.

[Numbered report](experiments/0116-p5-wreos-phase-label.md)


## Experiment 117 closed

Experiment 117 used 64 matched synthetic families on the W–Re–Os composition grid with GPSS-calibrated diffraction scales. Strong property relevance and cross-recipe structural transfer produced an early gain of +0.02788 target SD with a simultaneous interval spanning zero, and a terminal gain of −0.03221 [−0.09575, +0.02019] versus composition alone. The registered practical terminal gain of 0.05 target SD was excluded for this design. The frozen 12-sample rule also failed to improve held-out synthetic campaigns. A usable condition for measured campaigns remains unestablished.

[Numbered report](experiments/0117-p5-synthetic-structure-conditions.md)

## Garel source qualification closed

The Nb–Ti–Zr–Cr–Mo release supplied 412 native XRD stage positions, 464 initial hardness sites, and exact joins for 458 published phase labels. The archive supplied zero verified native-scan-to-hardness site pairs with a preselection nominal recipe. The named composition fields are post-deposition EDX. P5 closed the outcome-blind qualification before optimizer execution. A site-level crosswalk and nominal recipe calibration are the outstanding dependencies.

[Qualification and independent review](studies/p5-garel-source-qualification/QUALIFICATION.md)


## Experiment 118 closed

Experiment 118 replayed archived diffraction in two JARVIS nominal ABO₃ chemistry strata, with 173 distinct formulas and 96 matched search trajectories. Correctly paired peaks changed mean regret over observations 13–20 by −0.000528 eV/atom versus composition only [−0.004957, +0.003901]. Every policy reached the archive minimum by observation 40 on all 24 starts. Formation-energy contrast error increased with the tested structural representation both when held-out peaks were supplied and when they were hidden. The replay yielded no evidence of an archive-search advantage or a transferable early dataset rule.

[Numbered report](experiments/0118-p5-jarvis-formation-energy-xrd.md)


## Experiment 119 closed

Experiment 119 tested the named Li₃YCl₆ secondary phase on 28 measured GPSS lots at 400 °C across 10 archived batch groups. The held-batch mean conductivity error was 0.21372 log₁₀(S/cm) for composition alone, 0.23079 with the specimen's own phase fraction and 0.21446 with a phase forecast. In matched synthetic series and parallel mixing cases, the parallel case produced a mean gain of 0.31062 log₁₀(S/cm) with the own phase fraction, and the gain disappeared when it was forecast from chemistry. The measured archive failed the predictive check for this descriptor. The study closed at the mechanism diagnostic.

[Numbered report](experiments/0119-p5-gpss-li3ycl6-mechanism.md)


## Experiment 120 closed

Experiment 120 completed 96 trajectories across 24 matched starts on the independent 342-site Nb–Mo–Ta–W hardness archive. Acquired (110) line width improved early regret by 0.0015 GPa and final regret by 0.0083 GPa versus composition alone. The simultaneous terminal interval [0.0000, 0.0250] GPa excluded the registered practical gain of 0.05 GPa for this wafer and policy. Eight starts met the local-swap adequacy rule, leaving pairing attribution unresolved. In six composition holdouts, the model could forecast line width, while including the site's own measured width left pooled hardness prediction error essentially unchanged.

[Numbered report](experiments/0120-p5-nbmotaw-width-replay.md)


## Experiment 121 closed

Experiment 121 ran 544 trajectories on three reused measured pools and two structural conditions from the same 32 archived synthetic worlds. It compared XRD-guided composition boundaries with the identical boundary GP using property alone. Across the measured pools, the upper bounds on direct gains fell below the practical margins both early and at 40. Property-only boundaries improved mean regret over a stationary GP in Ba–Cu–S A and Nb–Mo–Ta–W. Local swaps passed on 1, 0 and 1 of 24 measured starts, leaving pairing attribution unresolved. The archived synthetic stress test remained inconclusive, and its generator had no true break of the modeled form.

[Numbered report](experiments/0121-p5-xrd-guided-boundary-replay.md)


## Experiment 122 closed

Experiment 122 tested the HCP to HCP+BCT boundary on 404 measured W–Re–Os compositions. Reducing cross-phase covariance lowered held-out hardness-contrast MAE from 319.27 to 177.52 HV with shared fitted means and residual scales. The full-map replay completed 48 trajectories. The true phase map increased mean early regret by 16.46 HV versus the flexible property-only GP, with a simultaneous 95% interval of [6.06, 28.69] HV for that increase. Every policy reached the archive maximum by measurement 20 on all 12 starts. The rotated control passed its perturbation checks. The registered result closes this boundary-weighting branch on W–Re–Os.

[Numbered report](experiments/0122-p5-wreos-known-phase-boundary.md)


## Experiment 123 closed

Experiment 123 tested acquired XRD as a near-tied expected-improvement reranker while keeping the property GP composition-only. It completed 448 trajectories across two fixed-temperature measured archives and two marker conditions from the same 32 synthetic worlds. Geometry-only reranking gave lower observed mean regret than intact XRD in both measured pools over counts 13–20 and at 40. The simultaneous upper bounds against geometry were below the registered 0.05 eV margin at both measured endpoints, and both measured pairing controls passed. No case met the registered practical benefit criterion.

[Numbered report](experiments/0123-p5-xrd-acquisition-reranking.md)


## Experiment 124 closed

Experiment 124 completed 488 held-out fits comparing an overlapping shared/private XRD latent with an equally sized both-shared model and matched recipe-only and paired-spectrum controls. At 24 counted samples, Cr–Mn–O held-out property contrast MAE was 0.299620 eV with recipe alone and 0.299621 eV with the shared/private latent. The paid-spectrum perturbation changed predicted contrasts by only 0.000015 eV on average. None of the registered primary transfer checks passed, so the conditional full campaign was not run. On the high-nuisance archived synthetic slice the split improved reconstruction without improving hidden-scan property contrast error.

[Numbered report](experiments/0124-p5-shared-private-xrd-latent.md)


## Experiment 125 closed

Experiment 125 completed 480 matched-policy campaign trajectories on two measured composition libraries and eight archived Synthetic D libraries. It froze a two-dimensional, property-free PIMA-style encoder after 12 starting composition–XRD pairs, then ran a property GP on only the latent coordinates through 40 counted assays. Neither measured library met the registered improvement criterion. Cr–Mn–O averaged 0.105 eV terminal regret with PIMA, 0.144 eV with plain composition, and 0.072 eV with wafer-context composition. Ba–Cu–S averaged 0.121, 0.092, and 0.048 eV, respectively. Synthetic D benefited from correctly paired spectra compared with rotated pairing, and PCA had the lowest mean regret there. The evidence covers finite-bank search with the frozen encoder and the registered acquisition policy.

[Numbered report](experiments/0125-p5-frozen-property-free-pima.md)


## Experiment 126 closed

Experiment 126 completed 480 offline campaigns testing whether a paid-only XRD classifier for high-property recipes improves acquisition while retaining the contextual composition GP. No measured endpoint met the registered criterion. At 40, gated XRD and contextual composition had 0.064 and 0.072 eV mean regret on Cr–Mn–O and identical 0.048 eV regret on Ba–Cu–S. The matched recipe-only tilt reached 0.057 eV on Cr–Mn–O. Both measured pairing controls passed, and rotation changed under 4% of same-history selections. Synthetic D's structural gate activated at 8/896 decisions. This experiment tests the bounded upper-tail tilt on reused archives.

[Numbered report](experiments/0126-p5-xrd-upper-tail-ei.md)


## Experiment 127 closed

Experiment 127 compared paid-XRD covariance attenuation with matched recipe, zero-mean and rotated-spectrum models under both expected improvement and correlated Thompson sampling. Across 640 replays, no measured archive passed the registered improvement criterion and no adjusted contrast established an acquisition interaction. At measurement 40, XRD with EI reduced Cr–Mn–O mean regret from 0.0722 to 0.0549 eV. XRD with Thompson sampling reduced Ba–Cu–S regret from 0.0950 to 0.0677 eV versus its matched Thompson baseline, while recipe EI averaged 0.0483 eV. All measured rotation controls passed. Synthetic D reached its optimum on all 32 intact-XRD Thompson trajectories, with uncertainty versus the rotated and zero-mean controls.

[Numbered report](experiments/0127-p5-soft-xrd-covariance.md)


## Experiment 128 closed

Experiment 128 tested whether actual XRD improves identification of high-property neighbors beyond matched composition distance and direction. Across covered wafers, the hit rate moved from 42.5% to 40.9% in Cr–Mn–O and from 42.7% to 49.7% in Ba–Cu–S. Ba gained 6.9 percentage points versus recipe distance and 6.5 points versus spatially reassigned spectra. Its recipe gain fell below the registered 10-point threshold. The evaluator had access to both neighbors' archived spectra. No optimizer replay ran. CAMEO provides related prior work on phase-map-guided search.

[Numbered report](experiments/0128-p5-xrd-local-search-screen.md)


## Experiment 129 closed

Experiment 129 qualified published PBE cell summaries and a recipe-derived ionic-size prior on 76 pure-Cs halide perovskites. With 12 counted lattice observations, the prior-residual GP achieved 0.0669 Å held-out lattice MAE versus 0.1211 Å for the recipe GP. The composition-EI baseline left 3.6603 percentage points of mean SLME regret over measurements 13–20 and zero at 40, when it reached the archive optimum in all 24 replays. The full four-policy XRD benefit remains unevaluated. The Yang geometry source lacks a verified per-recipe native diffraction or raw-coordinate join. An alternate Homm fixed-Pnma archive supplies coordinate–energy joins for 71 ternary ratios and awaits a headroom check. The qualification ran locally after Locust reset both SSH connections.

[Numbered report](experiments/0129-p5-physics-prior-qualification.md)


## Experiment 130 closed

**Experiment 130 completed the Homm archive qualification screen.** Composition-only expected improvement reached the best archived recipe by assay 14 on all 24 starts. Confirmed simple regret averaged 0.0058 meV per atom over assays 13–20 and zero at assay 40. Both values fell below the registered 1 meV per atom threshold for running the paired physics-prior and acquired-lattice comparison. Homm had exact composition, lattice and property linkage. The result leaves the method’s efficacy unmeasured.

[Numbered report](experiments/0130-p5-homm-physics-prior.md)


## Experiment 131 closed

**Experiment 131 completed the Yang lattice-prior replay and a separate public precomputed Homm mechanism check.** Over assays 13–20, the combination gained 0.076 SLME percentage points over composition alone (simultaneous 95% interval −0.043 to +0.323), below the 2-point target despite 3.747 points of composition-only regret. Every policy found the archive optimum by assay 40. The pairing rotation changed 505 of 672 same-history choices. In 325 matched Homm recipe pairs, the radius prior improved cell-length forecasts, while lattice deviations showed near-zero association with same-recipe energy differences. P5 has evidence that the prior improves lattice prediction and that acquired lattice shifts selections in this replay. A practical campaign gain and a transferable condition for experimental XRD remain open.

[Numbered report](experiments/0131-p5-yang-lattice-prior.md)


## Experiment 132 closed

**Experiment 132 completed a CAMEO-inspired held-out region screen on Yang.** After 12 counted observations, predicted cell-shape regions improved average precision by 0.00313 over radius-aware composition and 0.00287 over an equally flexible property-region model. The adjusted upper bounds were below the registered 0.05 gain. All four policies had 70.31% precision in their eight-recipe shortlists. The shape pairing control was active on 23 of 24 starts, but the learned deformation map had higher Brier error than a constant probability forecast on hidden labels. The 40-assay campaign did not advance. The result applies to predicted cell-shape regions in the reused calculated bank and leaves the benefit of identifiable phase regions open.

[Numbered report](experiments/0132-p5-predicted-structure-regions.md)


## Experiment 133 closed

**Experiment 133 completed the reserved adaptive Yang replay.** With 24 matched starts and 40 assays, acquired cell-shape regions improved mean confirmed regret over assays 13–20 by 0.00779 SLME points versus radius-aware composition and 0.04518 versus the matched property-region policy. Both adjusted upper bounds were below the 2-point practical gain despite more than 4.5 points of baseline early regret. All 96 trajectories reached the archive optimum by assay 40. The active rotation changed 130 of 672 same-history choices. This closes the tested Yang scalar cell-shape branch and leaves the case for identifiable phase regions open.

[Numbered report](experiments/0133-p5-yang-adaptive-regions.md)


## Experiment 134 closed

**Experiment 134 completed the structure-guided local-search replay on 255 Sr-based oxides.** There were 254 retained networks and one lost network. The policy required two paid nonincumbent examples per class, so it fell back to composition on all 336 local slots. Intact, rotated and recipe-local trajectories were identical, with 25.57 meV/atom of early regret and 6.91 at assay 40. Both nonstructural baselines had qualified on early adaptive regret. This establishes a state-coverage limit for this policy on this cohort. The value of the allocator when it can use both states remains open.

[Numbered report](experiments/0134-p5-phase-local-allocation.md)


## Experiment 135 closed

**Experiment 135 completed Se⁴⁺ topology qualification and a separately reviewed descriptive replay.** The composition baselines left 2.15 and 2.63 meV/atom of early regret, below the registered 20 meV/atom practical margin. The original confirmatory gate stayed closed. On the unchanged 24 reserved starts the topology allocator activated in 229 of 336 local decisions and changed 142 versus matched recipe-only selection on identical histories. Early regret was 3.615 meV/atom with topology, 3.374 with global composition, 4.799 with local composition, and 3.637 with rotated topology. Paid-state coverage enabled the policy to act. The weak attribution control and small regret differences leave a practical topology-specific benefit unresolved.

[Numbered report](experiments/0135-p5-se-topology-local.md)


## Experiment 136 closed

**Experiment 136 completed two reviewed Locust stages on 3,526 mixed-cation Se(IV) oxides.** The baselines qualified both regret windows, and topology changed 198 of 336 same-history decisions versus matched composition-only selection. The pairing control passed on all 24 starts. At assay 40 the intact topology policy averaged 104.10 meV/atom confirmed regret versus 84.90 for the matched composition-only local policy. The adjusted paired gain was −19.19 meV/atom [−41.36, −1.35]. The larger cohort and active control resolve the prior test limitations for this allocator, with no practical benefit on the registered endpoints. The next design can change the mechanism and use an independent calculated archive.

[Numbered report](experiments/0136-p5-mixed-se-topology-local.md)


## Experiment 137 closed

**Experiment 137 completed both reviewed Locust stages on 1,298 calculated layered carbide recipes.** Intact structure averaged 90.84 meV/atom regret over assays 13–20 and 18.11 at assay 40, compared with 90.53 and 17.37 for the matched property-only direction. Only five of 24 starts met the structural pairing criterion. The directional intervention reached 0.67 of the eight highest composition-EI candidates per decision on average, and intact structure changed just 19 of 672 same-history decisions versus the matched property policy. The measured Al bond did not establish a practical gain. Broader transfer without a paid target-family Al reference is an open test.

[Numbered report](experiments/0137-p5-max-a-direction.md)


## Experiment 138 closed

**Experiment 138 completed both reviewed Locust stages on 1,298 calculated layered carbides.** The donor weighting applied to every top-eight composition-EI candidate, and the pairing control passed on 22 of 24 starts. Intact bond weighting averaged 71.97 meV/atom regret across assays 13–20, versus 68.25 for property-only transfer and 67.16 for reassigned bond weights. The adjusted intact gain versus property transfer was −3.71 meV/atom [−13.97, 0.00]. At assay 40 the same three policies averaged 14.42, 15.16 and 13.68 meV/atom. Broader reach and an active control did not establish a practical gain from the acquired bond weights.

[Numbered report](experiments/0138-p5-max-donor-transfer.md)


## Experiment 139 closed

**Experiment 139 completed both reviewed Locust stages on 1,378 calculated cubic oxynitride recipes.** The measured-lattice correction changed 423 of 672 choices relative to nominal mismatch, and the pairing control passed on 22 of 24 starts. Mean verified regret at assay 40 was 38.50 meV/atom with measured lattice, 32.17 with nominal mismatch and 26.50 with global composition EI. The adjusted measured-vs-composition gain was −12.00 meV/atom [−23.50, −1.83]. The direct cubic mismatch correction did not establish practical benefit despite headroom and an active structural control.

[Numbered report](experiments/0139-p5-oxynitride-strain-observation.md)


## Experiment 140 closed

**Experiment 140 completed on Locust with 975 calculated ternary alloy recipes.** Measured-displacement leverage averaged 70.57 meV/atom regret over assays 13–20 versus 71.91 for global composition EI, a gain of 1.35 [−6.13, 7.16]. Both policies and the matched nominal-disorder policy reached the archive optimum on every reserved start by assay 40. The displacement reassignment passed on 15 of 24 starts. The analysis excludes a practical early gain for the tested leverage rule and leaves pairing-specific attribution limited.

[Numbered report](experiments/0140-p5-sqs-observation-leverage.md)


## Experiment 141 closed

**Experiment 141 completed both reviewed Locust stages on 281 paired archived alloy compositions.** The intact two-surface policy averaged 1.43 meV/atom final regret, versus 47.04 for composition EI, 60.69 for nominal two-surface EI and 4.16 for reassigned phase labels. Its adjusted terminal gain over composition EI was 45.61 [10.64, 87.27]. The gain over the reassigned-label control was 2.72 [−0.03, 8.19], and pairing passed on only six of 24 starts. The terminal performance motivates a matched test of geometry eligibility and phase identity.

[Numbered report](experiments/0141-p5-censored-phase-ei.md)


## Experiment 142 closed

**Experiment 142 completed its reviewed Locust replay, exactly reproducing all 96 Experiment 141 paths.** Mean confirmed regret at assay 40 was 47.04 meV/atom for composition EI, 1.43 for measured phase labels, 4.00 for availability-matched nominal labels and 6.86 for stronger reassignment. All availability-aware variants removed the large terminal misses seen with composition EI. The measured-label advantage against either new control remains unresolved, and stronger reassignment was adequately active in 11 of 24 starts.

[Numbered report](experiments/0142-p5-phase-attribution.md)


## Experiment 143 closed

**Experiment 143 completed its independently reviewed qualification on 126 dichalcogenide recipes.** Both composition baselines averaged 5.06 meV/atom confirmed regret across assays 13–20 and reached the exact optimum by assay 40 in all 24 starting panels. The predeclared 20 meV/atom minimum headroom condition did not pass, so this archive did not test the reserved structural policies.

[Numbered report](experiments/0143-p5-tmd-phase-replication.md)


## Experiment 144 closed

**Experiment 144 completed the early-window transfer test on 968 paired alloy compositions.** Intact phase and geometry-availability coding gained 0.18 and 0.31 meV/atom over composition EI, respectively. Their adjusted upper bounds were 8.28 and 8.43, below the registered practical gain of 20. The terminal endpoint lacked headroom in the development runs. No paid history had enough recognized labels to make the exact-phase reassignment adequate.

[Numbered report](experiments/0144-p5-alloy-phase-replication.md)


## Experiment 145 closed

**Experiment 145 completed the two-cohort upper-bound ablation and closed the ten-experiment budget.** On the favorable E142 cohort, retaining the bound improved terminal regret by 11.58 [0.99, 25.74] meV/atom with availability-matched nominal labels. The original gain mostly survived without the bound when phase labels were measured. The larger E144 cohort gave smaller early effects for both label sources, with adjusted intervals spanning zero and upper limits below the 20 meV/atom practical scale.

[Numbered report](experiments/0145-p5-phase-censor-mechanism.md)


## Experiment 146 closed

**Experiment 146 completed the external pilot-selector test on AFLOW and the frozen rule failed its registered criteria.** Every pilot had 12 readable observations. Both cutoffs therefore selected phase on all 48 starts. The resulting policy increased early regret by 24.19 [3.65, 53.07] meV/atom over composition EI. At assay 40, phase averaged 731.86 meV/atom regret and composition EI averaged 690.97. A hindsight selector could have gained 69.59 meV/atom over composition EI on those same terminal paths.

[Numbered report](experiments/0146-p5-aflow-pilot-selector.md)


## Experiment 147 closed

**Experiment 147 completed the shared phase GP test on three archived rosters.** The measured-label approach missed the practical gain threshold on every roster. On AFLOW, an active phase-label reassignment achieved lower terminal regret than the measured labels.

[Numbered report](experiments/0147-p5-shared-phase-mixture.md)


## Experiment 148 closed

**Experiment 148 completed the bounded structural-information acquisition test.** Terminal estimates versus composition EI were +10.72 meV/atom on Li64, −3.24 on Li27, and +13.12 on AFLOW. The prespecified practical criterion was unmet on all rosters, and mean early regret was higher on every roster.

[Numbered report](experiments/0148-p5-structural-information.md)


## Experiment 149 closed

**Experiment 149 completed the paid volume-gradient kernel test.** AFLOW had a +25.88 meV/atom terminal point gain over recipe EI, with an adjusted interval from −34.12 to 101.51. Reassigned contrasts and the activity check left structure-specific attribution unresolved, and no roster met the registered criterion.

[Numbered report](experiments/0149-p5-volume-gradient-kernel.md)


## Experiment 150 closed

**Experiment 150 completed the online phase-trust test.** Feedback produced no registered practical gain. Terminal regret was exactly equal to the fixed-weight control on every AFLOW and Li27 start.

[Numbered report](experiments/0150-p5-online-phase-trust.md)


## Experiment 151 closed

**Experiment 151 completed the geometry-informed chemistry metric test.** On AFLOW the terminal point gain over composition EI was 82.70 meV/atom, with an interval spanning zero and a larger point gain for the property-only metric. Li64 had a smaller favorable early comparison against property-only. No roster passed the registered criterion.

[Numbered report](experiments/0151-p5-geometry-chemistry-metric.md)


## Experiment 152 closed

**Experiment 152 completed the joint phase-and-reward Thompson sampling comparison.** AFLOW and Li64 had positive terminal estimates against composition EI, but matched recipe-only sampling explained the AFLOW point gain and nearly matched Li64. No registered practical gain was established.

[Numbered report](experiments/0152-p5-joint-phase-thompson.md)


## Experiment 153 closed

**Experiment 153 completed the geometry supplement to the property chemistry metric.** AFLOW terminal gain versus composition EI was 160.30 [36.40, 334.80] meV/atom. The geometry supplement showed no AFLOW gain over the same metric learned from property alone.

[Numbered report](experiments/0153-p5-geometry-supplemented-metric.md)


## Experiment 154 closed

**Experiment 154 completed. The geometry supplement did not improve campaign regret in either AFLOW chemistry group.**

[Numbered report](experiments/0154-p5-aflow-chemistry-strata.md)


## Experiment 155 closed

**Experiment 155 completed. The joint topology GP did not meet the improvement criterion on any of three calculated archives.**

[Numbered report](experiments/0155-p5-joint-topology-gp.md)


## Experiment 156 closed

**Experiment 156 completed the ten-experiment run. Known synthetic topology–reward coupling did not produce consistent regret gains for the joint GP.**

[Numbered report](experiments/0156-p5-synthetic-topology-coupling.md)


## Experiment 157 closed

**Experiment 157 completed. Using paid structure to alternate local search anchors did not establish a practical regret gain.**

[Numbered report](experiments/0157-p5-paid-anchor-portfolio.md)


## Experiment 158 closed

**Experiment 158 completed. Using lattice gradients to favor geometrically stable composition directions did not improve regret.**

[Numbered report](experiments/0158-p5-structure-tangent-steps.md)


## Experiment 159 closed

**Experiment 159 completed. Structural repeat avoidance improved AFLOW regret against standard EI, with incremental structural benefit unresolved.**

[Numbered report](experiments/0159-p5-structural-repeat-avoidance.md)


## Experiment 160 closed

**Experiment 160 completed. Paid structural calibration of exploration uncertainty did not establish a practical regret gain.**

[Numbered report](experiments/0160-p5-structural-confidence-calibration.md)


## Experiment 161 closed

**Experiment 161 completed. Structural weighting of paid property contrasts changed selections without establishing practical regret gains.**

[Numbered report](experiments/0161-p5-structure-weighted-property-contrasts.md)


## Experiment 162 closed

**Experiment 162 completed. The forest lowered AFLOW terminal regret against standard EI, with incremental structural value unresolved. It performed worse than recipe EI on FCC alloys.**

[Numbered report](experiments/0162-p5-structure-supervised-forest.md)


## Experiment 163 closed

**Experiment 163 completed. The structure-compatibility bonus did not establish a practical benefit for composition interpolation.**

[Numbered report](experiments/0163-p5-structure-compatible-interpolation.md)


## Experiment 164 closed

**Experiment 164 completed. A fresh-start AFLOW forest comparison left the incremental structural gain unresolved.**

[Numbered report](experiments/0164-p5-forest-fresh-start-transfer.md)


## Experiment 165 closed

**Experiment 165 completed. Repeat avoidance left the fresh-start AFLOW gain unresolved and increased regret in the d-block and main-group chemistry stratum.**

[Numbered report](experiments/0165-p5-repeat-avoidance-fresh-transfer.md)


## Experiment 166 closed

**Experiment 166 completed the ten-experiment run. Adaptation from completed assay blocks did not establish a practical structural regret gain.**

[Numbered report](experiments/0166-p5-paid-block-exploration-allocation.md)


## Experiment 167 closed

**Experiment 167 completed. The archive audit found three practical terminal gains against standard EI and zero against the matched property-only optimizer. All three gains against standard EI reused the full AFLOW recipe archive.**

[Numbered report](experiments/0167-p5-archived-structure-attribution.md)


## Experiment 168 closed

**Experiment 168 completed. Hindsight switching against four controls had practical early and terminal opportunities only in the AFLOW archive family. The archived benchmark program is complete.**

[Numbered report](experiments/0168-p5-archived-pilot-switch-ceiling.md)


## Experiment 169 closed

**Experiment 169 completed. Eight of eleven terminal AFLOW hindsight opportunities survived every single-start deletion after reoptimization.**

[Numbered report](experiments/0169-p5-switch-opportunity-influence.md)


## Experiment 170 closed

**Experiment 170 completed. Single-control removal restored three threshold-reaching hindsight opportunities, all on AFLOW.**

[Numbered report](experiments/0170-p5-switch-opportunity-control-constraints.md)


## Experiment 171 closed

**Experiment 171 completed. Relaxing companion-window protection added no 20 meV/atom hindsight opportunities. Every terminal case at a 10 meV/atom target still came from AFLOW.**

[Numbered report](experiments/0171-p5-switch-opportunity-margin-sensitivity.md)


## Experiment 172 closed

**Experiment 172 completed. A rounded-up 10% cap retained all four early and eleven terminal practical hindsight opportunities on AFLOW.**

[Numbered report](experiments/0172-p5-switch-opportunity-activation-quota.md)


## Experiment 173 closed

**Experiment 173 completed. A frozen structural pilot did not establish lower campaign regret than its matched property-input pilot on disjoint AFLOW starting memberships.**

[Numbered report](experiments/0173-p5-paid-pilot-held-out-starts.md)


## Experiment 174 closed

**Experiment 174 completed. Late AFLOW gains over ordinary EI often grew without a corresponding gain over the matched property-only policy.**

[Numbered report](experiments/0174-p5-archived-regret-timing.md)


## Experiment 175 closed

**Experiment 175 completed. All early cases had enough baseline headroom for a practical gain, and archived continuations still fell below the threshold in 38 of 42.**

[Numbered report](experiments/0175-p5-archived-headroom-and-continuation.md)


## Experiment 176 closed

**Experiment 176 completed. Excluding AFLOW reduced the descriptive assay-40 gain over ordinary EI from 33.92 to 0.71 meV/atom across the remaining archived cases.**

[Numbered report](experiments/0176-p5-archived-source-lineage-sensitivity.md)


## Experiment 177 closed

**Experiment 177 completed. Twelve comparisons passed structural reassignment activity, and none established a practical gain versus either matched property-only or reassigned structure.**

[Numbered report](experiments/0177-p5-archived-pairing-control-activity.md)


## Experiment 178 closed

**Experiment 178 completed the ten-report program. The reproducible manuscript evidence package separates gains from changing the optimizer, hindsight structural opportunity, and the held-out paid-pilot results.**

[Numbered report](experiments/0178-p5-benchmark-manuscript-evidence.md)

## Experiment 179 closed

Under controlled Synthetic D composition swaps, XRD correction reduced early regret by 0.014 of the target range versus the matched property-only optimizer. The adjusted interval included zero, and the experiment did not meet the 0.05 practical-gain criterion. [Experiment 179](experiments/0179-p5-synthetic-xrd-composition-correction.md)

## Experiment 180 closed

Knowing every candidate’s exact achieved composition improved early regret by 0.004 of the target range over exact paid composition alone. The adjusted upper bound of 0.044 was below the 0.05 practical margin on this optimizer and Synthetic D map. [Experiment 180](experiments/0180-p5-full-map-composition-diagnostic.md)


## Experiment 181 closed

**Experiment 181 completed.** Acquired element-pair relaxation gained 3.54 [−10.40, 17.19] meV/atom over a same-capacity composition-only policy at evaluations 13–20 and 2.04 [0.00, 8.15] at 40. Active within-recipe rotation changed many choices, and the gains fell short of the 20 meV/atom practical target on the 975-composition archive.

[Numbered report](experiments/0181-p5-element-pair-relaxation.md)


## Experiment 182 closed

**Experiment 182 completed.** Site-resolved relaxation gained 8.36 [-12.64, 28.38] meV/atom over its matched property control at evaluations 13–20 and -2.34 [-15.77, 10.62] at 40. The nominal optimizer used ordinary-EI fallback on 31 of 672 adaptive decisions.

[Numbered report](experiments/0182-p5-site-relaxation.md)


## Experiment 183 closed

**Experiment 183 completed.** On 24 fresh starts, site-resolved displacement gained **-11.99 [-33.56, 8.02] meV/atom** over the repaired property-only policy at evaluations 13–20 and **3.55 [0.00, 14.21]** at evaluation 40. The intervals adjust for all six registered contrasts.

[Numbered report](experiments/0183-p5-solver-repair-fresh-panels.md)


## Experiment 184 failed

**Experiment 184 recorded a launch failure.** Locust job 193435 stopped before opening the evaluator. The batch supplied a `.part` filename and the worker required a `.json` suffix. The job consumed one authorized slot and produced no observations or performance comparison.

[Numbered report](experiments/0184-p5-displacement-local-expert-selection.md)


## Experiment 185 closed

The early matched-minus-intact gain was -0.94 meV/atom with an adjusted interval of -3.60 to 0.03. At the early endpoint the adjusted interval against matched was -3.60 to 0.03 meV/atom, below the 20 meV/atom margin. The registered joint endpoint support criterion remained unmet. The terminal matched-minus-intact gain was -0.65 meV/atom with an adjusted interval of -2.59 to 0.00. At the terminal endpoint the adjusted interval against matched was -2.59 to 0.00 meV/atom, below the 20 meV/atom margin. The registered joint endpoint support criterion remained unmet. 18 of 48 panels met the reassignment criterion, against the required 36. Reassignment activity was insufficient to resolve attribution to the correct pairing. Inference covers starting sets on this fixed calculated alloy archive.

[Numbered report](experiments/0185-p5-displacement-local-expert-selection-replay.md)


## Experiment 186 closed

At the primary endpoint of 40 evaluations, the intact ranker did not meet the structural attribution criteria. Mean gain against archived EI was -2.45 meV/atom. Reassignment qualified at least five times in 47/48 panels (36 required). Over evaluations 13–20, the intact ranker did not meet the structural attribution criteria. Mean gain against archived EI was 0.80 meV/atom. Reassignment qualified at least five times in 23/48 panels (36 required). Inference covers starting-set variation on this fixed calculated alloy archive.

[Numbered report](experiments/0186-p5-displacement-selected-pairwise-ranking.md)


## Experiment 187 closed

E187 completed 336 trajectories and 13,440 counted evaluations. At count 40, the paired gain over widened nominal ranking was 1.947 meV/atom (adjusted interval -10.137 to 11.760). At count 40, widened reassignment qualified on 48/48 panels. The practical structural attribution criteria did not pass. At counts 13–20, widened reassignment qualified on 43/48 panels. The practical structural attribution criteria did not pass.

[Numbered report](experiments/0187-p5-displacement-ranking-shortlist-width.md)


## Experiment 188 closed

E188 completed 192 trajectories in one submission. At count 40 the intact arm averaged 2.718 meV/atom regret and ordinary EI averaged 0.443. Window 13-20 did not meet the structural-support criteria, with reassignment active on 6/48 panels. Weak reassignment leaves pairing attribution unresolved. Window 40 did not meet the structural-support criteria, with reassignment active on 45/48 panels.

[Numbered report](experiments/0188-p5-displacement-residual-transfer.md)


## Experiment 189 closed

On 48 starting sets, intact grouping gained -2.038 meV/atom over ordinary EI at count 40 (simultaneous interval -6.115 to 0.000). E189 did not meet the registered terminal support criterion and did not meet the early criterion. Reassignment was active on 7 early panels and 46 full-window panels. Inference covers starting-set variation on this calculated alloy archive. [Results](studies/p5-triplet-omission-ei/summary.json)

[Numbered report](experiments/0189-p5-triplet-omission-ei.md)


## Experiment 190 failed

E190 ran on Locust. A separate reconstruction recovered 8 of eight disputed proposals and 4 of their weight vectors. The independent audit remained incomplete, so this submission consumed one slot with efficacy estimates withheld.

[Numbered report](experiments/0190-p5-composition-matched-displacement-omission-ei.md)


## Experiment 191 failed

Experiment 191 consumed one authorized slot when Locust accepted job 193468. The scheduler reported a terminal execution failure. This experiment yielded no auditable performance comparison.

[Numbered report](experiments/0191-p5-portable-displacement-omission-ei.md)


## Experiment 192 closed

E192 completed 192 audited Castelli paths. Gains over the matched property-only interaction were -1.43 [-12.76, +9.91] early and +2.75 [-8.58, +14.08] at 40 in meV/atom.

[Numbered report](experiments/0192-p5-castelli-signed-lattice-interactions.md)


## Experiment 193 closed

E193 audited all 168 Li64 paths across 24 matched starts. Exchanged-mask minus intact-mask regret was +47.77 [+12.58, +82.95] meV/atom at count 40 and +3.52 [-31.66, +38.71] early, with simultaneous 95% intervals. The placement benefit is supported at count 40 and unresolved under the registered positive-lower-bound rule early. Inference is limited to the calculated paired-relaxation archive.

[Numbered report](experiments/0193-p5-li64-availability-placement.md)


## Experiment 194 closed

E194 audited 120 fresh Li64 paths on 24 matched panels. Exchanged minus intact regret was +61.40 [+26.70, +96.10] meV/atom at count 40 and +1.05 [-33.65, +35.75] over counts 13–20, with simultaneous 95% intervals. The terminal benefit replicated. The early comparison had insufficient exchange activity for attribution. These findings concern initialization on the fixed calculated archive.

[Numbered report](experiments/0194-p5-li64-fresh-availability-placement.md)


## Experiment 195 closed

E195 audited 120 new paths and 120 E194 references on 24 matched Li64 panels. Initial-only minus continuous regret at count 40 was -2.88 [-45.00, +39.24] meV/atom with a simultaneous 95% interval. The initial-only retention assessment was unresolved. Severe misses occurred on 0 initial-only and 0 continuous panels. These results concern starting-panel variation on one fixed calculated archive.

[Numbered report](experiments/0195-p5-li64-readability-timing.md)


## Experiment 196 closed

E196 audited 288 trajectories on 48 fresh matched Li64 panels. Initial-only minus continuous regret at count 40 was +1.14 [-4.12, +10.62] meV/atom with an adjusted 99.5% interval. The retention assessment was retained. The timing assessment was unresolved. Inference covers starting-panel variation on this fixed calculated archive.

[Numbered report](experiments/0196-p5-li64-initial-readability-retention.md)


## Experiment 197 closed

E197 audited 192 trajectories on 48 matched AFLOW panels. At count 40, mean intact regret was 720.69 meV/atom. Comparator-minus-intact gains with adjusted intervals were -48.60 [-168.39, +77.54] for ordinary EI, +50.10 [-68.24, +175.91] for residual placement and +8.16 [-126.93, +145.50] for exchanged placement. The terminal practical assessment was unresolved and placement attribution was unresolved. The early practical assessment was joint margin excluded and placement attribution was unresolved. Inference covers starting-panel variation on this fixed calculated archive.

[Numbered report](experiments/0197-p5-aflow-initial-paired-volume-placement.md)


## Experiment 198 closed

E198 audited 288 new and 144 archived trajectories on 48 matched Li64 panels. At count 40, fixed-quota volume minus readability regret was +123.59 [+96.00, +146.66] meV/atom. Fixed-quota retention was material loss and placement was unresolved. Conditional volume retention was material loss. Early fixed-quota retention was within margin without practical support. Inference covers starting-panel variation on this fixed calculated archive.

[Numbered report](experiments/0198-p5-li64-initial-volume-placement.md)


## Experiment 199 closed

E199 audited 144 new and 192 archived Li64 trajectories across 48 matched panels. At count 40, fully nominal minus intact regret was +78.16 [+46.02, +107.91] meV/atom and measured quota minus intact was +64.78 [+37.83, +92.50]. Incremental readability support was supported. Chemistry-constrained placement was insufficient activity with 32 adequate panels. Early incremental support was joint margin excluded. Inference covers variation in starting panels on this fixed archive.

[Numbered report](experiments/0199-p5-li64-chemistry-controlled-readability.md)


## Experiment 200 closed

E200 audited 192 new and 96 archived Li64 trajectories across 48 panels. At count 40, EI minus intact regret was +45.90 [+18.65, +75.11] meV/atom and fixed-quota medoids minus intact was +125.66 [+103.67, +143.07]. Practical incremental benefit passed. Strict exchange sensitivity did not pass and augmented exchange sensitivity passed. Fixed-quota retention was material loss and measured-quota retention was material loss. Early incremental benefit did not pass. Inference covers starting-panel variation on this fixed archive.

[Numbered report](experiments/0200-p5-li64-readability-coverage.md)


## Experiment 201 closed

E201 audited 192 logical Li64 paths with 190 unique executions and 144 archived references. At count 40, far minus near regret was +37.97 [+11.35, +71.45] meV/atom on 40 matched panels and three minus two swaps gave +6.12 [-20.63, +32.66] on 42 matched panels. Distance attribution did not pass and strength attribution did not pass. The six-panel interaction is descriptive. Inference covers initialization variation on the fixed calculated archive.

[Numbered report](experiments/0201-p5-li64-matched-readability-exchanges.md)


## Experiment 202 closed

E202 ran 240 confirmed-replay trajectories on the previously used AFLOW cohort. At evaluation 40, intact paid-volume interaction selection averaged 926.62 meV/atom regret, versus 872.43 for matched reward-only selection, 672.09 for ordinary composition EI, and 420.08 for the property-only forest. Paired structure added no demonstrated optimization benefit on this archive. The full report includes the paired intervals and reassignment activity.

[Numbered report](experiments/0202-p5-aflow-paid-volume-interaction-selection.md)


## Experiment 203 closed

Experiment 203 tested whether refitting both stages of PIMA after each paid measurement improves optimization. Across 32 matched starts on eight previously used Synthetic D libraries, retrained PIMA had higher mean regret than frozen PIMA at measurements 13–20 and at 40. The adjusted early interval excludes an improvement of two percentage points of the target range from retraining versus freezing. The terminal interval leaves that size of improvement possible. Correctly paired XRD did improve early regret over the retrained shuffled-XRD control. The registered improvement over composition-only expected improvement was unresolved at both endpoints. The results apply to these simulated libraries.

[Numbered report](experiments/0203-p5-adaptive-pima-retraining.md)


## Experiment 204 closed

Experiment 204 carried out the adaptive PIMA comparison on the two previously used measured HTEM archives. Both audits verified 192 matched campaign replays through count 40. Retraining reduced early mean regret versus frozen PIMA on Ba–Cu–S by 0.0307 eV, with an adjusted 95% interval of 0.0052 to 0.0783 eV. On that archive, retrained PIMA had 0.0663 eV more early regret than composition-only expected improvement, and its adjusted terminal interval excluded a 0.05 eV gain over that baseline. The retraining effect versus frozen PIMA remained unresolved on Cr–Mn–O at both endpoints and on Ba–Cu–S at 40. Neither archive met the joint criterion for a structural optimization gain. The comparisons describe site selection within the two fixed measured archives.

[Numbered report](experiments/0204-p5-adaptive-pima-measured-xrd.md)


## Experiment 205 closed

Experiment 205 compared rank-two NMF and PCA inside the same concatenated composition and XRD score GP. The independently audited replay covered 104 matched starts and 416 campaigns across three measured archives and eight Synthetic D libraries. No archive showed a clear NMF advantage over matched PCA at either endpoint. Synthetic D showed a 0.07481 reduction in early regret relative to composition EI on the target-range scale, with an adjusted interval of 0.01807 to 0.13327. The synthetic terminal interval favored correct pairing against live reassignment, while the PCA arm found all 32 optima by count 40. The registered joint criterion was unmet throughout. The NMF solver reached its iteration cap in 53 of 8,736 live and shadow NMF fits. All runs used the finite-iteration procedure registered before launch.

[Numbered report](experiments/0205-p5-nmf-vs-pca-xrd.md)


## Experiment 206 closed

Experiment 206 tested a paid-only XRD control variate on eight reused Synthetic D landscapes. All 768 paired campaigns completed and passed their independent audits. The learned adjustment met the registered joint regret criterion at none of the eight coupled noise-by-endpoint comparisons, and the reassignment control was active in every coupled window. At the strongest planted coupling and higher noise, the correction reduced the common-start property error RMS from 0.18094 to 0.16634 but produced 0.02292 more terminal latent regret than noise-aware composition EI, in fractions of the target range. The adjusted gain interval was −0.08433 to +0.02243. The oracle reduced observation error further and had inconsistent regret across settings. The controlled result concerns this learner, fixed acquisition rule, and the simulated within-specimen noise. The sealed replay ran on local CPU after Locust reset both SSH connections before login.

[Numbered report](experiments/0206-p5-xrd-control-variate.md)


## Experiment 207 closed

Experiment 207 ran the E205 hyperparameter sensitivity supplement on 104 matched archived starting panels. Neither refitted XRD policy met the practical gain criterion over refitted composition on any measured archive or endpoint. Adjusted intervals excluded a practical gain in 7/12 measured XRD-versus-composition comparisons. Synthetic D was sensitive to the refit. PCA had lower early regret than both composition and NMF under MAP.

[Numbered report](experiments/0207-p5-e205-hyperparameter-sensitivity.md)


## Experiment 208 closed

Experiment 208 reran the E206 oracle noise calibration across 32 matched Synthetic D panels. The calibrated oracle met the registered joint practical criterion in zero of eight coupled setting–endpoint comparisons. An adjusted interval excluded a practical combined gain in one comparison. At the strongest coupling and highest noise, the terminal gain over the original composition baseline was +0.03144 with an adjusted 95% interval of −0.15049 to +0.19102 of the target range. Applying the same reduced GP noise to raw observations captured most of that point gain. The incremental benefit attributable to XRD remained unresolved.

[Numbered report](experiments/0208-p5-e206-oracle-noise-calibration.md)


## Experiment 209 closed

Experiment 209 completed 240 independently checked campaigns on the two previously used measured XRD archives. Paired entropy search passed the registered joint criterion in none of four archive–endpoint comparisons. The adjusted intervals against matching composition entropy excluded a 0.05 eV gain in all four. On Cr–Mn–O, paired entropy had 0.08613 eV more regret than either EI policy at count 40. Ba–Cu–S paired entropy and composition entropy tied at count 40. The reassignment control did not meet the activity criterion on either archive, and doubling the posterior draws changed the selected recipe on 114 of 192 checked histories. The finding is conditional on the tested predictor, numerical approximation and archived pools.

[Numbered report](experiments/0209-p5-paired-entropy.md)

## Experiment 210 closed

Experiment 210 did not improve composition optimization with acquired XRD. On the 98-formula public calculated JARVIS archive, XRD-guided recombination had 151.93 meV/atom of mean regret over evaluations 13–20 versus 100.38 for composition EI and 117.44 for the same recombination rule driven by nominal chemistry. The adjusted interval versus composition EI confirmed higher regret, and all four composition-only comparisons excluded a 20 meV/atom early gain. Reassigning paid diffraction changed at least one early choice on 39/48 starts, so the structural input could affect selection. Its early regret contrast with live reassignment was unresolved. The two calculated archives support an inference about this mechanism and search policy, with no physical measurements.

[Numbered report](experiments/0210-p5-xrd-parent-recombination.md)

The sealed Locust rerun reproduced the primary early-regret comparison exactly. The same recipe sequence was selected in 574 of 576 campaigns and the registered decision was unchanged. [Locust reproduction](studies/p5-xrd-parent-recombination/LOCUST_REPLAY.md)

## Experiment 211 closed

Experiment 211 completed 144 audited Locust campaigns on the public calculated E136 selenium-oxide archive. Using an observed topology change to accelerate a local shrink or restart did not achieve the registered regret benefit. Early regret was 144.67 meV/atom with intact topology versus 145.18 for the matched property-only regional policy and 144.65 for the rate-matched policy. The adjusted intervals excluded a 20 meV/atom gain against all composition-only controls at both endpoints. Same-history topology reassignment changed 13 choices through evaluation 20 and 71 through evaluation 40. At evaluation 40 the global composition forest averaged 70.30 meV/atom regret, versus 111.40 for intact topology. These results describe the tested policy and reused, fixed calculated archive.

[Numbered report](experiments/0211-p5-structure-triggered-restart.md)

## Experiment 212 closed

Experiment 212 audited 104 matched starts across three measured archives and eight Synthetic D libraries. The no-prior CAMEO adaptation lowered regret against both composition-only controls on Cr–Mn–O at 700 °C (evaluation 40). At least one composition-only comparator had lower regret with simultaneous interval support on Ba–Cu–S at 300 °C (mean evaluations 13–20), Ba–Cu–S at 300 °C (evaluation 40), GPSS at 400 °C (evaluation 40).

The Fe–Ga–Pd implementation audit verified that the E212 adapter reproduces CAMEO phase mapping and the phase-to-property switch on identical measured histories. The property-stage choices diverged. E212 evaluates the P5 adaptation of CAMEO. [Implementation audit](studies/p5-cameo-archive-replay/CAMEO-IMPLEMENTATION-AUDIT.md)

The authors’ MATLAB controller is now packaged as an offline CAMEO entry point. It matched the corrected author reference on 336 of 336 next-recipe choices and all 12 uninterrupted Fe–Ga–Pd paths. The paired P5 transfer remains a separate validation stage. [Runnable reference and verification](studies/p5-cameo-archive-replay/DIRECT-CAMEO.md)

[Numbered report](experiments/0212-p5-cameo-archive-replay.md)

## Published CAMEO reproduction priority

P5's current priority is to reuse and verify the published CAMEO controller before evaluating it as the structure-aware comparator. The Fe–Ga–Pd package is the implementation reference. P5 campaign comparisons use identical counted starting recipes and the same evaluation cap. [Agent instructions](agent_instructions.md#current-priority--reproduce-published-cameo) · [Reproduction plan](studies/p5-cameo-archive-replay/CAMEO-REPRODUCTION-PLAN.md)

## Experiment 213 closed

Experiment 213 ran the verified public CAMEO controller on 64 matched panels from Synthetic D and the Fe–Co–Ni semisynthetic archive, with one or twelve shared starting recipes. All 288 paired and archived trajectories were audited through 40 observations. CAMEO had lower mean regret on Synthetic D over evaluations 13–20, with simultaneous intervals that included zero against both fitted-GP controls. GP-EI and reconstructed paper GP-UCB had lower mean early and terminal regret in the Fe–Co–Ni family under both starting protocols. CAMEO had lower mean terminal regret than uniform random in all four groups. Neither family established a CAMEO advantage over both fitted-GP controls at evaluation 40.

[Numbered report](experiments/0213-p5-direct-cameo-comparison.md)

## Experiment 214 closed

Experiment 214 checked the public Fe–Ga–Pd benchmark on 100 matched one-measurement starts. The comparison showed recovery of the early lag, with the later lead unresolved. In the paired CAMEO-minus-GP-UCB contrast, mean percent deviation differed by +8.04 [+2.09, +13.98] percentage points at measurement 5 and by -0.55 [-1.37, +0.26] over measurements 15–20. The original-code fixture matched with and without the AFLOW graph prior.

[Numbered report](experiments/0214-p5-cameo-fegapd-benchmark.md)

## Experiment 215 closed

Experiment 215 used the released CAMEO controller on measured spectra and properties from 921 Fe–Co–Ni recipes and 288 recipes on Bi–Cu–V wafer 3928. All 288 policy paths completed through 40 recipes, with 24 matched six-recipe starts per objective and four policy arms. CAMEO had more mean regret than composition GP-EI over measurements 10–20 for Kerr rotation by 0.149 mrad [0.113, 0.181], then tied at 40. The coercivity contrasts were unresolved. On Bi–Cu–V photocurrent, CAMEO had 1.595 µA more mean regret at 40 [0.868, 2.368] and found the measured maximum from 9 of 24 starts versus 21 of 24 for GP-EI. The offline matched-neighbor analysis found no robust increase in the composition-GP's held-out property-difference error across diffraction or phase regimes for any of the three measured properties. The archived measurements were used for this authorized benchmark.

[Numbered report](experiments/0215-p5-cameo-experimental-boundaries.md)

## Experiment 216 closed

Experiment 216 compared local GP-EI using paired XRD against composition EI, uniform local geometry, and locally reassigned diffraction. All 288 paths completed 40 counted recipes. Kerr rotation and photocurrent reached the measured maximum for every policy in all 24 starts by 40. On coercivity, paired XRD reduced terminal regret by 0.0323 mT versus composition [−0.215, 0.419] and 0.0051 mT versus uniform geometry [−0.058, 0.065]. None of the 27 adjusted contrasts established a gain. Of 2,448 adaptive decisions on intact histories, 610 used positive local variance and 32 chose a different recipe from both local controls. These results leave composition GP-EI as the working default for these archives.

[Numbered report](experiments/0216-p5-local-xrd-contrasts.md)

## Experiment 217 closed

Experiment 217 removed the extra local-variance penalty and retained the option of zero weight. While improvement remained possible, the local term activated on 599/1,238 decisions (48.4%) versus 281/1,257 (22.4%) in E216. Correct XRD pairing changed the choice relative to both local controls on 38/1,238 decisions. No registered comparison established a benefit. At 40, coercivity regret averaged 0.858 mT for paired XRD, 0.835 for uniform geometry and 0.950 for composition EI. Paired XRD incurred 1.45 µA more mean photocurrent regret than composition EI over counts 10–20 [0.13, 3.42]. Close this local covariance design and retain composition EI as the reference for these archives.

[Numbered report](experiments/0217-p5-local-xrd-penalty-ablation.md)

## Experiment 218 closed

**Experiment 218 isolated a loss during CAMEO’s regional property search.** After identical phase mapping, switching to global composition GP-EI reduced mean regret at measurement 40 from 2.145 to 0.149 µA for photocurrent and from 1.106 to 0.537 mT for coercivity. Starting EI immediately gave 0.549 µA and 0.919 mT. The two EI variants remained statistically unresolved. For Kerr rotation, immediate EI reached the exact optimum by 20 from 23 of 24 starts, versus 4 for CAMEO. Correct XRD assignments changed decisions without a supported regret advantage over local swaps. Keep composition EI as the reference on these two libraries. This comparison finds no reliable net gain from CAMEO within 40 measurements.

[Numbered report](experiments/0218-p5-cameo-stage-attribution.md)

