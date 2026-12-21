# Experiment 201: Do chemical distance and swap count separately affect initial Li64 readability?

- Experiment number: **201**
- Experiment key: `study:p5-li64-matched-readability-exchanges`
- Status: `science_complete`
- [Original report](../studies/p5-li64-matched-readability-exchanges/FINDINGS.md)
- Original report SHA-256: `7579493a522844b88db19572796d30c1d583d1c8e2f51efdd3a9a629d4fff1b5`


E201 audited 192 logical Li64 paths with 190 unique executions and 144 archived references. At count 40, far minus near regret was +37.97 [+11.35, +71.45] meV/atom on 40 matched panels and three minus two swaps gave +6.12 [-20.63, +32.66] on 42 matched panels. Distance attribution did not pass and strength attribution did not pass. The six-panel interaction is descriptive. Inference covers initialization variation on the fixed calculated archive.

## Matched decisions

### Counts 13–20

Distance gave +0.79 [-5.73, +6.16] meV/atom. Intact-relative activity reached 12/40 panels, direct activity reached 6/40 and both reached 2/40. Practical readability benefit did not pass. Positive attribution did not pass. Practical exclusion did not pass. The adjusted interval lies below 20.

Strength gave -4.75 [-21.35, +0.94] meV/atom. Intact-relative activity reached 10/42 panels, direct activity reached 4/42 and both reached 1/42. Practical readability benefit did not pass. Positive attribution did not pass. Practical exclusion did not pass. The adjusted interval lies below 20.

Near-two minus intact was -0.25 [-18.33, +14.92]. Near-mask activity reached 20/40 panels. Recipe-specific placement did not pass.

### Count 40

Distance gave +37.97 [+11.35, +71.45] meV/atom. Intact-relative activity reached 15/40 panels, direct activity reached 33/40 and both reached 12/40. Practical readability benefit passed. Positive attribution did not pass. Practical exclusion did not pass. The adjusted interval includes 20.

Strength gave +6.12 [-20.63, +32.66] meV/atom. Intact-relative activity reached 15/42 panels, direct activity reached 27/42 and both reached 9/42. Practical readability benefit passed. Positive attribution did not pass. Practical exclusion did not pass. The adjusted interval includes 20.

Near-two minus intact was +31.66 [+6.66, +63.31]. Near-mask activity reached 23/40 panels. Recipe-specific placement did not pass.

A positive attribution requires a positive matched adjusted lower bound, practical benefit over both controls and at least 36 panels passing every contributing intact-relative and direct activity check. Practical exclusion requires adequate activity and an adjusted interval strictly inside ±20 meV/atom. A positive interval wholly below 20 supports a smaller statistical effect. Intervals crossing 20 leave that magnitude uncertain.

## Assigned performance on all 48 panels

| Factor | Endpoint | Mean and adjusted interval | Matched contribution | Fallback panels | Fallback contribution |
| --- | --- | ---: | ---: | ---: | ---: |
| distance | early | +0.66 [-4.80, +5.26] | +0.66 | 8 | +0.00 |
| strength | early | -4.15 [-19.13, +0.86] | -4.15 | 6 | +0.00 |
| distance | final | +37.35 [+13.15, +66.66] | +31.64 | 8 | +5.71 |
| strength | final | +5.35 [-18.93, +29.48] | +5.35 | 6 | +0.00 |

Each contribution uses 48 as its denominator. Fallback assignments cannot establish a matched factor effect. A missing third swap reuses the two-swap path.

## Registered paired estimates

