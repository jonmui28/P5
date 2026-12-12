# Experiment 99: Can six acquired pairs guide XRD use on measured search tasks?

- Experiment number: **99**
- Experiment key: `study:p5-measured-six-pair-xrd-use`
- Status: `science_complete`
- [Original report](../studies/p5-measured-six-pair-xrd-use/FINDINGS.md)
- Original report SHA-256: `fde2105bb1b580bffd516cc3e962b317d164c82e77f8de26bbe1443cd3df1640`

Experiment 99 compared the six-pair XRD decision rule with fixed policies on 12 previously studied measured tasks in three material cohorts. Composition EI left more than 0.05 eV of regret in 9 tasks. The gate met all three practical margins in 0 tasks, retaining the result through every single-start omission in 0 and every single-map omission in 0. Always-use raw XRD met its own direct and pairing margins in 2 tasks. The intact gate used raw XRD in 38 of 96 starts. In Zn–Sn–N, equal-pool gains were -0.00956 eV over composition, -0.04147 eV over always-use raw and -0.01494 eV over matched gates. In Co–Sn–Ta, equal-pool gains were -0.02369 eV over composition, -0.01106 eV over always-use raw and -0.02641 eV over matched gates. In Co–Ni–Zn–O, equal-pool gains were +0.00356 eV over composition, +0.00142 eV over always-use raw and -0.00208 eV over matched gates.

![Composition regret and final-regret gains by archived search task](../studies/p5-measured-six-pair-xrd-use/e99_results.png)

The dashed line marks 0.05 eV of composition-only final regret. Positive effects favor the gate. All regrets refer to observation 20.

| Task | Composition regret (eV) | Always-use raw regret | Gate regret | Gate over composition | Gate over raw | Gate over its controls | Intact used XRD | Controls used XRD | Gate practical | Raw practical |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Zn–Sn–N A | 0.31587 | 0.22662 | 0.31587 | +0.00000 | -0.08925 | -0.01588 | 0/8 | 3/32 | No | Yes |
| Zn–Sn–N B | 0.24950 | 0.30887 | 0.34537 | -0.09588 | -0.03650 | -0.08741 | 3/8 | 15/32 | No | No |
| Zn–Sn–N C | 0.39650 | 0.30825 | 0.33887 | +0.05762 | -0.03062 | +0.03034 | 3/8 | 10/32 | No | Yes |
| Zn–Sn–N D | 0.35013 | 0.34063 | 0.35013 | +0.00000 | -0.00950 | +0.01319 | 2/8 | 17/32 | No | No |
| Co–Sn–Ta A | 0.64787 | 0.67238 | 0.69450 | -0.04663 | -0.02212 | -0.05206 | 3/8 | 13/32 | No | No |
| Co–Sn–Ta B | 0.00225 | 0.00300 | 0.00300 | -0.00075 | +0.00000 | -0.00075 | 5/8 | 8/32 | No | No |
| Co–Ni–Zn–O A | 0.65437 | 0.65437 | 0.65437 | +0.00000 | +0.00000 | +0.00000 | 4/8 | 17/32 | No | No |
| Co–Ni–Zn–O B | 0.22012 | 0.21100 | 0.21100 | +0.00912 | +0.00000 | +0.00000 | 6/8 | 28/32 | No | No |
| Co–Ni–Zn–O C | 0.10937 | 0.08537 | 0.08537 | +0.02400 | +0.00000 | -0.00131 | 8/8 | 32/32 | No | No |
| Co–Ni–Zn–O D | 0.09088 | 0.10263 | 0.09088 | +0.00000 | +0.01175 | +0.00000 | 0/8 | 0/32 | No | No |
| Co–Ni–Zn–O E | 0.04875 | 0.06362 | 0.06225 | -0.01350 | +0.00137 | -0.01350 | 2/8 | 1/32 | No | No |
| Co–Ni–Zn–O F | 0.00813 | 0.00175 | 0.00638 | +0.00175 | -0.00463 | +0.00231 | 2/8 | 12/32 | No | No |

