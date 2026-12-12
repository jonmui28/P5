# Experiment 104: Can six acquired scans choose between raw and composition-residual XRD?

- Experiment number: **104**
- Experiment key: `study:p5-six-scan-residual-xrd-choice`
- Status: `science_complete`
- [Original report](../studies/p5-six-scan-residual-xrd-choice/FINDINGS.md)
- Original report SHA-256: `192b6c9b2bb9ab1fdc5a4643a3a99acf03b5ccb0413cd8f52e98ed164669fcb6`

Experiment 104 tested the frozen six-scan choice between raw and composition-residual XRD on ten archived tasks. The rule met the practical criterion on 2 of 10 tasks and beat both fixed fits on 0. Its incremental criterion over raw was met on 2 tasks. Composition left more than 0.05 eV of mean regret on 7 tasks, and 7 tasks showed both intact score signs across their five starting sets. Equal-task gains were -0.03606 eV over composition, +0.00070 eV over fixed raw, -0.00320 eV over fixed residual, and +0.00254 eV over independently scored matched controls. The practical tasks were Zn–Sn–N A and Zn–Sn–N C. In 1 of them the result survived all single-start and single-map omissions. The rule tied fixed raw and fixed residual in Zn–Sn–N A. The rule tied fixed residual in Zn–Sn–N C. Across the 7 mixed-sign tasks, the mean within-task difference in fixed residual-over-raw gain between positive and nonpositive scores was -0.01699 eV.

![Final-regret comparisons for the six-scan XRD representation rule](../studies/p5-six-scan-residual-xrd-choice/e104_results.png)

Positive effects in the right panel favor the rule. The left bars show the maximum possible mean gain over composition. The dashed line marks the 0.05 eV practical threshold.

| Task | Composition regret (eV) | Raw regret | Residual regret | Rule regret | Rule over composition | Rule over raw | Rule over residual | Rule over its maps | Practical | Beats both fixed fits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Zn–Sn–N A | 0.36980 | 0.26780 | 0.26780 | 0.26780 | +0.10200 | +0.00000 | +0.00000 | +0.06660 | Yes | No |
| Zn–Sn–N B | 0.19700 | 0.33980 | 0.33980 | 0.33980 | -0.14280 | +0.00000 | +0.00000 | +0.10615 | No | No |
| Zn–Sn–N C | 0.28420 | 0.24520 | 0.22860 | 0.22860 | +0.05560 | +0.01660 | +0.00000 | +0.05045 | Yes | No |
| Zn–Sn–N D | 0.39820 | 0.35780 | 0.35780 | 0.35780 | +0.04040 | +0.00000 | +0.00000 | -0.05210 | No | No |
| Co–Sn–Ta A | 0.61600 | 1.03340 | 1.05240 | 1.03340 | -0.41740 | +0.00000 | +0.01900 | -0.06295 | No | No |
| Co–Sn–Ta B | 0.00280 | 0.00320 | 0.00320 | 0.00320 | -0.00040 | +0.00000 | +0.00000 | -0.00070 | No | No |
| Zn–Sn–N holdout | 0.06240 | 0.04240 | 0.04240 | 0.04240 | +0.02000 | +0.00000 | +0.00000 | -0.02940 | No | No |
| Cr–Mn–O A | 0.07500 | 0.06380 | 0.03740 | 0.07500 | +0.00000 | -0.01120 | -0.03760 | -0.03255 | No | No |
| Cr–Mn–O B | 0.00800 | 0.02680 | 0.01280 | 0.02620 | -0.01820 | +0.00060 | -0.01340 | -0.02040 | No | No |
| Co–Sn–Ta holdout | 0.00120 | 0.00200 | 0.00100 | 0.00100 | +0.00020 | +0.00100 | +0.00000 | +0.00035 | No | No |

| Fixed task group | Rule over composition (eV) | Rule over raw | Rule over residual | Rule over its maps |
|---|---:|---:|---:|---:|
| E102 original tasks | -0.06043 | +0.00277 | +0.00317 | +0.01791 |
| E103 transfer tasks | +0.00050 | -0.00240 | -0.01275 | -0.02050 |
| All tasks | -0.03606 | +0.00070 | -0.00320 | +0.00254 |

