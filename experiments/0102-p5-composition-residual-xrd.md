# Experiment 102: Does composition-residual XRD improve final regret on measured search tasks?

- Experiment number: **102**
- Experiment key: `study:p5-composition-residual-xrd`
- Status: `science_complete`
- [Original report](../studies/p5-composition-residual-xrd/FINDINGS.md)
- Original report SHA-256: `170a571e100ca7e469e345e0b4668ae505593e1e5a9739df40e5c12d6940b1af`

Experiment 102 completed 528 measured replays comparing composition-residual XRD with raw XRD on six archived Zn–Sn–N and Co–Sn–Ta pools. In pool Zn–Sn–N A, composition EI regret was 0.17425 eV. Raw XRD gained -0.08712 eV over composition and -0.01625 eV over its maps. Residuals gained -0.06825 eV over composition and +0.02250 eV over their maps. Intact residuals gained +0.01887 eV over intact raw XRD, with a +0.03875 eV pairing shift and a +0.01987 eV change in mapped regret. In pool Zn–Sn–N B, composition EI regret was 0.44337 eV. Raw XRD gained +0.08788 eV over composition and -0.04937 eV over its maps. Residuals gained +0.03300 eV over composition and -0.03309 eV over their maps. Intact residuals gained -0.05488 eV over intact raw XRD, with a +0.01628 eV pairing shift and a +0.07116 eV change in mapped regret. In pool Zn–Sn–N C, composition EI regret was 0.34987 eV. Raw XRD gained -0.06663 eV over composition and -0.06094 eV over its maps. Residuals gained -0.05200 eV over composition and -0.02397 eV over their maps. Intact residuals gained +0.01463 eV over intact raw XRD, with a +0.03697 eV pairing shift and a +0.02234 eV change in mapped regret. In pool Zn–Sn–N D, composition EI regret was 0.33650 eV. Raw XRD gained +0.00325 eV over composition and -0.00206 eV over its maps. Residuals gained +0.06225 eV over composition and +0.05137 eV over their maps. Intact residuals gained +0.05900 eV over intact raw XRD, with a +0.05344 eV pairing shift and a -0.00556 eV change in mapped regret. In pool Co–Sn–Ta A, composition EI regret was 0.47700 eV. Raw XRD gained -0.32412 eV over composition and +0.10516 eV over its maps. Residuals gained -0.32412 eV over composition and -0.12381 eV over their maps. Intact residuals gained +0.00000 eV over intact raw XRD, with a -0.22897 eV pairing shift and a -0.22897 eV change in mapped regret. In pool Co–Sn–Ta B, composition EI regret was 0.01625 eV. Raw XRD gained +0.01450 eV over composition and -0.00038 eV over its maps. Residuals gained +0.01475 eV over composition and -0.00019 eV over their maps. Intact residuals gained +0.00025 eV over intact raw XRD, with a +0.00019 eV pairing shift and a -0.00006 eV change in mapped regret. The joint practical criterion was met in 1 of 12 task and representation combinations. Residual XRD met the practical and incremental criteria together in 1 of six tasks. In Zn–Sn–N D, the residual advantage over raw survived single-start omissions. Its direct gain over composition fell as low as +0.01086 eV. The preregistered source-only reconstruction score was positive in 26 of 48 starts.

![Raw and residual XRD final-regret contrasts](../studies/p5-composition-residual-xrd/e102_results.png)

Points show paired mean effects. Spans show leave-one-start-out ranges. The dashed line marks the 0.05 eV threshold for available improvement over composition. Composition found the archive optimum in 4/8 in pool Zn–Sn–N A, 0/8 in pool Zn–Sn–N B, 0/8 in pool Zn–Sn–N C, 0/8 in pool Zn–Sn–N D, 0/8 in pool Co–Sn–Ta A, 3/8 in pool Co–Sn–Ta B.

