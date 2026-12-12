# Experiment 96: Does distributing structural reliability across contexts improve final BO regret?

- Experiment number: **96**
- Experiment key: `study:p5-structural-signal-coverage`
- Status: `science_complete`
- [Original report](../studies/p5-structural-signal-coverage/FINDINGS.md)
- Original report SHA-256: `be554ea2438f6bcc6deaaf59f6a678453d5b9ea07b1c401e64f5676912315c0f`

Experiment 96 compared uniform reliability with two fixed concentration masks in 1,024 paired synthetic worlds. Averaged across masks, concentration changed direct gain by -0.00922 target SD with known loadings, -0.00300 under full pooling, and +0.01997 under separate fits. The corresponding known-to-learned gap changes were -0.00622 and -0.02919 target SD. The joint practical criterion was supported in 0 of six profile and fitting-scope combinations, and excluded in 6.

![Final-regret gains and known-to-learned gaps by structural reliability profile](../studies/p5-structural-signal-coverage/e96_results.png)

Points show mean paired contrasts, with pointwise 95% whole-world percentile intervals. A positive direct gain means lower final regret. A positive gap change means that the difference between the learned fit's regret and the known-loading regret was larger under concentration. The dashed line marks 0.05 target SD.

| Policy | Mean final regret (target SD) |
|---|---:|
| Composition EI | 0.16905 |
| Separate fits with independent source | 0.19065 |
| Concentrated in blocks 0 and 2 · Separate fits | 0.15541 |
| Concentrated in blocks 1 and 3 · Separate fits | 0.17262 |
| Uniform reliability · Separate fits | 0.18399 |
| Concentrated in blocks 0 and 2 · Known loadings | 0.14809 |
| Concentrated in blocks 1 and 3 · Known loadings | 0.14843 |
| Uniform reliability · Known loadings | 0.13904 |
| Known zero | 0.16905 |
| Full pooling with independent source | 0.18232 |
| Concentrated in blocks 0 and 2 · Full pooling | 0.15961 |
| Concentrated in blocks 1 and 3 · Full pooling | 0.17175 |
| Uniform reliability · Full pooling | 0.16268 |

| Reliability profile | Practical full pooling | Practical separate fits |
|---|---|---|
| Uniform reliability | Excluded | Excluded |
| Concentrated in blocks 0 and 2 | Excluded | Excluded |
| Concentrated in blocks 1 and 3 | Excluded | Excluded |

