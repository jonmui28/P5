# Experiment 204: Does retraining PIMA after every measurement improve optimization on measured XRD archives?

- Experiment number: **204**
- Experiment key: `study:p5-adaptive-pima-measured-xrd`
- Status: `science_complete`
- [Original report](../studies/p5-adaptive-pima-measured-xrd/FINDINGS.md)
- Original report SHA-256: `5f709fd77c9ffb6026b0a43246e6645bfc58af5471adbc36cde137390554aeb5`


Retraining reduced early mean regret versus frozen PIMA by 0.0307 eV on Ba–Cu–S, with an adjusted 95% interval of 0.0052 to 0.0783 eV. Composition-only expected improvement had lower early regret on that archive. Retrained PIMA met the joint improvement criterion at neither endpoint on either archive.

This experiment replayed 192 campaigns on two previously used HTEM materials libraries. Each library contains 132 measured sites across three wafers. Each policy used the same 24 historical starts per library, with 12 unordered starting measurements counted toward a budget of 40. Distinct archive sites can share composition. Each acquired site revealed its archived XRD and optical band gap to the appropriate policy.

Retrained PIMA refit the joint composition–XRD model and its composition-only student on acquired pairs after each counted measurement. The encoder used no target values. The property GP used prior paid assays. The final updated encoder at count 40 made no further selection. Frozen PIMA trained once on the same initial panel. The shuffled control preserved paid wafer groups and the exact archived count-12 donor assignment.

![Campaign regret and adjusted paired contrasts in the two measured libraries](../studies/p5-adaptive-pima-measured-xrd/regret_curves.png)

The horizontal axis starts at count 12 because the initial set has no acquisition order. The early interval averages simple regret at counts 13–20. The final endpoint uses count 40. Regret is the best archived optical band gap minus the best paid value. Lower values are better.

Locust job `194345` completed the replays. Running the preflight on the original E125 compute node reproduced all 96 archived starting embeddings and first choices exactly. The two outcome audits verified all 192 paths, 7,680 counted outcomes, and 96 final encoder refits. [Locust receipt](../studies/p5-adaptive-pima-measured-xrd/sacct204.txt) · [Compute-node preflight](../studies/p5-adaptive-pima-measured-xrd/approved-preflight204.json) · [Factory analyst record](../studies/p5-adaptive-pima-measured-xrd/post-run-analysis.json)

## Cr–Mn–O at 700 °C

| Live policy | Mean regret at 13–20 (eV) | Regret at 40 (eV) | Best archived value found at 20 | At 40 |
| --- | ---: | ---: | ---: | ---: |
| Composition EI | 0.1906 | 0.1436 | 4/24 | 7/24 |
| Frozen PIMA | 0.1858 | 0.1054 | 5/24 | 11/24 |
| Retrained PIMA | 0.1922 | 0.0989 | 3/24 | 11/24 |
| Retrained PIMA with shuffled XRD | 0.1974 | 0.1085 | 3/24 | 10/24 |

Positive gain favors retrained PIMA. Intervals are adjusted across all 12 registered estimates. The practical criterion requires a point gain of at least 0.05 eV and an interval above zero.

| Endpoint | Comparator | Paired gain (eV) | Adjusted 95% interval (eV) | Starts won / tied / lost | 0.05 eV gain |
| --- | --- | ---: | ---: | ---: | --- |
| 13–20 mean | Composition EI | -0.0017 | [-0.0168, +0.0139] | 3 / 15 / 6 | Excluded by interval |
| 13–20 mean | Frozen PIMA | -0.0064 | [-0.0322, +0.0129] | 6 / 12 / 6 | Excluded by interval |
| 13–20 mean | Retrained PIMA with shuffled XRD | +0.0052 | [-0.0092, +0.0219] | 8 / 13 / 3 | Excluded by interval |
| At 40 | Composition EI | +0.0447 | [-0.0164, +0.1090] | 9 / 12 / 3 | Unresolved |
| At 40 | Frozen PIMA | +0.0065 | [-0.0679, +0.0819] | 7 / 12 / 5 | Unresolved |
| At 40 | Retrained PIMA with shuffled XRD | +0.0096 | [-0.0416, +0.0604] | 6 / 13 / 5 | Unresolved |

| Same-history diagnostic | Counts 13–20 | Through count 40 |
| --- | ---: | ---: |
| Retraining changed the selected site | 103/192 | 396/672 |
| Shuffling changed the selected site | 109/192 | 406/672 |
| Material shuffle also changed the selected site | 108/192 | 399/672 |
| Starts passing shuffle activity | 22/24 | 24/24 |

The joint improvement criterion was unmet at measurements 13–20. Mean regret for retrained PIMA relative to archived wafer-context composition EI differed by -0.0010 eV.

The joint improvement criterion was unmet at measurement 40. Mean regret for retrained PIMA relative to archived wafer-context composition EI differed by +0.0267 eV.

### Verified E125 context

These archived policies use the same bank and starting panels. They are descriptive comparisons.

| Archived policy | Mean regret at 13–20 (eV) | Regret at 40 (eV) | Best archived value found at 40 |
| --- | ---: | ---: | ---: |
| Wafer-context composition EI | 0.1933 | 0.0722 | 14/24 |
| Frozen PCA | 0.1913 | 0.0620 | 16/24 |
| Frozen composition autoencoder | 0.1971 | 0.1581 | 5/24 |

