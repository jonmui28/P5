# Experiment 103: Does composition-residual XRD transfer to disjoint measured tasks?

- Experiment number: **103**
- Experiment key: `study:p5-residual-xrd-heldout-transfer`
- Status: `science_complete`
- [Original report](../studies/p5-residual-xrd-heldout-transfer/FINDINGS.md)
- Original report SHA-256: `0fbb2696e6487d44aca19fe0a34fdd494939fec0ad4a52ee454e26d189aaa34a`

Experiment 103 completed 528 measured replays comparing composition-residual XRD with raw XRD on four measured holdouts disjoint from the E102 inputs. In pool Zn–Sn–N A, composition EI regret was 0.01100 eV. Raw XRD gained +0.00933 eV over composition and +0.00946 eV over its maps. Residuals gained +0.00933 eV over composition and +0.01210 eV over their maps. Intact residuals gained +0.00000 eV over intact raw XRD, with a +0.00265 eV pairing shift and a +0.00265 eV change in mapped regret. In pool Cr–Mn–O A, composition EI regret was 0.07533 eV. Raw XRD gained -0.00267 eV over composition and -0.00033 eV over its maps. Residuals gained +0.00892 eV over composition and +0.00394 eV over their maps. Intact residuals gained +0.01158 eV over intact raw XRD, with a +0.00427 eV pairing shift and a -0.00731 eV change in mapped regret. In pool Cr–Mn–O B, composition EI regret was 0.01358 eV. Raw XRD gained +0.00367 eV over composition and +0.01202 eV over its maps. Residuals gained -0.00017 eV over composition and +0.00517 eV over their maps. Intact residuals gained -0.00383 eV over intact raw XRD, with a -0.00685 eV pairing shift and a -0.00302 eV change in mapped regret. In pool Co–Sn–Ta A, composition EI regret was 0.00017 eV. Raw XRD gained -0.00033 eV over composition and +0.00033 eV over its maps. Residuals gained -0.00042 eV over composition and +0.00021 eV over their maps. Intact residuals gained -0.00008 eV over intact raw XRD, with a -0.00012 eV pairing shift and a -0.00004 eV change in mapped regret. The joint practical criterion was met in 0 of 8 task and representation combinations. Residual XRD met the practical and incremental criteria together in 0 of four tasks. Composition regret exceeded 0.05 eV in 1 of four tasks. The preregistered source-only reconstruction score was positive in 15 of 48 starts. Within-task residual-over-raw gains were higher in the positive stratum in 3 of the 3 tasks with both strata represented. Equal-task gains for residual XRD were +0.00442 eV over composition, +0.00192 eV over raw, and +0.00535 eV over matched maps.

![Raw and residual XRD final-regret contrasts](../studies/p5-residual-xrd-heldout-transfer/e103_results.png)

Points show paired mean effects. Spans show leave-one-start-out ranges. The dashed line marks the 0.05 eV threshold for available improvement over composition. Composition's optimum-hit counts were 1/12 in pool Zn–Sn–N A, 1/12 in pool Cr–Mn–O A, 2/12 in pool Cr–Mn–O B, 10/12 in pool Co–Sn–Ta A.

| Policy | Pool Zn–Sn–N A mean final regret (eV) | Pool Cr–Mn–O A mean final regret (eV) | Pool Cr–Mn–O B mean final regret (eV) | Pool Co–Sn–Ta A mean final regret (eV) |
|---|---:|---:|---:|---:|
| Composition EI | 0.01100 | 0.07533 | 0.01358 | 0.00017 |
| Intact raw XRD | 0.00167 | 0.07800 | 0.00992 | 0.00050 |
| Intact residuals | 0.00167 | 0.06642 | 0.01375 | 0.00058 |
| Raw map 1 | 0.00167 | 0.07242 | 0.01600 | 0.00175 |
| Raw map 2 | 0.00167 | 0.08117 | 0.02608 | 0.00092 |
| Raw map 3 | 0.03125 | 0.07925 | 0.02492 | 0.00017 |
| Raw map 4 | 0.00992 | 0.07783 | 0.02075 | 0.00050 |
| Residual map 1 | 0.00167 | 0.07933 | 0.01275 | 0.00100 |
| Residual map 2 | 0.01117 | 0.05258 | 0.02483 | 0.00092 |
| Residual map 3 | 0.03125 | 0.06658 | 0.01883 | 0.00042 |
| Residual map 4 | 0.01100 | 0.08292 | 0.01925 | 0.00083 |

