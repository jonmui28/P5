# Experiment 90: Can fixed partial pooling retain acquired-source gains under sign changes?

- Experiment number: **90**
- Experiment key: `study:p5-partial-pooling-sign-variation`
- Status: `science_complete`
- [Original report](../studies/p5-partial-pooling-sign-variation/FINDINGS.md)
- Original report SHA-256: `c32c98e3c1705886ad09e7808c5c90fd21c6b16907e0fd7d5791fbca28805bc8`

Experiment 90 compared fixed partial pooling on 1,024 paired synthetic worlds. Partial pooling gained +0.03418 target SD over separate fits with uniform signs and +0.02235 over full pooling with mixed signs. The registered compromise was supported. Its practical direct-and-pairing gain was unresolved under uniform signs and excluded under mixed signs.

![Partial pooling with uniform and mixed signs](../studies/p5-partial-pooling-sign-variation/e90_results.png)

Points show mean paired gains, with pointwise 95% intervals from whole-world resampling. Positive values favor the policy named first. The dashed line marks the 0.05 target-SD practical threshold. Each world retains both conditions and all 18 histories in each resample.

| Policy | Uniform signs final regret | Mixed signs final regret |
|---|---:|---:|
| Composition EI | 0.19025 | 0.19025 |
| Known coupling, informative | 0.12474 | 0.12474 |
| Known zero, independent | 0.19025 | 0.19025 |
| Pooled, informative | 0.13134 | 0.18380 |
| Pooled, independent | 0.20373 | 0.20358 |
| Separate fits, informative | 0.16249 | 0.16249 |
| Separate fits, independent | 0.22176 | 0.22176 |
| Partial pooling, informative | 0.12831 | 0.16144 |
| Partial pooling, independent | 0.20559 | 0.20789 |