The property-free score uses the six acquired scans and receiver compositions. A positive score chooses residual XRD. Each mapped control makes its own choice. The practical criterion requires more than 0.05 eV over composition and positive gain over the matching controls.

| Task | Intact chose residual | Map 1 | Map 2 | Map 3 | Map 4 | Fixed residual over raw for positive scores | Fixed residual over raw for nonpositive scores |
|---|---:|---:|---:|---:|---:|---|---|
| Zn–Sn–N A | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | No starts | 5 starts, +0.00000 eV |
| Zn–Sn–N B | 4/5 | 3/5 | 3/5 | 3/5 | 3/5 | 4 starts, +0.00000 eV | 1 start, +0.00000 eV |
| Zn–Sn–N C | 5/5 | 3/5 | 5/5 | 5/5 | 5/5 | 5 starts, +0.01660 eV | No starts |
| Zn–Sn–N D | 3/5 | 4/5 | 4/5 | 3/5 | 4/5 | 3 starts, +0.00000 eV | 2 starts, +0.00000 eV |
| Co–Sn–Ta A | 1/5 | 0/5 | 0/5 | 0/5 | 0/5 | 1 start, +0.00000 eV | 4 starts, -0.02375 eV |
| Co–Sn–Ta B | 1/5 | 0/5 | 2/5 | 0/5 | 0/5 | 1 start, +0.00000 eV | 4 starts, +0.00000 eV |
| Zn–Sn–N holdout | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | No starts | 5 starts, +0.00000 eV |
| Cr–Mn–O A | 3/5 | 3/5 | 3/5 | 3/5 | 3/5 | 3 starts, -0.01867 eV | 2 starts, +0.09400 eV |
| Cr–Mn–O B | 3/5 | 3/5 | 3/5 | 3/5 | 3/5 | 3 starts, +0.00100 eV | 2 starts, +0.03350 eV |
| Co–Sn–Ta holdout | 2/5 | 2/5 | 0/5 | 3/5 | 4/5 | 2 starts, +0.00250 eV | 3 starts, +0.00000 eV |

<details>
<summary>All final-regret means and omission ranges</summary>

| Task | Composition | Raw | Residual | Raw map 1 | Raw map 2 | Raw map 3 | Raw map 4 | Residual map 1 | Residual map 2 | Residual map 3 | Residual map 4 | Rule | Rule map 1 | Rule map 2 | Rule map 3 | Rule map 4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Zn–Sn–N A | 0.36980 | 0.26780 | 0.26780 | 0.30900 | 0.26780 | 0.38040 | 0.38040 | 0.30900 | 0.26780 | 0.38040 | 0.36260 | 0.26780 | 0.30900 | 0.26780 | 0.38040 | 0.38040 |
| Zn–Sn–N B | 0.19700 | 0.33980 | 0.33980 | 0.30160 | 0.57920 | 0.40440 | 0.40440 | 0.33220 | 0.43640 | 0.43640 | 0.47460 | 0.33980 | 0.43640 | 0.43640 | 0.43640 | 0.47460 |
| Zn–Sn–N C | 0.28420 | 0.24520 | 0.22860 | 0.30040 | 0.24920 | 0.25100 | 0.27520 | 0.30040 | 0.27660 | 0.25420 | 0.28500 | 0.22860 | 0.30040 | 0.27660 | 0.25420 | 0.28500 |
| Zn–Sn–N D | 0.39820 | 0.35780 | 0.35780 | 0.33840 | 0.26160 | 0.25400 | 0.36540 | 0.38060 | 0.26920 | 0.26160 | 0.38060 | 0.35780 | 0.31140 | 0.26920 | 0.26160 | 0.38060 |
| Co–Sn–Ta A | 0.61600 | 1.03340 | 1.05240 | 1.09320 | 1.09980 | 0.61100 | 1.07780 | 0.62820 | 1.09980 | 0.59400 | 1.08280 | 1.03340 | 1.09320 | 1.09980 | 0.61100 | 1.07780 |
| Co–Sn–Ta B | 0.00280 | 0.00320 | 0.00320 | 0.00320 | 0.00280 | 0.00280 | 0.00120 | 0.00280 | 0.00280 | 0.00280 | 0.00320 | 0.00320 | 0.00320 | 0.00280 | 0.00280 | 0.00120 |
| Zn–Sn–N holdout | 0.06240 | 0.04240 | 0.04240 | 0.00200 | 0.02400 | 0.00200 | 0.02400 | 0.02400 | 0.02400 | 0.00200 | 0.02400 | 0.04240 | 0.00200 | 0.02400 | 0.00200 | 0.02400 |
| Cr–Mn–O A | 0.07500 | 0.06380 | 0.03740 | 0.03900 | 0.05560 | 0.02080 | 0.03380 | 0.02620 | 0.05520 | 0.07500 | 0.06040 | 0.07500 | 0.03660 | 0.03380 | 0.06040 | 0.03900 |
| Cr–Mn–O B | 0.00800 | 0.02680 | 0.01280 | 0.01960 | 0.00360 | 0.00480 | 0.01520 | 0.00300 | 0.00680 | 0.00040 | 0.02900 | 0.02620 | 0.00280 | 0.00380 | 0.00040 | 0.01620 |
| Co–Sn–Ta holdout | 0.00120 | 0.00200 | 0.00100 | 0.00120 | 0.00120 | 0.00100 | 0.00200 | 0.00100 | 0.00100 | 0.00100 | 0.00200 | 0.00100 | 0.00120 | 0.00120 | 0.00100 | 0.00200 |

