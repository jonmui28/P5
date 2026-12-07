# Experiment 62: Planning comparison stopped before scientific execution

<!-- research-factory:report-numbering -->
**Report coverage:** Experiment 62. Labels 56–63 were assigned retrospectively on 6 December 2026; this is not a new execution.
[Open the numbered experiment report](../../experiments/0062-p5-policy-planning.md).
<!-- /research-factory:report-numbering -->

The proposed four-arm, twenty-experiment comparison was not run. Its first preregistered fabricated numerical screen did not establish the required planning accuracy, and the prospectively fixed stopping rule was followed. There are no new scientific optimizer results, dataset-condition findings, primary effect estimates or terminal-regret curves from this block.

The tested state was composition-only planning after the six fixed initialization experiments in toy library 902612050300. The production approximation used 24 first actions and 64 antithetic fantasies, selecting candidate 374. An independent 512-fantasy search over all 696 eligible candidates nominated 105. A separate 4096-fantasy validation, analyzed as 2048 independent antithetic-pair averages, estimated the reference-minus-production expected terminal-best difference at **0.00720**, with standard error **0.00871**. The registered simultaneous one-sided upper bound was **0.02808**, exceeding the fixed **0.01** numerical tolerance.

The point estimate was below the tolerance. Failure means that this procedure could not certify sufficiently small selected-action error; it does **not** demonstrate that the true error exceeds 0.01, that production rollout is worse than EI, or that structure lacks value. The reference itself is a finite-sample nominee, not an exact optimal planner. This was a numerical fidelity check using complete hypothetical EI continuations through count 20, not an isolated-measurement optimization benchmark.

The other five fixed accuracy states remain unrun. The screen used only the disjoint fabricated namespace. It took 340.6537 seconds with peak reported working set 319225856 bytes, and its six bound source files had matching before/after hashes. These measurements describe this partial preflight; they do not establish full 32- or 64-library feasibility. No full scientific worker or complete-cohort resource rehearsal was undertaken, no scientific field was generated, and no Locust scientific job was submitted.

Consequently, this block does not distinguish an information ceiling from a policy limitation. The preceding controlled studies remain the scientific evidence: some structural observations change the correct target posterior, but a mean twenty-experiment optimization benefit was not established. Those unresolved scientific results cannot be converted into a negative conclusion by this computational stop. Nor does this stop prove that every possible planner, resource allowance or application-specific formulation would fail.

All numerical settings, evidence and source pins are preserved. No tolerance relaxation, extra fantasies, easier generator, smaller domain/cohort, new horizon or automatic retry follows. The authorized procedure ends with a recorded feasibility limitation rather than a lower-fidelity scientific comparison.

Evidence: `NUMERICAL_SCREEN.json`, SHA-256 `8627a666f6fc9dcbb40d7cc5aa6a7b7c7b238dcf994c81d319a48d9f2a6f1e93`; `accuracy_result.json`, SHA-256 `573f61409f7c02d414e0c50e9e7e60f2d89ca5925f9b97ddea2d6d1f281bd391`. The latter binds the saved production, nomination and independent validation paths/returns, toy fields, known prior and unchanged screened sources.