| Cohort | Gate over composition (eV) | Gate over raw (eV) | Gate over own controls (eV) |
|---|---:|---:|---:|
| Zn–Sn–N | -0.00956 | -0.04147 | -0.01494 |
| Co–Sn–Ta | -0.02369 | -0.01106 | -0.02641 |
| Co–Ni–Zn–O | +0.00356 | +0.00142 | -0.00208 |

Each material cohort weights its fixed tasks equally. The decision uses only the six acquired pairs and is frozen for fourteen more acquisitions. Each mapped gate decides independently from its own donor pairs. The registered gate criterion requires a gain above 0.05 eV over composition and positive gains over always-use raw and the mean of the matched gated controls. The fixed raw criterion requires a gain above 0.05 eV over composition and a positive gain over its own mapped controls.

<details>
<summary>All policy means, paired gains and single-omission ranges</summary>

All policy means in this table are final regrets in eV.

| Task | Composition | Raw | Raw map 1 | Raw map 2 | Raw map 3 | Raw map 4 | Gate | Gate map 1 | Gate map 2 | Gate map 3 | Gate map 4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Zn–Sn–N A | 0.31587 | 0.22662 | 0.30075 | 0.20987 | 0.18412 | 0.24150 | 0.31587 | 0.28400 | 0.31587 | 0.28425 | 0.31587 |
| Zn–Sn–N B | 0.24950 | 0.30887 | 0.32275 | 0.21262 | 0.32162 | 0.21462 | 0.34537 | 0.28000 | 0.23025 | 0.26550 | 0.25612 |
| Zn–Sn–N C | 0.39650 | 0.30825 | 0.35200 | 0.36275 | 0.37500 | 0.33225 | 0.33887 | 0.34712 | 0.38375 | 0.37300 | 0.37300 |
| Zn–Sn–N D | 0.35013 | 0.34063 | 0.33325 | 0.37538 | 0.31850 | 0.34038 | 0.35013 | 0.35488 | 0.36700 | 0.36913 | 0.36225 |
| Co–Sn–Ta A | 0.64787 | 0.67237 | 0.69562 | 0.34500 | 0.69913 | 0.34788 | 0.69450 | 0.64787 | 0.64787 | 0.64787 | 0.62613 |
| Co–Sn–Ta B | 0.00225 | 0.00300 | 0.00225 | 0.00175 | 0.00300 | 0.00300 | 0.00300 | 0.00225 | 0.00225 | 0.00225 | 0.00225 |
| Co–Ni–Zn–O A | 0.65437 | 0.65437 | 0.65437 | 0.65437 | 0.59475 | 0.65437 | 0.65437 | 0.65437 | 0.65437 | 0.65437 | 0.65437 |
| Co–Ni–Zn–O B | 0.22012 | 0.21100 | 0.21100 | 0.21100 | 0.21100 | 0.21100 | 0.21100 | 0.21100 | 0.21100 | 0.21100 | 0.21100 |
| Co–Ni–Zn–O C | 0.10937 | 0.08537 | 0.08087 | 0.08625 | 0.07875 | 0.09037 | 0.08537 | 0.08087 | 0.08625 | 0.07875 | 0.09037 |
| Co–Ni–Zn–O D | 0.09088 | 0.10263 | 0.10075 | 0.11313 | 0.10450 | 0.09725 | 0.09088 | 0.09088 | 0.09088 | 0.09088 | 0.09088 |
| Co–Ni–Zn–O E | 0.04875 | 0.06362 | 0.07525 | 0.08225 | 0.06238 | 0.05488 | 0.06225 | 0.04875 | 0.04875 | 0.04875 | 0.04875 |
| Co–Ni–Zn–O F | 0.00813 | 0.00175 | 0.00488 | 0.00350 | 0.01425 | 0.00438 | 0.00638 | 0.00638 | 0.00613 | 0.01525 | 0.00700 |

