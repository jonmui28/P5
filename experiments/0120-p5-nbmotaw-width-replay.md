# Experiment 120: Acquired XRD peak width in Nb–Mo–Ta–W hardness optimization

- Experiment number: **120**
- Experiment key: `study:p5-nbmotaw-width-replay`
- Status: `science_complete`
- [Original report](../studies/p5-nbmotaw-width-replay/FINDINGS.md)
- Original report SHA-256: `a89f4643f460fcd712fe4fce333e951458191081be5a01a2ba0aa9d3ecc4ae35`

## Question and design

Can XRD peak breadth within a single crystal phase help choose higher-hardness compositions? The public Nb–Mo–Ta–W archive paired 342 distinct EDX compositions, integrated XRD traces and nanoindentation hardness values from one co-sputtered wafer. Eight labeled scans in the paper supplement confirmed the one-based site to zero-based XRD index offset. The measured compositions formed the known candidate map. At each round the optimizer chose a site and then received its hardness and, for the structural arms, its XRD-derived (110) log width. All arms shared 12 counted initial sites per start and ran through 40 measurements. The archive maximum was 10.30 GPa. [Data release](https://zenodo.org/records/7115356) · [Source paper](https://link.springer.com/article/10.1007/s44210-022-00007-3)

The composition-only and width-aware policies used the same Matérn GP and expected improvement. The width arm removed a regularized affine composition trend from the paid widths. It forecast the residual from prior measurements at unselected sites and added a bounded rank-one covariance to the hardness GP. The control swapped detrended widths within composition-local pairs on its paid tape. Its donors were within 0.03197 Euclidean distance in closed fraction coordinates. The zero-capacity arm reproduced the full composition-only trajectory on all 24 starts. The replay differs from E116's coarse phase labels, E118's archived peak fingerprints and E119's fitted secondary phase fraction.

## Campaign results

| Policy | Mean regret, measurements 13–20 (GPa) | Mean regret at 40 (GPa) | Found archive maximum by 40 |
|---|---:|---:|---:|
| Composition only | 0.4631 | 0.0583 | 10/24 |
| Intact acquired width | 0.4616 | 0.0500 | 12/24 |
| Composition-local width swap | 0.3999 | 0.0458 | 13/24 |

| Comparison for intact width | Mean improvement early (GPa) | Mean improvement at 40 (GPa) |
|---|---:|---:|
| Versus composition | +0.0015 [−0.0730, +0.0661] | +0.0083 [0.0000, +0.0250] |
| Versus local swap | −0.0617 [−0.1527, +0.0068] | −0.0042 [−0.0167, 0.0000] |

Brackets give simultaneous 95% paired start-bootstrap intervals for the four registered comparisons. The terminal interval against composition excludes the registered practical improvement of 0.05 GPa for this design. The early interval still includes gains of that size. The local-swap adequacy rule passed on 8 starts, below the required 18. Across its decision rounds the median displaced fraction was 43.2% at the registered 0.15-SD threshold and the median displacement RMS was 0.351 SD. The control's point estimates favored swapped width, and the adequacy shortfall leaves pairing attribution unresolved. All starts were retained.

## Mechanism and scope

In six held-out composition regions, forecast log-width RMSE fell from 0.05392 with the affine trend to 0.02152 with the composition GP. Hardness MAE was 0.62186 GPa for composition, 0.63067 GPa with forecast width and 0.62180 GPa with a site's own measured width. Width was forecastable with 285 training sites per fold, and there was essentially no pooled incremental hardness signal from adding the observed width to this model. The diagnostic provides no estimate of forecast accuracy with 12–39 paid observations.

The widths span 0.632° to 0.753°. Line breadth can reflect coherent domain size, strain and instrument response. The replay evaluates one descriptor, transfer model and wafer, with compositions mapped by EDX after deposition. The study bounds performance for this pre-mapped candidate library. It supplies no independent evidence across deposition batches or about other XRD descriptors.
