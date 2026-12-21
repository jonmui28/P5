# Experiment 198: Can initial paired-volume separation retain the Li64 readability benefit?

- Experiment number: **198**
- Experiment key: `study:p5-li64-initial-volume-placement`
- Status: `science_complete`
- [Original report](../studies/p5-li64-initial-volume-placement/FINDINGS.md)
- Original report SHA-256: `420b97c935f7d883534b97572ced4239ce86e7b3dd28a35971d4578de1007545`


E198 audited 288 new and 144 archived trajectories on 48 matched Li64 panels. At count 40, fixed-quota volume minus readability regret was +123.59 [+96.00, +146.66] meV/atom. Fixed-quota retention was material loss and placement was unresolved. Conditional volume retention was material loss. Early fixed-quota retention was within margin without practical support. Inference covers starting-panel variation on this fixed calculated archive.

One block counted 3,456 starting payments and 8,064 adaptive payments. Three independently replayed E196 arms supplied 5,760 additional archived observations. Each composition payment covers both parent relaxations. Every path continued through 40 distinct compositions.

## Confirmed regret and headroom

| Arm | Mean 13–20 | Mean 40 | Exact hits at 40 | Above 100 at 40 |
| --- | ---: | ---: | ---: | ---: |
| recipe_ei | 138.31 | 49.16 | 22 | 11 |
| initial_only | 137.58 | 3.26 | 38 | 1 |
| exchanged_initial_only | 142.31 | 129.66 | 2 | 37 |
| conditional_volume | 143.35 | 135.61 | 2 | 40 |
| conditional_residual | 141.19 | 133.92 | 2 | 40 |
| exchanged_conditional_volume | 133.90 | 53.97 | 23 | 13 |
| fixed_volume | 142.94 | 126.85 | 3 | 37 |
| fixed_residual | 141.34 | 134.13 | 1 | 40 |
| exchanged_fixed_volume | 138.63 | 82.71 | 15 | 26 |

Every comparator mean is its maximum possible gain in meV/atom. Regret uses the best confirmed reward relative to the optimum among all 281 compositions. The early endpoint averages counts 13 through 20 within each panel.

## Paired differences

| Endpoint | Comparator | Focal | Mean and adjusted interval | Focal wins | Ties | Focal losses |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| early | conditional_volume | initial_only | +5.77 [-0.71, +14.79] | 21 | 20 | 7 |
| early | conditional_residual | initial_only | +3.60 [-2.70, +12.49] | 13 | 17 | 18 |
| early | exchanged_initial_only | initial_only | +4.73 [-1.86, +14.03] | 14 | 20 | 14 |
| early | recipe_ei | initial_only | +0.73 [-5.51, +8.76] | 12 | 16 | 20 |
| early | fixed_residual | initial_only | +3.76 [-1.86, +11.93] | 16 | 18 | 14 |
| early | recipe_ei | fixed_volume | -4.64 [-15.48, +1.02] | 5 | 25 | 18 |
| early | fixed_residual | fixed_volume | -1.60 [-6.40, +1.05] | 6 | 31 | 11 |
| early | exchanged_fixed_volume | fixed_volume | -4.31 [-15.32, +2.15] | 11 | 21 | 16 |
| early | fixed_volume | initial_only | +5.36 [-1.31, +14.54] | 20 | 17 | 11 |
| early | exchanged_conditional_volume | conditional_volume | -9.45 [-23.89, +0.38] | 6 | 23 | 19 |
| early | conditional_residual | conditional_volume | -2.17 [-6.43, +0.88] | 6 | 25 | 17 |
| early | recipe_ei | conditional_volume | -5.05 [-15.82, +0.70] | 4 | 23 | 21 |
| early | fixed_residual | conditional_volume | -2.01 [-6.81, +0.76] | 8 | 27 | 13 |
| early | conditional_volume | fixed_volume | +0.41 [-0.35, +1.63] | 6 | 37 | 5 |
| final | conditional_volume | initial_only | +132.34 [+106.92, +151.62] | 45 | 2 | 1 |
| final | conditional_residual | initial_only | +130.66 [+106.02, +150.19] | 45 | 3 | 0 |
| final | exchanged_initial_only | initial_only | +126.40 [+98.54, +148.16] | 45 | 2 | 1 |
| final | recipe_ei | initial_only | +45.90 [+17.38, +77.65] | 24 | 22 | 2 |
| final | fixed_residual | initial_only | +130.87 [+106.31, +150.41] | 46 | 2 | 0 |
| final | recipe_ei | fixed_volume | -77.69 [-111.58, -39.43] | 3 | 8 | 37 |
| final | fixed_residual | fixed_volume | +7.28 [-13.70, +31.53] | 7 | 32 | 9 |
| final | exchanged_fixed_volume | fixed_volume | -44.14 [-78.54, -11.11] | 6 | 10 | 32 |
| final | fixed_volume | initial_only | +123.59 [+96.00, +146.66] | 43 | 5 | 0 |
| final | exchanged_conditional_volume | conditional_volume | -81.64 [-113.49, -46.37] | 2 | 7 | 39 |
| final | conditional_residual | conditional_volume | -1.69 [-18.30, +15.47] | 5 | 32 | 11 |
| final | recipe_ei | conditional_volume | -86.44 [-117.61, -52.03] | 1 | 10 | 37 |
| final | fixed_residual | conditional_volume | -1.48 [-18.20, +15.71] | 5 | 33 | 10 |
| final | conditional_volume | fixed_volume | +8.76 [-1.66, +27.83] | 9 | 35 | 4 |

