# P5 experimental protocol (draft)

## Stage 0 — recover and audit P4 evidence

1. Locate the P4 NbVMnO archive and the exact code, model checkpoints, preprocessing, candidate pool, split definitions, seeds, and run logs behind issues [#32](https://github.com/jonmui28/P4/issues/32), [#33](https://github.com/jonmui28/P4/issues/33), and [#40](https://github.com/jonmui28/P4/issues/40). Also review [#38](https://github.com/jonmui28/P4/issues/38) and [#39](https://github.com/jonmui28/P4/issues/39) for calibration and sequential-EI context.
2. Record source locations, Git revisions, archive and checkpoint hashes, licenses/access conditions, target-property units and direction, and how missing or repeated measurements are handled. No P4 data are currently bundled in this repository.
3. Reproduce the reported P4 comparisons before changing the method. If the archive or artifacts are unavailable, stop the replay plan and report the missing dependency instead of substituting a different dataset silently.

## Stage 1 — implement and verify the acquisition design

Specify a discrete candidate set and an observation model for the paired outcome (XRD, property). For each candidate, estimate how that observation would change the posterior property decision across the candidate set; select the candidate with the largest expected terminal decision value. Freeze the posterior update, Monte Carlo/sample count, random seeds, numerical safeguards, and any cost adjustment before confirmatory replay.

The proposal must distinguish (a) uncertainty in a sample's PIMA latent from (b) uncertainty in the learned encoder/decoder or cross-modal mapping. Calibrate the latter with a justified ensemble/bootstrap or another explicit method. Do not claim that better cross-modal reconstruction alone solves the query-time modality gap: verify candidate-time availability, calibration, and whether predictions change the property decision.

Before a run, add a non-executing unit/replay check for the decision logic and confirm it uses only information available at selection time. This project currently has no implemented acquisition code, replay harness, or tested measurement interface.

## Stage 2 — matched replay comparison

Use identical candidate sets, initial labeled observations, measurement budgets, and random starts for all arms. Keep a held-out evaluation set fixed and inaccessible to policies. Where exact P4 starts are recoverable, replay those; otherwise define and freeze new starts before inspecting results.

Compare at minimum:

1. Composition-only GP expected improvement.
2. P4 PIMA mean-only EI.
3. P4 PIMA integrated EI (with the exact P4 implementation and settings).
4. Proposed paired decision-aware value of information.
5. PIMA/XRD association-shuffled placebo.
6. Variance-matched random-feature placebo if it can be reproduced from P4.
7. Property-only knowledge gradient under the same lookahead and budget.

Use paired seeds and report per-seed terminal regret and full best-so-far curves. Include the same number of acquired observations per arm. Preserve P4's reported arms where possible; any deviations must be recorded before results are examined.

## Leakage and validity checks

- At each decision, the policy may use only current labeled observations and pre-query inputs/metadata. Hide the selected candidate's XRD, property, and any derived target-dependent features until after selection.
- Fit scaling and preprocessing on training data only. Keep split assignment and held-out outcomes fixed across arms.
- For the shuffled placebo, permute XRD-to-composition pairing within a preregistered scheme while preserving the XRD marginal distribution. Do not use a shuffle that accidentally exposes the true pairing through indices or metadata.
- Ensure all arms use the same objective direction, candidate feasibility rules, query budget, and stopping rule.
- Report failures, skipped seeds, and all deviations. Do not select checkpoints, seeds, or outcome definitions based on which favors the proposed policy.

## Analysis and decision gate

Primary estimand: paired difference in terminal simple regret between the proposed policy and each baseline at the fixed budget. Lower regret is better. Report point estimates, paired uncertainty intervals, and the preregistered minimum practically meaningful effect. The project owner must set that effect threshold after the P4 variance and measurement costs are audited but before confirmatory outcomes are unblinded.

A claim of PIMA-specific value additionally requires the proposed policy to beat relevant shuffled/random-feature controls under the same protocol. If regret improves without representation metrics improving, report an optimization gain without attributing it to improved PIMA representation. If representation metrics improve but regret does not, report that as a useful representation result that did not help optimization. Do not infer a physical mechanism from replay alone.

## Campaign readiness

This plan is not an executable charter. The generic factory currently accepts only random_search, gp_expected_improvement, codex_exec, and fixed_schedule; it does not implement the paired knowledge-gradient policy or the required P4 replay harness. measurement.py is still a refusing stub. Do not validate/approve/run a campaign until the data interface and decision policy are implemented, source/data provenance is pinned, and the protocol is reviewed. Any real measurement needs its own explicit approved charter.