| Final contrast | Paired mean | Pointwise 95% interval |
|---|---:|---:|
| composition regret difference | +0.00000 | [+0.00000, +0.00000] |
| Separate fits over their independent source · uniform signs | +0.05926 | [+0.03724, +0.08138] |
| B context minus pooled · uniform signs | -0.01312 | [-0.04158, +0.01441] |
| Known coupling over its independent source · uniform signs | +0.06551 | [+0.04650, +0.08468] |
| Full pooling over its independent source · uniform signs | +0.07239 | [+0.05298, +0.09237] |
| Partial pooling over its independent source · uniform signs | +0.07728 | [+0.05800, +0.09700] |
| Partial minus separate pairing gain · uniform signs | +0.01801 | [-0.00898, +0.04585] |
| Partial minus full pooled pairing gain · uniform signs | +0.00489 | [-0.00973, +0.01970] |
| Separate fits over composition · uniform signs | +0.02776 | [+0.01105, +0.04454] |
| Separate independent fit over composition · uniform signs | -0.03151 | [-0.05319, -0.00951] |
| D context minus pooled · uniform signs | -0.03116 | [-0.04612, -0.01649] |
| Known coupling over composition · uniform signs | +0.06551 | [+0.04650, +0.08468] |
| Full pooling over composition · uniform signs | +0.05891 | [+0.04097, +0.07742] |
| Pooled independent source over composition · uniform signs | -0.01348 | [-0.02891, +0.00181] |
| Partial pooling over composition · uniform signs | +0.06194 | [+0.04441, +0.07992] |
| Partial-pooling independent source over composition · uniform signs | -0.01534 | [-0.03162, +0.00108] |
| Partial pooling over separate fits · uniform signs | +0.03418 | [+0.02084, +0.04831] |
| Partial pooling over full pooling · uniform signs | +0.00303 | [-0.00602, +0.01243] |
| context independent cost vs pooled · uniform signs | +0.01803 | [-0.00475, +0.04090] |
| shrinkage independent cost vs context · uniform signs | -0.01617 | [-0.03852, +0.00636] |
| shrinkage independent cost vs pooled · uniform signs | +0.00187 | [-0.00954, +0.01325] |
| context direct gain loss from flips | +0.00000 | [+0.00000, +0.00000] |
| context pairing gain loss from flips | +0.00000 | [+0.00000, +0.00000] |
| Separate fits over their independent source · mixed signs | +0.05926 | [+0.03724, +0.08138] |
| B context minus pooled · mixed signs | +0.03948 | [+0.01074, +0.06718] |
| Known coupling over its independent source · mixed signs | +0.06551 | [+0.04650, +0.08468] |
| Full pooling over its independent source · mixed signs | +0.01979 | [-0.00083, +0.04082] |
| Partial pooling over its independent source · mixed signs | +0.04645 | [+0.02577, +0.06766] |
| Partial minus separate pairing gain · mixed signs | -0.01281 | [-0.03964, +0.01449] |
| Partial minus full pooled pairing gain · mixed signs | +0.02666 | [+0.01006, +0.04356] |
| Separate fits over composition · mixed signs | +0.02776 | [+0.01105, +0.04454] |
| Separate independent fit over composition · mixed signs | -0.03151 | [-0.05319, -0.00951] |
| D context minus pooled · mixed signs | +0.02130 | [+0.00253, +0.03997] |
| Known coupling over composition · mixed signs | +0.06551 | [+0.04650, +0.08468] |
| Full pooling over composition · mixed signs | +0.00645 | [-0.01170, +0.02514] |
| Pooled independent source over composition · mixed signs | -0.01334 | [-0.03019, +0.00348] |
| Partial pooling over composition · mixed signs | +0.02880 | [+0.01093, +0.04723] |
| Partial-pooling independent source over composition · mixed signs | -0.01765 | [-0.03536, -0.00049] |
| Partial pooling over separate fits · mixed signs | +0.00105 | [-0.01667, +0.01866] |
| Partial pooling over full pooling · mixed signs | +0.02235 | [+0.01043, +0.03485] |
| context independent cost vs pooled · mixed signs | +0.01817 | [-0.00260, +0.03879] |
| shrinkage independent cost vs context · mixed signs | -0.01386 | [-0.03371, +0.00628] |
| shrinkage independent cost vs pooled · mixed signs | +0.00431 | [-0.00752, +0.01651] |
| oracle direct gain difference | +0.00000 | [+0.00000, +0.00000] |
| pooled direct gain loss from flips | +0.05246 | [+0.03404, +0.07114] |
| pooled pairing gain loss from flips | +0.05260 | [+0.02830, +0.07716] |
| shrinkage direct gain loss from flips | +0.03313 | [+0.01621, +0.04998] |
| shrinkage pairing gain loss from flips | +0.03083 | [+0.00722, +0.05436] |

Partial pooling maximizes each block's own acquired conditional likelihood with fixed squared-distance penalty 4 toward the pooled estimate. The same penalty applies to the matched independent controls. The compromise criterion compares partial pooling with separate fits under uniform signs and full pooling under mixed signs. The practical criterion in each condition compares against both composition and the matched independent source. The independent-source outcomes identify where an apparent pairing gain includes worse performance when fitting an uninformative source.

The matched factorial comparison used fresh synthetic worlds on E86's public geometry. The source information under the known comparator stayed fixed, while two blocks changed the sign of the observed source. Regret is confirmed at observation 20 throughout. The result concerns this registered fixed penalty and generated relation. [Design](../studies/p5-partial-pooling-sign-variation/DESIGN.md) · [Independent review](../studies/p5-partial-pooling-sign-variation/POST_RUN_REVIEW.md)

[Canonical terminal evidence](../studies/p5-partial-pooling-sign-variation/result/evidence/primary_contrasts.json) · [Exact grid receipt](../studies/p5-partial-pooling-sign-variation/result/evidence/shrinkage_grid_receipt.json) · [Evidence archive](../artifacts/p5-experiment-0090-partial-pooling-sign-variation.zip)
