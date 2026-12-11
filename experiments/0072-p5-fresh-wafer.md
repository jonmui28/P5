# Experiment 72: Can initial measurements identify when acquired XRD improves optical-gap optimization?

- Experiment number: **72**
- Experiment key: `study:p5-fresh-wafer`
- Status: `science_complete`
- [Original report](../studies/p5-fresh-wafer/FINDINGS.md)
- Original report SHA-256: `c6ca9c78e5f3d98d0236f446ec5bb1da6b4ea13f8d8440a6e81a9041dd0cedf7`

Experiment 72 completed 744 matched optimization episodes across 31 fresh HTEM Co–Ni–Zn–O depositions. On the designated starts, 2 wafers met the initial XRD information and headroom condition and 29 did not. Intact-minus-composition regret averaged -0.1075 eV and intact-minus-shuffle regret averaged -0.1075 eV in the condition-positive category. One condition-positive wafer accounts for the mean difference against composition. The difference in intact-minus-composition regret between condition categories was -0.0680 eV (positive category minus negative category). The category counts limited the analysis to descriptive comparisons. The study covers one HTEM chemistry and provider lineage.

[Independent evidence audit](../studies/p5-fresh-wafer/independent_audit.json) · [Prespecified design](../studies/p5-fresh-wafer/DESIGN.md)

The objective was the recorded direct optical gap. Each replay used six initial acquisitions and a total of twenty property measurements. The three policies were composition-only expected improvement, intact acquired XRD, and the same XRD-assisted model with spectra reassigned locally in composition. The initial diagnostics used only the designated six acquisitions and public candidate compositions.

![Initial diagnostics, paired outcomes, and full regret curves](../studies/p5-fresh-wafer/e72_results.png)

## Registered comparisons

| Comparison | Mean difference (eV) | Simultaneous interval (eV) | Upper-limit criterion (eV) | Result |
|---|---:|---|---:|---|
| Positive wafers, intact minus composition | -0.1075 | — | < -0.05 | Descriptive |
| Positive wafers, intact minus local shuffle | -0.1075 | — | < +0.00 | Descriptive |
| Composition contrast, positive minus negative | -0.0680 | — | < +0.00 | Descriptive |

Negative contrasts favor intact XRD or a larger benefit in the condition-positive wafers.

## Designated start by wafer

| HTEM wafer | Added log predictive density (nats) | Predicted headroom (eV) | Condition | Intact − composition (eV) | Intact − shuffle (eV) |
|---:|---:|---:|---|---:|---:|
| 6651 | -1.45706 | 0.0169 | negative | +0.0000 | +0.0000 |
| 6662 | -0.42089 | 0.0014 | negative | +0.0000 | +0.0000 |
| 6710 | -0.09754 | 0.0207 | negative | +0.0000 | +0.0000 |
| 6719 | -0.75686 | 0.0487 | negative | +0.0000 | +0.0000 |
| 6861 | +0.00000 | 0.0224 | negative | +0.0000 | +0.0000 |
| 6876 | -0.29469 | 0.0265 | negative | +0.0000 | +0.0000 |
| 6908 | +0.14967 | 0.0260 | negative | +0.0000 | +0.0000 |
| 6923 | -0.00466 | 0.2152 | negative | +0.0000 | +0.0000 |
| 6931 | -0.02469 | 0.0010 | negative | +0.0000 | +0.0000 |
| 6940 | +0.10208 | 0.0275 | negative | +0.0000 | +0.0000 |
| 6943 | -0.45143 | 0.0006 | negative | +0.0000 | +0.0960 |
| 7097 | +0.00000 | 0.0125 | negative | +0.0000 | -0.0890 |
| 7113 | +0.00000 | 0.0200 | negative | +0.0000 | +0.0000 |
| 7123 | +0.01446 | 0.0081 | negative | +0.0000 | +0.0000 |
| 7150 | +0.01798 | 0.0282 | negative | -1.3320 | -1.3320 |
| 7167 | +0.01624 | 0.0195 | negative | +0.1090 | +0.0000 |
| 7182 | -0.13809 | 0.1463 | negative | +0.0380 | +0.0380 |
| 7188 | +0.00881 | 0.0131 | negative | +0.0000 | +0.0000 |
| 7291 | -0.60585 | 0.0043 | negative | +0.0400 | +0.0400 |
| 7360 | +0.29094 | 0.0047 | negative | +0.0000 | +0.0000 |
| 7392 | -0.37903 | 0.0359 | negative | +0.0000 | -0.2240 |
| 7421 | -0.72517 | 0.1429 | negative | +0.0000 | +0.0000 |
| 7523 | -0.35430 | 0.0005 | negative | +0.0000 | +0.0000 |
| 7536 | -5.35529 | 0.3315 | negative | +0.0000 | -0.0330 |
| 7540 | -0.63125 | 0.0036 | negative | +0.0000 | +0.0000 |
| 7541 | +0.39971 | 0.2415 | positive | +0.0000 | +0.0000 |
| 7542 | +0.06559 | 0.2016 | positive | -0.2150 | -0.2150 |
| 7561 | -0.01887 | 0.0015 | negative | +0.0000 | +0.0000 |
| 7564 | +0.39538 | 0.0207 | negative | +0.0000 | +0.0000 |
| 7579 | -0.22243 | 0.1560 | negative | +0.0000 | +0.0000 |
| 7580 | -0.03532 | 0.0856 | negative | +0.0000 | +0.0000 |

