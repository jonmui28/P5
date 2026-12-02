# P5 agent guidance

## Scientific stance

Treat PIMA benefit as an open question. P4's reported results include weak calibration/log-score performance, inconclusive integrated-EI gains, and shuffled/random XRD arms outperforming intact XRD in some comparisons. Do not rewrite those as evidence that PIMA helps. Reproduce the source results and preserve the controls.

## P4 results to inspect

- [#38 calibration](https://github.com/jonmui28/P4/issues/38): development rescaling yielded 88.3% and 91.8% nominal 90% coverage at 10/20 observations, while 50% coverage was 68.5% and 75.4%; PIMA log score lost to linear ridge in all 8 validation libraries at both checkpoints; the preregistered gate was missed.
- [#39 synthetic integrated EI](https://github.com/jonmui28/P4/issues/39): at 20 observations, mean-only regret was 13.85 percentage points versus 9.83 for integrated EI; estimated gain 4.01 points with descriptive 95% interval [-0.22, 8.25], therefore inconclusive.
- [#40 NbVMnO integrated EI](https://github.com/jonmui28/P4/issues/40): pairing-by-integration interaction -0.41 points [-7.48, 6.79]; integration gain -0.36 [-5.47, 4.22] intact and +0.05 [-5.36, 4.61] shuffled; no clear evidence that integrated EI helps.
- [#32 paired/shuffled XRD](https://github.com/jonmui28/P4/issues/32): intact XRD hit the optimum on 26/48 starts and shuffled XRD on 39/48; attribution criterion failed.
- [#33 placebo](https://github.com/jonmui28/P4/issues/33): shuffled XRD beat intact across four fresh seeds and saved 8.79 evaluations on average; variance-matched random features saved 11.39 versus intact, while direct random-versus-shuffled difference was inconclusive.
- [#16](https://github.com/jonmui28/P4/issues/16) and [#17](https://github.com/jonmui28/P4/issues/17) report PIMA reconstruction errors of 0.661 and 0.341 versus PCA+ridge errors of 0.257 and 0.274 in the corresponding evaluations. [#21](https://github.com/jonmui28/P4/issues/21) reports that lowering XRD NRMSE did not improve top-decile recall.

Use these as issue-reported context and verify against the actual artifacts before using them as an analysis baseline. They do not establish why a method won or lost.

## Method review checks

- Inspect whether the proposed acquisition sees only query-time available information and models paired XRD/property uncertainty appropriately.
- Separate per-sample latent uncertainty from uncertainty in the learned encoder/decoder or cross-modal mapping; assess calibration.
- Treat held-out predictive accuracy, neighborhood stability, and downstream regret as distinct outcomes. Exact latent coordinates are not an invariant success criterion.
- Maintain matched budgets, starts, candidate sets, preprocessing, and objective direction across arms.
- Preserve intact, shuffled, and random-feature controls. Report null or adverse results and deviations.
- Check archive provenance, split leakage, duplicated samples, and P4 revision alignment before fitting or evaluating.

## Execution boundary

The charter in campaigns/charter.json is deliberately non-executable until its pending policy is implemented. Do not change it to a supported policy, approve it, run a campaign, acquire external data, or perform physical measurements as part of this planning request. The factory's ordinary charter approval process must be used after implementation and review. Do not publish or send messages externally without explicit authorization.
