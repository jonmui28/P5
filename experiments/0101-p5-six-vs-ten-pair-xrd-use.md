# Experiment 101: Do four more acquired pairs improve the XRD decision at a fixed search horizon?

- Experiment number: **101**
- Experiment key: `study:p5-six-vs-ten-pair-xrd-use`
- Status: `science_complete`
- [Original report](../studies/p5-six-vs-ten-pair-xrd-use/FINDINGS.md)
- Original report SHA-256: `1b5375f59d618a9bc39018c167db0ea3e2bf790e46e0f264f0765628a9e32605`

Experiment 101 compared six- and ten-pair XRD choices with the same two 10-property continuation options on 12 fixed tasks. The ten-pair rule had lower mean final regret than the six-pair rule in 2 of 12 tasks, with 1 retaining the advantage after every single-start omission. The best-of-two continuation bound exceeded 0.05 eV in 1 of 12 tasks. The six-pair and ten-pair rules met the practical criterion in 0 and 0 tasks respectively. The equal-pool ten-minus-six final gain was -0.00812 eV in Zn–Sn–N. The equal-pool ten-minus-six final gain was +0.14250 eV in Co–Sn–Ta. The equal-pool ten-minus-six final gain was -0.00060 eV in Co–Ni–Zn–O. The largest ten-over-six gain was +0.28500 eV in Co–Sn–Ta A, where the ten-pair gain over composition was +0.00600 eV.

![Final regret under six and ten paid pairs at the same suffix budget](../studies/p5-six-vs-ten-pair-xrd-use/e101_results.png)

The dashed line marks the 0.05 eV practical direct-gain margin. The best-of-two bound picks the lower terminal regret of the two fixed continuations separately on each start. Only the evaluator uses those outcomes. Positive effects in the right panel indicate lower final regret.

| Task | Composition regret (eV) | Fixed XRD regret | Six-pair regret | Ten-pair regret | Ten over six | Best-of-two gain | Six used XRD | Ten used XRD | Six practical | Ten practical |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Zn–Sn–N A | 0.32062 | 0.29487 | 0.32062 | 0.32062 | +0.00000 | +0.02575 | 2/8 | 0/8 | No | No |
| Zn–Sn–N B | 0.38925 | 0.32650 | 0.39350 | 0.40687 | -0.01337 | +0.08037 | 3/8 | 2/8 | No | No |
| Zn–Sn–N C | 0.30675 | 0.32137 | 0.30675 | 0.32587 | -0.01913 | +0.00450 | 2/8 | 3/8 | No | No |
| Zn–Sn–N D | 0.39875 | 0.41275 | 0.39400 | 0.39400 | +0.00000 | +0.00475 | 4/8 | 4/8 | No | No |
| Co–Sn–Ta A | 0.64125 | 0.91425 | 0.92025 | 0.63525 | +0.28500 | +0.00600 | 4/8 | 3/8 | No | No |
| Co–Sn–Ta B | 0.00225 | 0.00225 | 0.00225 | 0.00225 | +0.00000 | +0.00000 | 5/8 | 8/8 | No | No |
| Co–Ni–Zn–O A | 0.55025 | 0.55025 | 0.55025 | 0.55025 | +0.00000 | +0.00000 | 7/8 | 4/8 | No | No |
| Co–Ni–Zn–O B | 0.18962 | 0.30925 | 0.18462 | 0.18462 | +0.00000 | +0.00500 | 5/8 | 2/8 | No | No |
| Co–Ni–Zn–O C | 0.08062 | 0.07612 | 0.07612 | 0.08062 | -0.00450 | +0.02063 | 8/8 | 3/8 | No | No |
| Co–Ni–Zn–O D | 0.10825 | 0.10488 | 0.10825 | 0.11125 | -0.00300 | +0.00638 | 3/8 | 3/8 | No | No |
| Co–Ni–Zn–O E | 0.08638 | 0.05300 | 0.05300 | 0.05300 | +0.00000 | +0.03338 | 3/8 | 2/8 | No | No |
| Co–Ni–Zn–O F | 0.00263 | 0.00563 | 0.00650 | 0.00263 | +0.00388 | +0.00088 | 3/8 | 3/8 | No | No |

