# Experiment 199: Can nominal atomic-size mismatch replace initial Li64 readability?

- Experiment number: **199**
- Experiment key: `study:p5-li64-chemistry-controlled-readability`
- Status: `science_complete`
- [Original report](../studies/p5-li64-chemistry-controlled-readability/FINDINGS.md)
- Original report SHA-256: `bd1d74b13311be59c0b002b759131f6b85906fbafb6cfc104c19461381b1f0e0`


E199 audited 144 new and 192 archived Li64 trajectories across 48 matched panels. At count 40, fully nominal minus intact regret was +78.16 [+46.02, +107.91] meV/atom and measured quota minus intact was +64.78 [+37.83, +92.50]. Incremental readability support was supported. Chemistry-constrained placement was insufficient activity with 32 adequate panels. Early incremental support was joint margin excluded. Inference covers variation in starting panels on this fixed archive.

One block used 1,728 initial and 4,032 adaptive payments. Four reconstructed references contributed 7,680 archived payments. All 336 trajectories reached 40 distinct compositions. The 562 source relaxations were reused throughout.

## Confirmed regret and comparator headroom

| Arm | Mean 13–20 | Mean 40 | Exact hits at 40 | Starting hits within 20 | Unreached by 40 | Severe at 40 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| recipe_ei | 138.31 | 49.16 | 22 | 1 | 20 | 11 |
| initial_only | 137.58 | 3.26 | 38 | 1 | 1 | 1 |
| exchanged_initial_only | 142.31 | 129.66 | 2 | 1 | 45 | 37 |
| fixed_residual | 141.34 | 134.13 | 1 | 1 | 44 | 40 |
| fully_nominal | 141.00 | 81.42 | 14 | 1 | 32 | 21 |
| measured_quota | 140.54 | 68.04 | 17 | 1 | 27 | 17 |
| constrained_exchange | 133.35 | 33.97 | 31 | 1 | 12 | 10 |

Regret is the archive maximum reward minus the best confirmed reward. Each comparator mean is its maximum possible gain. Early regret averages counts 13 through 20 within each panel. First attainment uses count 12 for a starting hit and records nonhits as unreached by 40.

## Paired regret differences

| Endpoint | Comparator | Subtracted arm | Mean and adjusted interval | Headroom | Wins / ties / losses | Thresholds inside interval |
| --- | --- | --- | ---: | ---: | ---: | --- |
| early | recipe_ei | initial_only | +0.73 [-5.14, +8.16] | 138.31 | 12 / 16 / 20 | 0 |
| early | fully_nominal | initial_only | +3.42 [-2.58, +11.08] | 141.00 | 13 / 21 / 14 | 0 |
| early | measured_quota | initial_only | +2.96 [-2.77, +10.57] | 140.54 | 11 / 24 / 13 | 0 |
| early | constrained_exchange | initial_only | -4.23 [-17.79, +6.85] | 133.35 | 13 / 17 / 18 | 0 |
| early | exchanged_initial_only | initial_only | +4.73 [-1.75, +13.75] | 142.31 | 14 / 20 / 14 | 0 |
| early | fixed_residual | initial_only | +3.76 [-1.67, +11.41] | 141.34 | 16 / 18 / 14 | 0 |
| early | recipe_ei | fully_nominal | -2.69 [-7.59, +0.11] | 138.31 | 7 / 25 / 16 | 0 |
| early | recipe_ei | measured_quota | -2.24 [-5.64, +0.07] | 138.31 | 5 / 26 / 17 | 0 |
| early | fully_nominal | measured_quota | +0.45 [-1.20, +2.88] | 141.00 | 6 / 39 / 3 | 0 |
| final | recipe_ei | initial_only | +45.90 [+17.55, +76.50] | 49.16 | 24 / 22 / 2 | 20 |
| final | fully_nominal | initial_only | +78.16 [+46.02, +107.91] | 81.42 | 33 / 12 / 3 | none |
| final | measured_quota | initial_only | +64.78 [+37.83, +92.50] | 68.04 | 27 / 21 / 0 | none |
| final | constrained_exchange | initial_only | +30.70 [+4.09, +61.29] | 33.97 | 15 / 28 / 5 | 20 |
| final | exchanged_initial_only | initial_only | +126.40 [+100.58, +147.45] | 129.66 | 45 / 2 / 1 | none |
| final | fixed_residual | initial_only | +130.87 [+105.72, +149.63] | 134.13 | 46 / 2 / 0 | none |
| final | recipe_ei | fully_nominal | -32.26 [-67.08, +2.34] | 49.16 | 14 / 13 / 21 | 0 |
| final | recipe_ei | measured_quota | -18.88 [-55.46, +19.76] | 49.16 | 15 / 13 / 20 | 0 |
| final | fully_nominal | measured_quota | +13.37 [-9.58, +39.96] | 81.42 | 9 / 31 / 8 | 0, 20 |

Positive differences favor the subtracted arm. Values are in meV/atom. One PCG64 stream seeded 199 drew 30,000 resamples of 48 whole panels with replacement. All arms and both endpoints shared the same indices. Linear percentile bounds at 0.05/36 and 1 − 0.05/36 give nominal simultaneous 95% coverage over the 18 registered estimates.

## Registered assessments

### Counts 13–20

Incremental readability support was joint margin excluded. Placement attribution was insufficient activity. The constrained exchange changed 201 of 384 proposals on intact histories. There were 174 jointly qualifying decisions and 20 adequate panels.

- fully_nominal retention was within margin. Practical substitution was not established. The gain over ordinary EI was -2.69 [-7.59, +0.11].
- measured_quota retention was within margin. Practical substitution was not established. The gain over ordinary EI was -2.24 [-5.64, +0.07].

