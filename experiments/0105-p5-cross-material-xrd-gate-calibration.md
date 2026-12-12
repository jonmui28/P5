# Experiment 105: Does six-pair XRD threshold calibration generalize across held-out materials?

- Experiment number: **105**
- Experiment key: `study:p5-cross-material-xrd-gate-calibration`
- Status: `science_complete`
- [Original report](../studies/p5-cross-material-xrd-gate-calibration/FINDINGS.md)
- Original report SHA-256: `557647d86704e540f23dd09970204ec1563198f288c00d9a98c3f82dc18fa6d0`

Experiment 105 calibrated the E99 six-pair cutoff on two materials and tested it on the third in each of three folds. The frozen choices were composition only for Zn–Sn–N, composition only for Co–Sn–Ta, composition only for Co–Ni–Zn–O. Calibration improved mean final regret over zero cutoff on 6 of 12 tasks. It met its practical criterion in 0 tasks and met that criterion together with a gain over zero in 0 tasks. Across whole-material means, 0 of 3 met the joint transfer criterion. In 0 tasks the latter conclusion survived every single-start and single-map omission. Across material means weighted equally, calibration gained +0.00571 eV over zero and +0.00000 eV over composition.

![Final regret for the held-out material cutoff and fixed alternatives](../studies/p5-cross-material-xrd-gate-calibration/e105_results.png)

The dashed line marks the 0.05 eV practical direct-gain threshold on the composition regret panel. Positive effects favor the calibrated policy on the right.

| Held-out material | Training materials | Frozen threshold |
|---|---|---|
| Zn–Sn–N | Co–Sn–Ta, Co–Ni–Zn–O | Composition only |
| Co–Sn–Ta | Zn–Sn–N, Co–Ni–Zn–O | Composition only |
| Co–Ni–Zn–O | Zn–Sn–N, Co–Sn–Ta | Composition only |

| Task | Composition regret (eV) | Raw regret | Zero regret | Calibrated regret | Calibrated over composition | Calibrated over zero | Calibrated over raw | Calibrated pairing | Zero used XRD | Calibrated used XRD | Practical and beats zero |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Zn–Sn–N A | 0.18412 | 0.28325 | 0.18412 | 0.18412 | +0.00000 | +0.00000 | +0.09912 | +0.00000 | 1/8 | 0/8 | No |
| Zn–Sn–N B | 0.49262 | 0.57912 | 0.49262 | 0.49262 | +0.00000 | +0.00000 | +0.08650 | +0.00000 | 1/8 | 0/8 | No |
| Zn–Sn–N C | 0.32400 | 0.29037 | 0.32762 | 0.32400 | +0.00000 | +0.00362 | -0.03363 | +0.00000 | 4/8 | 0/8 | No |
| Zn–Sn–N D | 0.41350 | 0.37925 | 0.42250 | 0.41350 | +0.00000 | +0.00900 | -0.03425 | +0.00000 | 4/8 | 0/8 | No |
| Co–Sn–Ta A | 0.07800 | 0.07463 | 0.08625 | 0.07800 | +0.00000 | +0.00825 | -0.00338 | +0.00000 | 5/8 | 0/8 | No |
| Co–Sn–Ta B | 0.01500 | 0.00125 | 0.00125 | 0.01500 | +0.00000 | -0.01375 | -0.01375 | +0.00000 | 7/8 | 0/8 | No |
| Co–Ni–Zn–O A | 0.68675 | 0.73400 | 0.73400 | 0.68675 | +0.00000 | +0.04725 | +0.04725 | +0.00000 | 7/8 | 0/8 | No |
| Co–Ni–Zn–O B | 0.21100 | 0.21100 | 0.21100 | 0.21100 | +0.00000 | +0.00000 | +0.00000 | +0.00000 | 8/8 | 0/8 | No |
| Co–Ni–Zn–O C | 0.06012 | 0.11575 | 0.11575 | 0.06012 | +0.00000 | +0.05562 | +0.05562 | +0.00000 | 8/8 | 0/8 | No |
| Co–Ni–Zn–O D | 0.09713 | 0.07088 | 0.09350 | 0.09713 | +0.00000 | -0.00362 | -0.02625 | +0.00000 | 2/8 | 0/8 | No |
| Co–Ni–Zn–O E | 0.07725 | 0.05588 | 0.07725 | 0.07725 | +0.00000 | +0.00000 | -0.02138 | +0.00000 | 2/8 | 0/8 | No |
| Co–Ni–Zn–O F | 0.00175 | 0.00375 | 0.00288 | 0.00175 | +0.00000 | +0.00112 | +0.00200 | +0.00000 | 4/8 | 0/8 | No |

