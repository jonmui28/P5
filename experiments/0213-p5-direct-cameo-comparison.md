# Experiment 213: Does the published CAMEO controller beat EI or GP-UCB on archived ternary datasets?

- Experiment number: **213**
- Experiment key: `study:p5-direct-cameo-comparison`
- Status: `science_complete`
- [Original report](../studies/p5-direct-cameo-comparison/FINDINGS.md)
- Original report SHA-256: `f2ab90f498069e2eacebe17beb4d26fad906e2d07003acdfefce168c21085bda`


Experiment 213 ran the verified public CAMEO controller on 64 matched panels from Synthetic D and the Fe–Co–Ni semisynthetic archive, with one or twelve shared starting recipes. All 288 paired and archived trajectories were audited through 40 observations. CAMEO had lower mean regret on Synthetic D over evaluations 13–20, with simultaneous intervals that included zero against both fitted-GP controls. GP-EI and reconstructed paper GP-UCB had lower mean early and terminal regret in the Fe–Co–Ni family under both starting protocols. CAMEO had lower mean terminal regret than uniform random in all four groups. Neither family established a CAMEO advantage over both fitted-GP controls at evaluation 40.

- **Synthetic D.** With 12 shared starting recipes, CAMEO’s mean early regret was 0.32821 versus 0.38005 for GP-EI and 0.41474 for GP-UCB. The paired gains of 0.05184 and 0.08653 had adjusted intervals of [−0.02472, +0.16118] and [−0.02759, +0.19228]. Both controls had lower mean regret at 40. CAMEO had lower early and terminal mean regret than the archived E205 EI policy, a secondary comparator with a different GP. With one shared starting recipe, all three fitted-GP policies found the optimum in seven of eight worlds. None of the primary paired Synthetic D intervals excluded zero, and those intervals also allow practical gains and losses.
- **Fe–Co–Ni semisynthetic.** Both composition GP controls had lower early and terminal mean regret in both initialization settings. With 12 starting points, GP-UCB found the exact optimum in all 18 panels, GP-EI found it in 17 and CAMEO in 13. In the leading-signal condition with one starting point, all three methods reached the optimum in all three worlds by 40. GP-EI and GP-UCB still had lower mean early regret. The combined Fe–Co–Ni results use three seed clusters and support a descriptive comparison.
- **Timing.** CAMEO typically spent more of the one-start budgets on phase mapping. On Synthetic D its mean regret was initially higher than the fitted-GP controls with one shared starting measurement and became lower over the evaluation 13–20 window. The full curves show both effects. No result isolates the impact of phase mapping, the property model or the boundary preference.

## Benchmark