| Set | Endpoint | Contrast | Panels | Mean and adjusted interval | Positive / tied / negative |
| --- | --- | --- | ---: | ---: | ---: |
| distance | early | distance | 40 | +0.79 [-5.73, +6.16] | 11 / 20 / 9 |
| distance | final | distance | 40 | +37.97 [+11.35, +71.45] | 15 / 25 / 0 |
| distance | early | near_minus_intact | 40 | -0.25 [-18.33, +14.92] | 15 / 12 / 13 |
| distance | final | near_minus_intact | 40 | +31.66 [+6.66, +63.31] | 15 / 22 / 3 |
| distance | early | far_minus_intact | 40 | +0.55 [-18.30, +12.94] | 19 / 12 / 9 |
| distance | final | far_minus_intact | 40 | +69.63 [+34.12, +105.19] | 25 / 14 / 1 |
| distance | early | ei_minus_intact | 40 | +0.63 [-7.05, +11.08] | 11 / 12 / 17 |
| distance | final | ei_minus_intact | 40 | +48.10 [+15.37, +83.63] | 21 / 19 / 0 |
| distance | early | medoids_minus_intact | 40 | +5.37 [-1.24, +15.69] | 14 / 15 / 11 |
| distance | final | medoids_minus_intact | 40 | +126.34 [+97.30, +147.25] | 38 / 2 / 0 |
| strength | early | strength | 42 | -4.75 [-21.35, +0.94] | 7 / 24 / 11 |
| strength | final | strength | 42 | +6.12 [-20.63, +32.66] | 13 / 24 / 5 |
| strength | early | two_minus_intact | 42 | +3.44 [-1.92, +12.00] | 15 / 17 / 10 |
| strength | final | two_minus_intact | 42 | +63.52 [+29.87, +99.59] | 24 / 13 / 5 |
| strength | early | three_minus_intact | 42 | -1.30 [-19.74, +11.15] | 16 / 17 / 9 |
| strength | final | three_minus_intact | 42 | +69.64 [+34.00, +106.65] | 26 / 10 / 6 |
| strength | early | ei_minus_intact | 42 | -0.10 [-7.06, +9.30] | 10 / 15 / 17 |
| strength | final | ei_minus_intact | 42 | +44.00 [+12.57, +78.85] | 21 / 19 / 2 |
| strength | early | medoids_minus_intact | 42 | +4.24 [-1.50, +13.34] | 14 / 17 / 11 |
| strength | final | medoids_minus_intact | 42 | +128.96 [+103.48, +148.05] | 39 / 3 / 0 |
| factorial | early | interaction | 6 | -2.68 [-16.11, +2.69] | 2 / 2 / 2 |
| factorial | final | interaction | 6 | -5.43 [-27.16, +0.00] | 0 / 5 / 1 |
| factorial | early | distance_two | 6 | +0.21 [-0.41, +1.16] | 2 / 3 / 1 |
| factorial | final | distance_two | 6 | +0.03 [+0.00, +0.14] | 1 / 5 / 0 |
| factorial | early | distance_three | 6 | -2.46 [-15.83, +2.29] | 3 / 2 / 1 |
| factorial | final | distance_three | 6 | -5.40 [-27.13, +0.14] | 1 / 4 / 1 |
| factorial | early | strength_near | 6 | -0.39 [-1.85, +0.01] | 1 / 3 / 2 |
| factorial | final | strength_near | 6 | +5.47 [+0.00, +27.33] | 1 / 5 / 0 |
| factorial | early | strength_far | 6 | -3.07 [-16.12, +0.85] | 1 / 3 / 2 |
| factorial | final | strength_far | 6 | +0.03 [+0.00, +0.17] | 1 / 5 / 0 |
| factorial | early | ei_minus_intact | 6 | -6.30 [-21.67, +3.14] | 2 / 2 / 2 |
| factorial | final | ei_minus_intact | 6 | +80.11 [+0.00, +161.21] | 4 / 2 / 0 |
| factorial | early | medoids_minus_intact | 6 | +8.70 [+0.00, +24.73] | 4 / 2 / 0 |
| factorial | final | medoids_minus_intact | 6 | +115.56 [+25.79, +161.21] | 5 / 1 / 0 |
| all | early | distance | 48 | +0.66 [-4.80, +5.26] | 12 / 25 / 11 |
| all | final | distance | 48 | +37.35 [+13.15, +66.66] | 19 / 29 / 0 |
| all | early | near_minus_intact | 48 | -1.64 [-18.81, +12.46] | 17 / 17 / 14 |
| all | final | near_minus_intact | 48 | +38.13 [+13.45, +67.22] | 21 / 23 / 4 |
| all | early | far_minus_intact | 48 | -0.98 [-18.30, +11.51] | 21 / 15 / 12 |
| all | final | far_minus_intact | 48 | +75.48 [+42.92, +107.58] | 31 / 15 / 2 |
| all | early | strength | 48 | -4.15 [-19.13, +0.86] | 7 / 30 / 11 |
| all | final | strength | 48 | +5.35 [-18.93, +29.48] | 13 / 30 / 5 |
| all | early | two_minus_intact | 48 | +4.66 [-1.10, +13.33] | 17 / 19 / 12 |
| all | final | two_minus_intact | 48 | +68.39 [+37.03, +101.57] | 30 / 13 / 5 |
| all | early | three_minus_intact | 48 | +0.51 [-15.90, +12.23] | 18 / 19 / 11 |
| all | final | three_minus_intact | 48 | +73.75 [+40.03, +107.15] | 32 / 10 / 6 |
| all | early | ei_minus_intact | 48 | +0.73 [-5.63, +9.24] | 12 / 16 / 20 |
| all | final | ei_minus_intact | 48 | +45.90 [+14.81, +80.55] | 24 / 22 / 2 |
| all | early | medoids_minus_intact | 48 | +5.40 [-0.55, +14.19] | 17 / 19 / 12 |
| all | final | medoids_minus_intact | 48 | +125.66 [+101.06, +144.47] | 45 / 3 / 0 |

