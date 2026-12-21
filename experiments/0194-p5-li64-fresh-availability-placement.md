# Experiment 194: Does paid structural availability improve Li64 search on fresh starting panels?

- Experiment number: **194**
- Experiment key: `study:p5-li64-fresh-availability-placement`
- Status: `science_complete`
- [Original report](../studies/p5-li64-fresh-availability-placement/FINDINGS.md)
- Original report SHA-256: `6cc1844b2ebc92ae2aab39145749f2572c0d331357be458742b6edca9957256f`


E194 audited 120 fresh Li64 paths on 24 matched panels. Exchanged minus intact regret was +61.40 [+26.70, +96.10] meV/atom at count 40 and +1.05 [-33.65, +35.75] over counts 13–20, with simultaneous 95% intervals. The terminal benefit replicated. The early comparison had insufficient exchange activity for attribution. These findings concern initialization on the fixed calculated archive.

All five policies paid for 12 initial and 28 adaptive recipes per panel. The single block counted 4,800 observations and reused 562 public calculations. No historical path entered an estimate. All frozen panels remained in the comparison.

## Confirmed regret in meV/atom

| Policy | Early mean | Count 40 | Exact hits at 40 | Misses above 100 at 40 |
| --- | ---: | ---: | ---: | ---: |
| masked_vec | 144.62 | 9.14 | 10 | 0 |
| exchanged_mask_vec | 145.67 | 70.53 | 7 | 9 |
| recipe_ei | 148.32 | 57.62 | 12 | 7 |
| nominal_phase | 148.71 | 87.22 | 9 | 12 |
| residual_selected_vec | 149.31 | 135.74 | 2 | 20 |

The recipe EI and residual-selected rows give realized headroom against each structure-free control. The historical qualification and reserved panels were verified separately. Their headroom is recorded in the summary.

## Paired gains relative to masked_vec

| Window | Comparator | Gain and simultaneous 95% interval |
| --- | --- | ---: |
| early | exchanged_mask_vec | +1.05 [-33.65, +35.75] |
| early | recipe_ei | +3.70 [-31.00, +38.40] |
| early | nominal_phase | +4.09 [-30.60, +38.79] |
| early | residual_selected_vec | +4.69 [-30.01, +39.39] |
| final | exchanged_mask_vec | +61.40 [+26.70, +96.10] |
| final | recipe_ei | +48.48 [+13.78, +83.18] |
| final | nominal_phase | +78.09 [+43.39, +112.79] |
| final | residual_selected_vec | +126.61 [+91.91, +161.30] |

Positive gains favor intact placement. Each early value averages counts 13–20 within a panel. One PCG64 stream seeded 194 resampled 24 whole panels 30,000 times, carrying all arms and windows together. The common simultaneous half-width was 34.6980 meV/atom.

## Exchange activity and practical support

- The early comparison had insufficient exchange activity for attribution. 16/24 panels qualified. There were 1063 feasible pairs, 2126 changed flags, 123 changed proposals and 123 jointly qualifying decisions. No-exchange fallbacks totaled 0 on intact histories and 0 on exchanged histories. Practical support against both controls was not established.
- The final comparison met both placement and practical criteria. 24/24 panels qualified. There were 5722 feasible pairs, 11444 changed flags, 530 changed proposals and 530 jointly qualifying decisions. No-exchange fallbacks totaled 0 on intact histories and 0 on exchanged histories. Practical support against both controls was established.

A qualifying decision changes the same-history proposal and at least four flags representing at least one fifth of paid recipes. Five qualifying decisions on each of at least 18 panels are required in the relevant window. Placement also requires a positive simultaneous lower bound. Practical support requires gains of at least 20 meV/atom and positive lower bounds against both structure-free controls.

## Severe terminal misses

- Against exchanged_mask_vec, 9 panels had a terminal miss above 100 in at least one arm. Their contribution to the overall mean gain was +56.73 meV/atom. The remaining panels contributed +4.67 meV/atom.
- Against recipe_ei, 7 panels had a terminal miss above 100 in at least one arm. Their contribution to the overall mean gain was +40.92 meV/atom. The remaining panels contributed +7.57 meV/atom.
- Against nominal_phase, 12 panels had a terminal miss above 100 in at least one arm. Their contribution to the overall mean gain was +74.26 meV/atom. The remaining panels contributed +3.83 meV/atom.
- Against residual_selected_vec, 20 panels had a terminal miss above 100 in at least one arm. Their contribution to the overall mean gain was +120.03 meV/atom. The remaining panels contributed +6.58 meV/atom.

This decomposition is descriptive and retains the full denominator of 24. Exact optimum hits are reported separately.

## Readability and scope

At initialization 24/24 panels permitted an exchange, with 105 disjoint pairs in total.

| Nominal VEC | Readable | Unreadable |
| --- | ---: | ---: |
| Below 8.125 | 86 | 46 |
| At least 8.125 | 84 | 65 |

The comparison isolates placement of the archived readability indicator. Measured phase identity and physical transfer remain open. Earlier studies on other rosters found limited headroom or adverse early effects, so this result does not establish cross-roster transfer.

[Li and Hattrick-Simpers data](https://doi.org/10.5281/zenodo.10854500) · [E141 archive](https://github.com/jonmui28/P5/blob/64ed6d2c569f53a00a78a2fc1981a63677296b59/artifacts/p5-experiment-0141-p5-censored-phase-ei.zip) · [E142 archive](https://github.com/jonmui28/P5/blob/6068e2eb195ce9339d8e8d194f44c1a49286e075/artifacts/p5-experiment-0142-p5-phase-attribution.zip) · [Source](../studies/p5-li64-fresh-availability-placement/source_receipt.json) · [Preflight](../studies/p5-li64-fresh-availability-placement/preflight.json) · [Review](../studies/p5-li64-fresh-availability-placement/POST_RUN_REVIEW.md) · [Audit](../studies/p5-li64-fresh-availability-placement/independent_audit.json) · [Summary](../studies/p5-li64-fresh-availability-placement/summary.json) · [Curves](../studies/p5-li64-fresh-availability-placement/regret_curves.csv) · [Paired outcomes](../studies/p5-li64-fresh-availability-placement/panel_outcomes.csv) · [Leave-one-panel-out estimates](../studies/p5-li64-fresh-availability-placement/paired_contrasts.csv) · [Activity](../studies/p5-li64-fresh-availability-placement/activity.csv)