| Policy | Pool Zn–Sn–N A mean final regret (eV) | Pool Zn–Sn–N B mean final regret (eV) | Pool Zn–Sn–N C mean final regret (eV) | Pool Zn–Sn–N D mean final regret (eV) | Pool Co–Sn–Ta A mean final regret (eV) | Pool Co–Sn–Ta B mean final regret (eV) |
|---|---:|---:|---:|---:|---:|---:|
| Composition EI | 0.17425 | 0.44337 | 0.34987 | 0.33650 | 0.47700 | 0.01625 |
| Intact raw XRD | 0.26137 | 0.35550 | 0.41650 | 0.33325 | 0.80113 | 0.00175 |
| Intact residuals | 0.24250 | 0.41037 | 0.40187 | 0.27425 | 0.80113 | 0.00150 |
| Raw map 1 | 0.26300 | 0.28400 | 0.39337 | 0.32675 | 1.06050 | 0.00150 |
| Raw map 2 | 0.24250 | 0.46100 | 0.35887 | 0.32225 | 1.03713 | 0.00100 |
| Raw map 3 | 0.19100 | 0.19525 | 0.27737 | 0.34250 | 0.51488 | 0.00150 |
| Raw map 4 | 0.28400 | 0.28425 | 0.39262 | 0.33325 | 1.01263 | 0.00150 |
| Residual map 1 | 0.25237 | 0.39475 | 0.36350 | 0.32675 | 0.49750 | 0.00075 |
| Residual map 2 | 0.25925 | 0.44762 | 0.34162 | 0.32675 | 0.47475 | 0.00150 |
| Residual map 3 | 0.24762 | 0.31275 | 0.40037 | 0.32675 | 0.44612 | 0.00175 |
| Residual map 4 | 0.30075 | 0.35400 | 0.40612 | 0.32225 | 1.29088 | 0.00125 |