| Cohort | Six over composition (eV) | Ten over composition | Ten over six | Ten over fixed XRD | Ten over own controls |
|---|---:|---:|---:|---:|---:|
| Zn–Sn–N | +0.00012 | -0.00800 | -0.00812 | -0.02297 | -0.00633 |
| Co–Sn–Ta | -0.13950 | +0.00300 | +0.14250 | +0.13950 | +0.00303 |
| Co–Ni–Zn–O | +0.00650 | +0.00590 | -0.00060 | +0.01946 | +0.00316 |

The two decisions use the same ten-property prefix and the same ten-property suffix alternatives. A selected XRD continuation fits all ten acquired pairs under either rule. Local donor controls each score their own histories. The practical criterion requires more than 0.05 eV over composition and positive gains over the fixed XRD continuation and the matching gated controls.

<details>
<summary>All policy means and single-omission ranges</summary>

| Task | Composition | Raw suffix | Raw map 1 | Raw map 2 | Raw map 3 | Raw map 4 | 6-pair intact | 6-pair map 1 | 6-pair map 2 | 6-pair map 3 | 6-pair map 4 | 10-pair intact | 10-pair map 1 | 10-pair map 2 | 10-pair map 3 | 10-pair map 4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Zn–Sn–N A | 0.32062 | 0.29487 | 0.31312 | 0.34325 | 0.32125 | 0.29487 | 0.32062 | 0.27812 | 0.34325 | 0.32125 | 0.32062 | 0.32062 | 0.29487 | 0.34325 | 0.32062 | 0.32062 |
| Zn–Sn–N B | 0.38925 | 0.32650 | 0.30500 | 0.27737 | 0.27175 | 0.22125 | 0.39350 | 0.38925 | 0.37587 | 0.32375 | 0.37587 | 0.40687 | 0.38925 | 0.37587 | 0.40687 | 0.37587 |
| Zn–Sn–N C | 0.30675 | 0.32137 | 0.32100 | 0.31412 | 0.31412 | 0.30962 | 0.30675 | 0.30675 | 0.31412 | 0.31412 | 0.31412 | 0.32587 | 0.30675 | 0.31412 | 0.30675 | 0.31412 |
| Zn–Sn–N D | 0.39875 | 0.41275 | 0.41750 | 0.42038 | 0.40613 | 0.41563 | 0.39400 | 0.41275 | 0.42038 | 0.40613 | 0.41563 | 0.39400 | 0.39875 | 0.42038 | 0.40613 | 0.39400 |
| Co–Sn–Ta A | 0.64125 | 0.91425 | 0.64125 | 0.66775 | 0.38875 | 0.91712 | 0.92025 | 0.64125 | 0.38875 | 0.38875 | 0.63813 | 0.63525 | 0.64125 | 0.64125 | 0.64125 | 0.64125 |
| Co–Sn–Ta B | 0.00225 | 0.00225 | 0.00225 | 0.00275 | 0.00225 | 0.00225 | 0.00225 | 0.00225 | 0.00250 | 0.00225 | 0.00225 | 0.00225 | 0.00225 | 0.00250 | 0.00225 | 0.00225 |
| Co–Ni–Zn–O A | 0.55025 | 0.55025 | 0.55025 | 0.55025 | 0.55025 | 0.55025 | 0.55025 | 0.55025 | 0.55025 | 0.55025 | 0.55025 | 0.55025 | 0.55025 | 0.55025 | 0.55025 | 0.55025 |
| Co–Ni–Zn–O B | 0.18962 | 0.30925 | 0.30925 | 0.30925 | 0.30925 | 0.30925 | 0.18462 | 0.18462 | 0.18462 | 0.18462 | 0.18462 | 0.18462 | 0.18462 | 0.18462 | 0.18462 | 0.18462 |
| Co–Ni–Zn–O C | 0.08062 | 0.07612 | 0.07612 | 0.08025 | 0.07712 | 0.07712 | 0.07612 | 0.07612 | 0.08025 | 0.07712 | 0.07712 | 0.08062 | 0.08062 | 0.08475 | 0.08162 | 0.08162 |
| Co–Ni–Zn–O D | 0.10825 | 0.10488 | 0.09200 | 0.09050 | 0.08938 | 0.09050 | 0.10825 | 0.10413 | 0.10413 | 0.10413 | 0.10413 | 0.11125 | 0.10825 | 0.10825 | 0.10713 | 0.11125 |
| Co–Ni–Zn–O E | 0.08638 | 0.05300 | 0.10138 | 0.06750 | 0.04225 | 0.04225 | 0.05300 | 0.08638 | 0.06750 | 0.06688 | 0.07150 | 0.05300 | 0.08638 | 0.06750 | 0.06688 | 0.06750 |
| Co–Ni–Zn–O F | 0.00263 | 0.00563 | 0.00538 | 0.00650 | 0.00588 | 0.00263 | 0.00650 | 0.00350 | 0.00563 | 0.00500 | 0.00263 | 0.00263 | 0.00450 | 0.00263 | 0.00425 | 0.00263 |

