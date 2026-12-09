# Experiment 68: Does stronger structural information improve optimization?

- Experiment number: **68**
- Experiment key: `study:p5-information-strength`
- Status: `science_complete`
- [Original report](../studies/p5-information-strength/FINDINGS.md)
- Original report SHA-256: `bc45d4059656c6719ab4088e8bcd426c9ea5f6571f2dc468fbf1e34893cf6df7`


Experiment 68 compared 0, 1 and 8 acquired structural fields across 512 fresh paired libraries. The eight-minus-zero terminal regret effect was +0.005278 (simultaneous interval [-0.015242, +0.026593]); the predefined 0.05-unit worthwhile gain was excluded. The eight-minus-one increment was +0.006151 ([-0.010916, +0.024031]), classified unresolved. All three policies completed twenty matched synthesis/property experiments. This synthetic study isolates a shared covariance mechanism under known kernels. Physical validation and applicability to other datasets remain open.

Independent audit: [independent_audit.json](../studies/p5-information-strength/independent_audit.json).

The property field, candidate geometry, six-point initial design and exact continuously updated mixture-EI policy are matched. Source counts are 0, 1 and 8 conditionally independent spatial fields sharing the unknown pattern; the single field is nested in the eight. Sources arrive only after the material's counted experiment is selected. Inference uses exact posterior model averaging, with property and structural likelihoods updated after every observation.

| Structural fields | Mean terminal regret | Terminal optimum count |
|---|---:|---:|
| 0 sources | 0.140818 | 359/512 |
| 1 source | 0.139945 | 360/512 |
| 8 sources | 0.146096 | 360/512 |

The single-minus-property effect is -0.000873, descriptive only. All 52 libraries initially containing the optimum were retained.

| Registered paired contrast | Mean | Simultaneous interval | Classification |
|---|---:|---|---|
| 8 − 0; worthwhile threshold −0.05 | +0.005278 | [-0.015242, +0.026593] | excluded |
| 8 − 1; incremental threshold 0 | +0.006151 | [-0.010916, +0.024031] | unresolved |

Both registered comparisons must pass for the combined worthwhile-and-incremental claim. Exclusion applies to the predefined gain margin; the direction of a smaller effect remains uncertain when its interval includes zero. The 8 − 1 contrast measures the additional effect of seven more structural fields.

![Full count curves and registered information-strength contrasts](../studies/p5-information-strength/e68_results.png)

## Mechanism diagnostics

| Sources | Entropy after 6 | Entropy after 20 | True-pattern log score after 6 | After 20 |
|---|---:|---:|---:|---:|
| 0 sources | 0.627593 | 0.000318509 | -0.638626 | -6.0473e-05 |
| 1 source | 0.57195 | 1.41532e-08 | -0.59053 | -8.29999e-10 |
| 8 sources | 0.310105 | 3.05312e-40 | -0.298299 | 0 |

Eight fields improved initial pattern identification, while the predefined worthwhile gain after twenty measurements was excluded. All three arms had nearly identified the pattern by the end. This is consistent with property-only learning catching up; isolating the cause of the small terminal effect requires a separate intervention. Entropy and evaluator-only pattern scores describe learning. Initial locations match; later adaptive locations can differ.

## Paired outcomes and limits

8 versus 0 sources: better/tied/worse = 35/447/30.

8 versus 1 sources: better/tied/worse = 28/462/22.

1 versus 0 sources: better/tied/worse = 20/469/23.

All adverse, tied and ceiling cases remain. Complete trajectories are secondary and cannot replace the endpoint after twenty measurements. The paired-library percentile intervals have approximate simultaneous coverage. The 512-library cohort determines precision; power depends on the variability of paired outcomes.

Eight independent GP fields are an idealized information-strength intervention. Transfer to experimental spectra requires validating dependence among characterization channels and learning the covariance relation from measured data. The present result concerns the fixed EI policy, known kernels and shared-pattern mechanism; broader dataset conditions and physical causation remain open.