| Pool | Final contrast | Mean (eV) | Start omission range (eV) | Matched map omission range (eV) |
|---|---|---:|---:|---:|
| Zn–Sn–N A | Raw XRD over composition | +0.00933 | [+0.00018, +0.01018] | [+0.00933, +0.00933] |
| Zn–Sn–N A | Residuals over composition | +0.00933 | [+0.00018, +0.01018] | [+0.00933, +0.00933] |
| Zn–Sn–N A | Raw XRD over its maps | +0.00946 | [+0.00434, +0.01032] | [+0.00275, +0.01261] |
| Zn–Sn–N A | Residuals over their maps | +0.01210 | [+0.00723, +0.01320] | [+0.00628, +0.01614] |
| Zn–Sn–N A | Intact residuals over intact raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N A | Residual minus raw pairing gain | +0.00265 | [-0.00220, +0.00509] | [+0.00036, +0.00353] |
| Zn–Sn–N A | Residual minus raw mapped regret | +0.00265 | [-0.00220, +0.00509] | [+0.00036, +0.00353] |
| Cr–Mn–O A | Raw XRD over composition | -0.00267 | [-0.00464, +0.00018] | [-0.00267, -0.00267] |
| Cr–Mn–O A | Residuals over composition | +0.00892 | [-0.00200, +0.01309] | [+0.00892, +0.00892] |
| Cr–Mn–O A | Raw XRD over its maps | -0.00033 | [-0.00639, +0.00527] | [-0.00150, +0.00142] |
| Cr–Mn–O A | Residuals over their maps | +0.00394 | [-0.00373, +0.00848] | [-0.00025, +0.00986] |
| Cr–Mn–O A | Intact residuals over intact raw | +0.01158 | [+0.00091, +0.01718] | [+0.01158, +0.01158] |
| Cr–Mn–O A | Residual minus raw pairing gain | +0.00427 | [-0.00336, +0.01016] | [-0.00047, +0.01136] |
| Cr–Mn–O A | Residual minus raw mapped regret | -0.00731 | [-0.01168, -0.00427] | [-0.01206, -0.00022] |
| Cr–Mn–O B | Raw XRD over composition | +0.00367 | [+0.00255, +0.00536] | [+0.00367, +0.00367] |
| Cr–Mn–O B | Residuals over composition | -0.00017 | [-0.00218, +0.00445] | [-0.00017, -0.00017] |
| Cr–Mn–O B | Raw XRD over its maps | +0.01202 | [+0.00875, +0.01384] | [+0.01064, +0.01400] |
| Cr–Mn–O B | Residuals over their maps | +0.00517 | [+0.00291, +0.00893] | [+0.00319, +0.00722] |
| Cr–Mn–O B | Intact residuals over intact raw | -0.00383 | [-0.00600, +0.00182] | [-0.00383, -0.00383] |
| Cr–Mn–O B | Residual minus raw pairing gain | -0.00685 | [-0.00930, +0.00018] | [-0.00744, -0.00583] |
| Cr–Mn–O B | Residual minus raw mapped regret | -0.00302 | [-0.00502, -0.00123] | [-0.00361, -0.00200] |
| Co–Sn–Ta A | Raw XRD over composition | -0.00033 | [-0.00036, +0.00000] | [-0.00033, -0.00033] |
| Co–Sn–Ta A | Residuals over composition | -0.00042 | [-0.00045, -0.00009] | [-0.00042, -0.00042] |
| Co–Sn–Ta A | Raw XRD over its maps | +0.00033 | [+0.00020, +0.00070] | [+0.00003, +0.00056] |
| Co–Sn–Ta A | Residuals over their maps | +0.00021 | [-0.00016, +0.00068] | [+0.00014, +0.00033] |
| Co–Sn–Ta A | Intact residuals over intact raw | -0.00008 | [-0.00009, +0.00000] | [-0.00008, -0.00008] |
| Co–Sn–Ta A | Residual minus raw pairing gain | -0.00012 | [-0.00043, +0.00000] | [-0.00025, +0.00011] |
| Co–Sn–Ta A | Residual minus raw mapped regret | -0.00004 | [-0.00034, +0.00007] | [-0.00017, +0.00019] |