Fully nominal minus measured-quota regret was +0.45 [-1.20, +2.88]. The direct quota assessment was unresolved. Measured quota minus intact regret was +2.96 [-2.77, +10.57] at identical branch counts.

### Count 40

Incremental readability support was supported. Placement attribution was insufficient activity. The constrained exchange changed 749 of 1344 proposals on intact histories. There were 376 jointly qualifying decisions and 32 adequate panels.

- fully_nominal retention was material loss. Practical substitution was not established. The gain over ordinary EI was -32.26 [-67.08, +2.34].
- measured_quota retention was material loss. Practical substitution was not established. The gain over ordinary EI was -18.88 [-55.46, +19.76].

Fully nominal minus measured-quota regret was +13.37 [-9.58, +39.96]. The direct quota assessment was unresolved. Measured quota minus intact regret was +64.78 [+37.83, +92.50] at identical branch counts.

Incremental support requires mean gains of at least 20 over both ordinary EI and fully nominal placement, with both adjusted lower bounds above zero. Placement additionally requires a positive lower bound against constrained exchange and at least five qualifying decisions in 36 panels. Each qualifying decision changes the proposed ordinal and moves at least four flags covering at least 20% of the paid prefix. An inadequate activity census ends the placement claim for that endpoint.

A radius arm retains performance when its adjusted upper loss bound against intact readability is below 20. A lower loss bound above 20 establishes material loss. Practical substitution additionally requires a mean gain of at least 20 over EI and an adjusted lower bound above zero. Intervals containing a decision threshold remain explicit in the comparison table.

## Terminal severe misses

| Comparator | Subtracted arm | Comparator alone | Subtracted arm alone | Both | Neither |
| --- | --- | ---: | ---: | ---: | ---: |
| recipe_ei | initial_only | 11 (+36.93) | 1 (-1.58) | 0 (+0.00) | 36 (+10.55) |
| fully_nominal | initial_only | 21 (+64.38) | 1 (-3.22) | 0 (+0.00) | 26 (+17.00) |
| measured_quota | initial_only | 16 (+48.70) | 0 (+0.00) | 1 (+0.00) | 31 (+16.08) |
| constrained_exchange | initial_only | 10 (+30.64) | 1 (-3.22) | 0 (+0.00) | 37 (+3.29) |
| exchanged_initial_only | initial_only | 37 (+118.74) | 1 (-1.58) | 0 (+0.00) | 10 (+9.24) |
| fixed_residual | initial_only | 39 (+125.23) | 0 (+0.00) | 1 (+0.00) | 8 (+5.64) |
| recipe_ei | fully_nominal | 3 (+6.78) | 13 (-37.39) | 8 (+0.56) | 24 (-2.21) |
| recipe_ei | measured_quota | 6 (+16.51) | 12 (-33.37) | 5 (+0.56) | 25 (-2.58) |
| fully_nominal | measured_quota | 5 (+16.10) | 1 (-3.22) | 16 (-0.43) | 26 (+0.93) |

Each cell gives the panel count and its contribution to the paired mean. Severe regret strictly exceeds 100 meV/atom. Contributions use all 48 panels as the denominator. The accompanying records identify individual panels and give every leave-one-panel-out mean.

## Scope and records

The fully nominal rule enables six starts with the lowest Cordero radius coefficient of variation within fixed VEC branch quotas. The measured-quota rule uses the same ranking with the two paid readable counts. Quota changes can affect allocation, total enabled starts and blend weight together. The chemistry exchange swaps opposite starting flags within a branch when at least 16 atoms are shared. The matching maximizes pair count, then total shared atoms, then uses ascending ordinal pairs for ties. The capacity census was 8, 16, 18 and 6 panels with one through four pairs. All 48 panels enter every regret estimate.

Each payment reveals the better signed formation-energy reward from the two parent calculations. Only the permitted initial information reaches each policy. Adaptive payments reveal scalar rewards alone. Counterfactual proposals use intact paid prefixes without obtaining their outcomes. The realized exchange arm follows its own history. Independent material transfer remains open.

[Public Li and Hattrick-Simpers data](https://doi.org/10.5281/zenodo.10854500) · [E141 archive](https://github.com/jonmui28/P5/blob/64ed6d2c569f53a00a78a2fc1981a63677296b59/artifacts/p5-experiment-0141-p5-censored-phase-ei.zip) · [E196 report](https://github.com/jonmui28/P5/blob/main/experiments/0196-p5-li64-initial-readability-retention.md) · [Source](../studies/p5-li64-chemistry-controlled-readability/source_receipt.json) · [Preflight](../studies/p5-li64-chemistry-controlled-readability/preflight.json) · [Audit](../studies/p5-li64-chemistry-controlled-readability/independent_audit.json) · [Review](../studies/p5-li64-chemistry-controlled-readability/POST_RUN_REVIEW.md) · [Summary](../studies/p5-li64-chemistry-controlled-readability/summary.json) · [Curves](../studies/p5-li64-chemistry-controlled-readability/regret_curves.csv) · [Contrasts](../studies/p5-li64-chemistry-controlled-readability/paired_contrasts.csv) · [Leave-one-out estimates](../studies/p5-li64-chemistry-controlled-readability/leave_one_out.csv) · [Attainment](../studies/p5-li64-chemistry-controlled-readability/attainment.csv) · [Severe misses](../studies/p5-li64-chemistry-controlled-readability/severe_misses.csv) · [Activity](../studies/p5-li64-chemistry-controlled-readability/exchange_activity.csv) · [Initial masks](../studies/p5-li64-chemistry-controlled-readability/initial_masks.csv)
