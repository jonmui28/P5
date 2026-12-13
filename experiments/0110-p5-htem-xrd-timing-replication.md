# Experiment 110: Does acquired XRD speed optimum discovery on held-out HTEM pools?

- Experiment number: **110**
- Experiment key: `study:p5-htem-xrd-timing-replication`
- Status: `science_complete`
- [Original report](../studies/p5-htem-xrd-timing-replication/FINDINGS.md)
- Original report SHA-256: `8099cb720c045f29d052e8bd3a34e7064ac4d7aafd8fe897558a5c9d3bcde8b8`

Experiment 110 tested whether acquired XRD speeds discovery across two held-out HTEM pools using 24 matched starts per pool and 40 observations per path. For the exact archive optimum, intact XRD saved an equal-pool mean of -1.88 [-4.00, +0.02] observations over composition and -0.47 [-1.62, +0.70] over the local maps, with paired pointwise 95% intervals in brackets. The registered recurrence criterion was unmet for the exact optimum and unmet for the target within 0.05 eV.

Locust job 191091 completed 288 retrospective paths, each including its six
matched starting observations. The frozen qualification used provenance and
site-matched measurement completeness. The two pools use distinct depositions
and physical specimens from each other and from Experiment 109. Both pools
share the HTEM archive and apparatus. Pool B’s third recorded deposition target
is part of its provenance. Model inputs use the two qualified measured XRF
channels. [Data provenance](../studies/p5-htem-xrd-timing-replication/DATA_PROVENANCE.md) · [Qualification plan](../studies/p5-htem-xrd-timing-replication/QUALIFICATION_PLAN.json) · [Source audit](../studies/p5-htem-xrd-timing-replication/SOURCE_QA.json)

| Pool | Qualified HTEM libraries | Sites with exact measurements |
|---|---|---:|
| A | 6837, 6959, 7213 | 132 |
| B | 6934, 7449, 7153, 7439, 6936, 6790 | 264 |

![Exact-optimum attainment, useful-target attainment and confirmed regret by budget](../studies/p5-htem-xrd-timing-replication/e110_results.png)

## Measurements saved to each target

The primary endpoint is the first observation that reaches the exact archive
optimum. The secondary target is within 0.05 eV of that optimum. A miss through
observation 40 counts as 41 in the restricted mean. Positive observations saved
favor intact XRD. Pointwise 95% intervals use 20,000 bootstrap resamples of
whole matched starts within each fixed pool. The recurrence criterion requires
both equal-pool interval lower bounds above zero and positive point estimates
against both controls in each pool. These intervals describe variation across
starts in the two fixed pools. [Registered design](../studies/p5-htem-xrd-timing-replication/DESIGN.md)

| Target | Pool | Composition count | XRD count | Local maps count | Saved vs composition [95% CI] | Saved vs local maps [95% CI] |
|---|---|---:|---:|---:|---:|---:|
| Exact optimum | A | 14.83 | 14.21 | 14.94 | +0.62 [-0.79, +2.17] | +0.73 [-0.36, +1.90] |
| Exact optimum | B | 30.25 | 34.62 | 32.96 | -4.38 [-8.38, -0.92] | -1.67 [-3.71, +0.39] |
| Exact optimum | Equal-pool mean | 22.54 | 24.42 | 23.95 | -1.88 [-4.00, +0.02] | -0.47 [-1.62, +0.70] |
| Within 0.05 eV | A | 14.83 | 14.21 | 14.94 | +0.62 [-0.79, +2.17] | +0.73 [-0.36, +1.90] |
| Within 0.05 eV | B | 5.62 | 6.42 | 6.15 | -0.79 [-1.50, -0.17] | -0.27 [-1.04, +0.32] |
| Within 0.05 eV | Equal-pool mean | 10.23 | 10.31 | 10.54 | -0.08 [-0.88, +0.75] | +0.23 [-0.42, +0.89] |

## Target attainment and regret by budget

Triples list composition-only, acquired XRD and the mean of the four local maps
in that order. The figure displays each trajectory summary across the full
40-observation budget. [Audited estimates](../studies/p5-htem-xrd-timing-replication/result/evidence/summary.json)

| Pool | Cumulative observations | Exact optimum hit fraction | Within 0.05 eV hit fraction | Mean regret (eV) |
|---|---:|---:|---:|---:|
| A | 10 | 12.5% / 8.3% / 18.8% | 12.5% / 8.3% / 18.8% | 0.1683 / 0.1707 / 0.1583 |
| A | 15 | 66.7% / 70.8% / 60.4% | 66.7% / 70.8% / 60.4% | 0.0618 / 0.0488 / 0.0747 |
| A | 20 | 91.7% / 91.7% / 82.3% | 91.7% / 91.7% / 82.3% | 0.0178 / 0.0157 / 0.0304 |
| A | 30 | 100.0% / 100.0% / 99.0% | 100.0% / 100.0% / 99.0% | 0.0000 / 0.0000 / 0.0021 |
| A | 40 | 100.0% / 100.0% / 100.0% | 100.0% / 100.0% / 100.0% | 0.0000 / 0.0000 / 0.0000 |
| B | 10 | 16.7% / 12.5% / 12.5% | 83.3% / 70.8% / 68.8% | 0.0263 / 0.0295 / 0.0301 |
| B | 15 | 16.7% / 12.5% / 16.7% | 95.8% / 91.7% / 96.9% | 0.0213 / 0.0193 / 0.0177 |
| B | 20 | 29.2% / 12.5% / 17.7% | 95.8% / 95.8% / 97.9% | 0.0161 / 0.0175 / 0.0161 |
| B | 30 | 33.3% / 20.8% / 22.9% | 100.0% / 100.0% / 100.0% | 0.0123 / 0.0129 / 0.0135 |
| B | 40 | 45.8% / 37.5% / 42.7% | 100.0% / 100.0% / 100.0% | 0.0085 / 0.0091 / 0.0086 |

| Pool | Regret comparison | Gain over composition (eV) [95% CI] | Gain over local maps (eV) [95% CI] |
|---|---|---:|---:|
| A | Mean over 7–20 | +0.0057 [-0.0097, +0.0228] | +0.0107 [+0.0003, +0.0218] |
| A | At 40 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| B | Mean over 7–20 | -0.0010 [-0.0051, +0.0025] | -0.0005 [-0.0029, +0.0023] |
| B | At 40 | -0.0006 [-0.0048, +0.0040] | -0.0005 [-0.0035, +0.0024] |
| Equal-pool mean | Mean over 7–20 | +0.0023 [-0.0056, +0.0111] | +0.0051 [-0.0002, +0.0108] |
| Equal-pool mean | At 40 | -0.0003 [-0.0024, +0.0020] | -0.0003 [-0.0018, +0.0012] |

The comparison uses the fixed paid-history PCA1 representation and expected
improvement. The within-wafer local maps retain nearby spectral associations.
[Post-run review](../studies/p5-htem-xrd-timing-replication/POST_RUN_REVIEW.md)
