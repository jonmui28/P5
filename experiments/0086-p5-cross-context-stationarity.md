# Experiment 86: Does context-specific fitting recover final-regret gains under opposite structural couplings?

- Experiment number: **86**
- Experiment key: `study:p5-cross-context-stationarity`
- Status: `science_complete`
- [Original report](../studies/p5-cross-context-stationarity/FINDINGS.md)
- Original report SHA-256: `1f008bc6968747c6ca82fc46d0a8c1f4815f0a9446c7ef9aec39bc59ea0d6ccd`

Experiment 86 compared uniform and opposite-sign couplings on 2,048 matched synthetic worlds. The estimated pooled direct loss from reversal was +0.0515 target SD. Block-specific fitting changed direct gain by +0.0320 over pooling under reversal. The registered cancellation mechanism was supported. The block-specific direct gain at the 0.05 practical margin was excluded.

![Final-regret contrasts for uniform and reversed coupling](../studies/p5-cross-context-stationarity/e86_results.png)

Intervals are paired, pointwise 95% bootstrap intervals over complete worlds. Gains compare a policy with composition EI or its model-matched independent source. The known comparator reverses each acquired sign and exactly reproduced its posterior and choices in both encodings in every world. Known-zero coupling followed composition EI throughout. The two block-specific fits on the informative source chose identical full paths in 2,048 of 2,048 worlds.

| Policy | Uniform signs mean final regret | Opposite signs mean final regret |
|---|---:|---:|
| Composition EI | 0.19219 | 0.19219 |
| Known coupling, informative | 0.12368 | 0.12368 |
| Known zero, independent | 0.19219 | 0.19219 |
| Pooled fit, informative | 0.13665 | 0.18814 |
| Pooled fit, independent | 0.20460 | 0.20134 |
| Block-specific fit, informative | 0.15618 | 0.15618 |
| Block-specific fit, independent | 0.21014 | 0.21014 |

| Contrast | Estimate | Paired pointwise 95% interval |
|---|---:|---:|
| Composition regret difference across encodings | +0.00000 | [+0.00000, +0.00000] |
| Block-specific pairing · uniform signs | +0.05396 | [+0.03957, +0.06842] |
| Block-specific minus pooled pairing gain · uniform signs | -0.01399 | [-0.03141, +0.00347] |
| Known pairing · uniform signs | +0.06851 | [+0.05484, +0.08235] |
| Pooled pairing · uniform signs | +0.06796 | [+0.05336, +0.08251] |
| Block-specific direct · uniform | +0.03601 | [+0.02324, +0.04885] |
| Block-specific independent vs composition · uniform signs | -0.01795 | [-0.03171, -0.00462] |
| Block-specific minus pooled direct gain · uniform signs | -0.01953 | [-0.03012, -0.00911] |
| Known · uniform | +0.06851 | [+0.05484, +0.08235] |
| Pooled direct · uniform | +0.05554 | [+0.04197, +0.06925] |
| Pooled independent vs composition · uniform signs | -0.01241 | [-0.02467, -0.00009] |
| Block-specific independent cost versus pooled · uniform signs | +0.00554 | [-0.00797, +0.01932] |
| Block-specific direct loss from reversal | +0.00000 | [+0.00000, +0.00000] |
| Block-specific pairing loss from reversal | +0.00000 | [+0.00000, +0.00000] |
| Block-specific pairing · reversed | +0.05396 | [+0.03957, +0.06842] |
| Block-specific pairing recovery | +0.04076 | [+0.02265, +0.05879] |
| Known pairing · opposite signs in two blocks | +0.06851 | [+0.05484, +0.08235] |
| Pooled pairing · reversed | +0.01321 | [-0.00115, +0.02733] |
| Block-specific direct · reversed | +0.03601 | [+0.02324, +0.04885] |
| Block-specific independent vs composition · opposite signs in two blocks | -0.01795 | [-0.03171, -0.00462] |
| Block-specific direct recovery | +0.03196 | [+0.01902, +0.04498] |
| Known · reversed | +0.06851 | [+0.05484, +0.08235] |
| Pooled direct · reversed | +0.00405 | [-0.00852, +0.01643] |
| Pooled independent vs composition · opposite signs in two blocks | -0.00916 | [-0.02122, +0.00297] |
| Block-specific independent cost versus pooled · opposite signs in two blocks | +0.00880 | [-0.00494, +0.02266] |
| Known direct gain difference across encodings | +0.00000 | [+0.00000, +0.00000] |
| Pooled direct loss from reversal | +0.05149 | [+0.03778, +0.06523] |
| Pooled pairing loss from reversal | +0.05475 | [+0.03732, +0.07231] |

The reversible recoding preserved the source covariance and the target information available under the correct model. The pooled learner estimates one signed relationship from its acquired history. The block-specific learner estimates a separate relationship in each block. Under reversal, its direct gain was +0.03601 with an upper interval bound of 0.04885. Its pairing gain was +0.05396, which includes any regret increase caused by fitting the independent source. This separates the practical optimization claim from the pairing result. With uniform signs, the block-specific minus pooled difference in direct gain was -0.01953 [-0.03012, -0.00911], showing the performance cost of four fitted relationships in that condition.

This experiment uses generated target and source values on public composition geometry. The evidence applies to the specified coupling law and the two acquired-history learners. The measured Ba–Cu–S sources could have different cross-context relationships. [Design](../studies/p5-cross-context-stationarity/DESIGN.md) · [Independent review](../studies/p5-cross-context-stationarity/POST_RUN_REVIEW.md)

[Canonical terminal contrasts](../studies/p5-cross-context-stationarity/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0086-cross-context-stationarity.zip)