| Pool | Final contrast | Mean (eV) | Start omission range (eV) | Matched map omission range (eV) |
|---|---|---:|---:|---:|
| Zn–Sn–N A | Raw XRD over composition | -0.08712 | [-0.12657, -0.05100] | [-0.08712, -0.08712] |
| Zn–Sn–N A | Residuals over composition | -0.06825 | [-0.07800, -0.02943] | [-0.06825, -0.06825] |
| Zn–Sn–N A | Raw XRD over its maps | -0.01625 | [-0.04164, -0.00032] | [-0.02921, +0.00179] |
| Zn–Sn–N A | Residuals over their maps | +0.02250 | [-0.01475, +0.04043] | [+0.01058, +0.02829] |
| Zn–Sn–N A | Intact residuals over intact raw | +0.01887 | [-0.02700, +0.04857] | [+0.01887, +0.01887] |
| Zn–Sn–N A | Residual minus raw pairing gain | +0.03875 | [-0.01443, +0.07129] | [+0.02650, +0.04892] |
| Zn–Sn–N A | Residual minus raw mapped regret | +0.01987 | [+0.01175, +0.02289] | [+0.00762, +0.03004] |
| Zn–Sn–N B | Raw XRD over composition | +0.08788 | [-0.02829, +0.17486] | [+0.08788, +0.08788] |
| Zn–Sn–N B | Residuals over composition | +0.03300 | [-0.09100, +0.11214] | [+0.03300, +0.03300] |
| Zn–Sn–N B | Raw XRD over its maps | -0.04937 | [-0.08007, -0.02296] | [-0.10100, -0.01242] |
| Zn–Sn–N B | Residuals over their maps | -0.03309 | [-0.05986, +0.02093] | [-0.05654, -0.01158] |
| Zn–Sn–N B | Intact residuals over intact raw | -0.05488 | [-0.06271, +0.00000] | [-0.05488, -0.05488] |
| Zn–Sn–N B | Residual minus raw pairing gain | +0.01628 | [-0.01868, +0.06836] | [+0.00083, +0.04446] |
| Zn–Sn–N B | Residual minus raw mapped regret | +0.07116 | [+0.04404, +0.08671] | [+0.05571, +0.09933] |
| Zn–Sn–N C | Raw XRD over composition | -0.06663 | [-0.11600, -0.03514] | [-0.06663, -0.06663] |
| Zn–Sn–N C | Residuals over composition | -0.05200 | [-0.08243, -0.01843] | [-0.05200, -0.05200] |
| Zn–Sn–N C | Raw XRD over its maps | -0.06094 | [-0.09554, -0.03514] | [-0.07354, -0.03487] |
| Zn–Sn–N C | Residuals over their maps | -0.02397 | [-0.04139, +0.00100] | [-0.03337, -0.01187] |
| Zn–Sn–N C | Intact residuals over intact raw | +0.01463 | [-0.01429, +0.03357] | [+0.01463, +0.01463] |
| Zn–Sn–N C | Residual minus raw pairing gain | +0.03697 | [+0.01836, +0.06950] | [+0.00342, +0.05438] |
| Zn–Sn–N C | Residual minus raw mapped regret | +0.02234 | [+0.00396, +0.03593] | [-0.01121, +0.03975] |
| Zn–Sn–N D | Raw XRD over composition | +0.00325 | [-0.01257, +0.02171] | [+0.00325, +0.00325] |
| Zn–Sn–N D | Residuals over composition | +0.06225 | [+0.01086, +0.07114] | [+0.06225, +0.06225] |
| Zn–Sn–N D | Raw XRD over its maps | -0.00206 | [-0.00764, +0.00936] | [-0.00583, +0.00092] |
| Zn–Sn–N D | Residuals over their maps | +0.05137 | [+0.01064, +0.06143] | [+0.05100, +0.05250] |
| Zn–Sn–N D | Intact residuals over intact raw | +0.05900 | [+0.02343, +0.06743] | [+0.05900, +0.05900] |
| Zn–Sn–N D | Residual minus raw pairing gain | +0.05344 | [+0.01707, +0.06107] | [+0.05008, +0.05683] |
| Zn–Sn–N D | Residual minus raw mapped regret | -0.00556 | [-0.01036, +0.00536] | [-0.00892, -0.00217] |
| Co–Sn–Ta A | Raw XRD over composition | -0.32412 | [-0.37043, -0.00071] | [-0.32412, -0.32412] |
| Co–Sn–Ta A | Residuals over composition | -0.32412 | [-0.37043, -0.00071] | [-0.32412, -0.32412] |
| Co–Sn–Ta A | Raw XRD over its maps | +0.10516 | [-0.12482, +0.31171] | [+0.05375, +0.23562] |
| Co–Sn–Ta A | Residuals over their maps | -0.12381 | [-0.22314, +0.15029] | [-0.32833, -0.04675] |
| Co–Sn–Ta A | Intact residuals over intact raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta A | Residual minus raw pairing gain | -0.22897 | [-0.26361, -0.09832] | [-0.39804, -0.11763] |
| Co–Sn–Ta A | Residual minus raw mapped regret | -0.22897 | [-0.26361, -0.09832] | [-0.39804, -0.11763] |
| Co–Sn–Ta B | Raw XRD over composition | +0.01450 | [+0.00057, +0.01657] | [+0.01450, +0.01450] |
| Co–Sn–Ta B | Residuals over composition | +0.01475 | [+0.00086, +0.01686] | [+0.01475, +0.01475] |
| Co–Sn–Ta B | Raw XRD over its maps | -0.00038 | [-0.00057, -0.00014] | [-0.00042, -0.00025] |
| Co–Sn–Ta B | Residuals over their maps | -0.00019 | [-0.00050, +0.00021] | [-0.00033, +0.00000] |
| Co–Sn–Ta B | Intact residuals over intact raw | +0.00025 | [+0.00000, +0.00029] | [+0.00025, +0.00025] |
| Co–Sn–Ta B | Residual minus raw pairing gain | +0.00019 | [-0.00007, +0.00036] | [+0.00000, +0.00042] |
| Co–Sn–Ta B | Residual minus raw mapped regret | -0.00006 | [-0.00021, +0.00007] | [-0.00025, +0.00017] |