All differences are in meV/atom. Positive values mean greater regret for the first arm. The interaction subtracts the two-swap distance difference from the three-swap distance difference. The two nested differences are averaged within each factorial panel for strength estimates.

A single PCG64 stream seeded 201 generated 30,000 whole-panel resamples for each frozen set in distance, strength, factorial and all-panel order. Arms and endpoints shared indices within sets. Linear percentile bounds at 0.0005 and 0.9995 adjust across 50 registered estimates. No activity filter was applied.

## Confirmed regret

| Set | Arm | Mean 13–20 | Mean 40 | Exact hits at 40 |
| --- | --- | ---: | ---: | ---: |
| distance | initial_only | 137.13 | 0.04 | 32 |
| distance | recipe_ei | 137.76 | 48.14 | 18 |
| distance | fixed_medoids | 142.49 | 126.38 | 2 |
| distance | near_two | 136.88 | 31.70 | 23 |
| distance | far_two | 137.67 | 69.67 | 14 |
| distance | nested_two | 141.45 | 59.48 | 15.5 |
| distance | nested_three | 136.47 | 67.75 | 13.5 |
| strength | initial_only | 144.44 | 3.73 | 32 |
| strength | recipe_ei | 144.34 | 47.73 | 19 |
| strength | fixed_medoids | 148.69 | 132.69 | 2 |
| strength | near_two | 140.69 | 37.14 | 24 |
| strength | far_two | 141.44 | 75.52 | 15 |
| strength | nested_two | 147.89 | 67.25 | 15.5 |
| strength | nested_three | 143.14 | 73.36 | 13.5 |
| factorial | initial_only | 127.44 | 0.00 | 6 |
| factorial | recipe_ei | 121.14 | 80.11 | 2 |
| factorial | fixed_medoids | 136.14 | 115.56 | 1 |
| factorial | near_two | 132.81 | 37.10 | 4 |
| factorial | far_two | 133.03 | 37.13 | 3 |
| factorial | nested_two | 132.92 | 37.12 | 3.5 |
| factorial | nested_three | 131.19 | 39.87 | 2.5 |
| factorial | near_three | 132.43 | 42.57 | 3 |
| factorial | far_three | 129.96 | 37.17 | 2 |
| all | initial_only | 137.58 | 3.26 | 38 |
| all | recipe_ei | 138.31 | 49.16 | 22 |
| all | fixed_medoids | 142.98 | 128.92 | 2 |
| all | near_two | 135.94 | 41.39 | 24 |
| all | far_two | 136.60 | 78.75 | 15 |
| all | nested_two | 142.24 | 71.66 | 15.5 |
| all | nested_three | 138.09 | 77.01 | 13.5 |

