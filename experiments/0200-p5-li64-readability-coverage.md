# Experiment 200: Can representative composition and reward coverage replace initial Li64 readability?

- Experiment number: **200**
- Experiment key: `study:p5-li64-readability-coverage`
- Status: `science_complete`
- [Original report](../studies/p5-li64-readability-coverage/FINDINGS.md)
- Original report SHA-256: `03987f93ae036817eb392f28a7738123da5641f12f66f635d7df96c1d5709608`


E200 audited 192 new and 96 archived Li64 trajectories across 48 panels. At count 40, EI minus intact regret was +45.90 [+18.65, +75.11] meV/atom and fixed-quota medoids minus intact was +125.66 [+103.67, +143.07]. Practical incremental benefit passed. Strict exchange sensitivity did not pass and augmented exchange sensitivity passed. Fixed-quota retention was material loss and measured-quota retention was material loss. Early incremental benefit did not pass. Inference covers starting-panel variation on this fixed archive.

One block used 2,304 starting and 5,376 adaptive virtual payments. The two archived references contributed 3,840 historical payments separately. All 288 paths reached 40 distinct recipes. The same 562 public relaxations supplied every observation. Fresh calculations and physical assays totaled zero.

## Confirmed regret and available headroom

| Arm | Mean 13–20 | Mean 40 | Exact hits at 40 | Within 20 at 12 | Unreached through 40 | Severe at 40 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| recipe_ei | 138.31 | 49.16 | 22 | 1 | 20 | 11 |
| initial_only | 137.58 | 3.26 | 38 | 1 | 1 | 1 |
| fixed_medoids | 142.98 | 128.92 | 2 | 1 | 45 | 39 |
| measured_medoids | 142.98 | 127.00 | 3 | 1 | 43 | 39 |
| strict_exchange | 133.46 | 37.19 | 30 | 1 | 13 | 11 |
| augmented_exchange | 139.09 | 67.43 | 20 | 1 | 24 | 19 |

Regret is the maximum reward among all 281 eligible recipes minus the highest paid reward. The mean regret of each comparator is its maximum possible mean gain. Early regret averages counts 13 through 20 within each panel. Starting attainment is recorded at count 12.

## Paired regret differences

| Endpoint | First arm | Subtracted arm | Mean and adjusted interval | Headroom | Wins / ties / losses | Practical gain |
| --- | --- | --- | ---: | ---: | ---: | --- |
| early | recipe_ei | initial_only | +0.73 [-4.93, +8.36] | 138.31 | 12 / 16 / 20 | did not pass |
| early | fixed_medoids | initial_only | +5.40 [+0.04, +12.85] | 142.98 | 17 / 19 / 12 | did not pass |
| early | measured_medoids | initial_only | +5.40 [-0.30, +13.78] | 142.98 | 17 / 20 / 11 | — |
| early | strict_exchange | initial_only | -4.12 [-17.32, +6.81] | 133.46 | 13 / 17 / 18 | — |
| early | augmented_exchange | initial_only | +1.51 [-10.98, +11.77] | 139.09 | 14 / 21 / 13 | — |
| early | recipe_ei | fixed_medoids | -4.67 [-12.13, +0.18] | 138.31 | 5 / 23 / 20 | did not pass |
| early | augmented_exchange | strict_exchange | +5.64 [-0.02, +16.47] | 139.09 | 6 / 41 / 1 | — |
| final | recipe_ei | initial_only | +45.90 [+18.65, +75.11] | 49.16 | 24 / 22 / 2 | passed with magnitude uncertain below 20 |
| final | fixed_medoids | initial_only | +125.66 [+103.67, +143.07] | 128.92 | 45 / 3 / 0 | passed |
| final | measured_medoids | initial_only | +123.73 [+99.10, +144.09] | 127.00 | 44 / 3 / 1 | — |
| final | strict_exchange | initial_only | +33.93 [+5.80, +63.63] | 37.19 | 16 / 27 / 5 | — |
| final | augmented_exchange | initial_only | +64.17 [+33.72, +94.95] | 67.43 | 26 / 18 / 4 | — |
| final | recipe_ei | fixed_medoids | -79.76 [-104.97, -54.03] | 49.16 | 2 / 10 / 36 | did not pass |
| final | augmented_exchange | strict_exchange | +30.24 [+8.18, +57.44] | 67.43 | 13 / 33 / 2 | — |

Positive differences and wins favor the subtracted arm. Values are in meV/atom. One PCG64 stream seeded 200 drew 30,000 resamples of 48 whole panels with replacement. All arms and endpoints shared the indices. Linear percentile bounds at 0.05/28 and 1 − 0.05/28 provide nominal simultaneous 95% coverage across 14 estimates.

A practical gain requires a mean of at least 20 and an adjusted lower bound above zero. A passing interval extending below 20 leaves the magnitude uncertain. Incremental benefit requires passing gains over both ordinary EI and fixed-quota medoids. The archived early EI gain of 0.73 prevents an early incremental-benefit decision.

## Registered assessments

### Counts 13–20

Practical incremental benefit did not pass. Structure-free substitution did not pass. Fixed-quota medoids were assessed as retained. Measured-quota medoids were assessed as retained.

- strict_exchange changed 194 of 384 proposals. There were 168 qualifying decisions and 19 adequate panels. Sensitivity did not pass. Attribution to practical benefit did not pass.
- augmented_exchange changed 205 of 384 proposals. There were 205 qualifying decisions and 23 adequate panels. Sensitivity did not pass. Attribution to practical benefit did not pass.

### Count 40

Practical incremental benefit passed. Structure-free substitution did not pass. Fixed-quota medoids were assessed as material loss. Measured-quota medoids were assessed as material loss.

