# Experiment 93: Does compatible context grouping improve acquired-source BO at fixed fitting capacity?

- Experiment number: **93**
- Experiment key: `study:p5-fixed-capacity-context-grouping`
- Status: `science_complete`
- [Original report](../studies/p5-fixed-capacity-context-grouping/FINDINGS.md)
- Original report SHA-256: `b709b9f6088ec8f773bb2f89128544c5c834e45632e0db282bc541ddd97125bf`

Experiment 93 compared three groupings with exactly two fitted loadings in 1,024 paired synthetic worlds. Aligned grouping gained +0.06744 and +0.07406 target SD over the two mixed groupings. Both gains had positive lower confidence bounds. Its mean gains over composition and its independent source were +0.05936 and +0.08865 target SD. The two aligned gains over composition and its independent source left the 0.05 target-SD joint criterion unresolved.

![Final-regret contrasts at fixed fitting capacity](../studies/p5-fixed-capacity-context-grouping/e93_results.png)

Points show mean paired gains. Intervals are pointwise 95% whole-world percentile intervals. Positive values favor the first policy named. The dashed line in the lower panel marks the 0.05 target-SD practical threshold.

| Policy | Mean final regret (target SD) |
|---|---:|
| Composition EI | 0.19115 |
| Known loading | 0.11910 |
| Known zero with independent source | 0.19115 |
| All blocks pooled | 0.19743 |
| All blocks pooled with independent source | 0.20609 |
| Four separate fits | 0.14683 |
| Four separate fits with independent source | 0.22502 |
| Aligned grouping | 0.13179 |
| Aligned grouping with independent source | 0.22044 |
| Mixed grouping (0,1)/(2,3) | 0.19922 |
| Mixed grouping (0,1)/(2,3) with independent source | 0.22156 |
| Mixed grouping (0,3)/(1,2) | 0.20585 |
| Mixed grouping (0,3)/(1,2) with independent source | 0.22227 |

| Contrast at observation 20 | Mean gain (target SD) | Pointwise 95% interval |
|---|---:|---:|
| Aligned over its independent source | +0.08865 | [+0.06772, +0.11015] |
| Aligned minus separate-fit pairing gain | +0.01046 | [-0.01074, +0.03113] |
| Aligned minus mixed (0,1)/(2,3) pairing gain | +0.06632 | [+0.03909, +0.09395] |
| Aligned minus mixed (0,3)/(1,2) pairing gain | +0.07223 | [+0.04489, +0.09973] |
| Aligned minus mean mixed pairing gain | +0.06927 | [+0.04528, +0.09303] |
| Aligned minus pooled pairing gain | +0.08000 | [+0.05437, +0.10537] |
| Separate fitting over its independent source | +0.07819 | [+0.05698, +0.10013] |
| Known loading over its independent source | +0.07204 | [+0.05301, +0.09170] |
| Mixed grouping (0,1)/(2,3) over its independent source | +0.02234 | [-0.00017, +0.04446] |
| Mixed grouping (0,3)/(1,2) over its independent source | +0.01642 | [-0.00547, +0.03848] |
| Full pooling over its independent source | +0.00865 | [-0.01239, +0.03026] |
| Aligned over composition EI | +0.05936 | [+0.04174, +0.07782] |
| Aligned grouping independent fit over composition EI | -0.02929 | [-0.04981, -0.00901] |
| Aligned over four separate fits | +0.01505 | [+0.00451, +0.02616] |
| Aligned over mixed (0,1)/(2,3) | +0.06744 | [+0.04869, +0.08705] |
| Aligned over mixed (0,3)/(1,2) | +0.07406 | [+0.05427, +0.09423] |
| Aligned over the mean of both mixed fits | +0.07075 | [+0.05422, +0.08782] |
| Aligned over full pooling | +0.06565 | [+0.04726, +0.08409] |
| Separate fitting over composition EI | +0.04431 | [+0.02635, +0.06257] |
| Separate fitting independent fit over composition EI | -0.03388 | [-0.05606, -0.01186] |
| Known loading over composition EI | +0.07204 | [+0.05301, +0.09170] |
| Known loading independent fit over composition EI | +0.00000 | [+0.00000, +0.00000] |
| Known loading over aligned | +0.01268 | [+0.00100, +0.02493] |
| Mixed grouping (0,1)/(2,3) over composition EI | -0.00808 | [-0.02910, +0.01324] |
| Mixed grouping (0,1)/(2,3) independent fit over composition EI | -0.03041 | [-0.05076, -0.01007] |
| Mixed grouping (0,3)/(1,2) over composition EI | -0.01470 | [-0.03602, +0.00656] |
| Mixed grouping (0,3)/(1,2) independent fit over composition EI | -0.03112 | [-0.04982, -0.01256] |
| Full pooling over composition EI | -0.00628 | [-0.02659, +0.01403] |
| Full pooling independent fit over composition EI | -0.01494 | [-0.03307, +0.00332] |

Each primary fit estimated two loadings with the same grid and conditional likelihood. The aligned groups share coupling signs. The mixed groups combine blocks with opposite signs. Every learned policy refit on its own acquired pairs, and each independent-source comparator used the same grouping and refitting procedure. Composition EI and the known-zero independent witness followed identical measurement sequences and had identical final regret. The evaluator-only known fit shows the performance obtained with the generating loadings supplied.

The study used four blocks in one fixed public geometry and a signed Gaussian source relation. The aligned grouping was prescribed from the generative design. A prospective use on measured surfaces would require usable metadata defined before observing the held-out properties. [Design](../studies/p5-fixed-capacity-context-grouping/DESIGN.md) · [Independent review](../studies/p5-fixed-capacity-context-grouping/POST_RUN_REVIEW.md)

[Terminal evidence](../studies/p5-fixed-capacity-context-grouping/result/evidence/primary_contrasts.json) · [Fitted grid receipt](../studies/p5-fixed-capacity-context-grouping/result/evidence/grouping_grid_receipt.json) · [Evidence archive](../artifacts/p5-experiment-0093-fixed-capacity-context-grouping.zip)