Strength rows average the physical near and far paths within factorial panels. Their hit counts can therefore include half a panel. The attainment record reports each physical arm separately from count 12 through 40.

## Matching and residual imbalance

The independent census found 40 chemically feasible factorials, 33 after absolute-gap balance and six after signed branch balance. The separate sets contain 40 distance panels and 42 strength panels, with 38 in both. The six joint factorials support descriptive interaction estimates only.

| Set | Panels | Mean near-minus-far overlap or absolute nested overlap change | Largest normalized coordinate range |
| --- | ---: | ---: | ---: |
| distance | 40 | 11.000 | 1.0000 |
| strength | 42 | 2.111 | 1.0000 |
| factorial | 6 | 15.333 | 1.0000 |

Overlap is the sum of shared elemental counts in the two 64-site recipes. Distance matching requires eight additional shared atoms on average for near assignments. Nested strength matching preserves both canonical pairs and limits the change in mean overlap to four atoms. Reward and midrank coordinate ranges are capped at 20 meV/atom and one rank. The assignment record includes signed branch totals, canonical pairs and all fallback failures.

## Terminal severe misses

| Set | Contrast | First only | Second only | Both | Neither |
| --- | --- | ---: | ---: | ---: | ---: |
| distance | distance | 10 (+33.14) | 0 (+0.00) | 7 (+0.50) | 23 (+4.33) |
| distance | near_minus_intact | 7 (+25.35) | 0 (+0.00) | 0 (+0.00) | 33 (+6.32) |
| distance | far_minus_intact | 17 (+61.78) | 0 (+0.00) | 0 (+0.00) | 23 (+7.85) |
| distance | ei_minus_intact | 9 (+36.25) | 0 (+0.00) | 0 (+0.00) | 31 (+11.84) |
| distance | medoids_minus_intact | 32 (+118.05) | 0 (+0.00) | 0 (+0.00) | 8 (+8.29) |
| strength | strength | 4 (+11.52) | 2 (-6.85) | 15 (+0.63) | 21 (+0.82) |
| strength | two_minus_intact | 16 (+57.58) | 0 (+0.00) | 1 (+0.00) | 25 (+5.93) |
| strength | three_minus_intact | 18 (+65.62) | 0 (+0.00) | 1 (-0.49) | 23 (+4.51) |
| strength | ei_minus_intact | 9 (+34.53) | 1 (-1.80) | 0 (+0.00) | 32 (+11.28) |
| strength | medoids_minus_intact | 35 (+122.96) | 0 (+0.00) | 1 (+0.00) | 6 (+6.00) |
| factorial | interaction | 0 (+0.00) | 0 (+0.00) | 2 (+0.00) | 10 (-5.43) |
| factorial | distance_two | 0 (+0.00) | 0 (+0.00) | 1 (+0.00) | 5 (+0.03) |
| factorial | distance_three | 0 (+0.00) | 0 (+0.00) | 1 (+0.00) | 5 (-5.40) |
| factorial | strength_near | 0 (+0.00) | 0 (+0.00) | 1 (+0.00) | 5 (+5.47) |
| factorial | strength_far | 0 (+0.00) | 0 (+0.00) | 1 (+0.00) | 5 (+0.03) |
| factorial | ei_minus_intact | 2 (+53.74) | 0 (+0.00) | 0 (+0.00) | 4 (+26.37) |
| factorial | medoids_minus_intact | 4 (+105.33) | 0 (+0.00) | 0 (+0.00) | 2 (+10.23) |
| all | distance | 12 (+32.35) | 0 (+0.00) | 11 (+1.39) | 25 (+3.61) |
| all | near_minus_intact | 10 (+29.94) | 0 (+0.00) | 1 (+0.00) | 37 (+8.19) |
| all | far_minus_intact | 22 (+67.30) | 0 (+0.00) | 1 (+0.00) | 25 (+8.19) |
| all | strength | 4 (+10.08) | 2 (-5.99) | 18 (+0.55) | 24 (+0.72) |
| all | two_minus_intact | 19 (+59.90) | 0 (+0.00) | 1 (+0.00) | 28 (+8.49) |
| all | three_minus_intact | 21 (+66.93) | 0 (+0.00) | 1 (-0.43) | 26 (+7.24) |
| all | ei_minus_intact | 11 (+36.93) | 1 (-1.58) | 0 (+0.00) | 36 (+10.55) |
| all | medoids_minus_intact | 38 (+117.10) | 0 (+0.00) | 1 (+0.00) | 9 (+8.55) |

