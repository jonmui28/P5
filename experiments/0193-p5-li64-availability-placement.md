# Experiment 193: Does the placement of readable structural observations improve Li64 composition search?

- Experiment number: **193**
- Experiment key: `study:p5-li64-availability-placement`
- Status: `science_complete`
- [Original report](../studies/p5-li64-availability-placement/FINDINGS.md)
- Original report SHA-256: `436388f193eb21442eaf82e96f5237cdd8946c07aec5c4c8899c9520494561c2`


E193 audited all 168 Li64 paths across 24 matched starts. Exchanged-mask minus intact-mask regret was +47.77 [+12.58, +82.95] meV/atom at count 40 and +3.52 [-31.66, +38.71] early, with simultaneous 95% intervals. The placement benefit is supported at count 40 and unresolved under the registered positive-lower-bound rule early. Inference is limited to the calculated paired-relaxation archive.

The primary endpoint is confirmed simple regret at count 40. Early regret averages counts 13–20 within each start. Positive contrasts favor the focal policy. All 24 starts were retained, including early optimum hits. A single PCG64 stream with seed 193 sampled 30,000 whole-start panels for the simultaneous family of 20 estimates. The common half-width was 35.1839 meV/atom.

## Confirmed regret

| Policy | Early | Count 40 | Optimum hits at 40 | Misses above 100 at 40 |
| --- | ---: | ---: | ---: | ---: |
| recipe_ei | 135.30 | 47.04 | 17 | 7 |
| nominal_phase | 136.92 | 60.69 | 13 | 8 |
| masked_vec | 128.18 | 4.00 | 13 | 0 |
| measured_phase | 129.36 | 1.43 | 15 | 0 |
| active_swap_phase | 124.35 | 6.86 | 16 | 0 |
| exchanged_mask_vec | 131.70 | 51.77 | 9 | 5 |
| residual_selected_vec | 135.99 | 112.71 | 2 | 17 |

The residual-selected policy’s mean regrets are the maximum achievable mean gains against that comparator. They were 135.99 early and 112.71 at 40. The inherited qualification and reserved baseline panels were checked separately. Neither headroom nor activity removed a start.

## Paired gains in meV/atom

| Window | Comparator | Focal | Gain and simultaneous 95% interval |
| --- | --- | --- | ---: |
| early | recipe_ei | masked_vec | +7.12 [-28.06, +42.30] |
| early | residual_selected_vec | masked_vec | +7.82 [-27.37, +43.00] |
| early | nominal_phase | masked_vec | +8.75 [-26.44, +43.93] |
| early | exchanged_mask_vec | masked_vec | +3.52 [-31.66, +38.71] |
| early | recipe_ei | measured_phase | +5.94 [-29.24, +41.13] |
| early | residual_selected_vec | measured_phase | +6.64 [-28.55, +41.82] |
| early | nominal_phase | measured_phase | +7.57 [-27.61, +42.75] |
| early | masked_vec | measured_phase | -1.18 [-36.36, +34.00] |
| early | active_swap_phase | measured_phase | -5.01 [-40.19, +30.18] |
| early | nominal_phase | exchanged_mask_vec | +5.23 [-29.96, +40.41] |
| final | recipe_ei | masked_vec | +43.04 [+7.86, +78.23] |
| final | residual_selected_vec | masked_vec | +108.71 [+73.53, +143.89] |
| final | nominal_phase | masked_vec | +56.69 [+21.50, +91.87] |
| final | exchanged_mask_vec | masked_vec | +47.77 [+12.58, +82.95] |
| final | recipe_ei | measured_phase | +45.61 [+10.42, +80.79] |
| final | residual_selected_vec | measured_phase | +111.28 [+76.09, +146.46] |
| final | nominal_phase | measured_phase | +59.25 [+24.07, +94.44] |
| final | masked_vec | measured_phase | +2.57 [-32.62, +37.75] |
| final | active_swap_phase | measured_phase | +5.42 [-29.76, +40.61] |
| final | nominal_phase | exchanged_mask_vec | +8.92 [-26.26, +44.10] |

## Attribution and practical optimization

- Early placement is unresolved under the registered positive-lower-bound rule. 20/24 starts qualified. There were 1050 feasible pairs, 2100 flag changes, 135 proposal changes and 135 jointly qualifying decisions.
  Identity reassignment qualified 0/24 starts after allowing global phase-name reversal. Its contrasts are descriptive.
  The joint practical gain for masked_vec is unresolved. Both point gains reached 20 meV/atom = False. Both lower bounds exceeded zero = False. Lower bounds above 20 were observed against neither comparator.
  The joint practical gain for measured_phase is unresolved. Both point gains reached 20 meV/atom = False. Both lower bounds exceeded zero = False. Lower bounds above 20 were observed against neither comparator.
- Final placement is supported. 24/24 starts qualified. There were 5347 feasible pairs, 10694 flag changes, 550 proposal changes and 550 jointly qualifying decisions.
  Identity reassignment qualified 11/24 starts after allowing global phase-name reversal. Its contrasts are descriptive.
  The joint practical gain for masked_vec is supported. Both point gains reached 20 meV/atom = True. Both lower bounds exceeded zero = True. Lower bounds above 20 were observed against residual_selected_vec.
  The joint practical gain for measured_phase is supported. Both point gains reached 20 meV/atom = True. Both lower bounds exceeded zero = True. Lower bounds above 20 were observed against residual_selected_vec.

One accepted block included 120 verified historical paths and 48 new control paths. The 6,720 virtual evaluations reuse 562 calculated relaxations. The attribution comparison concerns the specified within-VEC exchange. Transfer to physical campaigns remains untested.

[Li and Hattrick-Simpers data](https://doi.org/10.5281/zenodo.10854500) · [E142 archive](https://github.com/jonmui28/P5/blob/6068e2eb195ce9339d8e8d194f44c1a49286e075/artifacts/p5-experiment-0142-p5-phase-attribution.zip) · [Source receipt](../studies/p5-li64-availability-placement/source_receipt.json) · [Independent review](../studies/p5-li64-availability-placement/POST_RUN_REVIEW.md) · [Audit](../studies/p5-li64-availability-placement/independent_audit.json) · [Results](../studies/p5-li64-availability-placement/summary.json) · [Curves](../studies/p5-li64-availability-placement/regret_curves.csv) · [Leave-one-start-out estimates](../studies/p5-li64-availability-placement/paired_contrasts.csv) · [Activity](../studies/p5-li64-availability-placement/activity.csv)