| Final-regret contrast | Mean (target SD) | Pointwise 95% interval |
|---|---:|---:|
| Concentrated in blocks 0 and 2 · Separate fits relative to own independent control | +0.03524 | [+0.01797, +0.05282] |
| Concentrated in blocks 0 and 2 · Known loadings relative to own independent control | +0.02096 | [+0.00550, +0.03674] |
| Concentrated in blocks 0 and 2 · Full pooling relative to own independent control | +0.02271 | [+0.00441, +0.04087] |
| Concentrated in blocks 0 and 2 · Separate fits relative to composition | +0.01363 | [-0.00411, +0.03128] |
| Concentrated in blocks 0 and 2 · Known loadings relative to composition | +0.02096 | [+0.00550, +0.03674] |
| Concentrated in blocks 0 and 2 · Full pooling relative to composition | +0.00944 | [-0.00866, +0.02786] |
| Concentrated in blocks 0 and 2 · Regret gap from known to separate | +0.00733 | [-0.00913, +0.02415] |
| Concentrated in blocks 0 and 2 · Regret gap from known to pooled | +0.01152 | [-0.00646, +0.02959] |
| Blocks 0 and 2 versus uniform · Separate fits relative to own independent control | +0.02857 | [+0.00951, +0.04789] |
| Blocks 0 and 2 versus uniform · Known loadings relative to own independent control | -0.00905 | [-0.02568, +0.00750] |
| Blocks 0 and 2 versus uniform · Full pooling relative to own independent control | +0.00307 | [-0.01634, +0.02258] |
| Blocks 0 and 2 versus uniform · Separate fits relative to composition | +0.02857 | [+0.00951, +0.04789] |
| Blocks 0 and 2 versus uniform · Known loadings relative to composition | -0.00905 | [-0.02568, +0.00750] |
| Blocks 0 and 2 versus uniform · Full pooling relative to composition | +0.00307 | [-0.01634, +0.02258] |
| Blocks 0 and 2 versus uniform · Regret gap from known to separate | -0.03762 | [-0.06021, -0.01522] |
| Blocks 0 and 2 versus uniform · Regret gap from known to pooled | -0.01212 | [-0.03596, +0.01118] |
| Concentrated in blocks 1 and 3 · Separate fits relative to own independent control | +0.01803 | [+0.00209, +0.03430] |
| Concentrated in blocks 1 and 3 · Known loadings relative to own independent control | +0.02062 | [+0.00597, +0.03541] |
| Concentrated in blocks 1 and 3 · Full pooling relative to own independent control | +0.01057 | [-0.00811, +0.02951] |
| Concentrated in blocks 1 and 3 · Separate fits relative to composition | -0.00358 | [-0.02265, +0.01562] |
| Concentrated in blocks 1 and 3 · Known loadings relative to composition | +0.02062 | [+0.00597, +0.03541] |
| Concentrated in blocks 1 and 3 · Full pooling relative to composition | -0.00270 | [-0.02037, +0.01490] |
| Concentrated in blocks 1 and 3 · Regret gap from known to separate | +0.02420 | [+0.00724, +0.04083] |
| Concentrated in blocks 1 and 3 · Regret gap from known to pooled | +0.02332 | [+0.00461, +0.04224] |
| Blocks 1 and 3 versus uniform · Separate fits relative to own independent control | +0.01136 | [-0.00920, +0.03228] |
| Blocks 1 and 3 versus uniform · Known loadings relative to own independent control | -0.00939 | [-0.02672, +0.00738] |
| Blocks 1 and 3 versus uniform · Full pooling relative to own independent control | -0.00907 | [-0.02682, +0.00891] |
| Blocks 1 and 3 versus uniform · Separate fits relative to composition | +0.01136 | [-0.00920, +0.03228] |
| Blocks 1 and 3 versus uniform · Known loadings relative to composition | -0.00939 | [-0.02672, +0.00738] |
| Blocks 1 and 3 versus uniform · Full pooling relative to composition | -0.00907 | [-0.02682, +0.00891] |
| Blocks 1 and 3 versus uniform · Regret gap from known to separate | -0.02075 | [-0.04632, +0.00416] |
| Blocks 1 and 3 versus uniform · Regret gap from known to pooled | -0.00032 | [-0.02516, +0.02452] |
| Mean concentrated versus uniform · Separate fits relative to own independent control | +0.01997 | [+0.00318, +0.03701] |
| Mean concentrated versus uniform · Known loadings relative to own independent control | -0.00922 | [-0.02332, +0.00487] |
| Mean concentrated versus uniform · Full pooling relative to own independent control | -0.00300 | [-0.01849, +0.01273] |
| Mean concentrated versus uniform · Separate fits relative to composition | +0.01997 | [+0.00318, +0.03701] |
| Mean concentrated versus uniform · Known loadings relative to composition | -0.00922 | [-0.02332, +0.00487] |
| Mean concentrated versus uniform · Full pooling relative to composition | -0.00300 | [-0.01849, +0.01273] |
| Mean concentrated versus uniform · Regret gap from known to separate | -0.02919 | [-0.04978, -0.00874] |
| Mean concentrated versus uniform · Regret gap from known to pooled | -0.00622 | [-0.02623, +0.01358] |
| Separate independent control over composition | -0.02160 | [-0.03997, -0.00304] |
| Pooled independent control over composition | -0.01327 | [-0.02882, +0.00206] |
| Uniform reliability · Separate fits relative to own independent control | +0.00667 | [-0.01385, +0.02676] |
| Uniform reliability · Known loadings relative to own independent control | +0.03001 | [+0.01212, +0.04858] |
| Uniform reliability · Full pooling relative to own independent control | +0.01964 | [+0.00104, +0.03809] |
| Uniform reliability · Separate fits relative to composition | -0.01494 | [-0.03502, +0.00525] |
| Uniform reliability · Known loadings relative to composition | +0.03001 | [+0.01212, +0.04858] |
| Uniform reliability · Full pooling relative to composition | +0.00637 | [-0.01244, +0.02509] |
| Uniform reliability · Regret gap from known to separate | +0.04495 | [+0.02585, +0.06443] |
| Uniform reliability · Regret gap from known to pooled | +0.02364 | [+0.00895, +0.03857] |

Both concentration masks preserve the source marginal covariance and the equally weighted block-average squared loading. The two masks cover complementary locations. The target, start and latent fields remain matched. Each learned scope uses the same independent-source control across all profile comparisons. The known-zero witness follows the composition policy's measurement sequence and has the same final regret.

Each practical result requires the lower bounds of gains over composition and the matching independent-source fit to both exceed 0.05 target SD. Comparing the known policies isolates performance with the generating loadings supplied. Changes in the known-to-learned gap quantify the additional effect of fitting with the available acquired history under this synthetic law. [Design](../studies/p5-structural-signal-coverage/DESIGN.md) · [Independent review](../studies/p5-structural-signal-coverage/POST_RUN_REVIEW.md)

[Exact terminal contrasts](../studies/p5-structural-signal-coverage/result/evidence/primary_contrasts.json) · [Profile and grid receipt](../studies/p5-structural-signal-coverage/result/evidence/profile_grid_receipt.json) · [Evidence archive](../artifacts/p5-experiment-0096-structural-signal-coverage.zip)