Severe regret strictly exceeds 100 meV/atom. Cells give weighted counts and contributions to the full paired mean. Factorial averages use half-weight physical comparisons. The interaction uses the signed contributions of both distance comparisons, so its component counts total twice its panel denominator.

## Observation boundary and scope

One block used 2,304 starting and 5,376 adaptive logical payments. Deduplication required 7600 unique payments. The 144 historical paths account separately for 5,760 payments. Every trajectory reached 40 distinct recipes. The same 562 public relaxations supplied all observations, with zero new calculations and zero physical assays.

All 281 compositions remained eligible. Each payment covers both parent relaxations and returns −1000 times the lower signed formation energy. Readability requires unequal energies and one recognized FCC-like and one recognized BCC-like relaxed structure. The archive contains 170 readable and 111 unreadable recipes. Only the assigned twelve-bit mask is released after payment 12. Later payments return scalar rewards alone. Enabled starts use their nominal VEC branch and the archived censored two-surface model.

Proposal diagnostics use identical intact paid histories. Five disagreements are required, with at least four flags moved and at least 20% prefix coverage for each mask against intact. Direct comparisons require five disagreements and a nested increment moves two flags. The early window covers choices 13–20 and the final window covers choices 13–40. Independent material transfer remains untested.

[Public calculation release](https://doi.org/10.5281/zenodo.10854500) · [E141 archive](https://github.com/jonmui28/P5/blob/64ed6d2c569f53a00a78a2fc1981a63677296b59/artifacts/p5-experiment-0141-p5-censored-phase-ei.zip) · [E196 report](https://github.com/jonmui28/P5/blob/main/experiments/0196-p5-li64-initial-readability-retention.md) · [Source](../studies/p5-li64-matched-readability-exchanges/source_receipt.json) · [Preflight](../studies/p5-li64-matched-readability-exchanges/preflight.json) · [Audit](../studies/p5-li64-matched-readability-exchanges/independent_audit.json) · [Review](../studies/p5-li64-matched-readability-exchanges/POST_RUN_REVIEW.md) · [Summary](../studies/p5-li64-matched-readability-exchanges/summary.json) · [Curves](../studies/p5-li64-matched-readability-exchanges/regret_curves.csv) · [Contrasts](../studies/p5-li64-matched-readability-exchanges/paired_contrasts.csv) · [Attainment](../studies/p5-li64-matched-readability-exchanges/attainment.csv) · [Severe misses](../studies/p5-li64-matched-readability-exchanges/severe_misses.csv) · [Assignments](../studies/p5-li64-matched-readability-exchanges/assignments.csv) · [Proposal activity](../studies/p5-li64-matched-readability-exchanges/proposal_activity.csv) · [Fallback contributions](../studies/p5-li64-matched-readability-exchanges/fallback_contributions.csv)
