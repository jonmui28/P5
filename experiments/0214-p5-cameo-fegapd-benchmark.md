# Experiment 214: Does the released CAMEO controller reproduce the authors’ Fe–Ga–Pd optimization benchmark?

- Experiment number: **214**
- Experiment key: `study:p5-cameo-fegapd-benchmark`
- Status: `science_complete`
- [Original report](../studies/p5-cameo-fegapd-benchmark/FINDINGS.md)
- Original report SHA-256: `bc54b58449ca7221f242040980be54087c98359b2e6aea51d84d0033f4ea09aa`


Experiment 214 checked the public Fe–Ga–Pd benchmark on 100 matched one-measurement starts. The comparison showed recovery of the early lag, with the later lead unresolved. In the paired CAMEO-minus-GP-UCB contrast, mean percent deviation differed by +8.04 [+2.09, +13.98] percentage points at measurement 5 and by -0.55 [-1.37, +0.26] over measurements 15–20. The original-code fixture matched with and without the AFLOW graph prior.

## Verification setup

The public author archive contains the 278 Fe–Ga–Pd compositions, their XRD, their target, and the AFLOW-derived phase labels. We used the pinned author controller with the previously documented correction to Eq. 9, one uniform initial site, an identical recipe start per arm, and 25 total counted measurements. The paper describes a prior edge shift of 0.5 and the public demo leaves the shift disabled by default. We tested both settings. GP-UCB used the same nominal ternary coordinates, MATLAB’s default GP, and the paper’s full-library UCB schedule. EI used the same global GP with expected improvement. Uniform random also matches a control in the paper. [Original paper](https://doi.org/10.1038/s41467-020-19597-w) · [Supplementary Figure 1a](https://pmc-oa-opendata.s3.amazonaws.com/PMC7686338.1/41467_2020_19597_MOESM1_ESM.pdf) · [Reviewed protocol](../studies/p5-cameo-fegapd-benchmark/DESIGN.md) · [E212 controller](../studies/p5-cameo-archive-replay/DIRECT-CAMEO.md)

The standalone author reference and the paid-only controller selected the same 25 recipes on the fixed fixture under both settings. We observed 88 native edges weighted 0.5 and 690 weighted 1.5 after the prior was enabled. With the prior disabled the same edges had unit weight. The target was the authors’ smoothed magnetization. Its archive optimum was 10.91412.

## Published benchmark and replay

Values are mean percent deviation from the optimum, using the paper’s Eq. 18. Lower is better. The Fig. S1a values are read from the solid vector trace with log-axis calibration. That inset clips below 0.1%. The paper did not release its seed list, GP-UCB control source, or numerical trajectories. Iteration labels are aligned to counted measurements for comparison, with the initial-count convention in the inset left implicit.

| Count | Fig. S1a CAMEO | Fig. S1a UCB | Fig. S1a random | Replay CAMEO + AFLOW | Replay CAMEO without prior | Replay UCB | Replay EI | Replay random |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | ≈24.82 | ≈16.01 | ≈20.85 | 31.26 | 36.49 | 23.22 | 29.78 | 25.35 |
| 10 | ≈3.90 | ≈3.72 | ≈11.88 | 9.38 | 13.01 | 6.78 | 14.26 | 14.58 |
| 15 | ≈0.84 | ≈1.17 | ≈7.72 | 0.79 | 0.72 | 1.91 | 5.70 | 9.82 |
| 20 | <0.10, clipped | ≈0.17 | ≈5.51 | 0.33 | 0.26 | 0.58 | 2.02 | 7.72 |
| 25 | <0.10, clipped | <0.10, clipped | ≈4.92 | 0.11 | 0.09 | 0.20 | 0.44 | 5.41 |

![Published and replayed Fe–Ga–Pd optimization curves](../studies/p5-cameo-fegapd-benchmark/regret.png)

Mean replay deviation for CAMEO with the AFLOW prior stayed below GP-UCB from count 11 through 25. The mean curves crossed the 1% line at counts 14 and 17, respectively. In the published inset, the corresponding crossings were approximately 15 and 16. These are crossings of the mean curves. The separate table below reports how many individual runs met the 1% threshold by count 20.

The early and later contrasts use paired 97.5% intervals for familywise 95% coverage. Positive differences favor GP-UCB. The paired complete-case result was **recovery of the early lag, with the later lead unresolved**, with 100 pairs at measurement 5 and 100 pairs through the end of the later window. Native stops across all arms totaled 0. Each reported trajectory preserves its actual measurements. [Audited measurements and interval values](../studies/p5-cameo-fegapd-benchmark/summary.json)

| Policy | Within 1% by 20 | Exact optimum by 20 | Reached 25 measurements |
| --- | ---: | ---: | ---: |
| CAMEO + AFLOW prior | 96/100 | 75/100 | 100/100 |
| CAMEO without prior | 98/100 | 71/100 | 100/100 |
| GP-UCB | 94/100 | 88/100 | 100/100 |
| GP-EI | 83/100 | 71/100 | 100/100 |
| Uniform random | 25/100 | 8/100 | 100/100 |

## Implications for P5

The code fixture tests whether we are running CAMEO correctly. The Fe–Ga–Pd result tests whether it recovers the reported behavior on the dataset the authors used for tuning. The transfer tests on other datasets answer whether it improves optimization under their own observation conditions. Fe–Ga–Pd used an AFLOW phase prior and a smoothed magnetization target. E213 used the released controller without a whole-library prior. The live Ge–Sb–Te campaign used an optical prior whose underlying input was absent from the public package. [E213 held-out comparisons](0213-p5-direct-cameo-comparison.md) · [Reproduction](../studies/p5-cameo-fegapd-benchmark/REPRODUCE.md)
