# P5 experiment history

## Current state

No optimization campaign or physical measurement has run. P5 has a research definition, a proposed protocol, and a factory handoff request. The charter is intentionally not accepted by the generic runner because the proposed paired value-of-information policy and P4 replay interface are not implemented.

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

The researcher now authorized revised streamed numerical validation followed, if it passes reviewed numerical/resource requirements, by a fresh full four-arm EI/rollout with/without structure comparison. New study studies/p5-planning-validation-v2. Current status: implementation and review, no revised job yet submitted. The fixed twenty-synthesis/property-experiment endpoint, characterization-after-selection rule and no-economics priority remain. New outcomes will be appended after independent verification.