| Task | Final-regret contrast | Mean (eV) | Leave-one-start range | Leave-one-map range |
|---|---|---:|---:|---:|
| Zn–Sn–N A | Six-pair rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N A | Six-pair rule over the fixed XRD suffix | -0.02575 | [-0.02943, +0.00000] | [-0.02575, -0.02575] |
| Zn–Sn–N A | Six-pair rule over its controls | -0.00481 | [-0.01196, +0.00664] | [-0.01396, +0.00775] |
| Zn–Sn–N A | Ten-pair rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N A | Ten-pair rule over the fixed XRD suffix | -0.02575 | [-0.02943, +0.00000] | [-0.02575, -0.02575] |
| Zn–Sn–N A | Ten-pair rule over its controls | -0.00078 | [-0.01214, +0.01125] | [-0.00858, +0.00754] |
| Zn–Sn–N A | Ten-pair rule over six-pair rule | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N A | Ten-pair minus six-pair pairing gain | +0.00403 | [-0.00018, +0.00479] | [-0.00021, +0.00558] |
| Zn–Sn–N A | Ten-pair minus six-pair mapped regret | +0.00403 | [-0.00018, +0.00479] | [-0.00021, +0.00558] |
| Zn–Sn–N A | Fixed XRD suffix over composition | +0.02575 | [+0.00000, +0.02943] | [+0.02575, +0.02575] |
| Zn–Sn–N A | Fixed XRD suffix over its controls | +0.02325 | [-0.00675, +0.03871] | [+0.01488, +0.03100] |
| Zn–Sn–N A | Best fixed suffix over composition | +0.02575 | [+0.00000, +0.02943] | [+0.02575, +0.02575] |
| Zn–Sn–N B | Six-pair rule over composition | -0.00425 | [-0.02014, +0.01529] | [-0.00425, -0.00425] |
| Zn–Sn–N B | Six-pair rule over the fixed XRD suffix | -0.06700 | [-0.07657, -0.00043] | [-0.06700, -0.06700] |
| Zn–Sn–N B | Six-pair rule over its controls | -0.02731 | [-0.03121, -0.01511] | [-0.03500, -0.01317] |
| Zn–Sn–N B | Ten-pair rule over composition | -0.01763 | [-0.02014, +0.00000] | [-0.01763, -0.01763] |
| Zn–Sn–N B | Ten-pair rule over the fixed XRD suffix | -0.08037 | [-0.09186, -0.01571] | [-0.08037, -0.08037] |
| Zn–Sn–N B | Ten-pair rule over its controls | -0.01991 | [-0.02275, -0.00764] | [-0.02654, -0.01621] |
| Zn–Sn–N B | Ten-pair rule over six-pair rule | -0.01337 | [-0.01529, +0.00000] | [-0.01337, -0.01337] |
| Zn–Sn–N B | Ten-pair minus six-pair pairing gain | +0.00741 | [+0.00000, +0.00846] | [-0.01337, +0.01433] |
| Zn–Sn–N B | Ten-pair minus six-pair mapped regret | +0.02078 | [+0.00000, +0.02375] | [+0.00000, +0.02771] |
| Zn–Sn–N B | Fixed XRD suffix over composition | +0.06275 | [-0.00443, +0.09186] | [+0.06275, +0.06275] |
| Zn–Sn–N B | Fixed XRD suffix over its controls | -0.05766 | [-0.09389, -0.00321] | [-0.06971, -0.04179] |
| Zn–Sn–N B | Best fixed suffix over composition | +0.08037 | [+0.01571, +0.09186] | [+0.08037, +0.08037] |
| Zn–Sn–N C | Six-pair rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N C | Six-pair rule over the fixed XRD suffix | +0.01462 | [-0.00514, +0.02186] | [+0.01462, +0.01462] |
| Zn–Sn–N C | Six-pair rule over its controls | +0.00553 | [+0.00000, +0.00632] | [+0.00492, +0.00738] |
| Zn–Sn–N C | Ten-pair rule over composition | -0.01913 | [-0.02186, +0.00000] | [-0.01913, -0.01913] |
| Zn–Sn–N C | Ten-pair rule over the fixed XRD suffix | -0.00450 | [-0.00514, +0.00000] | [-0.00450, -0.00450] |
| Zn–Sn–N C | Ten-pair rule over its controls | -0.01544 | [-0.02186, +0.00421] | [-0.01667, -0.01421] |
| Zn–Sn–N C | Ten-pair rule over six-pair rule | -0.01913 | [-0.02186, +0.00000] | [-0.01913, -0.01913] |
| Zn–Sn–N C | Ten-pair minus six-pair pairing gain | -0.02097 | [-0.02396, -0.00211] | [-0.02158, -0.01913] |
| Zn–Sn–N C | Ten-pair minus six-pair mapped regret | -0.00184 | [-0.00211, +0.00000] | [-0.00246, +0.00000] |
| Zn–Sn–N C | Fixed XRD suffix over composition | -0.01462 | [-0.02186, +0.00514] | [-0.01462, -0.01462] |
| Zn–Sn–N C | Fixed XRD suffix over its controls | -0.00666 | [-0.01393, +0.00879] | [-0.00875, -0.00496] |
| Zn–Sn–N C | Best fixed suffix over composition | +0.00450 | [+0.00000, +0.00514] | [+0.00450, +0.00450] |
| Zn–Sn–N D | Six-pair rule over composition | +0.00475 | [+0.00000, +0.00543] | [+0.00475, +0.00475] |
| Zn–Sn–N D | Six-pair rule over the fixed XRD suffix | +0.01875 | [+0.00000, +0.02143] | [+0.01875, +0.01875] |
| Zn–Sn–N D | Six-pair rule over its controls | +0.01972 | [+0.00482, +0.02254] | [+0.01750, +0.02225] |
| Zn–Sn–N D | Ten-pair rule over composition | +0.00475 | [+0.00000, +0.00543] | [+0.00475, +0.00475] |
| Zn–Sn–N D | Ten-pair rule over the fixed XRD suffix | +0.01875 | [+0.00000, +0.02143] | [+0.01875, +0.01875] |
| Zn–Sn–N D | Ten-pair rule over its controls | +0.01081 | [+0.00618, +0.01236] | [+0.00562, +0.01442] |
| Zn–Sn–N D | Ten-pair rule over six-pair rule | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N D | Ten-pair minus six-pair pairing gain | -0.00891 | [-0.01154, +0.00136] | [-0.01188, -0.00467] |
| Zn–Sn–N D | Ten-pair minus six-pair mapped regret | -0.00891 | [-0.01154, +0.00136] | [-0.01188, -0.00467] |
| Zn–Sn–N D | Fixed XRD suffix over composition | -0.01400 | [-0.02143, +0.00543] | [-0.01400, -0.01400] |
| Zn–Sn–N D | Fixed XRD suffix over its controls | +0.00216 | [-0.00025, +0.00618] | [+0.00033, +0.00508] |
| Zn–Sn–N D | Best fixed suffix over composition | +0.00475 | [+0.00000, +0.00543] | [+0.00475, +0.00475] |
| Co–Sn–Ta A | Six-pair rule over composition | -0.27900 | [-0.31886, +0.00000] | [-0.27900, -0.27900] |
| Co–Sn–Ta A | Six-pair rule over the fixed XRD suffix | -0.00600 | [-0.00686, -0.00329] | [-0.00600, -0.00600] |
| Co–Sn–Ta A | Six-pair rule over its controls | -0.40603 | [-0.46404, -0.14518] | [-0.44837, -0.36421] |
| Co–Sn–Ta A | Ten-pair rule over composition | +0.00600 | [+0.00329, +0.00686] | [+0.00600, +0.00600] |
| Co–Sn–Ta A | Ten-pair rule over the fixed XRD suffix | +0.27900 | [+0.00000, +0.31886] | [+0.27900, +0.27900] |
| Co–Sn–Ta A | Ten-pair rule over its controls | +0.00600 | [+0.00329, +0.00686] | [+0.00600, +0.00600] |
| Co–Sn–Ta A | Ten-pair rule over six-pair rule | +0.28500 | [+0.00686, +0.32571] | [+0.28500, +0.28500] |
| Co–Sn–Ta A | Ten-pair minus six-pair pairing gain | +0.41203 | [+0.15204, +0.47089] | [+0.37021, +0.45437] |
| Co–Sn–Ta A | Ten-pair minus six-pair mapped regret | +0.12703 | [+0.00089, +0.14518] | [+0.08521, +0.16937] |
| Co–Sn–Ta A | Fixed XRD suffix over composition | -0.27300 | [-0.31557, +0.00686] | [-0.27300, -0.27300] |
| Co–Sn–Ta A | Fixed XRD suffix over its controls | -0.26053 | [-0.30132, -0.13832] | [-0.34833, -0.17221] |
| Co–Sn–Ta A | Best fixed suffix over composition | +0.00600 | [+0.00329, +0.00686] | [+0.00600, +0.00600] |
| Co–Sn–Ta B | Six-pair rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta B | Six-pair rule over the fixed XRD suffix | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta B | Six-pair rule over its controls | +0.00006 | [+0.00000, +0.00007] | [+0.00000, +0.00008] |
| Co–Sn–Ta B | Ten-pair rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta B | Ten-pair rule over the fixed XRD suffix | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta B | Ten-pair rule over its controls | +0.00006 | [+0.00000, +0.00007] | [+0.00000, +0.00008] |
| Co–Sn–Ta B | Ten-pair rule over six-pair rule | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta B | Ten-pair minus six-pair pairing gain | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta B | Ten-pair minus six-pair mapped regret | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta B | Fixed XRD suffix over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta B | Fixed XRD suffix over its controls | +0.00013 | [+0.00007, +0.00014] | [+0.00000, +0.00017] |
| Co–Sn–Ta B | Best fixed suffix over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | Six-pair rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | Six-pair rule over the fixed XRD suffix | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | Six-pair rule over its controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | Ten-pair rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | Ten-pair rule over the fixed XRD suffix | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | Ten-pair rule over its controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | Ten-pair rule over six-pair rule | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | Ten-pair minus six-pair pairing gain | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | Ten-pair minus six-pair mapped regret | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | Fixed XRD suffix over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | Fixed XRD suffix over its controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | Best fixed suffix over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | Six-pair rule over composition | +0.00500 | [+0.00000, +0.00571] | [+0.00500, +0.00500] |
| Co–Ni–Zn–O B | Six-pair rule over the fixed XRD suffix | +0.12463 | [+0.00000, +0.14243] | [+0.12463, +0.12463] |
| Co–Ni–Zn–O B | Six-pair rule over its controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | Ten-pair rule over composition | +0.00500 | [+0.00000, +0.00571] | [+0.00500, +0.00500] |
| Co–Ni–Zn–O B | Ten-pair rule over the fixed XRD suffix | +0.12463 | [+0.00000, +0.14243] | [+0.12463, +0.12463] |
| Co–Ni–Zn–O B | Ten-pair rule over its controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | Ten-pair rule over six-pair rule | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | Ten-pair minus six-pair pairing gain | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | Ten-pair minus six-pair mapped regret | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | Fixed XRD suffix over composition | -0.11963 | [-0.14243, +0.00571] | [-0.11963, -0.11963] |
| Co–Ni–Zn–O B | Fixed XRD suffix over its controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | Best fixed suffix over composition | +0.00500 | [+0.00000, +0.00571] | [+0.00500, +0.00500] |
| Co–Ni–Zn–O C | Six-pair rule over composition | +0.00450 | [-0.01843, +0.01543] | [+0.00450, +0.00450] |
| Co–Ni–Zn–O C | Six-pair rule over the fixed XRD suffix | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O C | Six-pair rule over its controls | +0.00153 | [+0.00000, +0.00175] | [+0.00067, +0.00204] |
| Co–Ni–Zn–O C | Ten-pair rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O C | Ten-pair rule over the fixed XRD suffix | -0.00450 | [-0.01543, +0.01843] | [-0.00450, -0.00450] |
| Co–Ni–Zn–O C | Ten-pair rule over its controls | +0.00153 | [+0.00000, +0.00175] | [+0.00067, +0.00204] |
| Co–Ni–Zn–O C | Ten-pair rule over six-pair rule | -0.00450 | [-0.01543, +0.01843] | [-0.00450, -0.00450] |
| Co–Ni–Zn–O C | Ten-pair minus six-pair pairing gain | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O C | Ten-pair minus six-pair mapped regret | +0.00450 | [-0.01843, +0.01543] | [+0.00450, +0.00450] |
| Co–Ni–Zn–O C | Fixed XRD suffix over composition | +0.00450 | [-0.01843, +0.01543] | [+0.00450, +0.00450] |
| Co–Ni–Zn–O C | Fixed XRD suffix over its controls | +0.00153 | [+0.00000, +0.00175] | [+0.00067, +0.00204] |
| Co–Ni–Zn–O C | Best fixed suffix over composition | +0.02063 | [+0.00000, +0.02357] | [+0.02063, +0.02063] |
| Co–Ni–Zn–O D | Six-pair rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O D | Six-pair rule over the fixed XRD suffix | -0.00338 | [-0.00729, +0.00000] | [-0.00338, -0.00338] |
| Co–Ni–Zn–O D | Six-pair rule over its controls | -0.00412 | [-0.00471, +0.00000] | [-0.00412, -0.00412] |
| Co–Ni–Zn–O D | Ten-pair rule over composition | -0.00300 | [-0.00343, +0.00000] | [-0.00300, -0.00300] |
| Co–Ni–Zn–O D | Ten-pair rule over the fixed XRD suffix | -0.00638 | [-0.00729, -0.00343] | [-0.00638, -0.00638] |
| Co–Ni–Zn–O D | Ten-pair rule over its controls | -0.00253 | [-0.00289, +0.00000] | [-0.00337, -0.00200] |
| Co–Ni–Zn–O D | Ten-pair rule over six-pair rule | -0.00300 | [-0.00343, +0.00000] | [-0.00300, -0.00300] |
| Co–Ni–Zn–O D | Ten-pair minus six-pair pairing gain | +0.00159 | [-0.00289, +0.00471] | [+0.00075, +0.00212] |
| Co–Ni–Zn–O D | Ten-pair minus six-pair mapped regret | +0.00459 | [+0.00054, +0.00525] | [+0.00375, +0.00512] |
| Co–Ni–Zn–O D | Fixed XRD suffix over composition | +0.00338 | [+0.00000, +0.00729] | [+0.00338, +0.00338] |
| Co–Ni–Zn–O D | Fixed XRD suffix over its controls | -0.01428 | [-0.02189, -0.00361] | [-0.01475, -0.01387] |
| Co–Ni–Zn–O D | Best fixed suffix over composition | +0.00638 | [+0.00343, +0.00729] | [+0.00638, +0.00638] |
| Co–Ni–Zn–O E | Six-pair rule over composition | +0.03338 | [+0.01657, +0.03814] | [+0.03338, +0.03338] |
| Co–Ni–Zn–O E | Six-pair rule over the fixed XRD suffix | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O E | Six-pair rule over its controls | +0.02006 | [+0.00675, +0.02293] | [+0.01563, +0.02213] |
| Co–Ni–Zn–O E | Ten-pair rule over composition | +0.03338 | [+0.01657, +0.03814] | [+0.03338, +0.03338] |
| Co–Ni–Zn–O E | Ten-pair rule over the fixed XRD suffix | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O E | Ten-pair rule over its controls | +0.01906 | [+0.01079, +0.02179] | [+0.01429, +0.02079] |
| Co–Ni–Zn–O E | Ten-pair rule over six-pair rule | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O E | Ten-pair minus six-pair pairing gain | -0.00100 | [-0.00539, +0.00425] | [-0.00133, +0.00000] |
| Co–Ni–Zn–O E | Ten-pair minus six-pair mapped regret | -0.00100 | [-0.00539, +0.00425] | [-0.00133, +0.00000] |
| Co–Ni–Zn–O E | Fixed XRD suffix over composition | +0.03338 | [+0.01657, +0.03814] | [+0.03338, +0.03338] |
| Co–Ni–Zn–O E | Fixed XRD suffix over its controls | +0.01034 | [+0.00507, +0.01346] | [-0.00233, +0.01738] |
| Co–Ni–Zn–O E | Best fixed suffix over composition | +0.03338 | [+0.01657, +0.03814] | [+0.03338, +0.03338] |
| Co–Ni–Zn–O F | Six-pair rule over composition | -0.00388 | [-0.00443, +0.00000] | [-0.00388, -0.00388] |
| Co–Ni–Zn–O F | Six-pair rule over the fixed XRD suffix | -0.00088 | [-0.00100, +0.00000] | [-0.00088, -0.00088] |
| Co–Ni–Zn–O F | Six-pair rule over its controls | -0.00231 | [-0.00371, +0.00107] | [-0.00279, -0.00179] |
| Co–Ni–Zn–O F | Ten-pair rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O F | Ten-pair rule over the fixed XRD suffix | +0.00300 | [-0.00100, +0.00443] | [+0.00300, +0.00300] |
| Co–Ni–Zn–O F | Ten-pair rule over its controls | +0.00088 | [+0.00029, +0.00100] | [+0.00054, +0.00117] |
| Co–Ni–Zn–O F | Ten-pair rule over six-pair rule | +0.00388 | [+0.00000, +0.00443] | [+0.00388, +0.00388] |
| Co–Ni–Zn–O F | Ten-pair minus six-pair pairing gain | +0.00319 | [-0.00079, +0.00471] | [+0.00263, +0.00396] |
| Co–Ni–Zn–O F | Ten-pair minus six-pair mapped regret | -0.00069 | [-0.00107, +0.00029] | [-0.00125, +0.00008] |
| Co–Ni–Zn–O F | Fixed XRD suffix over composition | -0.00300 | [-0.00443, +0.00100] | [-0.00300, -0.00300] |
| Co–Ni–Zn–O F | Fixed XRD suffix over its controls | -0.00053 | [-0.00189, +0.00311] | [-0.00100, +0.00029] |
| Co–Ni–Zn–O F | Best fixed suffix over composition | +0.00088 | [+0.00000, +0.00100] | [+0.00088, +0.00088] |

</details>

The starts and maps compare two acquired-information levels on the same archived surfaces. Cohort means weight their fixed tasks equally. The comparison leaves the value of acting after just six observations open. [Design](../studies/p5-six-vs-ten-pair-xrd-use/DESIGN.md) · [Data provenance](../studies/p5-six-vs-ten-pair-xrd-use/DATA_PROVENANCE.md) · [Independent review](../studies/p5-six-vs-ten-pair-xrd-use/POST_RUN_REVIEW.md)

[Exact terminal and omission evidence](../studies/p5-six-vs-ten-pair-xrd-use/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0101-six-vs-ten-pair-xrd-use.zip)
