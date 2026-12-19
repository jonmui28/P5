# Experiment 186: Does choosing paid alloy comparisons by relaxation similarity improve composition search?

- Experiment number: **186**
- Experiment key: `study:p5-displacement-selected-pairwise-ranking`
- Status: `science_complete`
- [Original report](../studies/p5-displacement-selected-pairwise-ranking/FINDINGS.md)
- Original report SHA-256: `a423851cefa5fc247432f785ad3eae491062e8d73f1484fb2a254cba8178725e`


At the primary endpoint of 40 evaluations, the intact ranker did not meet the structural attribution criteria. Mean gain against archived EI was -2.45 meV/atom. Reassignment qualified at least five times in 47/48 panels (36 required). Over evaluations 13–20, the intact ranker did not meet the structural attribution criteria. Mean gain against archived EI was 0.80 meV/atom. Reassignment qualified at least five times in 23/48 panels (36 required). Inference covers starting-set variation on this fixed calculated alloy archive.

| Endpoint | Comparator | Mean gain | Adjusted interval | Maximum attainable gain | Margin assessment |
|---|---|---:|---:|---:|---|
| early | nominal | 2.850 | [-9.291, 14.289] | 75.730 | excluded (20) |
| early | reassigned | 9.695 | [-1.474, 21.024] | 82.575 | unresolved (0) |
| early | e181 | 0.800 | [-9.644, 12.681] | 73.680 | excluded (20) |
| terminal | nominal | -1.161 | [-6.718, 3.093] | 1.734 | excluded (20) |
| terminal | reassigned | -0.989 | [-5.376, 1.596] | 1.906 | unresolved (0) |
| terminal | e181 | -2.452 | [-7.473, 0.000] | 0.443 | excluded (20) |

Development early mean regret was 64.602 for the nominal ranker and 70.430 for EI. Their minimum was 64.602 meV/atom (above the 20 meV/atom margin). All 48 evaluation panels contributed to both endpoints.

At paid count 12, intact ranking improved pairwise accuracy with the same proposal in 10/48 comparable panels against nominal. At paid count 12, intact ranking improved pairwise accuracy with the same proposal in 9/48 comparable panels against reassigned. At paid count 20, intact ranking improved pairwise accuracy with the same proposal in 8/48 comparable panels against nominal. At paid count 20, intact ranking improved pairwise accuracy with the same proposal in 4/48 comparable panels against reassigned. These comparisons measure ordering within the common eight-candidate shortlist. They cannot identify an effect of the cutoff.

[Numerical results](../studies/p5-displacement-selected-pairwise-ranking/summary.json) · [Independent audit](../studies/p5-displacement-selected-pairwise-ranking/independent_audit.json) · [Source data](https://doi.org/10.5281/zenodo.10854500)