| Task | Final-regret contrast | Paired mean (eV) | Leave-one-start range | Leave-one-map range |
|---|---|---:|---:|---:|
| Zn–Sn–N A | Rule minus raw pairing gain | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N A | Rule minus raw mapped regret | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N A | Rule minus residual pairing gain | +0.00445 | [+0.00000, +0.00556] | [+0.00000, +0.00593] |
| Zn–Sn–N A | Rule minus residual mapped regret | +0.00445 | [+0.00000, +0.00556] | [+0.00000, +0.00593] |
| Zn–Sn–N A | Rule over composition | +0.10200 | [+0.07600, +0.12750] | [+0.10200, +0.10200] |
| Zn–Sn–N A | Rule over fixed raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N A | Rule over fixed residual | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N A | Rule over its matched maps | +0.06660 | [+0.00662, +0.10175] | [+0.05127, +0.08880] |
| Zn–Sn–N A | Residual minus raw pairing gain | -0.00445 | [-0.00556, +0.00000] | [-0.00593, +0.00000] |
| Zn–Sn–N A | Raw over composition | +0.10200 | [+0.07600, +0.12750] | [+0.10200, +0.10200] |
| Zn–Sn–N A | Raw over its maps | +0.06660 | [+0.00662, +0.10175] | [+0.05127, +0.08880] |
| Zn–Sn–N A | Residual over composition | +0.10200 | [+0.07600, +0.12750] | [+0.10200, +0.10200] |
| Zn–Sn–N A | Intact residual over intact raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N A | Residual over its maps | +0.06215 | [+0.00106, +0.10175] | [+0.04533, +0.08287] |
| Zn–Sn–N A | Residual minus raw mapped regret | -0.00445 | [-0.00556, +0.00000] | [-0.00593, +0.00000] |
| Zn–Sn–N B | Rule minus raw pairing gain | +0.02355 | [-0.03269, +0.06213] | [-0.01353, +0.07900] |
| Zn–Sn–N B | Rule minus raw mapped regret | +0.02355 | [-0.03269, +0.06213] | [-0.01353, +0.07900] |
| Zn–Sn–N B | Rule minus residual pairing gain | +0.02605 | [+0.00000, +0.03256] | [+0.00000, +0.03473] |
| Zn–Sn–N B | Rule minus residual mapped regret | +0.02605 | [+0.00000, +0.03256] | [+0.00000, +0.03473] |
| Zn–Sn–N B | Rule over composition | -0.14280 | [-0.30925, +0.00000] | [-0.14280, -0.14280] |
| Zn–Sn–N B | Rule over fixed raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N B | Rule over fixed residual | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N B | Rule over its matched maps | +0.10615 | [-0.03581, +0.29925] | [+0.09660, +0.10933] |
| Zn–Sn–N B | Residual minus raw pairing gain | -0.00250 | [-0.06525, +0.02956] | [-0.02673, +0.04427] |
| Zn–Sn–N B | Raw over composition | -0.14280 | [-0.30925, +0.00000] | [-0.14280, -0.14280] |
| Zn–Sn–N B | Raw over its maps | +0.08260 | [-0.02750, +0.23713] | [+0.03033, +0.12287] |
| Zn–Sn–N B | Residual over composition | -0.14280 | [-0.30925, +0.00000] | [-0.14280, -0.14280] |
| Zn–Sn–N B | Intact residual over intact raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N B | Residual over its maps | +0.08010 | [-0.06837, +0.26669] | [+0.06187, +0.10933] |
| Zn–Sn–N B | Residual minus raw mapped regret | -0.00250 | [-0.06525, +0.02956] | [-0.02673, +0.04427] |
| Zn–Sn–N C | Rule minus raw pairing gain | +0.02670 | [-0.01125, +0.05663] | [+0.02093, +0.03007] |
| Zn–Sn–N C | Rule minus raw mapped regret | +0.01010 | [+0.00100, +0.01437] | [+0.00433, +0.01347] |
| Zn–Sn–N C | Rule minus residual pairing gain | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N C | Rule minus residual mapped regret | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N C | Rule over composition | +0.05560 | [-0.00100, +0.08150] | [+0.05560, +0.05560] |
| Zn–Sn–N C | Rule over fixed raw | +0.01660 | [-0.01225, +0.04225] | [+0.01660, +0.01660] |
| Zn–Sn–N C | Rule over fixed residual | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N C | Rule over its matched maps | +0.05045 | [-0.00137, +0.07269] | [+0.04333, +0.05873] |
| Zn–Sn–N C | Residual minus raw pairing gain | +0.02670 | [-0.01125, +0.05663] | [+0.02093, +0.03007] |
| Zn–Sn–N C | Raw over composition | +0.03900 | [+0.01125, +0.04875] | [+0.03900, +0.03900] |
| Zn–Sn–N C | Raw over its maps | +0.02375 | [+0.00987, +0.03344] | [+0.01327, +0.03033] |
| Zn–Sn–N C | Residual over composition | +0.05560 | [-0.00100, +0.08150] | [+0.05560, +0.05560] |
| Zn–Sn–N C | Intact residual over intact raw | +0.01660 | [-0.01225, +0.04225] | [+0.01660, +0.01660] |
| Zn–Sn–N C | Residual over its maps | +0.05045 | [-0.00137, +0.07269] | [+0.04333, +0.05873] |
| Zn–Sn–N C | Residual minus raw mapped regret | +0.01010 | [+0.00100, +0.01437] | [+0.00433, +0.01347] |
| Zn–Sn–N D | Rule minus raw pairing gain | +0.00085 | [-0.00606, +0.00712] | [-0.00393, +0.01013] |
| Zn–Sn–N D | Rule minus raw mapped regret | +0.00085 | [-0.00606, +0.00712] | [-0.00393, +0.01013] |
| Zn–Sn–N D | Rule minus residual pairing gain | -0.01730 | [-0.02163, +0.00000] | [-0.02307, +0.00000] |
| Zn–Sn–N D | Rule minus residual mapped regret | -0.01730 | [-0.02163, +0.00000] | [-0.02307, +0.00000] |
| Zn–Sn–N D | Rule over composition | +0.04040 | [+0.00950, +0.05050] | [+0.04040, +0.04040] |
| Zn–Sn–N D | Rule over fixed raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N D | Rule over fixed residual | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N D | Rule over its matched maps | -0.05210 | [-0.07700, -0.00025] | [-0.07707, -0.03740] |
| Zn–Sn–N D | Residual minus raw pairing gain | +0.01815 | [+0.00106, +0.02875] | [+0.01013, +0.02167] |
| Zn–Sn–N D | Raw over composition | +0.04040 | [+0.00950, +0.05050] | [+0.04040, +0.04040] |
| Zn–Sn–N D | Raw over its maps | -0.05295 | [-0.08175, -0.00131] | [-0.07313, -0.03600] |
| Zn–Sn–N D | Residual over composition | +0.04040 | [+0.00950, +0.05050] | [+0.04040, +0.04040] |
| Zn–Sn–N D | Intact residual over intact raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N D | Residual over its maps | -0.03480 | [-0.05538, +0.02137] | [-0.05400, -0.01433] |
| Zn–Sn–N D | Residual minus raw mapped regret | +0.01815 | [+0.00106, +0.02875] | [+0.01013, +0.02167] |
| Co–Sn–Ta A | Rule minus raw pairing gain | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta A | Rule minus raw mapped regret | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta A | Rule minus residual pairing gain | +0.13825 | [+0.03331, +0.17438] | [+0.02300, +0.17967] |
| Co–Sn–Ta A | Rule minus residual mapped regret | +0.11925 | [+0.00956, +0.15062] | [+0.00400, +0.16067] |
| Co–Sn–Ta A | Rule over composition | -0.41740 | [-0.57075, +0.05150] | [-0.41740, -0.41740] |
| Co–Sn–Ta A | Rule over fixed raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta A | Rule over fixed residual | +0.01900 | [+0.00000, +0.02375] | [+0.01900, +0.01900] |
| Co–Sn–Ta A | Rule over its matched maps | -0.06295 | [-0.11756, +0.06081] | [-0.10607, +0.05687] |
| Co–Sn–Ta A | Residual minus raw pairing gain | -0.13825 | [-0.17438, -0.03331] | [-0.17967, -0.02300] |
| Co–Sn–Ta A | Raw over composition | -0.41740 | [-0.57075, +0.05150] | [-0.41740, -0.41740] |
| Co–Sn–Ta A | Raw over its maps | -0.06295 | [-0.11756, +0.06081] | [-0.10607, +0.05687] |
| Co–Sn–Ta A | Residual over composition | -0.43640 | [-0.59450, +0.02775] | [-0.43640, -0.43640] |
| Co–Sn–Ta A | Intact residual over intact raw | -0.01900 | [-0.02375, +0.00000] | [-0.01900, -0.01900] |
| Co–Sn–Ta A | Residual over its maps | -0.20120 | [-0.29194, +0.02750] | [-0.28407, -0.11547] |
| Co–Sn–Ta A | Residual minus raw mapped regret | -0.11925 | [-0.15062, -0.00956] | [-0.16067, -0.00400] |
| Co–Sn–Ta B | Rule minus raw pairing gain | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta B | Rule minus raw mapped regret | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta B | Rule minus residual pairing gain | -0.00040 | [-0.00050, -0.00025] | [-0.00067, +0.00013] |
| Co–Sn–Ta B | Rule minus residual mapped regret | -0.00040 | [-0.00050, -0.00025] | [-0.00067, +0.00013] |
| Co–Sn–Ta B | Rule over composition | -0.00040 | [-0.00050, +0.00000] | [-0.00040, -0.00040] |
| Co–Sn–Ta B | Rule over fixed raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta B | Rule over fixed residual | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta B | Rule over its matched maps | -0.00070 | [-0.00088, -0.00050] | [-0.00093, -0.00027] |
| Co–Sn–Ta B | Residual minus raw pairing gain | +0.00040 | [+0.00025, +0.00050] | [-0.00013, +0.00067] |
| Co–Sn–Ta B | Raw over composition | -0.00040 | [-0.00050, +0.00000] | [-0.00040, -0.00040] |
| Co–Sn–Ta B | Raw over its maps | -0.00070 | [-0.00088, -0.00050] | [-0.00093, -0.00027] |
| Co–Sn–Ta B | Residual over composition | -0.00040 | [-0.00050, +0.00000] | [-0.00040, -0.00040] |
| Co–Sn–Ta B | Intact residual over intact raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta B | Residual over its maps | -0.00030 | [-0.00038, +0.00000] | [-0.00040, -0.00027] |
| Co–Sn–Ta B | Residual minus raw mapped regret | +0.00040 | [+0.00025, +0.00050] | [-0.00013, +0.00067] |
| Zn–Sn–N holdout | Rule minus raw pairing gain | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N holdout | Rule minus raw mapped regret | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N holdout | Rule minus residual pairing gain | -0.00550 | [-0.00687, +0.00000] | [-0.00733, +0.00000] |
| Zn–Sn–N holdout | Rule minus residual mapped regret | -0.00550 | [-0.00687, +0.00000] | [-0.00733, +0.00000] |
| Zn–Sn–N holdout | Rule over composition | +0.02000 | [-0.01275, +0.04800] | [+0.02000, +0.02000] |
| Zn–Sn–N holdout | Rule over fixed raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N holdout | Rule over fixed residual | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N holdout | Rule over its matched maps | -0.02940 | [-0.03675, -0.01375] | [-0.03307, -0.02573] |
| Zn–Sn–N holdout | Residual minus raw pairing gain | +0.00550 | [+0.00000, +0.00687] | [+0.00000, +0.00733] |
| Zn–Sn–N holdout | Raw over composition | +0.02000 | [-0.01275, +0.04800] | [+0.02000, +0.02000] |
| Zn–Sn–N holdout | Raw over its maps | -0.02940 | [-0.03675, -0.01375] | [-0.03307, -0.02573] |
| Zn–Sn–N holdout | Residual over composition | +0.02000 | [-0.01275, +0.04800] | [+0.02000, +0.02000] |
| Zn–Sn–N holdout | Intact residual over intact raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N holdout | Residual over its maps | -0.02390 | [-0.02988, -0.00687] | [-0.02573, -0.01840] |
| Zn–Sn–N holdout | Residual minus raw mapped regret | +0.00550 | [+0.00000, +0.00687] | [+0.00000, +0.00733] |
| Cr–Mn–O A | Rule minus raw pairing gain | -0.00605 | [-0.00756, -0.00206] | [-0.01753, +0.00293] |
| Cr–Mn–O A | Rule minus raw mapped regret | +0.00515 | [-0.00169, +0.00812] | [-0.00633, +0.01413] |
| Cr–Mn–O A | Rule minus residual pairing gain | -0.04935 | [-0.06306, -0.01338] | [-0.05673, -0.04613] |
| Cr–Mn–O A | Rule minus residual mapped regret | -0.01175 | [-0.01606, +0.00138] | [-0.01913, -0.00853] |
| Cr–Mn–O A | Rule over composition | +0.00000 | [-0.00850, +0.00850] | [+0.00000, +0.00000] |
| Cr–Mn–O A | Rule over fixed raw | -0.01120 | [-0.01400, -0.00550] | [-0.01120, -0.01120] |
| Cr–Mn–O A | Rule over fixed residual | -0.03760 | [-0.04700, -0.01475] | [-0.03760, -0.03760] |
| Cr–Mn–O A | Rule over its matched maps | -0.03255 | [-0.04069, -0.01444] | [-0.03853, -0.02967] |
| Cr–Mn–O A | Residual minus raw pairing gain | +0.04330 | [+0.00581, +0.06100] | [+0.03087, +0.05320] |
| Cr–Mn–O A | Raw over composition | +0.01120 | [+0.00550, +0.01400] | [+0.01120, +0.01120] |
| Cr–Mn–O A | Raw over its maps | -0.02650 | [-0.03862, -0.00687] | [-0.03260, -0.02100] |
| Cr–Mn–O A | Residual over composition | +0.03760 | [+0.01475, +0.05550] | [+0.03760, +0.03760] |
| Cr–Mn–O A | Intact residual over intact raw | +0.02640 | [+0.00075, +0.04150] | [+0.02640, +0.02640] |
| Cr–Mn–O A | Residual over its maps | +0.01680 | [-0.00106, +0.02525] | [+0.00987, +0.02613] |
| Cr–Mn–O A | Residual minus raw mapped regret | +0.01690 | [+0.00506, +0.02281] | [+0.00447, +0.02680] |
| Cr–Mn–O B | Rule minus raw pairing gain | -0.00440 | [-0.00550, -0.00231] | [-0.00640, -0.00047] |
| Cr–Mn–O B | Rule minus raw mapped regret | -0.00500 | [-0.00625, -0.00231] | [-0.00700, -0.00107] |
| Cr–Mn–O B | Rule minus residual pairing gain | -0.01740 | [-0.02175, +0.00000] | [-0.01873, -0.01447] |
| Cr–Mn–O B | Rule minus residual mapped regret | -0.00400 | [-0.00500, +0.00000] | [-0.00533, -0.00107] |
| Cr–Mn–O B | Rule over composition | -0.01820 | [-0.02425, -0.00225] | [-0.01820, -0.01820] |
| Cr–Mn–O B | Rule over fixed raw | +0.00060 | [+0.00000, +0.00075] | [+0.00060, +0.00060] |
| Cr–Mn–O B | Rule over fixed residual | -0.01340 | [-0.01675, +0.00000] | [-0.01340, -0.01340] |
| Cr–Mn–O B | Rule over its matched maps | -0.02040 | [-0.02569, -0.00481] | [-0.02387, -0.01860] |
| Cr–Mn–O B | Residual minus raw pairing gain | +0.01300 | [-0.00550, +0.01944] | [+0.00807, +0.01820] |
| Cr–Mn–O B | Raw over composition | -0.01880 | [-0.02500, -0.00300] | [-0.01880, -0.01880] |
| Cr–Mn–O B | Raw over its maps | -0.01600 | [-0.02338, +0.00069] | [-0.01893, -0.01360] |
| Cr–Mn–O B | Residual over composition | -0.00480 | [-0.00750, -0.00225] | [-0.00480, -0.00480] |
| Cr–Mn–O B | Intact residual over intact raw | +0.01400 | [+0.00075, +0.01750] | [+0.01400, +0.01400] |
| Cr–Mn–O B | Residual over its maps | -0.00300 | [-0.00481, -0.00094] | [-0.00940, +0.00013] |
| Cr–Mn–O B | Residual minus raw mapped regret | -0.00100 | [-0.00625, +0.00269] | [-0.00593, +0.00420] |
| Co–Sn–Ta holdout | Rule minus raw pairing gain | +0.00100 | [+0.00000, +0.00125] | [+0.00100, +0.00100] |
| Co–Sn–Ta holdout | Rule minus raw mapped regret | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta holdout | Rule minus residual pairing gain | +0.00010 | [+0.00006, +0.00012] | [+0.00007, +0.00013] |
| Co–Sn–Ta holdout | Rule minus residual mapped regret | +0.00010 | [+0.00006, +0.00012] | [+0.00007, +0.00013] |
| Co–Sn–Ta holdout | Rule over composition | +0.00020 | [+0.00000, +0.00025] | [+0.00020, +0.00020] |
| Co–Sn–Ta holdout | Rule over fixed raw | +0.00100 | [+0.00000, +0.00125] | [+0.00100, +0.00100] |
| Co–Sn–Ta holdout | Rule over fixed residual | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta holdout | Rule over its matched maps | +0.00035 | [+0.00012, +0.00044] | [+0.00013, +0.00047] |
| Co–Sn–Ta holdout | Residual minus raw pairing gain | +0.00090 | [-0.00012, +0.00119] | [+0.00087, +0.00093] |
| Co–Sn–Ta holdout | Raw over composition | -0.00080 | [-0.00125, +0.00025] | [-0.00080, -0.00080] |
| Co–Sn–Ta holdout | Raw over its maps | -0.00065 | [-0.00087, +0.00012] | [-0.00087, -0.00053] |
| Co–Sn–Ta holdout | Residual over composition | +0.00020 | [+0.00000, +0.00025] | [+0.00020, +0.00020] |
| Co–Sn–Ta holdout | Intact residual over intact raw | +0.00100 | [+0.00000, +0.00125] | [+0.00100, +0.00100] |
| Co–Sn–Ta holdout | Residual over its maps | +0.00025 | [+0.00000, +0.00031] | [+0.00000, +0.00033] |
| Co–Sn–Ta holdout | Residual minus raw mapped regret | -0.00010 | [-0.00012, -0.00006] | [-0.00013, -0.00007] |

</details>

This is a fixed decision rule evaluated with fresh starts on existing measured surfaces. Score signs describe choices, and the optimization endpoint is confirmed regret at property observation 20. [Design](../studies/p5-six-scan-residual-xrd-choice/DESIGN.md) · [Data provenance](../studies/p5-six-scan-residual-xrd-choice/DATA_PROVENANCE.md) · [Independent review](../studies/p5-six-scan-residual-xrd-choice/POST_RUN_REVIEW.md)

[Canonical terminal evidence](../studies/p5-six-scan-residual-xrd-choice/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0104-six-scan-residual-xrd-choice.zip)