| Pool | Registered criterion | Full sample | Every start omission | Every map omission |
|---|---|---|---|---|
| Zn–Sn–N A | Raw practical | No | No | No |
| Zn–Sn–N A | Residual practical | No | No | No |
| Zn–Sn–N A | Residuals over raw | Yes | No | Yes |
| Zn–Sn–N A | Residual practical and better than raw | No | No | No |
| Zn–Sn–N B | Raw practical | No | No | No |
| Zn–Sn–N B | Residual practical | No | No | No |
| Zn–Sn–N B | Residuals over raw | No | No | No |
| Zn–Sn–N B | Residual practical and better than raw | No | No | No |
| Zn–Sn–N C | Raw practical | No | No | No |
| Zn–Sn–N C | Residual practical | No | No | No |
| Zn–Sn–N C | Residuals over raw | Yes | No | Yes |
| Zn–Sn–N C | Residual practical and better than raw | No | No | No |
| Zn–Sn–N D | Raw practical | No | No | No |
| Zn–Sn–N D | Residual practical | Yes | No | Yes |
| Zn–Sn–N D | Residuals over raw | Yes | Yes | Yes |
| Zn–Sn–N D | Residual practical and better than raw | Yes | No | Yes |
| Co–Sn–Ta A | Raw practical | No | No | No |
| Co–Sn–Ta A | Residual practical | No | No | No |
| Co–Sn–Ta A | Residuals over raw | No | No | No |
| Co–Sn–Ta A | Residual practical and better than raw | No | No | No |
| Co–Sn–Ta B | Raw practical | No | No | No |
| Co–Sn–Ta B | Residual practical | No | No | No |
| Co–Sn–Ta B | Residuals over raw | Yes | No | Yes |
| Co–Sn–Ta B | Residual practical and better than raw | No | No | No |

| Cohort | Raw over composition (eV) | Residual over composition | Residual over matched maps | Residual over raw |
|---|---:|---:|---:|---:|
| Zn–Sn–N | -0.01566 | -0.00625 | +0.00420 | +0.00941 |
| Co–Sn–Ta | -0.15481 | -0.15469 | -0.06200 | +0.00013 |

| Pool | Six-scan reconstruction score | Starts | Mean residual over raw (eV) |
|---|---|---:|---:|
| Zn–Sn–N A | Positive | 4 | +0.08500 |
| Zn–Sn–N A | Nonpositive | 4 | -0.04725 |
| Zn–Sn–N B | Positive | 8 | -0.05488 |
| Zn–Sn–N B | Nonpositive | 0 | No starts |
| Zn–Sn–N C | Positive | 5 | +0.01980 |
| Zn–Sn–N C | Nonpositive | 3 | +0.00600 |
| Zn–Sn–N D | Positive | 4 | +0.07700 |
| Zn–Sn–N D | Nonpositive | 4 | +0.04100 |
| Co–Sn–Ta A | Positive | 3 | +0.00000 |
| Co–Sn–Ta A | Nonpositive | 5 | +0.00000 |
| Co–Sn–Ta B | Positive | 2 | +0.00100 |
| Co–Sn–Ta B | Nonpositive | 6 | +0.00000 |

The reconstruction score compares leave-one-out reconstruction against the training-fold mean using only the six acquired spectra and their receiver compositions. These fixed-cutoff strata describe the replay. The score never selects a policy or filters a start.

| Cohort | Reconstruction score | Starts | Contributing pools | Equal-pool residual over raw (eV) |
|---|---|---:|---:|---:|
| Zn–Sn–N | Nonpositive | 11 | 3 | -0.00008 |
| Zn–Sn–N | Positive | 21 | 4 | +0.03173 |
| Co–Sn–Ta | Nonpositive | 11 | 2 | +0.00000 |
| Co–Sn–Ta | Positive | 5 | 2 | +0.00050 |

Each stratum averages the pools that contain starts with that label. The contributing pool sets can differ between strata.

Practical gain requires more than 0.05 eV over composition and positive own-map pairing. Superiority of residuals over raw requires positive intact and pairing gains. The residual-minus-raw pairing shift is the intact gain plus the residual-minus-raw difference in mapped regret. Local mapping can retain some composition-associated information. Starts and maps describe sensitivity on the fixed measured search tasks.

[Design](../studies/p5-composition-residual-xrd/DESIGN.md) · [Data provenance](../studies/p5-composition-residual-xrd/DATA_PROVENANCE.md) · [Independent review](../studies/p5-composition-residual-xrd/POST_RUN_REVIEW.md) · [Terminal and omission contrasts](../studies/p5-composition-residual-xrd/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0102-composition-residual-xrd.zip)
