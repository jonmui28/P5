# P5 after Experiment 106

Experiment 106 found identical gate decisions for the informative and independent sources in all 512 pairs of panel-only worlds. With dispersed starts, the informative gate used structure in 280/512 worlds and its independent-source control did so in 156/512. The dispersed-minus-panel changes in the gate's mean terminal gains were +0.00150 target SD over composition and -0.00812 over the matched independent source. These results did not meet the joint coverage criterion. For dispersed starts, practical gain at 20 measurements was supported for the exact-covariance benchmark, excluded for the pooled learner and excluded for the gate.

- [Numbered report and evidence](../experiments/0106-p5-six-pair-xrd-coverage-blind-spot.md)
- [Independent review](../studies/p5-six-pair-xrd-coverage-blind-spot/POST_RUN_REVIEW.md)
- [Native factory closing analysis](../studies/p5-six-pair-xrd-coverage-blind-spot/FACTORY_CLOSING_ANALYSIS.json)

## Experiments 97–106

The campaign used all ten authorized experiment slots. Every experiment used one Locust job, passed independent audit and report review, and was verified on GitHub. The sole optimization endpoint was confirmed simple regret after 20 property observations.

| Experiment | Locust job | Independent review |
|---|---:|---|
| [97](../experiments/0097-p5-cosnta-acquired-peak-representation.md) | 190179 | [Audited](../studies/p5-cosnta-acquired-peak-representation/POST_RUN_REVIEW.md) |
| [98](../experiments/0098-p5-znsnn-unused-peak-representation.md) | 190184 | [Audited](../studies/p5-znsnn-unused-peak-representation/POST_RUN_REVIEW.md) |
| [99](../experiments/0099-p5-measured-six-pair-xrd-use.md) | 190189 | [Audited](../studies/p5-measured-six-pair-xrd-use/POST_RUN_REVIEW.md) |
| [100](../experiments/0100-p5-crmno-six-pair-xrd-use.md) | 190200 | [Audited](../studies/p5-crmno-six-pair-xrd-use/POST_RUN_REVIEW.md) |
| [101](../experiments/0101-p5-six-vs-ten-pair-xrd-use.md) | 190210 | [Audited](../studies/p5-six-vs-ten-pair-xrd-use/POST_RUN_REVIEW.md) |
| [102](../experiments/0102-p5-composition-residual-xrd.md) | 190222 | [Audited](../studies/p5-composition-residual-xrd/POST_RUN_REVIEW.md) |
| [103](../experiments/0103-p5-residual-xrd-heldout-transfer.md) | 190233 | [Audited](../studies/p5-residual-xrd-heldout-transfer/POST_RUN_REVIEW.md) |
| [104](../experiments/0104-p5-six-scan-residual-xrd-choice.md) | 190238 | [Audited](../studies/p5-six-scan-residual-xrd-choice/POST_RUN_REVIEW.md) |
| [105](../experiments/0105-p5-cross-material-xrd-gate-calibration.md) | 190258 | [Audited](../studies/p5-cross-material-xrd-gate-calibration/POST_RUN_REVIEW.md) |
| [106](../experiments/0106-p5-six-pair-xrd-coverage-blind-spot.md) | 190267 | [Audited](../studies/p5-six-pair-xrd-coverage-blind-spot/POST_RUN_REVIEW.md) |

## What the continuation established

