# Research request to Agentic Research Factory

Experiment: p5-pima-voi-bo
Problem: P5
Status: planning draft; no run or measurement authorized.

## Request

Design and implement a reproducible offline replay study to test whether property-maximizing acquisition can also acquire paired measurements that improve the usefulness of a PIMA latent representation. The proposed policy values a candidate composition by the expected improvement in the best property recommendation after observing both its XRD and property (a paired, decision-aware knowledge-gradient/value-of-information rule).

The expected research output is an audited replay comparison against composition-only EI, P4 PIMA mean-only EI, P4 PIMA integrated EI, and shuffled or variance-matched random-feature placebos, using matched starts and query budgets. The primary metric is terminal property regret; latent reconstruction or calibration are secondary diagnostics. The policy must account for uncertainty in the learned mapping, not only per-sample latent variance.

## Required first steps

1. Find and identify the immutable P4 NbVMnO data and run artifacts behind [issue #40](https://github.com/jonmui28/P4/issues/40), with supporting context from [#32](https://github.com/jonmui28/P4/issues/32), [#33](https://github.com/jonmui28/P4/issues/33), [#38](https://github.com/jonmui28/P4/issues/38), and [#39](https://github.com/jonmui28/P4/issues/39).
2. Reproduce the relevant P4 baseline results before implementing a new acquisition rule. Record code/data/checkpoint hashes and explain any irrecoverable artifact.
3. Propose an acquisition and observation interface compatible with the factory's approval-gated workflow. The current generic runner does not implement this policy or the matched P4 replay harness; identify required framework changes and keep them separate from the scientific protocol.
4. Define leakage checks, paired seed analysis, and a practical effect threshold before confirmatory replay.
5. Return a concrete implementation and validation plan. Keep the campaign non-executable until the method, data, and measurement interface are reviewable and a separate exact charter can be approved.

## Hypothesis

At equal measurement budgets, paired decision-aware value of information will reduce terminal property regret versus composition-only EI and P4's PIMA-EI baselines. A PIMA-specific benefit must also exceed shuffled/random-feature placebos. Failure against any of these criteria is a meaningful negative result.

## Constraints

- Offline archived-data replay first; no new physical measurements in this request.
- No leaking a candidate's unmeasured XRD or property into its query-time decision.
- No assumption that reconstruction fidelity alone makes a latent useful for optimization.
- No causal or mechanistic claim based only on predictive/replay outcomes.
- No external publication or remote execution in this draft.