Positive values favor the focal arm. Volume minus readability is the registered retention loss. One PCG64 stream seeded 198 generated 30,000 resamples of 48 whole panels. Both endpoints and all arms used the same indices. Linear percentile bounds at 0.05/56 and 1 − 0.05/56 provide nominal simultaneous 95% coverage across 28 estimates.

## Registered assessments

### Counts 13–20

- initial_only practical support was joint margin excluded. Placement was activity-limited. Exchange changed 229 of 384 proposals. There were 229 jointly qualifying decisions and 26 adequate panels.
- fixed_volume practical support was joint margin excluded. Placement was activity-limited. Retention was within margin without practical support. Exchange changed 228 of 384 proposals. There were 228 jointly qualifying decisions and 23 adequate panels.
- conditional_volume practical support was joint margin excluded. Placement was activity-limited. Retention was within margin without practical support. Exchange changed 204 of 384 proposals. There were 204 jointly qualifying decisions and 21 adequate panels.

Readability-specific placement was not established. Broader volume placement was not established. The direct conditional-minus-fixed quota contrast was +0.41 [-0.35, +1.63] meV/atom, with assessment unresolved.

### Count 40

- initial_only practical support was supported. Placement was supported. Exchange changed 950 of 1344 proposals. There were 875 jointly qualifying decisions and 47 adequate panels.
- fixed_volume practical support was joint margin excluded. Placement was unresolved. Retention was material loss. Exchange changed 1090 of 1344 proposals. There were 1090 jointly qualifying decisions and 48 adequate panels.
- conditional_volume practical support was joint margin excluded. Placement was unresolved. Retention was material loss. Exchange changed 1075 of 1344 proposals. There were 991 jointly qualifying decisions and 48 adequate panels.

Readability-specific placement was supported. Broader volume placement was not established. The direct conditional-minus-fixed quota contrast was +8.76 [-1.66, +27.83] meV/atom, with assessment unresolved.

The quota rules matched in total on 9 panels and in both branches on 3. Their volume masks shared 4.71 enabled starts on average and disagreed on 1.73 flags. Changing quotas can alter enabled count, branch allocation and acquisition weight together. The direct interval governs the quota comparison. Different significance labels alone do not identify a quota effect.

Practical support requires mean gains of at least 20 against ordinary EI and fixed-quota residual, with both adjusted lower bounds above zero. Inadequate comparator headroom is reported separately. With adequate headroom, an upper gain bound below 20 against either control excludes the joint margin. Retention also requires an upper loss bound below 20. A lower loss bound above 20 establishes material loss.

