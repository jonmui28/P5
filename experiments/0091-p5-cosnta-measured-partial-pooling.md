# Experiment 91: Does fixed partial pooling improve acquired-XRD search on measured Co–Sn–Ta?

- Experiment number: **91**
- Experiment key: `study:p5-cosnta-measured-partial-pooling`
- Status: `science_complete`
- [Original report](../studies/p5-cosnta-measured-partial-pooling/FINDINGS.md)
- Original report SHA-256: `b04221c998400e0a9082b99ce1b16997c612ed0ea35439bce0377bf5824f26c7`

Experiment 91 completed 384 measured replays on the two reused Co–Sn–Ta pools. In primary pool A, partial pooling gained +0.18825 eV over composition, -0.07654 eV over its shuffles, +0.00000 eV over pooled XRD, and +0.22025 eV over separate fits. At least one registered primary margin fell short on the full means. The full pooled fit gained +0.18825 eV over composition on those starts.

![Measured partial-pooling contrasts](../studies/p5-cosnta-measured-partial-pooling/e91_results.png)

Dots show matched starts. Diamonds show full means, and short lines show leave-one-start-out ranges. Positive differences favor partial pooling. The 0.05 eV practical threshold applies to the mean gain over composition.

| Pool | Composition regret | Pooled direct gain | Separate direct gain | Partial direct gain | Pooled pairing gain | Separate pairing gain | Partial pairing gain |
|---|---:|---:|---:|---:|---:|---:|---:|
| A (primary, 170 sites) | 0.66225 | +0.18825 | -0.03200 | +0.18825 | -0.07658 | -0.16233 | -0.07654 |
| B (descriptive, 147 sites) | 0.00233 | +0.00033 | +0.00000 | +0.00033 | -0.00000 | -0.00029 | -0.00000 |

| Pool | Partial-pooling comparison | Mean gain (eV) | Range omitting one start (eV) |
|---|---|---:|---:|
| A (primary, 170 sites) | Over composition | +0.18825 | [+0.00245, +0.40809] |
| A (primary, 170 sites) | Over its shuffles | -0.07654 | [-0.15039, +0.06864] |
| A (primary, 170 sites) | Over pooled XRD | +0.00000 | [+0.00000, +0.00000] |
| A (primary, 170 sites) | Over separate fits | +0.22025 | [+0.03736, +0.24027] |
| B (descriptive, 147 sites) | Over composition | +0.00033 | [+0.00000, +0.00073] |
| B (descriptive, 147 sites) | Over its shuffles | -0.00000 | [-0.00018, +0.00014] |
| B (descriptive, 147 sites) | Over pooled XRD | +0.00000 | [+0.00000, +0.00000] |
| B (descriptive, 147 sites) | Over separate fits | +0.00033 | [+0.00000, +0.00036] |

| Pool | Partial pairing gain range omitting one map (eV) |
|---|---:|
| A (primary, 170 sites) | [-0.11967, -0.04203] |
| B (descriptive, 147 sites) | [-0.00011, +0.00017] |

| Policy | A final regret (eV) | B final regret (eV) |
|---|---:|---:|
| Composition EI | 0.66225 | 0.00233 |
| Pooled intact | 0.47400 | 0.00200 |
| Separate intact | 0.69425 | 0.00233 |
| Partial pooling intact | 0.47400 | 0.00200 |
| Pooled shuffle 1 | 0.52683 | 0.00217 |
| Pooled shuffle 2 | 0.29375 | 0.00150 |
| Pooled shuffle 3 | 0.46100 | 0.00233 |
| Pooled shuffle 4 | 0.30808 | 0.00200 |
| Separate shuffle 1 | 0.49392 | 0.00200 |
| Separate shuffle 2 | 0.48025 | 0.00233 |
| Separate shuffle 3 | 0.49183 | 0.00183 |
| Separate shuffle 4 | 0.66167 | 0.00200 |
| Partial pooling shuffle 1 | 0.52683 | 0.00217 |
| Partial pooling shuffle 2 | 0.29392 | 0.00150 |
| Partial pooling shuffle 3 | 0.46100 | 0.00233 |
| Partial pooling shuffle 4 | 0.30808 | 0.00200 |

Each regret and contrast is in eV. Direct gains compare with composition EI. Pairing gains compare with each fit's own four shuffles, averaged within each start. The three fits use the same acquired-only PCA1 and wafer-blocked marginals. Partial pooling adds the fixed penalty to the summed measured leave-one-out loss, so its weight can differ from the synthetic likelihood scale. At least one single-start omission left a primary margin unmet. [Design](../studies/p5-cosnta-measured-partial-pooling/DESIGN.md) · [Source provenance](../studies/p5-cosnta-measured-partial-pooling/DATA_PROVENANCE.md)

Partial pooling and full pooling chose the same complete sequences on 12 of 12 starts in pool A and 11 of 12 in pool B. Their terminal regrets were pairwise identical on 24 of 24 starts. This path check describes how the policies behaved on the saved tasks.

Both pools reuse the same measured archive and maps as E89. The new starts assess sensitivity on the same task surfaces. All observations count toward final confirmed regret at measurement 20. [Independent review](../studies/p5-cosnta-measured-partial-pooling/POST_RUN_REVIEW.md) · [Canonical terminal contrasts](../studies/p5-cosnta-measured-partial-pooling/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0091-cosnta-measured-partial-pooling.zip)
