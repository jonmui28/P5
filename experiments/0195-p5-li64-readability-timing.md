# Experiment 195: Do twelve initial structural readouts protect Li64 search against severe misses?

- Experiment number: **195**
- Experiment key: `study:p5-li64-readability-timing`
- Status: `science_complete`
- [Original report](../studies/p5-li64-readability-timing/FINDINGS.md)
- Original report SHA-256: `812aa9188de9ce6a070baed69b765ebcd4d8621ebeab21404627fd9db510b4ec`


E195 audited 120 new paths and 120 E194 references on 24 matched Li64 panels. Initial-only minus continuous regret at count 40 was -2.88 [-45.00, +39.24] meV/atom with a simultaneous 95% interval. The initial-only retention assessment was unresolved. Severe misses occurred on 0 initial-only and 0 continuous panels. These results concern starting-panel variation on one fixed calculated archive.

One block counted 4,800 observations across five new schedules. Five archived E194 references supplied another 4,800 observations. Each path paid for 12 shared starts and 28 distinct adaptive choices. All 24 panels remained in every comparison. The 562 public calculations underlie both sets of paths. Replay and resampling add no independent material observations.

## Confirmed regret and discovery

| Policy | Early mean | Count 40 | Exact hits | Above 100 | Within 20 in starts | Never within 20 | Mean readable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| masked_vec | 144.62 | 9.14 | 10 | 0 | 0 | 5 | 12.38 |
| exchanged_mask_vec | 145.67 | 70.53 | 7 | 9 | 0 | 15 | 20.17 |
| recipe_ei | 148.32 | 57.62 | 12 | 7 | 0 | 11 | No readouts |
| nominal_phase | 148.71 | 87.22 | 9 | 12 | 0 | 15 | No readouts |
| residual_selected_vec | 149.31 | 135.74 | 2 | 20 | 0 | 22 | No readouts |
| initial_only | 149.49 | 6.26 | 14 | 0 | 0 | 3 | 5.17 |
| adaptive_only | 147.53 | 15.79 | 5 | 1 | 0 | 7 | 9.67 |
| delayed_12 | 147.53 | 29.59 | 7 | 4 | 0 | 6 | 6.92 |
| exchange_initial | 146.66 | 85.08 | 8 | 13 | 0 | 15 | 19.88 |
| exchange_adaptive | 145.37 | 1.43 | 15 | 0 | 0 | 1 | 13.67 |

Regret is measured in meV/atom. Early means average counts 13–20 within each panel. Exact hits and misses strictly above 100 are terminal counts. First attainment at or below 20 is recorded at count 12 for unordered starts.

## Registered differences

| Endpoint | Left minus right | Mean and simultaneous 95% interval |
| --- | --- | ---: |
| early | initial_only minus masked_vec | +4.88 [-37.24, +47.00] |
| early | adaptive_only minus masked_vec | +2.91 [-39.21, +45.03] |
| early | delayed_12 minus masked_vec | +2.91 [-39.21, +45.03] |
| early | exchange_initial minus masked_vec | +2.04 [-40.08, +44.16] |
| early | exchange_adaptive minus masked_vec | +0.75 [-41.37, +42.87] |
| early | recipe_ei minus masked_vec | +3.70 [-38.42, +45.82] |
| early | residual_selected_vec minus masked_vec | +4.69 [-37.43, +46.81] |
| early | recipe_ei minus initial_only | -1.18 [-43.30, +40.94] |
| early | residual_selected_vec minus initial_only | -0.18 [-42.30, +41.93] |
| early | recipe_ei minus adaptive_only | +0.79 [-41.33, +42.91] |
| early | residual_selected_vec minus adaptive_only | +1.78 [-40.34, +43.90] |
| early | recipe_ei minus delayed_12 | +0.79 [-41.33, +42.91] |
| early | residual_selected_vec minus delayed_12 | +1.78 [-40.34, +43.90] |
| early | delayed_12 minus initial_only | -1.96 [-44.08, +40.15] |
| final | initial_only minus masked_vec | -2.88 [-45.00, +39.24] |
| final | adaptive_only minus masked_vec | +6.65 [-35.47, +48.77] |
| final | delayed_12 minus masked_vec | +20.45 [-21.67, +62.57] |
| final | exchange_initial minus masked_vec | +75.94 [+33.83, +118.06] |
| final | exchange_adaptive minus masked_vec | -7.70 [-49.82, +34.42] |
| final | recipe_ei minus masked_vec | +48.48 [+6.36, +90.60] |
| final | residual_selected_vec minus masked_vec | +126.61 [+84.49, +168.73] |
| final | recipe_ei minus initial_only | +51.36 [+9.24, +93.48] |
| final | residual_selected_vec minus initial_only | +129.48 [+87.36, +171.60] |
| final | recipe_ei minus adaptive_only | +41.83 [-0.29, +83.95] |
| final | residual_selected_vec minus adaptive_only | +119.96 [+77.84, +162.08] |
| final | recipe_ei minus delayed_12 | +28.03 [-14.09, +70.15] |
| final | residual_selected_vec minus delayed_12 | +106.15 [+64.03, +148.27] |
| final | delayed_12 minus initial_only | +23.33 [-18.79, +65.45] |

Positive differences favor the right-hand policy. One PCG64 stream seeded 195 resampled 24 complete panels 30,000 times. The 95th percentile of the largest absolute centered deviation across all 28 contrasts was 42.119 meV/atom.

## Timing and practical benefit

Both initial-only and delayed 13–24 access offered 12 readouts. They averaged 5.17 and 6.92 readable observations, respectively. Delayed minus initial terminal regret was +23.33 [-18.79, +65.45] meV/atom. The direct timing comparison was unresolved. Different selected compositions and realized readability can contribute to this difference.