| Pool | Registered criterion | Full sample | Every start omission | Every map omission |
|---|---|---|---|---|
| Zn–Sn–N A | Raw practical | No | No | No |
| Zn–Sn–N A | Residual practical | No | No | No |
| Zn–Sn–N A | Residuals over raw | No | No | No |
| Zn–Sn–N A | Residual practical and better than raw | No | No | No |
| Cr–Mn–O A | Raw practical | No | No | No |
| Cr–Mn–O A | Residual practical | No | No | No |
| Cr–Mn–O A | Residuals over raw | Yes | No | No |
| Cr–Mn–O A | Residual practical and better than raw | No | No | No |
| Cr–Mn–O B | Raw practical | No | No | No |
| Cr–Mn–O B | Residual practical | No | No | No |
| Cr–Mn–O B | Residuals over raw | No | No | No |
| Cr–Mn–O B | Residual practical and better than raw | No | No | No |
| Co–Sn–Ta A | Raw practical | No | No | No |
| Co–Sn–Ta A | Residual practical | No | No | No |
| Co–Sn–Ta A | Residuals over raw | No | No | No |
| Co–Sn–Ta A | Residual practical and better than raw | No | No | No |

| Cohort | Raw over composition (eV) | Residual over composition | Residual over matched maps | Residual over raw |
|---|---:|---:|---:|---:|
| Zn–Sn–N | +0.00933 | +0.00933 | +0.01210 | +0.00000 |
| Cr–Mn–O | +0.00050 | +0.00437 | +0.00455 | +0.00387 |
| Co–Sn–Ta | -0.00033 | -0.00042 | +0.00021 | -0.00008 |

| Pool | Six-scan reconstruction score | Starts | Mean residual over raw (eV) |
|---|---|---:|---:|
| Zn–Sn–N A | Positive | 0 | No starts |
| Zn–Sn–N A | Nonpositive | 12 | +0.00000 |
| Cr–Mn–O A | Positive | 3 | +0.03433 |
| Cr–Mn–O A | Nonpositive | 9 | +0.00400 |
| Cr–Mn–O B | Positive | 7 | +0.00286 |
| Cr–Mn–O B | Nonpositive | 5 | -0.01320 |
| Co–Sn–Ta A | Positive | 5 | +0.00000 |
| Co–Sn–Ta A | Nonpositive | 7 | -0.00014 |

The reconstruction score compares leave-one-out reconstruction against the training-fold mean using only the six acquired spectra and their receiver compositions. These fixed-cutoff strata describe the replay. The score never selects a policy or filters a start.

| Cohort | Reconstruction score | Starts | Contributing pools | Equal-pool residual over raw (eV) |
|---|---|---:|---:|---:|
| Zn–Sn–N | Nonpositive | 12 | 1 | +0.00000 |
| Zn–Sn–N | Positive | 0 | 0 | No starts |
| Cr–Mn–O | Nonpositive | 14 | 2 | -0.00460 |
| Cr–Mn–O | Positive | 10 | 2 | +0.01860 |
| Co–Sn–Ta | Nonpositive | 7 | 1 | -0.00014 |
| Co–Sn–Ta | Positive | 5 | 1 | +0.00000 |

Each stratum averages the pools that contain starts with that label. The contributing pool sets can differ between strata.

| Pool | Positive minus nonpositive residual-over-raw gain (eV) |
|---|---:|
| Zn–Sn–N A | One stratum empty |
| Cr–Mn–O A | +0.03033 |
| Cr–Mn–O B | +0.01606 |
| Co–Sn–Ta A | +0.00014 |

Practical gain requires more than 0.05 eV over composition and positive own-map pairing. Superiority of residuals over raw requires positive intact and pairing gains. The residual-minus-raw pairing shift is the intact gain plus the residual-minus-raw difference in mapped regret. Local mapping can retain some composition-associated information. Starts and maps describe sensitivity on the fixed measured search tasks.

[Design](../studies/p5-residual-xrd-heldout-transfer/DESIGN.md) · [Data provenance](../studies/p5-residual-xrd-heldout-transfer/DATA_PROVENANCE.md) · [Independent review](../studies/p5-residual-xrd-heldout-transfer/POST_RUN_REVIEW.md) · [Terminal and omission contrasts](../studies/p5-residual-xrd-heldout-transfer/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0103-residual-xrd-heldout-transfer.zip)