Placement requires a positive exchange lower bound and at least five jointly qualifying decisions on at least 36 panels. Each qualification requires a changed proposal and at least four moved flags covering 20% of the paid prefix. Exchange proposals use intact histories without querying counterfactual outcomes.

## Terminal severe misses

| Comparator | Focal | Comparator only | Focal only | Both | Neither |
| --- | --- | ---: | ---: | ---: | ---: |
| conditional_volume | initial_only | 39 (+126.23) | 0 (+0.00) | 1 (-0.43) | 8 (+6.54) |
| conditional_residual | initial_only | 39 (+125.02) | 0 (+0.00) | 1 (+0.00) | 8 (+5.64) |
| exchanged_initial_only | initial_only | 37 (+118.74) | 1 (-1.58) | 0 (+0.00) | 10 (+9.24) |
| recipe_ei | initial_only | 11 (+36.93) | 1 (-1.58) | 0 (+0.00) | 36 (+10.55) |
| fixed_residual | initial_only | 39 (+125.23) | 0 (+0.00) | 1 (+0.00) | 8 (+5.64) |
| recipe_ei | fixed_volume | 2 (+6.71) | 28 (-76.94) | 9 (-0.03) | 9 (-7.42) |
| fixed_residual | fixed_volume | 4 (+11.96) | 1 (-3.21) | 36 (-0.20) | 7 (-1.27) |
| exchanged_fixed_volume | fixed_volume | 3 (+7.75) | 14 (-42.17) | 23 (-5.14) | 8 (-4.58) |
| fixed_volume | initial_only | 36 (+115.48) | 0 (+0.00) | 1 (+0.00) | 11 (+8.11) |
| exchanged_conditional_volume | conditional_volume | 1 (+3.35) | 28 (-79.09) | 12 (-2.67) | 7 (-3.23) |
| conditional_residual | conditional_volume | 1 (+3.35) | 1 (-3.21) | 39 (-0.93) | 7 (-0.91) |
| recipe_ei | conditional_volume | 1 (+3.35) | 30 (-83.24) | 10 (-0.02) | 7 (-6.54) |
| fixed_residual | conditional_volume | 1 (+3.35) | 1 (-3.21) | 39 (-0.72) | 7 (-0.90) |
| conditional_volume | fixed_volume | 3 (+8.59) | 0 (+0.00) | 37 (+0.54) | 8 (-0.37) |

Each cell gives the number of panels and contribution to the paired mean in meV/atom. Severe regret strictly exceeds 100. Each category sum uses the full denominator of 48.

## Scope and records

The starting readout is the absolute natural log of relaxed FCC-parent volume divided by relaxed BCC-parent volume. Conditional selectors additionally receive readable counts by nominal branch. Fixed-quota residual receives only nominal inputs and paid rewards. No adaptive geometry is released. The experiment uses 562 existing calculations. Transfer to independent materials and physical campaigns remains open.

[Public Li and Hattrick-Simpers release](https://doi.org/10.5281/zenodo.10854500) · [E141 archive](https://github.com/jonmui28/P5/blob/64ed6d2c569f53a00a78a2fc1981a63677296b59/artifacts/p5-experiment-0141-p5-censored-phase-ei.zip) · [E196 report](https://github.com/jonmui28/P5/blob/main/experiments/0196-p5-li64-initial-readability-retention.md) · [Source](../studies/p5-li64-initial-volume-placement/source_receipt.json) · [Preflight](../studies/p5-li64-initial-volume-placement/preflight.json) · [Audit](../studies/p5-li64-initial-volume-placement/independent_audit.json) · [Review](../studies/p5-li64-initial-volume-placement/POST_RUN_REVIEW.md) · [Summary](../studies/p5-li64-initial-volume-placement/summary.json) · [Curves](../studies/p5-li64-initial-volume-placement/regret_curves.csv) · [Contrasts](../studies/p5-li64-initial-volume-placement/paired_contrasts.csv) · [Activity](../studies/p5-li64-initial-volume-placement/exchange_activity.csv) · [Overlap](../studies/p5-li64-initial-volume-placement/mask_overlap.csv) · [Severe misses](../studies/p5-li64-initial-volume-placement/severe_misses.csv)
