# Experiment 187: Does widening the EI shortlist improve displacement-guided alloy search?

- Experiment number: **187**
- Experiment key: `study:p5-displacement-ranking-shortlist-width`
- Status: `science_complete`
- [Original report](../studies/p5-displacement-ranking-shortlist-width/FINDINGS.md)
- Original report SHA-256: `4bbac55a6f23f95e0e225deb65ab79a9fc913a5552a0dd80330c7500387a3310`


Positive contrasts favor widened intact ranking or a larger structural gain at width 32. Intervals use the registered ten-comparison adjustment.

| Window | Contrast | Mean | Lower | Upper | Margin | Classification |
|---|---|---:|---:|---:|---:|---|
| count 40 | N32−I32 | 1.947 | -10.137 | 11.760 | 20 | margin excluded |
| count 40 | S32−I32 | 0.391 | -5.696 | 7.371 | 0 | unresolved |
| count 40 | E−I32 | -4.405 | -15.440 | 0.000 | 20 | margin excluded |
| count 40 | I8−I32 | -1.953 | -13.662 | 5.774 | 0 | unresolved |
| count 40 | (N32−I32)−(N8−I8) | 3.108 | -10.318 | 15.283 | 0 | unresolved |
| counts 13–20 | N32−I32 | -0.247 | -16.161 | 14.956 | 20 | margin excluded |
| counts 13–20 | S32−I32 | 7.744 | -3.406 | 19.182 | 0 | unresolved |
| counts 13–20 | E−I32 | -5.828 | -19.609 | 7.940 | 20 | margin excluded |
| counts 13–20 | I8−I32 | -6.628 | -22.667 | 6.644 | 0 | unresolved |
| counts 13–20 | (N32−I32)−(N8−I8) | -3.097 | -19.238 | 11.816 | 0 | unresolved |

E187 completed 336 trajectories and 13,440 counted evaluations. At count 40, the paired gain over widened nominal ranking was 1.947 meV/atom (adjusted interval -10.137 to 11.760). At count 40, widened reassignment qualified on 48/48 panels. The practical structural attribution criteria did not pass. At counts 13–20, widened reassignment qualified on 43/48 panels. The practical structural attribution criteria did not pass.

The block reused 192 E186 paths, replayed 0 reference paths and generated 144 widened paths. Inference covers starting-set variation on this calculated archive.

## Shortlist access and realized improvement

| Selections | Arm | Decisions | Top 8 could improve | Only ranks 9–32 could improve | Selected ranks 9–32 | Improved | Mean positive gain | Already optimal | Fallback / structural anchors |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| 13–20 | I8 | 384 | 235 | 49 | 0 | 127 | 36.236 | 62 | 99 / 5952 |
| 13–20 | N8 | 384 | 248 | 52 | 0 | 126 | 35.460 | 52 | 0 / 0 |
| 13–20 | S8 | 384 | 250 | 49 | 0 | 118 | 34.047 | 53 | 101 / 5952 |
| 13–20 | E | 384 | 213 | 51 | 0 | 112 | 40.453 | 64 | 0 / 0 |
| 13–20 | I32 | 384 | 246 | 47 | 324 | 120 | 36.097 | 54 | 100 / 5952 |
| 13–20 | N32 | 384 | 273 | 40 | 316 | 110 | 38.276 | 53 | 0 / 0 |
| 13–20 | S32 | 384 | 298 | 33 | 325 | 90 | 42.708 | 38 | 128 / 5952 |
| 13–40 | I8 | 1344 | 356 | 117 | 0 | 186 | 35.585 | 795 | 294 / 34272 |
| 13–40 | N8 | 1344 | 389 | 107 | 0 | 198 | 33.710 | 777 | 0 / 0 |
| 13–40 | S8 | 1344 | 432 | 117 | 0 | 206 | 32.361 | 733 | 274 / 34272 |
| 13–40 | E | 1344 | 386 | 103 | 0 | 174 | 38.716 | 778 | 0 / 0 |
| 13–40 | I32 | 1344 | 420 | 90 | 1077 | 201 | 32.463 | 737 | 280 / 34272 |
| 13–40 | N32 | 1344 | 519 | 86 | 1079 | 206 | 31.222 | 674 | 0 / 0 |
| 13–40 | S32 | 1344 | 568 | 98 | 1024 | 204 | 31.894 | 608 | 355 / 34272 |

The statistics file contains the count-12 through count-40 curves, pairwise accuracy on both nested lists, tied rewards, tied predictions and pair denominators. Each accuracy gives half credit to a tied prediction on unequal rewards.

[Sealed calculations](https://doi.org/10.5281/zenodo.10854500) · [E186 results](https://github.com/jonmui28/P5/blob/main/studies/p5-displacement-selected-pairwise-ranking/FINDINGS.md) · [Audit](../studies/p5-displacement-ranking-shortlist-width/independent_audit.json) · [Statistics](../studies/p5-displacement-ranking-shortlist-width/summary.json)
