# Experiment 100: Does the six-pair XRD decision rule transfer to unused Cr–Mn–O depositions?

- Experiment number: **100**
- Experiment key: `study:p5-crmno-six-pair-xrd-use`
- Status: `science_complete`
- [Original report](../studies/p5-crmno-six-pair-xrd-use/FINDINGS.md)
- Original report SHA-256: `23eadcd0ffca899bbef1b5d97c0aaab5dc73945f369db333ff1984fd981d7ad9`

Experiment 100 tested the frozen six-pair XRD decision rule on two 175-site Cr–Mn–O tasks with unused depositions. Composition EI left more than 0.05 eV of regret in 1 of two tasks. The gate met all three practical margins in 0 of two tasks, retaining the result through every single-start omission in 0 and every single-map omission in 0. Always-use raw XRD met its own direct and pairing margins in 0 of two tasks. The intact gate used raw XRD in 23 of 32 starts. In Cr–Mn–O, equal-pool gains were -0.00722 eV over composition, +0.00094 eV over always-use raw and -0.00584 eV over matched gates.

![Composition regret and final-regret gains by archived search task](../studies/p5-crmno-six-pair-xrd-use/e100_results.png)

The dashed line marks 0.05 eV of composition-only final regret. Positive effects favor the gate. All regrets refer to observation 20.

| Task | Composition regret (eV) | Always-use raw regret | Gate regret | Gate over composition | Gate over raw | Gate over its controls | Intact used XRD | Controls used XRD | Gate practical | Raw practical |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Cr–Mn–O A | 0.08919 | 0.09706 | 0.09444 | -0.00525 | +0.00262 | -0.00553 | 8/16 | 29/64 | No | No |
| Cr–Mn–O B | 0.01287 | 0.02131 | 0.02206 | -0.00919 | -0.00075 | -0.00616 | 15/16 | 56/64 | No | No |

| Cohort | Gate over composition (eV) | Gate over raw (eV) | Gate over own controls (eV) |
|---|---:|---:|---:|
| Cr–Mn–O | -0.00722 | +0.00094 | -0.00584 |

| Task | Always-use raw finishes better | Composition finishes better | Exact tie | Gate skips a better raw branch | Gate uses raw when composition is better |
|---|---:|---:|---:|---:|---:|
| Cr–Mn–O A | 4 | 4 | 8 | 2 | 3 |
| Cr–Mn–O B | 8 | 6 | 2 | 1 | 6 |

Branch diagnostics compare the two fixed final outcomes on the same starts after execution.

The two pools receive equal weight. The decision uses only the six acquired pairs and is frozen for fourteen more acquisitions. Each mapped gate decides independently from its own donor pairs. The registered gate criterion requires a gain above 0.05 eV over composition and positive gains over always-use raw and the mean of the matched gated controls. The fixed raw criterion requires a gain above 0.05 eV over composition and a positive gain over its own mapped controls.

<details>
<summary>All policy means, paired gains and single-omission ranges</summary>

All policy means in this table are final regrets in eV.

| Task | Composition | Raw | Raw map 1 | Raw map 2 | Raw map 3 | Raw map 4 | Gate | Gate map 1 | Gate map 2 | Gate map 3 | Gate map 4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Cr–Mn–O A | 0.08919 | 0.09706 | 0.09363 | 0.09213 | 0.08600 | 0.07706 | 0.09444 | 0.09700 | 0.08888 | 0.08375 | 0.08600 |
| Cr–Mn–O B | 0.01287 | 0.02131 | 0.01031 | 0.02288 | 0.02631 | 0.00794 | 0.02206 | 0.01031 | 0.02013 | 0.02350 | 0.00969 |

| Task | Final-regret contrast | Mean (eV) | Leave-one-start range | Leave-one-map range |
|---|---|---:|---:|---:|
| Cr–Mn–O A | Gate over composition | -0.00525 | [-0.00960, +0.00300] | [-0.00525, -0.00525] |
| Cr–Mn–O A | Gate over always-use raw | +0.00262 | [-0.00580, +0.00620] | [+0.00262, +0.00262] |
| Cr–Mn–O A | Always-use raw over composition | -0.00787 | [-0.01240, +0.00020] | [-0.00787, -0.00787] |
| Cr–Mn–O A | Gate over its local controls | -0.00553 | [-0.00817, -0.00170] | [-0.00823, -0.00381] |
| Cr–Mn–O A | Always-use raw over its local controls | -0.00986 | [-0.01278, -0.00632] | [-0.01200, -0.00648] |
| Cr–Mn–O A | Gate minus always-use pairing gain | +0.00433 | [+0.00202, +0.00582] | [+0.00192, +0.00598] |
| Cr–Mn–O A | Gated minus raw mapped regret | +0.00170 | [-0.00232, +0.00947] | [-0.00071, +0.00335] |
| Cr–Mn–O B | Gate over composition | -0.00919 | [-0.01120, -0.00553] | [-0.00919, -0.00919] |
| Cr–Mn–O B | Gate over always-use raw | -0.00075 | [-0.00080, +0.00000] | [-0.00075, -0.00075] |
| Cr–Mn–O B | Always-use raw over composition | -0.00844 | [-0.01040, -0.00473] | [-0.00844, -0.00844] |
| Cr–Mn–O B | Gate over its local controls | -0.00616 | [-0.00740, -0.00287] | [-0.00869, -0.00408] |
| Cr–Mn–O B | Always-use raw over its local controls | -0.00445 | [-0.00558, -0.00255] | [-0.00760, -0.00148] |
| Cr–Mn–O B | Gate minus always-use pairing gain | -0.00170 | [-0.00185, -0.00018] | [-0.00260, -0.00108] |
| Cr–Mn–O B | Gated minus raw mapped regret | -0.00095 | [-0.00160, +0.00062] | [-0.00185, -0.00033] |

</details>

The sixteen starts per task compare policies on fixed measured surfaces. The gate is a plug-in score with a fixed cutoff. The same rule and both tasks were retained on the unused Cr–Mn–O specimens. [Design](../studies/p5-crmno-six-pair-xrd-use/DESIGN.md) · [Data provenance](../studies/p5-crmno-six-pair-xrd-use/DATA_PROVENANCE.md) · [Independent review](../studies/p5-crmno-six-pair-xrd-use/POST_RUN_REVIEW.md)

[Exact terminal and omission evidence](../studies/p5-crmno-six-pair-xrd-use/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0100-crmno-six-pair-xrd-use.zip)
