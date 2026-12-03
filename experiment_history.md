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

The [eight-slot structure program](programs/p5-structure-eight.md) is configured for one approval per experiment. The factory first plans and reviews the acquisition-policy comparison. Its result informs the next draft under the eight-slot remaining budget.

## Required record for each future run

Record the issue number, UTC start/completion, immutable P4 data and source revisions, artifact hashes, plan ID, MLflow run ID if applicable, Git revisions, exact method/configuration, seeds/starts, observed results, uncertainty intervals, interpretation limits, deviations, and rationale for the next method change. Link to the approval-gated charter and preserve all arms including controls.