## Scope

The evidence includes 744 full-budget policy episodes and all eight matched starts per eligible deposition. The condition test designates one start per wafer. The seven other starts share specimens and describe within-wafer stability.

The predictive-information diagnostic is a noisy estimate from six paired observations. The headroom diagnostic estimates opportunity across the full candidate pool under the composition model. The terminal outcome depends on what the policy can find within the remaining fourteen measurements. The planned bootstrap treats depositions as exchangeable within condition categories. The shared HTEM source, chemistry and deposition campaigns limit transfer and can confound differences by condition.

## Initial condition coverage

10 of 31 wafers had a positive initial XRD predictive score, and 8 had a headroom estimate above 0.05 eV. 2 wafers met both criteria.

The largest designated-start reduction against composition came from wafer 7150 (-1.3320 eV), which fell outside the condition. Its initial headroom estimate was 0.0282 eV.

## Terminal regret and optima

| Start cohort | Policy | Mean terminal regret (eV) | Recorded optima reached |
|---|---|---:|---:|
| Designated starts, all wafers | Composition | 0.2579 | 14/31 |
| Designated starts, all wafers | Intact XRD | 0.2141 | 14/31 |
| Designated starts, all wafers | Locally shuffled XRD | 0.2695 | 11/31 |
| Designated starts, condition positive | Composition | 0.1125 | 1/2 |
| Designated starts, condition positive | Intact XRD | 0.0050 | 1/2 |
| Designated starts, condition positive | Locally shuffled XRD | 0.1125 | 1/2 |
| Designated starts, condition negative | Composition | 0.2680 | 13/29 |
| Designated starts, condition negative | Intact XRD | 0.2285 | 13/29 |
| Designated starts, condition negative | Locally shuffled XRD | 0.2803 | 10/29 |
| All eight starts | Composition | 0.2204 | 125/248 |
| All eight starts | Intact XRD | 0.2173 | 120/248 |
| All eight starts | Locally shuffled XRD | 0.2216 | 124/248 |

## Campaign and repeat-start checks

| Deposition year | Condition category | Wafers | Mean intact − composition (eV) | Mean intact − shuffle (eV) |
|---|---|---:|---:|---:|
| 2010 | Negative | 16 | -0.0832 | -0.0853 |
| 2010 | Positive | 2 | -0.1075 | -0.1075 |
| 2012 | Negative | 13 | +0.0144 | -0.0107 |

Many 2010 wafers were deposited at 400–700 °C. The 2012 records report 25 °C where temperature is listed. Calendar cohorts are useful context for shared preparation conditions.

| Start cohort | Control | Intact better | Terminal ties | Intact worse |
|---|---|---:|---:|---:|
| Designated starts | Composition | 2 | 26 | 3 |
| Designated starts | Locally shuffled XRD | 5 | 23 | 3 |
| Seven other starts per wafer | Composition | 13 | 183 | 21 |
| Seven other starts per wafer | Locally shuffled XRD | 8 | 195 | 14 |

The HTEM intake retained 31 of 32 candidate wafers, with 44 paired sites on each wafer. One wafer had a missing optical-gap record. See the [source-only checks](../studies/p5-fresh-wafer/source_only_QA.json).