- strict_exchange changed 743 of 1344 proposals. There were 372 qualifying decisions and 32 adequate panels. Sensitivity did not pass. Attribution to practical benefit did not pass.
- augmented_exchange changed 824 of 1344 proposals. There were 540 qualifying decisions and 46 adequate panels. Sensitivity passed. Attribution to practical benefit passed.

Sensitivity was confined to the broader reassignment. The strict exchange did not establish sensitivity.

Sensitivity requires a positive adjusted lower bound for the named exchange minus intact and at least 36 panels with five qualifying changes. Qualification requires a changed proposal, at least four moved flags and coverage of at least 20% of the paid prefix. The windows use choices 13–20 and 13–40. Attribution also requires practical benefit at the same endpoint. Every panel enters every regret estimate.

Medoid retention requires an adjusted upper loss bound below 20. A lower bound above 20 establishes material loss. An interval containing 20 leaves retention unresolved. Structure-free substitution requires fixed-quota retention and a passing EI-minus-fixed-quota gain.

## Exchange assignments

| Pair type | Pairs | Mean shared atoms | Mean distance | Mean absolute reward difference | Mean absolute rank difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| strict | 118 | 31.25 | 0.4188 | 65.80 | 3.58 |
| added | 30 | 2.67 | 0.5489 | 35.02 | 1.53 |

The strict capacity census was 8, 16, 18 and 6 panels with one through four pairs. Unrestricted capacities were 2, 6, 16, 23 and 1 panels with two through six pairs. Augmented assignments attained two pairs on 2 panels, three on 40 and four on 6. The pair record separates frozen strict pairs from additions.

## Terminal severe misses

| First arm | Subtracted arm | First alone | Second alone | Both | Neither |
| --- | --- | ---: | ---: | ---: | ---: |
| recipe_ei | initial_only | 11 (+36.93) | 1 (-1.58) | 0 (+0.00) | 36 (+10.55) |
| fixed_medoids | initial_only | 38 (+117.10) | 0 (+0.00) | 1 (+0.00) | 9 (+8.55) |
| measured_medoids | initial_only | 38 (+118.52) | 0 (+0.00) | 1 (-0.43) | 9 (+5.64) |
| strict_exchange | initial_only | 11 (+33.86) | 1 (-3.22) | 0 (+0.00) | 36 (+3.29) |
| augmented_exchange | initial_only | 19 (+59.60) | 1 (-1.58) | 0 (+0.00) | 28 (+6.15) |
| recipe_ei | fixed_medoids | 0 (+0.00) | 28 (-72.99) | 11 (+1.11) | 9 (-7.88) |
| augmented_exchange | strict_exchange | 8 (+25.74) | 0 (+0.00) | 11 (+0.00) | 29 (+4.50) |

Each cell gives a panel count and contribution to the overall paired mean. Severe regret strictly exceeds 100 meV/atom. Each group sum uses all 48 panels as its denominator. The accompanying records identify panels and give every leave-one-panel-out mean.

## Method and scope

Each recipe payment covers the FCC-parent and BCC-parent calculations and returns −1000 times the lower signed formation energy. Readability requires unequal energies and two recognized relaxed classes comprising one FCC-like and one BCC-like structure. The frozen archive contains 170 readable and 111 unreadable recipes. All remain eligible.

Each panel begins with twelve paid recipes. Distances average the fraction of unshared atoms and the absolute reward midrank difference divided by 11. Within each nominal VEC branch, exhaustive medoid selection minimizes total nearest-medoid distance. Fixed quotas enable six starts. Measured quotas use only the two paid readable counts. Strict exchange maximizes same-branch opposite-flag pair count under a 16-shared-atom minimum and then minimizes distance. Augmentation freezes those pairs and adds the nearest feasible disjoint matches up to three total. Exact ties use ascending ordinal tuples.

The optimizer uses the archived scalar model and enabled nominal-branch observations with alternate-surface upper bounds. Assignments remain frozen and the blend is k/(k+6). Adaptive payments reveal scalar rewards alone. Common-history proposals leave counterfactual outcomes unopened. Independent material transfer remains open.

[Public Li and Hattrick-Simpers data](https://doi.org/10.5281/zenodo.10854500) · [Published E141 archive](https://github.com/jonmui28/P5/blob/64ed6d2c569f53a00a78a2fc1981a63677296b59/artifacts/p5-experiment-0141-p5-censored-phase-ei.zip) · [E196 report](https://github.com/jonmui28/P5/blob/main/experiments/0196-p5-li64-initial-readability-retention.md) · [Source](../studies/p5-li64-readability-coverage/source_receipt.json) · [Preflight](../studies/p5-li64-readability-coverage/preflight.json) · [Audit](../studies/p5-li64-readability-coverage/independent_audit.json) · [Review](../studies/p5-li64-readability-coverage/POST_RUN_REVIEW.md) · [Summary](../studies/p5-li64-readability-coverage/summary.json) · [Curves](../studies/p5-li64-readability-coverage/regret_curves.csv) · [Contrasts](../studies/p5-li64-readability-coverage/paired_contrasts.csv) · [Leave-one-out estimates](../studies/p5-li64-readability-coverage/leave_one_out.csv) · [Attainment](../studies/p5-li64-readability-coverage/attainment.csv) · [Severe misses](../studies/p5-li64-readability-coverage/severe_misses.csv) · [Pairs](../studies/p5-li64-readability-coverage/exchange_pairs.csv) · [Activity](../studies/p5-li64-readability-coverage/exchange_activity.csv) · [Initial masks](../studies/p5-li64-readability-coverage/initial_masks.csv)