### Repeated nominal compositions

The 132 sites contain 128 exact nominal composition vectors. 4 composition vectors occur at multiple sites.

| Live policy | Campaigns with a repeat | Average / maximum repeats | Campaigns with a repeat after initialization |
| --- | ---: | ---: | ---: |
| Composition EI | 10/24 | 0.42 / 1 | 10/24 |
| Frozen PIMA | 8/24 | 0.38 / 2 | 8/24 |
| Retrained PIMA | 14/24 | 0.58 / 1 | 14/24 |
| Retrained PIMA with shuffled XRD | 11/24 | 0.54 / 2 | 11/24 |

## Ba–Cu–S at 300 °C

| Live policy | Mean regret at 13–20 (eV) | Regret at 40 (eV) | Best archived value found at 20 | At 40 |
| --- | ---: | ---: | ---: | ---: |
| Composition EI | 0.2700 | 0.0918 | 2/24 | 5/24 |
| Frozen PIMA | 0.3670 | 0.1214 | 1/24 | 5/24 |
| Retrained PIMA | 0.3363 | 0.0991 | 2/24 | 7/24 |
| Retrained PIMA with shuffled XRD | 0.3333 | 0.1162 | 2/24 | 5/24 |

Positive gain favors retrained PIMA. Intervals are adjusted across all 12 registered estimates. The practical criterion requires a point gain of at least 0.05 eV and an interval above zero.

| Endpoint | Comparator | Paired gain (eV) | Adjusted 95% interval (eV) | Starts won / tied / lost | 0.05 eV gain |
| --- | --- | ---: | ---: | ---: | --- |
| 13–20 mean | Composition EI | -0.0663 | [-0.1374, -0.0050] | 7 / 3 / 14 | Excluded by interval |
| 13–20 mean | Frozen PIMA | +0.0307 | [+0.0052, +0.0783] | 12 / 11 / 1 | Unresolved |
| 13–20 mean | Retrained PIMA with shuffled XRD | -0.0030 | [-0.0829, +0.0383] | 11 / 9 / 4 | Excluded by interval |
| At 40 | Composition EI | -0.0073 | [-0.0525, +0.0360] | 4 / 15 / 5 | Excluded by interval |
| At 40 | Frozen PIMA | +0.0223 | [-0.0331, +0.0726] | 8 / 13 / 3 | Unresolved |
| At 40 | Retrained PIMA with shuffled XRD | +0.0170 | [-0.0145, +0.0534] | 4 / 19 / 1 | Unresolved |

| Same-history diagnostic | Counts 13–20 | Through count 40 |
| --- | ---: | ---: |
| Retraining changed the selected site | 108/192 | 462/672 |
| Shuffling changed the selected site | 126/192 | 460/672 |
| Material shuffle also changed the selected site | 124/192 | 434/672 |
| Starts passing shuffle activity | 24/24 | 24/24 |

The joint improvement criterion was unmet at measurements 13–20. Mean regret for retrained PIMA relative to archived wafer-context composition EI differed by +0.1095 eV.

The joint improvement criterion was unmet at measurement 40. Mean regret for retrained PIMA relative to archived wafer-context composition EI differed by +0.0508 eV.

### Verified E125 context

These archived policies use the same bank and starting panels. They are descriptive comparisons.

| Archived policy | Mean regret at 13–20 (eV) | Regret at 40 (eV) | Best archived value found at 40 |
| --- | ---: | ---: | ---: |
| Wafer-context composition EI | 0.2268 | 0.0483 | 14/24 |
| Frozen PCA | 0.2734 | 0.1119 | 2/24 |
| Frozen composition autoencoder | 0.3172 | 0.1019 | 4/24 |

### Repeated nominal compositions

The 132 sites contain 132 exact nominal composition vectors. 0 composition vectors occur at multiple sites.

| Live policy | Campaigns with a repeat | Average / maximum repeats | Campaigns with a repeat after initialization |
| --- | ---: | ---: | ---: |
| Composition EI | 0/24 | 0.00 / 0 | 0/24 |
| Frozen PIMA | 0/24 | 0.00 / 0 | 0/24 |
| Retrained PIMA | 0/24 | 0.00 / 0 | 0/24 |
| Retrained PIMA with shuffled XRD | 0/24 | 0.00 / 0 | 0/24 |

## Interpretation scope

The paired bootstrap resamples 24 matched starts within each fixed map. The Bonferroni family covers two maps, two endpoints, and three live contrasts. The analysis used 30,000 draws and the E125 practical margin of 0.05 eV. These intervals quantify variation under the archival starting-panel design. They do not capture repeated sample measurements, new wafers, or performance on new materials. No new laboratory measurements were taken.

[Numerical results](../studies/p5-adaptive-pima-measured-xrd/summary.json) | [Campaign curves](../studies/p5-adaptive-pima-measured-xrd/regret_curves.csv) | [Independent outcome re-scoring](../studies/p5-adaptive-pima-measured-xrd/independent_audit.json) | [Implementation audit](../studies/p5-adaptive-pima-measured-xrd/audit204.json) | [Measured source](../studies/p5-adaptive-pima-measured-xrd/source204.json) | [Registered design](../studies/p5-adaptive-pima-measured-xrd/registration204.json)
