# Experiment 112: Does a second acquired-XRD component improve early Bayesian optimization?

- Experiment number: **112**
- Experiment key: `study:p5-pca-component-dimension-corrected-replay`
- Status: `science_complete`
- [Original report](../studies/p5-pca-component-dimension-corrected-replay/FINDINGS.md)
- Original report SHA-256: `c74e69668dd251865830f7644d43bfa00ba5503c60107dea0b066bf6b5631d04`

Experiment 112 compared PCA1 and PCA1+PC2 on the two fixed Cr–Mn–O pools and 16 matched synthetic worlds. Across measurements 7–20, intact PC2 gained -0.0010 [-0.0091, +0.0079] eV on measured data. The measured pairing-specific criterion was unmet. In the synthetic second-direction regime, learned PC2 gained -0.006 [-0.020, +0.006] target SD, and the known-score model gained +0.006 [-0.012, +0.025] target SD. The synthetic result did not meet the full registered criterion.

Locust job 191988 completed 528 measured replay paths and 624 synthetic
paths. Every policy had six initial observations and a total cap of 40.
[Registered design](../studies/p5-pca-component-dimension-corrected-replay/DESIGN.md) · [Data provenance](../studies/p5-pca-component-dimension-corrected-replay/DATA_PROVENANCE.md)

![Measured and synthetic confirmed regret through measurement 40](../studies/p5-pca-component-dimension-corrected-replay/e112_results.png)

## Measured Cr–Mn–O replays

Positive dimension gain means that PCA1+PC2 reduced confirmed regret relative
to PCA1. The pairing-adjusted gain subtracts the average dimension gain on
four matched within-wafer donor maps. Intervals are paired pointwise 95%
intervals across starts within each fixed pool. The equal-pool comparison
did not meet the registered practical margin.

| Pool | Counts | Intact dimension gain (eV) | Pairing-adjusted gain (eV) | Two scores over composition (eV) | Two scores over maps (eV) |
|---|---:|---:|---:|---:|---:|
| A | 7–20 | -0.0012 [-0.0170, +0.0164] | +0.0042 [-0.0099, +0.0207] | -0.0065 [-0.0246, +0.0128] | +0.0015 [-0.0113, +0.0169] |
| A | 40 | +0.0017 [-0.0013, +0.0057] | -0.0005 [-0.0074, +0.0052] | +0.0002 [-0.0040, +0.0047] | -0.0006 [-0.0056, +0.0043] |
| B | 7–20 | -0.0008 [-0.0041, +0.0017] | -0.0019 [-0.0072, +0.0024] | -0.0011 [-0.0073, +0.0058] | +0.0031 [-0.0018, +0.0094] |
| B | 40 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0008 [+0.0000, +0.0024] | +0.0004 [+0.0000, +0.0011] |
| Equal-pool mean | 7–20 | -0.0010 [-0.0091, +0.0079] | +0.0011 [-0.0063, +0.0098] | -0.0038 [-0.0134, +0.0063] | +0.0023 [-0.0046, +0.0106] |
| Equal-pool mean | 40 | +0.0009 [-0.0007, +0.0028] | -0.0003 [-0.0037, +0.0026] | +0.0005 [-0.0017, +0.0029] | -0.0001 [-0.0026, +0.0024] |

The timing columns list composition, PCA1 and PCA1+PC2 in that order.
A miss by 40 contributes a restricted count of 41.

| Pool | Target | Restricted mean counts | Hits at 40 out of 24 |
|---|---|---:|---:|
| A | Exact optimum | 38.46 / 39.54 / 37.92 | 3 / 2 / 3 |
| A | Within 0.05 eV | 22.79 / 23.42 / 22.96 | 23 / 23 / 23 |
| B | Exact optimum | 25.12 / 23.75 / 24.75 | 23 / 24 / 24 |
| B | Within 0.05 eV | 10.08 / 10.71 / 11.04 | 24 / 24 / 24 |

## Synthetic mechanism benchmark

The three regimes share targets, initial sites and candidate geometry within
each world. Intervals resample whole worlds. The second-direction early
intact gain minus the dominant and absent regime gains was +0.013 [-0.012, +0.043]
and -0.002 [-0.021, +0.016] target SD, respectively. The known-score check for a
second-direction early gain was unresolved at the registered threshold. Known scores become available
only after site commitment.

| Planted signal | Counts | Intact dimension gain (target SD) | Pairing-adjusted gain (target SD) | Known-score dimension gain (target SD) |
|---|---:|---:|---:|---:|
| Dominant | 7–20 | -0.019 [-0.046, +0.001] | -0.018 [-0.040, -0.002] | +0.004 [-0.021, +0.031] |
| Dominant | 40 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| Second | 7–20 | -0.006 [-0.020, +0.006] | -0.007 [-0.020, +0.003] | +0.006 [-0.012, +0.025] |
| Second | 40 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| Absent | 7–20 | -0.004 [-0.019, +0.012] | -0.007 [-0.020, +0.004] | +0.006 [-0.006, +0.019] |
| Absent | 40 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |

The measured analysis characterizes two reused HTEM pools. The synthetic
analysis characterizes the registered generator and optimizer.
[Full outcomes](../studies/p5-pca-component-dimension-corrected-replay/result/evidence/summary.json) · [Recovery and stability diagnostics](../studies/p5-pca-component-dimension-corrected-replay/result/evidence/diagnostics.json) · [Post-run review](../studies/p5-pca-component-dimension-corrected-replay/POST_RUN_REVIEW.md)