| Group | Calibrated over composition (eV) | Calibrated over zero | Calibrated over raw | Calibrated pairing | Whole-material transfer |
|---|---:|---:|---:|---:|---|
| Zn–Sn–N | +0.00000 | +0.00316 | +0.02944 | +0.00000 | No |
| Co–Sn–Ta | +0.00000 | -0.00275 | -0.00856 | +0.00000 | No |
| Co–Ni–Zn–O | +0.00000 | +0.01673 | +0.00954 | +0.00000 | No |
| Equal tasks | +0.00000 | +0.00896 | +0.01316 | +0.00000 | — |
| Equal materials | +0.00000 | +0.00571 | +0.01014 | +0.00000 | — |

Cutoff selection uses clipped direct gains and requires positive pairing within both training materials. Application uses the held-out six-pair score and active-component flag. Each mapped control is scored independently. All reported optimization effects use confirmed simple regret at measurement 20 in original eV units. Practical gain requires more than 0.05 eV over composition and positive gains over raw and matching controls.

<details>
<summary>All policy means and omission comparisons</summary>

| Task | Composition | Raw | Raw map 1 | Raw map 2 | Raw map 3 | Raw map 4 | Zero | Zero map 1 | Zero map 2 | Zero map 3 | Zero map 4 | Calibrated | Calibrated map 1 | Calibrated map 2 | Calibrated map 3 | Calibrated map 4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Zn–Sn–N A | 0.18412 | 0.28325 | 0.24075 | 0.23662 | 0.25075 | 0.28325 | 0.18412 | 0.18412 | 0.18412 | 0.18412 | 0.18412 | 0.18412 | 0.18412 | 0.18412 | 0.18412 | 0.18412 |
| Zn–Sn–N B | 0.49262 | 0.57912 | 0.34087 | 0.51937 | 0.48612 | 0.54350 | 0.49262 | 0.34212 | 0.43137 | 0.51650 | 0.45137 | 0.49262 | 0.49262 | 0.49262 | 0.49262 | 0.49262 |
| Zn–Sn–N C | 0.32400 | 0.29037 | 0.36787 | 0.31725 | 0.32975 | 0.32087 | 0.32762 | 0.38662 | 0.32400 | 0.35162 | 0.32512 | 0.32400 | 0.32400 | 0.32400 | 0.32400 | 0.32400 |
| Zn–Sn–N D | 0.41350 | 0.37925 | 0.35963 | 0.29588 | 0.37813 | 0.39113 | 0.42250 | 0.41350 | 0.35600 | 0.41513 | 0.45338 | 0.41350 | 0.41350 | 0.41350 | 0.41350 | 0.41350 |
| Co–Sn–Ta A | 0.07800 | 0.07463 | 0.07863 | 0.08063 | 0.11225 | 0.11525 | 0.08625 | 0.07800 | 0.07800 | 0.08263 | 0.07800 | 0.07800 | 0.07800 | 0.07800 | 0.07800 | 0.07800 |
| Co–Sn–Ta B | 0.01500 | 0.00125 | 0.00075 | 0.00050 | 0.00075 | 0.00175 | 0.00125 | 0.00100 | 0.00100 | 0.00125 | 0.01525 | 0.01500 | 0.01500 | 0.01500 | 0.01500 | 0.01500 |
| Co–Ni–Zn–O A | 0.68675 | 0.73400 | 0.71400 | 0.71400 | 0.71400 | 0.71400 | 0.73400 | 0.71400 | 0.71400 | 0.71400 | 0.71400 | 0.68675 | 0.68675 | 0.68675 | 0.68675 | 0.68675 |
| Co–Ni–Zn–O B | 0.21100 | 0.21100 | 0.21100 | 0.21100 | 0.21100 | 0.21100 | 0.21100 | 0.21100 | 0.21100 | 0.21100 | 0.21100 | 0.21100 | 0.21100 | 0.21100 | 0.21100 | 0.21100 |
| Co–Ni–Zn–O C | 0.06012 | 0.11575 | 0.09400 | 0.08937 | 0.10425 | 0.11075 | 0.11575 | 0.09400 | 0.08937 | 0.10425 | 0.11075 | 0.06012 | 0.06012 | 0.06012 | 0.06012 | 0.06012 |
| Co–Ni–Zn–O D | 0.09713 | 0.07088 | 0.08575 | 0.10600 | 0.08963 | 0.08738 | 0.09350 | 0.09413 | 0.09700 | 0.09775 | 0.09763 | 0.09713 | 0.09713 | 0.09713 | 0.09713 | 0.09713 |
| Co–Ni–Zn–O E | 0.07725 | 0.05588 | 0.07938 | 0.05763 | 0.05625 | 0.07338 | 0.07725 | 0.09650 | 0.07725 | 0.07725 | 0.07725 | 0.07725 | 0.07725 | 0.07725 | 0.07725 | 0.07725 |
| Co–Ni–Zn–O F | 0.00175 | 0.00375 | 0.00638 | 0.01225 | 0.00800 | 0.00800 | 0.00288 | 0.00350 | 0.00513 | 0.00175 | 0.00263 | 0.00175 | 0.00175 | 0.00175 | 0.00175 | 0.00175 |