| Task | Final-regret contrast | Mean (eV) | Leave-one-start range | Leave-one-map range |
|---|---|---:|---:|---:|
| Zn–Sn–N A | Gate over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N A | Gate over always-use raw | -0.08925 | [-0.12114, -0.05343] | [-0.08925, -0.08925] |
| Zn–Sn–N A | Always-use raw over composition | +0.08925 | [+0.05343, +0.12114] | [+0.08925, +0.08925] |
| Zn–Sn–N A | Gate over its local controls | -0.01588 | [-0.01814, -0.00904] | [-0.02117, -0.01054] |
| Zn–Sn–N A | Always-use raw over its local controls | +0.00744 | [-0.01100, +0.03279] | [-0.01479, +0.02408] |
| Zn–Sn–N A | Gate minus always-use pairing gain | -0.02331 | [-0.05093, +0.00046] | [-0.03667, +0.00425] |
| Zn–Sn–N A | Gated minus raw mapped regret | +0.06594 | [+0.04629, +0.08971] | [+0.05258, +0.09350] |
| Zn–Sn–N B | Gate over composition | -0.09588 | [-0.10957, -0.04629] | [-0.09588, -0.09588] |
| Zn–Sn–N B | Gate over always-use raw | -0.03650 | [-0.04171, -0.02157] | [-0.03650, -0.03650] |
| Zn–Sn–N B | Always-use raw over composition | -0.05938 | [-0.08800, -0.00457] | [-0.05938, -0.05938] |
| Zn–Sn–N B | Gate over its local controls | -0.08741 | [-0.09989, -0.03021] | [-0.09475, -0.07817] |
| Zn–Sn–N B | Always-use raw over its local controls | -0.04097 | [-0.08761, +0.02286] | [-0.05925, -0.02254] |
| Zn–Sn–N B | Gate minus always-use pairing gain | -0.04644 | [-0.05593, -0.01229] | [-0.06358, -0.03104] |
| Zn–Sn–N B | Gated minus raw mapped regret | -0.00994 | [-0.03436, +0.02300] | [-0.02708, +0.00546] |
| Zn–Sn–N C | Gate over composition | +0.05762 | [+0.03086, +0.06586] | [+0.05762, +0.05762] |
| Zn–Sn–N C | Gate over always-use raw | -0.03062 | [-0.04257, +0.00529] | [-0.03062, -0.03062] |
| Zn–Sn–N C | Always-use raw over composition | +0.08825 | [+0.06057, +0.10843] | [+0.08825, +0.08825] |
| Zn–Sn–N C | Gate over its local controls | +0.03034 | [+0.01250, +0.03468] | [+0.02550, +0.03771] |
| Zn–Sn–N C | Always-use raw over its local controls | +0.04725 | [+0.03364, +0.06400] | [+0.04075, +0.05500] |
| Zn–Sn–N C | Gate minus always-use pairing gain | -0.01691 | [-0.02932, -0.00425] | [-0.02592, -0.01071] |
| Zn–Sn–N C | Gated minus raw mapped regret | +0.01372 | [-0.00954, +0.02432] | [+0.00471, +0.01992] |
| Zn–Sn–N D | Gate over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Zn–Sn–N D | Gate over always-use raw | -0.00950 | [-0.03429, +0.01386] | [-0.00950, -0.00950] |
| Zn–Sn–N D | Always-use raw over composition | +0.00950 | [-0.01386, +0.03429] | [+0.00950, +0.00950] |
| Zn–Sn–N D | Gate over its local controls | +0.01319 | [+0.00407, +0.01507] | [+0.01125, +0.01600] |
| Zn–Sn–N D | Always-use raw over its local controls | +0.00125 | [-0.00957, +0.01943] | [-0.00992, +0.00904] |
| Zn–Sn–N D | Gate minus always-use pairing gain | +0.01194 | [-0.00707, +0.02179] | [+0.00221, +0.02188] |
| Zn–Sn–N D | Gated minus raw mapped regret | +0.02144 | [-0.00536, +0.02721] | [+0.01171, +0.03138] |
| Co–Sn–Ta A | Gate over composition | -0.04663 | [-0.05329, +0.00000] | [-0.04663, -0.04663] |
| Co–Sn–Ta A | Gate over always-use raw | -0.02212 | [-0.02614, +0.00086] | [-0.02212, -0.02212] |
| Co–Sn–Ta A | Always-use raw over composition | -0.02450 | [-0.05414, +0.02529] | [-0.02450, -0.02450] |
| Co–Sn–Ta A | Gate over its local controls | -0.05206 | [-0.05950, -0.00621] | [-0.05388, -0.04663] |
| Co–Sn–Ta A | Always-use raw over its local controls | -0.15047 | [-0.18696, -0.03964] | [-0.20954, -0.09150] |
| Co–Sn–Ta A | Gate minus always-use pairing gain | +0.09841 | [-0.01986, +0.13311] | [+0.03762, +0.15567] |
| Co–Sn–Ta A | Gated minus raw mapped regret | +0.12053 | [+0.00543, +0.13839] | [+0.05975, +0.17779] |
| Co–Sn–Ta B | Gate over composition | -0.00075 | [-0.00086, +0.00000] | [-0.00075, -0.00075] |
| Co–Sn–Ta B | Gate over always-use raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Sn–Ta B | Always-use raw over composition | -0.00075 | [-0.00086, +0.00000] | [-0.00075, -0.00075] |
| Co–Sn–Ta B | Gate over its local controls | -0.00075 | [-0.00086, +0.00000] | [-0.00075, -0.00075] |
| Co–Sn–Ta B | Always-use raw over its local controls | -0.00050 | [-0.00057, -0.00014] | [-0.00067, -0.00025] |
| Co–Sn–Ta B | Gate minus always-use pairing gain | -0.00025 | [-0.00043, +0.00014] | [-0.00050, -0.00008] |
| Co–Sn–Ta B | Gated minus raw mapped regret | -0.00025 | [-0.00043, +0.00014] | [-0.00050, -0.00008] |
| Co–Ni–Zn–O A | Gate over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | Gate over always-use raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | Always-use raw over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | Gate over its local controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O A | Always-use raw over its local controls | -0.01491 | [-0.01704, +0.00000] | [-0.01988, +0.00000] |
| Co–Ni–Zn–O A | Gate minus always-use pairing gain | +0.01491 | [+0.00000, +0.01704] | [+0.00000, +0.01988] |
| Co–Ni–Zn–O A | Gated minus raw mapped regret | +0.01491 | [+0.00000, +0.01704] | [+0.00000, +0.01988] |
| Co–Ni–Zn–O B | Gate over composition | +0.00912 | [+0.00000, +0.01043] | [+0.00912, +0.00912] |
| Co–Ni–Zn–O B | Gate over always-use raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | Always-use raw over composition | +0.00912 | [+0.00000, +0.01043] | [+0.00912, +0.00912] |
| Co–Ni–Zn–O B | Gate over its local controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | Always-use raw over its local controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | Gate minus always-use pairing gain | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O B | Gated minus raw mapped regret | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O C | Gate over composition | +0.02400 | [+0.01257, +0.03543] | [+0.02400, +0.02400] |
| Co–Ni–Zn–O C | Gate over always-use raw | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O C | Always-use raw over composition | +0.02400 | [+0.01257, +0.03543] | [+0.02400, +0.02400] |
| Co–Ni–Zn–O C | Gate over its local controls | -0.00131 | [-0.00482, +0.00779] | [-0.00342, +0.00046] |
| Co–Ni–Zn–O C | Always-use raw over its local controls | -0.00131 | [-0.00482, +0.00779] | [-0.00342, +0.00046] |
| Co–Ni–Zn–O C | Gate minus always-use pairing gain | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O C | Gated minus raw mapped regret | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O D | Gate over composition | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O D | Gate over always-use raw | +0.01175 | [+0.00271, +0.01686] | [+0.01175, +0.01175] |
| Co–Ni–Zn–O D | Always-use raw over composition | -0.01175 | [-0.01686, -0.00271] | [-0.01175, -0.01175] |
| Co–Ni–Zn–O D | Gate over its local controls | +0.00000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Co–Ni–Zn–O D | Always-use raw over its local controls | +0.00128 | [-0.00168, +0.00364] | [-0.00179, +0.00350] |
| Co–Ni–Zn–O D | Gate minus always-use pairing gain | -0.00128 | [-0.00364, +0.00168] | [-0.00350, +0.00179] |
| Co–Ni–Zn–O D | Gated minus raw mapped regret | -0.01303 | [-0.01661, -0.00104] | [-0.01525, -0.00996] |
| Co–Ni–Zn–O E | Gate over composition | -0.01350 | [-0.02157, +0.00614] | [-0.01350, -0.01350] |
| Co–Ni–Zn–O E | Gate over always-use raw | +0.00137 | [-0.01271, +0.00814] | [+0.00137, +0.00137] |
| Co–Ni–Zn–O E | Always-use raw over composition | -0.01487 | [-0.02357, +0.00457] | [-0.01487, -0.01487] |
| Co–Ni–Zn–O E | Gate over its local controls | -0.01350 | [-0.02157, +0.00614] | [-0.01350, -0.01350] |
| Co–Ni–Zn–O E | Always-use raw over its local controls | +0.00506 | [-0.00504, +0.01768] | [+0.00054, +0.00967] |
| Co–Ni–Zn–O E | Gate minus always-use pairing gain | -0.01856 | [-0.03107, -0.01039] | [-0.02317, -0.01404] |
| Co–Ni–Zn–O E | Gated minus raw mapped regret | -0.01994 | [-0.02279, -0.01311] | [-0.02454, -0.01542] |
| Co–Ni–Zn–O F | Gate over composition | +0.00175 | [+0.00100, +0.00200] | [+0.00175, +0.00175] |
| Co–Ni–Zn–O F | Gate over always-use raw | -0.00463 | [-0.00529, -0.00300] | [-0.00463, -0.00463] |
| Co–Ni–Zn–O F | Always-use raw over composition | +0.00638 | [+0.00500, +0.00729] | [+0.00638, +0.00638] |
| Co–Ni–Zn–O F | Gate over its local controls | +0.00231 | [+0.00161, +0.00264] | [+0.00013, +0.00317] |
| Co–Ni–Zn–O F | Always-use raw over its local controls | +0.00500 | [+0.00239, +0.00671] | [+0.00250, +0.00608] |
| Co–Ni–Zn–O F | Gate minus always-use pairing gain | -0.00269 | [-0.00407, -0.00079] | [-0.00292, -0.00237] |
| Co–Ni–Zn–O F | Gated minus raw mapped regret | +0.00194 | [+0.00121, +0.00229] | [+0.00171, +0.00225] |

</details>

The eight starts per task compare policies on fixed measured surfaces. The gate is a plug-in score with a fixed cutoff. The same rule and all tasks were retained across the three cohorts. [Design](../studies/p5-measured-six-pair-xrd-use/DESIGN.md) · [Data provenance](../studies/p5-measured-six-pair-xrd-use/DATA_PROVENANCE.md) · [Independent review](../studies/p5-measured-six-pair-xrd-use/POST_RUN_REVIEW.md)

[Exact terminal and omission evidence](../studies/p5-measured-six-pair-xrd-use/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0099-measured-six-pair-xrd-use.zip)