Practical benefit requires gains of at least 20 and positive simultaneous lower bounds against both recipe EI and residual-selected VEC. Retention also requires a restricted-minus-continuous upper bound below 20. A lower bound above 20 establishes material loss.

- At the early endpoint the policies meeting both practical criteria were none.
- The early assessment for initial_only was unresolved.
- The early assessment for adaptive_only was unresolved.
- The early assessment for delayed_12 was unresolved.
- At the final endpoint the policies meeting both practical criteria were masked_vec, initial_only.
- The final assessment for initial_only was unresolved.
- The final assessment for adaptive_only was unresolved.
- The final assessment for delayed_12 was unresolved.

## Readability placement

A qualifying decision changes the proposal and moves at least four flags covering at least one fifth of all paid compositions. The E194 criterion requires five qualifying decisions on at least 18 intact-history panels and a positive simultaneous lower bound. Adaptive exchange has at most four qualifying early choices. Its early result is descriptive by design.

| Intervention | History | Endpoint | Qualifying panels | Pairs | Moved flags | Proposal changes | Fallbacks / decisions |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| exchange_adaptive | exchanged | early | 0/24 | 113 | 226 | 41 | 110/192 |
| exchange_adaptive | exchanged | final | 22/24 | 2067 | 4134 | 371 | 121/672 |
| exchange_adaptive | intact | early | 0/24 | 109 | 218 | 43 | 110/192 |
| exchange_adaptive | intact | final | 20/24 | 2066 | 4132 | 414 | 121/672 |
| exchange_initial | exchanged | early | 12/24 | 840 | 1680 | 105 | 0/192 |
| exchange_initial | exchanged | final | 24/24 | 2940 | 5880 | 500 | 0/672 |
| exchange_initial | intact | early | 16/24 | 840 | 1680 | 122 | 0/192 |
| exchange_initial | intact | final | 24/24 | 2940 | 5880 | 516 | 0/672 |
| exchanged_mask_vec | exchanged | early | 15/24 | 1023 | 2046 | 116 | 0/192 |
| exchanged_mask_vec | exchanged | final | 24/24 | 5728 | 11456 | 525 | 0/672 |
| exchanged_mask_vec | intact | early | 16/24 | 1063 | 2126 | 123 | 0/192 |
| exchanged_mask_vec | intact | final | 24/24 | 5722 | 11444 | 530 | 0/672 |

- Placement attribution for exchange_initial at the early endpoint was unresolved.
- Placement attribution for exchange_adaptive at the early endpoint was descriptive by design.
- Placement attribution for exchange_initial at the final endpoint was supported.
- Placement attribution for exchange_adaptive at the final endpoint was unresolved.

## Paired severe terminal misses

| Left minus right | Left only | Right only | Both | Neither | Contribution from either | Remaining contribution |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| initial_only minus masked_vec | 0 | 0 | 0 | 24 | +0.00 | -2.88 |
| adaptive_only minus masked_vec | 1 | 0 | 0 | 23 | +6.44 | +0.21 |
| delayed_12 minus masked_vec | 4 | 0 | 0 | 20 | +23.45 | -2.99 |
| exchange_initial minus masked_vec | 13 | 0 | 0 | 11 | +77.03 | -1.09 |
| exchange_adaptive minus masked_vec | 0 | 0 | 0 | 24 | +0.00 | -7.70 |
| recipe_ei minus masked_vec | 7 | 0 | 0 | 17 | +40.92 | +7.57 |
| residual_selected_vec minus masked_vec | 20 | 0 | 0 | 4 | +120.03 | +6.58 |
| recipe_ei minus initial_only | 7 | 0 | 0 | 17 | +42.40 | +8.96 |
| residual_selected_vec minus initial_only | 20 | 0 | 0 | 4 | +122.90 | +6.58 |
| recipe_ei minus adaptive_only | 6 | 0 | 1 | 17 | +38.04 | +3.79 |
| residual_selected_vec minus adaptive_only | 19 | 0 | 1 | 4 | +117.14 | +2.82 |
| recipe_ei minus delayed_12 | 7 | 4 | 0 | 13 | +24.32 | +3.71 |
| residual_selected_vec minus delayed_12 | 18 | 2 | 2 | 2 | +106.16 | -0.01 |
| delayed_12 minus initial_only | 4 | 0 | 0 | 20 | +23.45 | -0.12 |

Each contribution uses the full denominator of 24. This decomposition describes severe misses separately from exact discovery.

## Scope and records

Below nominal VEC 8.125 the archive contains 86 readable and 46 unreadable pairs. At or above the threshold it contains 84 and 65. The study changes the timing of paid binary readability only. Generalization to independent materials and physical campaigns remains untested.

[Li and Hattrick-Simpers data](https://doi.org/10.5281/zenodo.10854500) · [E141 archive](https://github.com/jonmui28/P5/blob/64ed6d2c569f53a00a78a2fc1981a63677296b59/artifacts/p5-experiment-0141-p5-censored-phase-ei.zip) · [Source](../studies/p5-li64-readability-timing/source_receipt.json) · [Preflight](../studies/p5-li64-readability-timing/preflight.json) · [Review](../studies/p5-li64-readability-timing/POST_RUN_REVIEW.md) · [Audit](../studies/p5-li64-readability-timing/independent_audit.json) · [Summary](../studies/p5-li64-readability-timing/summary.json) · [Curves](../studies/p5-li64-readability-timing/regret_curves.csv) · [Leave-one-panel-out estimates](../studies/p5-li64-readability-timing/paired_contrasts.csv) · [Panel readouts](../studies/p5-li64-readability-timing/panel_readouts.csv) · [Activity](../studies/p5-li64-readability-timing/activity.csv)