The replay used the verified MATLAB author loop with the paper’s Eq. 9 correction, unscaled archived target values, its original geometry routines, and the public demo’s effective no-prior setting. The GP-EI and reconstructed paper GP-UCB arms share MATLAB’s default composition Gaussian process and differ in acquisition. Uniform random was a second paper control. The additional E205 composition EI retained its original weighted acquisition with two fixed Matérn length scales on the matching 12-start Synthetic D panels. CAMEO received an archived spectrum only after the recipe was selected. All arms in a panel received the same starting properties and counted those samples toward 40. The one-measurement setting used one uniformly chosen shared recipe. The 12-measurement setting treated the starting recipes as an unordered batch. [CAMEO paper](https://doi.org/10.1038/s41467-020-19597-w) · [Verified controller](../studies/p5-cameo-archive-replay/DIRECT-CAMEO.md) · [Frozen design](../studies/p5-direct-cameo-comparison/DESIGN.md)

Synthetic D contains eight 177-recipe worlds. The Fe–Co–Ni semisynthetic family uses an already published 307-recipe held-out roster from E56, in two conditions paired within each of three seeds. The author graph connected all sites in each domain. The two families offer different simulated tasks. Neither provides a new experimental campaign. [E205 archive](../artifacts/p5-experiment-0205-p5-nmf-vs-pca-xrd.zip) · [E56 archive](../artifacts/p5-experimental-style-synthetic-v1.zip)

![Confirmed regret by dataset family and initialization](../studies/p5-direct-cameo-comparison/regret.png)

## Confirmed regret and completion

Regret is the gap to the best archived property as a fraction of that library’s target range. Lower is better. Early regret averages measurements 13–20. The 40 column also reports the delivered incumbent when a policy stopped early.

| Dataset | Initial recipes | Policy | Early | At 40 | Optima found | Paths completed |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| Synthetic D | 12 | Published CAMEO | 0.32821 | 0.02686 | 28/32 | 32/32 |
| Synthetic D | 12 | GP-EI | 0.38005 | 0.01453 | 31/32 | 32/32 |
| Synthetic D | 12 | GP-UCB | 0.41474 | 0.02198 | 29/32 | 32/32 |
| Synthetic D | 12 | Uniform random | 0.46952 | 0.22629 | 6/32 | 32/32 |
| Synthetic D | 12 | E205 composition EI | 0.39187 | 0.05940 | 25/32 | 32/32 |
| Synthetic D | 1 | Published CAMEO | 0.11148 | 0.02001 | 7/8 | 8/8 |
| Synthetic D | 1 | GP-EI | 0.11942 | 0.03074 | 7/8 | 8/8 |
| Synthetic D | 1 | GP-UCB | 0.16551 | 0.01707 | 7/8 | 8/8 |
| Synthetic D | 1 | Uniform random | 0.33431 | 0.26820 | 0/8 | 8/8 |
| Fe–Co–Ni semisynthetic | 12 | Published CAMEO | 0.18918 | 0.01570 | 13/18 | 18/18 |
| Fe–Co–Ni semisynthetic | 12 | GP-EI | 0.05989 | 0.00083 | 17/18 | 18/18 |
| Fe–Co–Ni semisynthetic | 12 | GP-UCB | 0.07498 | 0.00000 | 18/18 | 18/18 |
| Fe–Co–Ni semisynthetic | 12 | Uniform random | 0.18040 | 0.14120 | 1/18 | 18/18 |
| Fe–Co–Ni semisynthetic | 1 | Published CAMEO | 0.21622 | 0.02015 | 5/6 | 6/6 |
| Fe–Co–Ni semisynthetic | 1 | GP-EI | 0.05016 | 0.00250 | 5/6 | 6/6 |
| Fe–Co–Ni semisynthetic | 1 | GP-UCB | 0.06114 | 0.00250 | 5/6 | 6/6 |
| Fe–Co–Ni semisynthetic | 1 | Uniform random | 0.18645 | 0.13436 | 0/6 | 6/6 |

Every new and archived arm completed its counted budget.

Among completed CAMEO paths, Synthetic D at 12 initial had a median 5.5 phase queries, Synthetic D at 1 initial had a median 11 phase queries, Fe–Co–Ni semisynthetic at 12 initial had a median 7 phase queries, Fe–Co–Ni semisynthetic at 1 initial had a median 14 phase queries.

## Paired comparisons

Positive differences favor CAMEO. Synthetic D intervals resample whole worlds and adjust across eight primary contrasts. The Fe–Co–Ni results are descriptive because they come from three paired seed clusters. The E205 EI comparator is secondary and only available on the 12-start Synthetic D panels.

| Dataset | Initial recipes | Control | Measurements | Control minus CAMEO | Wins/Ties/Losses |
| --- | ---: | --- | --- | ---: | ---: |
| Synthetic D | 12 | GP-EI | 13–20 mean | +0.05184 [-0.02472, +0.16118] | 18/1/13 |
| Synthetic D | 12 | GP-EI | 40 | -0.01233 [-0.07701, +0.05468] | 1/27/4 |
| Synthetic D | 12 | GP-UCB | 13–20 mean | +0.08653 [-0.02759, +0.19228] | 16/2/14 |
| Synthetic D | 12 | GP-UCB | 40 | -0.00488 [-0.07541, +0.06912] | 3/25/4 |
| Synthetic D | 12 | E205 composition EI | 13–20 mean | +0.06365 | 17/3/12 |
| Synthetic D | 12 | E205 composition EI | 40 | +0.03253 | 6/23/3 |
| Synthetic D | 1 | GP-EI | 13–20 mean | +0.00794 [-0.15572, +0.25858] | 2/2/4 |
| Synthetic D | 1 | GP-EI | 40 | +0.01072 [-0.08006, +0.12294] | 1/6/1 |
| Synthetic D | 1 | GP-UCB | 13–20 mean | +0.05403 [-0.18050, +0.30845] | 3/1/4 |
| Synthetic D | 1 | GP-UCB | 40 | -0.00295 [-0.08006, +0.06827] | 1/6/1 |
| Fe–Co–Ni semisynthetic | 12 | GP-EI | 13–20 mean | -0.12928 | 2/0/16 |
| Fe–Co–Ni semisynthetic | 12 | GP-EI | 40 | -0.01486 | 0/13/5 |
| Fe–Co–Ni semisynthetic | 12 | GP-UCB | 13–20 mean | -0.11420 | 0/2/16 |
| Fe–Co–Ni semisynthetic | 12 | GP-UCB | 40 | -0.01570 | 0/13/5 |
| Fe–Co–Ni semisynthetic | 1 | GP-EI | 13–20 mean | -0.16606 | 1/0/5 |
| Fe–Co–Ni semisynthetic | 1 | GP-EI | 40 | -0.01765 | 1/4/1 |
| Fe–Co–Ni semisynthetic | 1 | GP-UCB | 13–20 mean | -0.15508 | 1/1/4 |
| Fe–Co–Ni semisynthetic | 1 | GP-UCB | 40 | -0.01765 | 1/4/1 |

## Fe–Co–Ni semisynthetic conditions

| Condition | Initial recipes | Policy | Early | At 40 | Optima found | Paths completed |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| Leading signal | 12 | Published CAMEO | 0.18907 | 0.02134 | 7/9 | 9/9 |
| Leading signal | 12 | GP-EI | 0.10402 | 0.00000 | 9/9 | 9/9 |
| Leading signal | 12 | GP-UCB | 0.08051 | 0.00000 | 9/9 | 9/9 |
| Leading signal | 12 | Uniform random | 0.17420 | 0.15208 | 0/9 | 9/9 |
| No direct spectral term | 12 | Published CAMEO | 0.18928 | 0.01005 | 6/9 | 9/9 |
| No direct spectral term | 12 | GP-EI | 0.01577 | 0.00167 | 8/9 | 9/9 |
| No direct spectral term | 12 | GP-UCB | 0.06945 | 0.00000 | 9/9 | 9/9 |
| No direct spectral term | 12 | Uniform random | 0.18661 | 0.13032 | 1/9 | 9/9 |
| Leading signal | 1 | Published CAMEO | 0.17256 | 0.00000 | 3/3 | 3/3 |
| Leading signal | 1 | GP-EI | 0.07201 | 0.00000 | 3/3 | 3/3 |
| Leading signal | 1 | GP-UCB | 0.01928 | 0.00000 | 3/3 | 3/3 |
| Leading signal | 1 | Uniform random | 0.24162 | 0.20642 | 0/3 | 3/3 |
| No direct spectral term | 1 | Published CAMEO | 0.25989 | 0.04030 | 2/3 | 3/3 |
| No direct spectral term | 1 | GP-EI | 0.02832 | 0.00501 | 2/3 | 3/3 |
| No direct spectral term | 1 | GP-UCB | 0.10301 | 0.00501 | 2/3 | 3/3 |
| No direct spectral term | 1 | Uniform random | 0.13128 | 0.06230 | 0/3 | 3/3 |

The experiment audited 64 matched panels and 288 trajectories, including 32 archived E205 controls. The comparison tests the complete CAMEO workflow. It cannot attribute any gain to XRD alone. The Ge–Sb–Te study used an optical phase prior outside these information conditions. [Numerical results](../studies/p5-direct-cameo-comparison/summary.json) · [Paired contrasts](../studies/p5-direct-cameo-comparison/contrasts.csv) · [Path audit](../studies/p5-direct-cameo-comparison/audit.json) · [Plan review](../studies/p5-direct-cameo-comparison/review.json) · [Factory analysis](../studies/p5-direct-cameo-comparison/factory-analysis.json) · [Reproduction](../studies/p5-direct-cameo-comparison/REPRODUCE.md)
