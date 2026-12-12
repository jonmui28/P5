# Experiment 106: Can sparse starting coverage hide structural information that improves the final search?

- Experiment number: **106**
- Experiment key: `study:p5-six-pair-xrd-coverage-blind-spot`
- Status: `science_complete`
- [Original report](../studies/p5-six-pair-xrd-coverage-blind-spot/FINDINGS.md)
- Original report SHA-256: `aa16d2c8621d0348c9e94cf40627b005137311f1495c397bac10c234d897a09f`

Experiment 106 found identical gate decisions for the informative and independent sources in all 512 pairs of panel-only worlds. With dispersed starts, the informative gate used structure in 280/512 worlds and its independent-source control did so in 156/512. The dispersed-minus-panel changes in the gate's mean terminal gains were +0.00150 target SD over composition and -0.00812 over the matched independent source. These results did not meet the joint coverage criterion. For dispersed starts, practical gain at 20 measurements was supported for the exact-covariance benchmark, excluded for the pooled learner and excluded for the gate.

![Final-regret gains under panel-only and dispersed starts](../studies/p5-six-pair-xrd-coverage-blind-spot/e106_results.png)

All optimization effects use confirmed simple regret after 20 property observations, including the six starting observations. Effects below are expressed in generating-target standard deviations. Positive gains favor the named policy. Brackets are pointwise 95% intervals from 20,000 whole-world paired resamples. Practical support requires both lower bounds above 0.05. An upper bound below 0.05 for either comparison excludes the joint practical result. The dashed line in the figure marks that margin.

| Start schedule | Policy | Gain over composition | Gain over matched independent source | Joint practical result |
|---|---|---:|---:|---|
| Panel-only | Exact covariance | +0.05316 [+0.02673, +0.07937] | +0.05316 [+0.02673, +0.07937] | Unresolved |
| Panel-only | Pooled learner | -0.00245 [-0.03429, +0.02887] | +0.01582 [-0.01499, +0.04603] | Excluded |
| Panel-only | Six-pair gate | +0.00092 [-0.01981, +0.02208] | +0.02439 [+0.00441, +0.04478] | Excluded |
| Dispersed | Exact covariance | +0.08101 [+0.05745, +0.10546] | +0.08101 [+0.05745, +0.10546] | Supported |
| Dispersed | Pooled learner | -0.00149 [-0.02713, +0.02510] | +0.02671 [-0.00191, +0.05553] | Excluded |
| Dispersed | Six-pair gate | +0.00241 [-0.01737, +0.02236] | +0.01627 [-0.00590, +0.03887] | Excluded |

The informative and independent worlds share their entire target field, the source marginal covariance, and the exact paid panel inputs. The dispersed schedule changes the initial property and source locations. All methods within a schedule use its own matched baseline. The independently executed zero-cross-covariance benchmark equals composition on every world and schedule, so the two gain columns for exact covariance express the same comparison.

| Start schedule | Informative choices using structure | Independent choices using structure | Paired difference (percentage points) |
|---|---:|---:|---:|
| Panel-only | 184/512 | 184/512 | +0.00000 [+0.00000, +0.00000] |
| Dispersed | 280/512 | 156/512 | +24.21875 [+18.55469, +29.88281] |

The coverage criterion requires positive lower bounds for dispersed adoption discrimination and for both dispersed-minus-panel gate-gain changes. Adoption is a diagnostic of the six-pair decision. The design measures optimization through final regret.

| Terminal diagnostic | Panel-only | Dispersed | Dispersed minus panel |
|---|---:|---:|---:|
| Composition final regret | +0.22416 [+0.19442, +0.25570] | +0.19796 [+0.16876, +0.22857] | -0.02620 [-0.06381, +0.01073] |
| Independent pooled learner over composition | -0.01827 [-0.04766, +0.01069] | -0.02820 [-0.05394, -0.00266] | -0.00994 [-0.04920, +0.02912] |
| Independently gated control over composition | -0.02347 [-0.04323, -0.00426] | -0.01385 [-0.02940, +0.00022] | +0.00962 [-0.01547, +0.03409] |
| Exact covariance over pooled learner | +0.05561 [+0.02592, +0.08607] | +0.08250 [+0.05559, +0.11045] | +0.02689 [-0.01104, +0.06560] |
| Exact covariance over gate | +0.05225 [+0.02352, +0.08064] | +0.07859 [+0.05407, +0.10350] | +0.02635 [-0.01029, +0.06409] |
| Gate over pooled learner | +0.00336 [-0.02028, +0.02785] | +0.00390 [-0.01298, +0.02070] | +0.00054 [-0.02741, +0.02847] |
| Gate over composition | +0.00092 [-0.01981, +0.02208] | +0.00241 [-0.01737, +0.02236] | +0.00150 [-0.02778, +0.03022] |
| Gate over matched independent source | +0.02439 [+0.00441, +0.04478] | +0.01627 [-0.00590, +0.03887] | -0.00812 [-0.03828, +0.02201] |

| Policy | Panel-only mean final regret | Dispersed mean final regret |
|---|---:|---:|
| Composition EI | 0.22416 | 0.19796 |
| Exact covariance | 0.17100 | 0.11695 |
| Known-zero control | 0.22416 | 0.19796 |
| Pooled learner | 0.22661 | 0.19945 |
| Pooled independent control | 0.24243 | 0.22616 |
| Six-pair gate | 0.22324 | 0.19555 |
| Independently gated control | 0.24763 | 0.21181 |

This controlled generator shows the limits of the paid panel under its specified conditional covariance. The exact-covariance policy uses generator information. The learner and gate use acquired values. The synthetic result leaves measured-material transfer open. [Design](../studies/p5-six-pair-xrd-coverage-blind-spot/DESIGN.md) · [Data provenance](../studies/p5-six-pair-xrd-coverage-blind-spot/DATA_PROVENANCE.md) · [Independent review](../studies/p5-six-pair-xrd-coverage-blind-spot/POST_RUN_REVIEW.md)

[Exact terminal contrasts](../studies/p5-six-pair-xrd-coverage-blind-spot/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0106-six-pair-xrd-coverage-blind-spot.zip)
