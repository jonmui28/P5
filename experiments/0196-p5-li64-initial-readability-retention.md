# Experiment 196: Do twelve initial structural readouts retain the benefit of continuous access on fresh Li64 panels?

- Experiment number: **196**
- Experiment key: `study:p5-li64-initial-readability-retention`
- Status: `science_complete`
- [Original report](../studies/p5-li64-initial-readability-retention/FINDINGS.md)
- Original report SHA-256: `4e734ebabd06daa46145e2579470ddcd3ef8ea5d66dba6eebac962acc347916d`


E196 audited 288 trajectories on 48 fresh matched Li64 panels. Initial-only minus continuous regret at count 40 was +1.14 [-4.12, +10.62] meV/atom with an adjusted 99.5% interval. The retention assessment was retained. The timing assessment was unresolved. Inference covers starting-panel variation on this fixed calculated archive.

One replay block counted 3,456 starting and 8,064 adaptive observations. Every path continued to count 40. The 562 archived calculations were reused. All 48 panels contribute equally, including inactive panels and starting hits.

## Discovery and confirmed regret

| Arm | Early mean | Count 40 | Exact hits at 40 | Above 100 | Within 20 at start | Never within 20 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| recipe_ei | 138.31 | 49.16 | 22 | 11 | 1 | 20 |
| residual_selected_vec | 142.79 | 130.56 | 2 | 38 | 1 | 44 |
| masked_vec | 131.24 | 2.12 | 29 | 0 | 1 | 3 |
| initial_only | 137.58 | 3.26 | 38 | 1 | 1 | 1 |
| exchanged_initial_only | 142.31 | 129.66 | 2 | 37 | 1 | 45 |
| delayed_initial_only | 138.31 | 4.49 | 36 | 1 | 1 | 2 |

Regret is measured in meV/atom. Early regret averages counts 13–20 within each panel. Starting attainment is recorded at 12. The trajectory file includes every count from 12 through 40.

## Paired differences

| Endpoint | Left minus right | Mean and adjusted interval | Width |
| --- | --- | ---: | ---: |
| early | initial_only minus masked_vec | +6.34 [+0.18, +15.18] | 15.00 |
| early | recipe_ei minus initial_only | +0.73 [-4.78, +7.95] | 12.73 |
| early | residual_selected_vec minus initial_only | +5.21 [-0.46, +13.17] | 13.63 |
| early | exchanged_initial_only minus initial_only | +4.73 [-1.39, +12.99] | 14.38 |
| early | delayed_initial_only minus initial_only | +0.73 [-4.78, +7.95] | 12.73 |
| final | initial_only minus masked_vec | +1.14 [-4.12, +10.62] | 14.74 |
| final | recipe_ei minus initial_only | +45.90 [+19.72, +74.60] | 54.89 |
| final | residual_selected_vec minus initial_only | +127.30 [+104.51, +146.04] | 41.53 |
| final | exchanged_initial_only minus initial_only | +126.40 [+102.08, +145.96] | 43.88 |
| final | delayed_initial_only minus initial_only | +1.22 [-0.01, +6.08] | 6.09 |

Positive differences favor the right-hand arm. A single PCG64 stream seeded 196 resampled 48 whole panels 30,000 times. Each estimate uses its own linear percentile bounds at 0.0025 and 0.9975. The ten intervals have nominal Bonferroni familywise coverage of 95%.

## Registered assessments

Practical benefit requires both control gains to reach 20 with positive adjusted lower bounds. Retention also requires the upper bound for initial-only minus continuous regret to fall below 20. A lower bound above 20 supports material loss. An interval touching 20 leaves the margin unresolved.

- The early result did not meet both practical criteria. Retention was practical benefit unestablished. Placement attribution was unresolved.
- The early timing comparison was unresolved. The point estimate favored earlier with interval width 12.73 meV/atom.
- The final result met both practical criteria. Retention was retained. Placement attribution was supported.
- The final timing comparison was unresolved. The point estimate favored earlier with interval width 6.09 meV/atom.

The immediate and delayed arms used the same twelve starting ID–flag pairs. Delay withheld them through decision 20. The exchanged arm moved starting flags within nominal VEC groups. All three schedules withheld adaptive flags.

## Same-history exchange activity

| History | Endpoint | Adequate panels | Pair opportunities | Flags moved | Choices changed | Joint | Fallbacks |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| exchanged_initial_only | early | 24/48 | 1656 | 3312 | 219 | 219 | 0 |
| exchanged_initial_only | final | 48/48 | 5796 | 11592 | 1087 | 995 | 0 |
| initial_only | early | 26/48 | 1656 | 3312 | 229 | 229 | 0 |
| initial_only | final | 47/48 | 5796 | 11592 | 950 | 875 | 0 |

A qualifying decision changes the proposed composition while moving at least four flags covering at least one fifth of the paid prefix. Attribution requires at least five qualifying decisions on at least 36 intact-history panels and a positive adjusted exchange-minus-intact lower bound. Exchanged-history activity is diagnostic.

## Severe terminal misses

| Left minus right | Left only | Right only | Both | Neither |
| --- | ---: | ---: | ---: | ---: |
| initial_only minus masked_vec | 1 (+2.54) | 0 (+0.00) | 0 (+0.00) | 47 (-1.40) |
| recipe_ei minus initial_only | 11 (+36.93) | 1 (-1.58) | 0 (+0.00) | 36 (+10.55) |
| residual_selected_vec minus initial_only | 37 (+118.30) | 0 (+0.00) | 1 (+0.00) | 10 (+9.00) |
| exchanged_initial_only minus initial_only | 37 (+118.74) | 1 (-1.58) | 0 (+0.00) | 10 (+9.24) |
| delayed_initial_only minus initial_only | 0 (+0.00) | 0 (+0.00) | 1 (+0.00) | 47 (+1.22) |

Each cell gives the number of panels and the contribution in meV/atom. A severe miss exceeds 100. Each category sum is divided by 48, so the four contributions sum to the terminal difference before rounding.

## Scope and records

Historical controls supplied headroom and exclusion evidence only. The results concern one archive of calculated alloy relaxations and do not establish transfer to other materials or physical campaigns.

[Li and Hattrick-Simpers data](https://doi.org/10.5281/zenodo.10854500) · [E195 source receipt](https://github.com/jonmui28/P5/blob/main/studies/p5-li64-readability-timing/source_receipt.json) · [Source](../studies/p5-li64-initial-readability-retention/source_receipt.json) · [Preflight](../studies/p5-li64-initial-readability-retention/preflight.json) · [Audit](../studies/p5-li64-initial-readability-retention/independent_audit.json) · [Review](../studies/p5-li64-initial-readability-retention/POST_RUN_REVIEW.md) · [Summary](../studies/p5-li64-initial-readability-retention/summary.json) · [Trajectories](../studies/p5-li64-initial-readability-retention/trajectories.csv) · [Contrasts](../studies/p5-li64-initial-readability-retention/paired_contrasts.csv) · [Activity](../studies/p5-li64-initial-readability-retention/activity.csv) · [Severe misses](../studies/p5-li64-initial-readability-retention/severe_misses.csv)