- **A larger pairing contrast can come from worse controls.** On the unused Zn–Sn–N holdout, fixed peaks improved mean final regret over raw XRD by 0.00713 eV. The paired gain increased by 0.02377 eV, of which 0.01664 eV came from the change in mapped regret. In Co–Sn–Ta E97, raw XRD beat local maps on one task while trailing composition EI. [E97](../experiments/0097-p5-cosnta-acquired-peak-representation.md) · [E98](../experiments/0098-p5-znsnn-unused-peak-representation.md)
- **A fixed six-pair score did not select useful XRD reliably.** The score cleared the practical gate criterion on zero of 12 previously measured tasks. Always-use XRD cleared its own margins on two tasks. Neither policy met its practical criterion on the two new Cr–Mn–O tasks. [E99](../experiments/0099-p5-measured-six-pair-xrd-use.md) · [E100](../experiments/0100-p5-crmno-six-pair-xrd-use.md)
- **More evidence at the same late decision provided limited gains.** With the first ten acquisition sites and two options for the final ten held fixed, the ten-pair rule beat the six-pair rule in two measured tasks, trailed in four, and tied in six. Only one of 12 tasks had a best-of-two gain above 0.05 eV. This bound applies to the tested pair of possible continuations after measurement ten. [E101](../experiments/0101-p5-six-vs-ten-pair-xrd-use.md)
- **Composition-residual XRD improved the Zn–Sn–N D replay.** It reduced mean final regret by 0.06225 eV versus composition, 0.05900 eV versus raw XRD, and 0.05138 eV versus its own matched maps. The intact and pairing advantages over raw survived every single-start and single-map omission. Omitting one start reduced the direct composition gain to 0.01086 eV. The initial six-scan reconstruction score remains descriptive and its strata contained different sets of pools. [E102](../experiments/0102-p5-composition-residual-xrd.md)
- **The measured transfer test did not replicate the practical residual gain.** Residual XRD met its joint criteria on zero of four physically disjoint holdouts. Only one holdout left more than 0.05 eV of composition-only regret. In the three holdouts with both reconstruction-score strata represented, the positive stratum had a larger residual-over-raw gain. This comparison stays within each task and does not test a rule that acts on the score. [E103](../experiments/0103-p5-residual-xrd-heldout-transfer.md)
- **Acting on the reconstruction score failed to improve on both fixed fits.** E104's rule met its practical margin in two Zn–Sn–N tasks, tying both fixed fits in one task and tying fixed residual XRD in the other. Across the seven tasks with both score signs on the fresh starts, the positive group had a 0.01699 eV smaller residual-over-raw gain on average within tasks. [E104](../experiments/0104-p5-six-scan-residual-xrd-choice.md)
- **Calibrating the six-pair cutoff across materials selected composition EI in all three folds.** No cutoff in the registered grid met the training requirements in both training materials in any fold. On held-out data, the fallback gained 0.00571 eV over the fixed zero cutoff when material means were weighted equally. It was identical to composition EI on every task and met the joint transfer criterion in zero of three materials. [E105](../experiments/0105-p5-cross-material-xrd-gate-calibration.md)
- **Dispersed starts improved detection of synthetic source signal.** In E106, the gate made identical decisions for all 512 informative and independent world pairs with the same six panel observations. Dispersed starts raised informative-minus-independent gate use by 24.22 percentage points (95% interval 18.55 to 29.88). The changes in the gate's final gain over composition and its matched independent source both had intervals spanning zero. With dispersed starts, exact covariance reduced final regret by 0.08101 target SD (0.05745 to 0.10546), clearing the 0.05 practical margin. The pooled learner and six-pair gate were both excluded at that margin. The exact covariance was given to the benchmark by the generator. [E106](../experiments/0106-p5-six-pair-xrd-coverage-blind-spot.md)

## What this implies for dataset conditions

Composition-only final regret bounds the gain a second channel can deliver at a fixed budget. The measured replays also show that beating shuffled structure can coexist with trailing composition, and that improving one representation can depend on a few starting sets. A dataset can contain structure–property information in regions a short start fails to sample. E106 shows that acquiring evidence of that information and learning how to use it for final optimization are separate requirements. The measured campaign leaves open which pre-query statistics predict a meaningful gain on a new material.

## Execution notes

E102 review corrected the timing of the reconstruction-score calculation to occur after the sixth paid receipt. E103 repeated its review after an exact comparison corrected the treatment of values on the strict 0.05 eV boundary. Both revisions preceded any cluster allocation. A shorter evidence packet allowed the E105 analyst to complete after its first attempt timed out. E106's opening report sentence was numbered and independently reviewed again to satisfy the publication check. Each experiment used one Locust job.