| Task | Final-regret contrast | Paired mean (eV) | Leave-one-start range | Leave-one-map range |
|---|---|---:|---:|---:|
| Zn–Sn–N A | calibrated minus raw pairing | +0.03041 | [+0.01618, +0.03475] | [+0.02500, +0.04054] |
| Zn–Sn–N A | calibrated minus raw shuffle regret | -0.06872 | [-0.09068, -0.02996] | [-0.07412, -0.05858] |
| Zn–Sn–N A | calibrated minus zero pairing | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N A | calibrated minus zero shuffle regret | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N A | Calibrated rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N A | Calibrated rule over fixed raw | +0.09912 | [+0.06471, +0.11329] | [+0.09912, +0.09912] |
| Zn–Sn–N A | Calibrated rule over zero cutoff | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N A | Calibrated rule over its matched controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N A | Fixed raw over composition | -0.09912 | [-0.11329, -0.06471] | [-0.09912, -0.09912] |
| Zn–Sn–N A | Fixed raw over its matched controls | -0.03041 | [-0.03475, -0.01618] | [-0.04054, -0.02500] |
| Zn–Sn–N A | zero minus raw pairing | +0.03041 | [+0.01618, +0.03475] | [+0.02500, +0.04054] |
| Zn–Sn–N A | zero minus raw shuffle regret | -0.06872 | [-0.09068, -0.02996] | [-0.07412, -0.05858] |
| Zn–Sn–N A | Zero cutoff over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N A | Zero cutoff over fixed raw | +0.09912 | [+0.06471, +0.11329] | [+0.09912, +0.09912] |
| Zn–Sn–N A | Zero cutoff over its matched controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N B | calibrated minus raw pairing | +0.10666 | [+0.05904, +0.17611] | [+0.06279, +0.13033] |
| Zn–Sn–N B | calibrated minus raw shuffle regret | +0.02016 | [-0.04125, +0.12186] | [-0.02371, +0.04383] |
| Zn–Sn–N B | calibrated minus zero pairing | +0.05728 | [+0.02129, +0.07918] | [+0.02621, +0.08433] |
| Zn–Sn–N B | calibrated minus zero shuffle regret | +0.05728 | [+0.02129, +0.07918] | [+0.02621, +0.08433] |
| Zn–Sn–N B | Calibrated rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N B | Calibrated rule over fixed raw | +0.08650 | [+0.01771, +0.14600] | [+0.08650, +0.08650] |
| Zn–Sn–N B | Calibrated rule over zero cutoff | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N B | Calibrated rule over its matched controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N B | Fixed raw over composition | -0.08650 | [-0.14600, -0.01771] | [-0.08650, -0.08650] |
| Zn–Sn–N B | Fixed raw over its matched controls | -0.10666 | [-0.17611, -0.05904] | [-0.13033, -0.06279] |
| Zn–Sn–N B | zero minus raw pairing | +0.04938 | [+0.01907, +0.11064] | [+0.02687, +0.06771] |
| Zn–Sn–N B | zero minus raw shuffle regret | -0.03713 | [-0.07979, +0.05639] | [-0.05963, -0.01879] |
| Zn–Sn–N B | Zero cutoff over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N B | Zero cutoff over fixed raw | +0.08650 | [+0.01771, +0.14600] | [+0.08650, +0.08650] |
| Zn–Sn–N B | Zero cutoff over its matched controls | -0.05728 | [-0.07918, -0.02129] | [-0.08433, -0.02621] |
| Zn–Sn–N C | calibrated minus raw pairing | -0.04356 | [-0.05625, +0.00614] | [-0.04913, -0.03225] |
| Zn–Sn–N C | calibrated minus raw shuffle regret | -0.00994 | [-0.03139, +0.01382] | [-0.01550, +0.00137] |
| Zn–Sn–N C | calibrated minus zero pairing | -0.01922 | [-0.03014, +0.00014] | [-0.02683, -0.00596] |
| Zn–Sn–N C | calibrated minus zero shuffle regret | -0.02284 | [-0.03714, -0.00400] | [-0.03046, -0.00958] |
| Zn–Sn–N C | Calibrated rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N C | Calibrated rule over fixed raw | -0.03363 | [-0.06114, +0.01871] | [-0.03363, -0.03363] |
| Zn–Sn–N C | Calibrated rule over zero cutoff | +0.00362 | [-0.01729, +0.02143] | [+0.00362, +0.00362] |
| Zn–Sn–N C | Calibrated rule over its matched controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N C | Fixed raw over composition | +0.03363 | [-0.01871, +0.06114] | [+0.03363, +0.03363] |
| Zn–Sn–N C | Fixed raw over its matched controls | +0.04356 | [-0.00614, +0.05625] | [+0.03225, +0.04913] |
| Zn–Sn–N C | zero minus raw pairing | -0.02434 | [-0.04746, +0.02811] | [-0.02733, -0.02146] |
| Zn–Sn–N C | zero minus raw shuffle regret | +0.01291 | [+0.00575, +0.01782] | [+0.00992, +0.01579] |
| Zn–Sn–N C | Zero cutoff over composition | -0.00362 | [-0.02143, +0.01729] | [-0.00362, -0.00362] |
| Zn–Sn–N C | Zero cutoff over fixed raw | -0.03725 | [-0.06529, +0.01457] | [-0.03725, -0.03725] |
| Zn–Sn–N C | Zero cutoff over its matched controls | +0.01922 | [-0.00014, +0.03014] | [+0.00596, +0.02683] |
| Zn–Sn–N D | calibrated minus raw pairing | +0.02306 | [+0.00779, +0.03611] | [+0.00296, +0.03471] |
| Zn–Sn–N D | calibrated minus raw shuffle regret | +0.05731 | [+0.03968, +0.06725] | [+0.03721, +0.06896] |
| Zn–Sn–N D | calibrated minus zero pairing | +0.01300 | [+0.00461, +0.02761] | [-0.00483, +0.02763] |
| Zn–Sn–N D | calibrated minus zero shuffle regret | +0.00400 | [-0.00568, +0.01732] | [-0.01383, +0.01863] |
| Zn–Sn–N D | Calibrated rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N D | Calibrated rule over fixed raw | -0.03425 | [-0.04757, -0.00357] | [-0.03425, -0.03425] |
| Zn–Sn–N D | Calibrated rule over zero cutoff | +0.00900 | [+0.00186, +0.01029] | [+0.00900, +0.00900] |
| Zn–Sn–N D | Calibrated rule over its matched controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N D | Fixed raw over composition | +0.03425 | [+0.00357, +0.04757] | [+0.03425, +0.03425] |
| Zn–Sn–N D | Fixed raw over its matched controls | -0.02306 | [-0.03611, -0.00779] | [-0.03471, -0.00296] |
| Zn–Sn–N D | zero minus raw pairing | +0.01006 | [+0.00050, +0.03150] | [+0.00708, +0.01550] |
| Zn–Sn–N D | zero minus raw shuffle regret | +0.05331 | [+0.04536, +0.06093] | [+0.05033, +0.05875] |
| Zn–Sn–N D | Zero cutoff over composition | -0.00900 | [-0.01029, -0.00186] | [-0.00900, -0.00900] |
| Zn–Sn–N D | Zero cutoff over fixed raw | -0.04325 | [-0.05486, -0.01386] | [-0.04325, -0.04325] |
| Zn–Sn–N D | Zero cutoff over its matched controls | -0.01300 | [-0.02761, -0.00461] | [-0.02763, +0.00483] |
| Co–Sn–Ta A | calibrated minus raw pairing | -0.02206 | [-0.02521, -0.01564] | [-0.02808, -0.01588] |
| Co–Sn–Ta A | calibrated minus raw shuffle regret | -0.01869 | [-0.02893, -0.00836] | [-0.02471, -0.01250] |
| Co–Sn–Ta A | calibrated minus zero pairing | +0.00709 | [-0.00164, +0.01079] | [+0.00671, +0.00825] |
| Co–Sn–Ta A | calibrated minus zero shuffle regret | -0.00116 | [-0.00236, +0.00193] | [-0.00154, +0.00000] |
| Co–Sn–Ta A | Calibrated rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta A | Calibrated rule over fixed raw | -0.00338 | [-0.01686, +0.00943] | [-0.00338, -0.00338] |
| Co–Sn–Ta A | Calibrated rule over zero cutoff | +0.00825 | [-0.00357, +0.01300] | [+0.00825, +0.00825] |
| Co–Sn–Ta A | Calibrated rule over its matched controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta A | Fixed raw over composition | +0.00338 | [-0.00943, +0.01686] | [+0.00338, +0.00338] |
| Co–Sn–Ta A | Fixed raw over its matched controls | +0.02206 | [+0.01564, +0.02521] | [+0.01588, +0.02808] |
| Co–Sn–Ta A | zero minus raw pairing | -0.02916 | [-0.03332, -0.02357] | [-0.03479, -0.02258] |
| Co–Sn–Ta A | zero minus raw shuffle regret | -0.01753 | [-0.02657, -0.01029] | [-0.02317, -0.01096] |
| Co–Sn–Ta A | Zero cutoff over composition | -0.00825 | [-0.01300, +0.00357] | [-0.00825, -0.00825] |
| Co–Sn–Ta A | Zero cutoff over fixed raw | -0.01162 | [-0.01329, +0.00000] | [-0.01162, -0.01162] |
| Co–Sn–Ta A | Zero cutoff over its matched controls | -0.00709 | [-0.01079, +0.00164] | [-0.00825, -0.00671] |
| Co–Sn–Ta B | calibrated minus raw pairing | +0.00031 | [+0.00018, +0.00043] | [+0.00017, +0.00058] |
| Co–Sn–Ta B | calibrated minus raw shuffle regret | +0.01406 | [+0.00007, +0.01629] | [+0.01392, +0.01433] |
| Co–Sn–Ta B | calibrated minus zero pairing | -0.00337 | [-0.00414, +0.00014] | [-0.00458, +0.00017] |
| Co–Sn–Ta B | calibrated minus zero shuffle regret | +0.01037 | [-0.00014, +0.01200] | [+0.00917, +0.01392] |
| Co–Sn–Ta B | Calibrated rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta B | Calibrated rule over fixed raw | -0.01375 | [-0.01600, +0.00029] | [-0.01375, -0.01375] |
| Co–Sn–Ta B | Calibrated rule over zero cutoff | -0.01375 | [-0.01600, +0.00029] | [-0.01375, -0.01375] |
| Co–Sn–Ta B | Calibrated rule over its matched controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta B | Fixed raw over composition | +0.01375 | [-0.00029, +0.01600] | [+0.01375, +0.01375] |
| Co–Sn–Ta B | Fixed raw over its matched controls | -0.00031 | [-0.00043, -0.00018] | [-0.00058, -0.00017] |
| Co–Sn–Ta B | zero minus raw pairing | +0.00369 | [+0.00021, +0.00432] | [+0.00042, +0.00483] |
| Co–Sn–Ta B | zero minus raw shuffle regret | +0.00369 | [+0.00021, +0.00432] | [+0.00042, +0.00483] |
| Co–Sn–Ta B | Zero cutoff over composition | +0.01375 | [-0.00029, +0.01600] | [+0.01375, +0.01375] |
| Co–Sn–Ta B | Zero cutoff over fixed raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta B | Zero cutoff over its matched controls | +0.00337 | [-0.00014, +0.00414] | [-0.00017, +0.00458] |
| Co–Ni–Zn–O A | calibrated minus raw pairing | +0.02000 | [+0.00000, +0.02286] | [+0.02000, +0.02000] |
| Co–Ni–Zn–O A | calibrated minus raw shuffle regret | -0.02725 | [-0.03114, +0.00000] | [-0.02725, -0.02725] |
| Co–Ni–Zn–O A | calibrated minus zero pairing | +0.02000 | [+0.00000, +0.02286] | [+0.02000, +0.02000] |
| Co–Ni–Zn–O A | calibrated minus zero shuffle regret | -0.02725 | [-0.03114, +0.00000] | [-0.02725, -0.02725] |
| Co–Ni–Zn–O A | Calibrated rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | Calibrated rule over fixed raw | +0.04725 | [+0.02286, +0.05400] | [+0.04725, +0.04725] |
| Co–Ni–Zn–O A | Calibrated rule over zero cutoff | +0.04725 | [+0.02286, +0.05400] | [+0.04725, +0.04725] |
| Co–Ni–Zn–O A | Calibrated rule over its matched controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | Fixed raw over composition | -0.04725 | [-0.05400, -0.02286] | [-0.04725, -0.04725] |
| Co–Ni–Zn–O A | Fixed raw over its matched controls | -0.02000 | [-0.02286, +0.00000] | [-0.02000, -0.02000] |
| Co–Ni–Zn–O A | zero minus raw pairing | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | zero minus raw shuffle regret | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | Zero cutoff over composition | -0.04725 | [-0.05400, -0.02286] | [-0.04725, -0.04725] |
| Co–Ni–Zn–O A | Zero cutoff over fixed raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | Zero cutoff over its matched controls | -0.02000 | [-0.02286, +0.00000] | [-0.02000, -0.02000] |
| Co–Ni–Zn–O B | calibrated minus raw pairing | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | calibrated minus raw shuffle regret | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | calibrated minus zero pairing | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | calibrated minus zero shuffle regret | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | Calibrated rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | Calibrated rule over fixed raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | Calibrated rule over zero cutoff | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | Calibrated rule over its matched controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | Fixed raw over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | Fixed raw over its matched controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | zero minus raw pairing | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | zero minus raw shuffle regret | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | Zero cutoff over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | Zero cutoff over fixed raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | Zero cutoff over its matched controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O C | calibrated minus raw pairing | +0.01616 | [+0.00525, +0.02136] | [+0.01275, +0.01988] |
| Co–Ni–Zn–O C | calibrated minus raw shuffle regret | -0.03947 | [-0.04746, -0.02746] | [-0.04287, -0.03575] |
| Co–Ni–Zn–O C | calibrated minus zero pairing | +0.01616 | [+0.00525, +0.02136] | [+0.01275, +0.01988] |
| Co–Ni–Zn–O C | calibrated minus zero shuffle regret | -0.03947 | [-0.04746, -0.02746] | [-0.04287, -0.03575] |
| Co–Ni–Zn–O C | Calibrated rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O C | Calibrated rule over fixed raw | +0.05562 | [+0.03271, +0.06357] | [+0.05562, +0.05562] |
| Co–Ni–Zn–O C | Calibrated rule over zero cutoff | +0.05562 | [+0.03271, +0.06357] | [+0.05562, +0.05562] |
| Co–Ni–Zn–O C | Calibrated rule over its matched controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O C | Fixed raw over composition | -0.05562 | [-0.06357, -0.03271] | [-0.05562, -0.05562] |
| Co–Ni–Zn–O C | Fixed raw over its matched controls | -0.01616 | [-0.02136, -0.00525] | [-0.01988, -0.01275] |
| Co–Ni–Zn–O C | zero minus raw pairing | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O C | zero minus raw shuffle regret | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O C | Zero cutoff over composition | -0.05562 | [-0.06357, -0.03271] | [-0.05562, -0.05562] |
| Co–Ni–Zn–O C | Zero cutoff over fixed raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O C | Zero cutoff over its matched controls | -0.01616 | [-0.02136, -0.00525] | [-0.01988, -0.01275] |
| Co–Ni–Zn–O D | calibrated minus raw pairing | -0.02131 | [-0.02968, -0.01050] | [-0.02346, -0.01671] |
| Co–Ni–Zn–O D | calibrated minus raw shuffle regret | +0.00494 | [-0.00339, +0.01493] | [+0.00279, +0.00954] |
| Co–Ni–Zn–O D | calibrated minus zero pairing | -0.00312 | [-0.00614, -0.00046] | [-0.00396, -0.00275] |
| Co–Ni–Zn–O D | calibrated minus zero shuffle regret | +0.00050 | [-0.00200, +0.00361] | [-0.00033, +0.00087] |
| Co–Ni–Zn–O D | Calibrated rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O D | Calibrated rule over fixed raw | -0.02625 | [-0.03929, -0.01271] | [-0.02625, -0.02625] |
| Co–Ni–Zn–O D | Calibrated rule over zero cutoff | -0.00362 | [-0.00414, +0.00000] | [-0.00362, -0.00362] |
| Co–Ni–Zn–O D | Calibrated rule over its matched controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O D | Fixed raw over composition | +0.02625 | [+0.01271, +0.03929] | [+0.02625, +0.02625] |
| Co–Ni–Zn–O D | Fixed raw over its matched controls | +0.02131 | [+0.01050, +0.02968] | [+0.01671, +0.02346] |
| Co–Ni–Zn–O D | zero minus raw pairing | -0.01819 | [-0.02611, -0.00436] | [-0.02013, -0.01371] |
| Co–Ni–Zn–O D | zero minus raw shuffle regret | +0.00444 | [-0.00396, +0.01436] | [+0.00250, +0.00892] |
| Co–Ni–Zn–O D | Zero cutoff over composition | +0.00362 | [+0.00000, +0.00414] | [+0.00362, +0.00362] |
| Co–Ni–Zn–O D | Zero cutoff over fixed raw | -0.02263 | [-0.03514, -0.00857] | [-0.02263, -0.02263] |
| Co–Ni–Zn–O D | Zero cutoff over its matched controls | +0.00312 | [+0.00046, +0.00614] | [+0.00275, +0.00396] |
| Co–Ni–Zn–O E | calibrated minus raw pairing | -0.01078 | [-0.01511, +0.00046] | [-0.01425, -0.00654] |
| Co–Ni–Zn–O E | calibrated minus raw shuffle regret | +0.01059 | [-0.00568, +0.02057] | [+0.00713, +0.01483] |
| Co–Ni–Zn–O E | calibrated minus zero pairing | -0.00481 | [-0.00550, +0.00000] | [-0.00642, +0.00000] |
| Co–Ni–Zn–O E | calibrated minus zero shuffle regret | -0.00481 | [-0.00550, +0.00000] | [-0.00642, +0.00000] |
| Co–Ni–Zn–O E | Calibrated rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O E | Calibrated rule over fixed raw | -0.02138 | [-0.03057, +0.00614] | [-0.02138, -0.02138] |
| Co–Ni–Zn–O E | Calibrated rule over zero cutoff | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O E | Calibrated rule over its matched controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O E | Fixed raw over composition | +0.02138 | [-0.00614, +0.03057] | [+0.02138, +0.02138] |
| Co–Ni–Zn–O E | Fixed raw over its matched controls | +0.01078 | [-0.00046, +0.01511] | [+0.00654, +0.01425] |
| Co–Ni–Zn–O E | zero minus raw pairing | -0.00597 | [-0.01000, +0.00596] | [-0.00783, -0.00213] |
| Co–Ni–Zn–O E | zero minus raw shuffle regret | +0.01541 | [-0.00018, +0.02057] | [+0.01354, +0.01925] |
| Co–Ni–Zn–O E | Zero cutoff over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O E | Zero cutoff over fixed raw | -0.02138 | [-0.03057, +0.00614] | [-0.02138, -0.02138] |
| Co–Ni–Zn–O E | Zero cutoff over its matched controls | +0.00481 | [+0.00000, +0.00550] | [+0.00000, +0.00642] |
| Co–Ni–Zn–O F | calibrated minus raw pairing | -0.00491 | [-0.00714, -0.00043] | [-0.00567, -0.00371] |
| Co–Ni–Zn–O F | calibrated minus raw shuffle regret | -0.00691 | [-0.00814, -0.00271] | [-0.00767, -0.00571] |
| Co–Ni–Zn–O F | calibrated minus zero pairing | -0.00038 | [-0.00196, +0.00129] | [-0.00088, +0.00025] |
| Co–Ni–Zn–O F | calibrated minus zero shuffle regret | -0.00150 | [-0.00196, +0.00000] | [-0.00200, -0.00088] |
| Co–Ni–Zn–O F | Calibrated rule over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O F | Calibrated rule over fixed raw | +0.00200 | [+0.00100, +0.00229] | [+0.00200, +0.00200] |
| Co–Ni–Zn–O F | Calibrated rule over zero cutoff | +0.00112 | [+0.00000, +0.00129] | [+0.00112, +0.00112] |
| Co–Ni–Zn–O F | Calibrated rule over its matched controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O F | Fixed raw over composition | -0.00200 | [-0.00229, -0.00100] | [-0.00200, -0.00200] |
| Co–Ni–Zn–O F | Fixed raw over its matched controls | +0.00491 | [+0.00043, +0.00714] | [+0.00371, +0.00567] |
| Co–Ni–Zn–O F | zero minus raw pairing | -0.00453 | [-0.00618, +0.00000] | [-0.00538, -0.00396] |
| Co–Ni–Zn–O F | zero minus raw shuffle regret | -0.00541 | [-0.00618, -0.00100] | [-0.00625, -0.00483] |
| Co–Ni–Zn–O F | Zero cutoff over composition | -0.00112 | [-0.00129, +0.00000] | [-0.00112, -0.00112] |
| Co–Ni–Zn–O F | Zero cutoff over fixed raw | +0.00088 | [+0.00000, +0.00100] | [+0.00088, +0.00088] |
| Co–Ni–Zn–O F | Zero cutoff over its matched controls | +0.00038 | [-0.00129, +0.00196] | [-0.00025, +0.00088] |

</details>

Each material is held out as a whole, with all of its tasks retained. All three materials come from the original HTEM archive. [Design](../studies/p5-cross-material-xrd-gate-calibration/DESIGN.md) · [Data provenance](../studies/p5-cross-material-xrd-gate-calibration/DATA_PROVENANCE.md) · [Independent review](../studies/p5-cross-material-xrd-gate-calibration/POST_RUN_REVIEW.md)

[Exact cutoff receipts](../studies/p5-cross-material-xrd-gate-calibration/result/evidence/calibration_folds.json) · [Terminal and omission evidence](../studies/p5-cross-material-xrd-gate-calibration/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0105-cross-material-xrd-gate-calibration.zip)
