# Experiment 71: Can acquired XRD improve optical-gap optimization across HTEM wafers?

- Experiment number: **71**
- Experiment key: `study:p5-htem-xrd-bridge`
- Status: `science_complete`
- [Original report](../studies/p5-htem-xrd-bridge/FINDINGS.md)
- Original report SHA-256: `c87977ed58b2066077cd64be2e06584c8db190e4dff1cade9162a631c2a1da8b`

Experiment 71 completed measured HTEM and controlled spectral-readout replays with twenty matched measurements. Wafer 6701 intact-minus-composition regret -0.079813 eV and intact-minus-local-shuffle -0.159625 eV (combined descriptive criterion met). All of its mean gain over composition comes from one of sixteen starts, with 15 terminal ties. Wafer 7269 intact-minus-composition regret +0.011000 eV and intact-minus-local-shuffle +0.011000 eV (combined descriptive criterion unmet). The adverse mean difference comes from one start, with 15 terminal ties. Composition reaches the recorded optimum in 15/16 starts. In the synthetic benchmark, the worthwhile visible-source gain was excluded, its independent-readout contrast was unresolved, and its visibility contrast was unresolved. Measured conclusions describe fixed starts on two related wafers. Synthetic conclusions concern the registered generator and fitted model.

Independent reconstruction: [independent_audit.json](../studies/p5-htem-xrd-bridge/independent_audit.json).

Each policy acquires six initial specimens and fourteen adaptive specimens. XRD enters only after selection. The measured objective maximizes recorded direct Tauc gap. The fitted direct-coupling Gaussian process uses history-only PCA1 and fold-refitted property predictive density to select its cross-output loading.

## Measured wafer 6701

| Policy | Mean regret after 20 measurements (eV) |
|---|---:|
| Composition | 0.327188 |
| Intact XRD | 0.247375 |
| Local-shuffled XRD | 0.407000 |

| Descriptive contrast | Mean (eV) | Strict criterion | Result |
|---|---:|---:|---|
| Intact − composition | -0.079813 | < -0.05 | met |
| Intact − local shuffle | -0.159625 | < +0.00 | met |

| Start | Composition regret | Intact XRD regret | Local-shuffled regret |
|---|---:|---:|---:|
| 1 | 0.000000 | 0.000000 | 0.000000 |
| 2 | 0.702000 | 0.702000 | 0.702000 |
| 3 | 0.000000 | 0.000000 | 0.000000 |
| 4 | 1.277000 | 0.000000 | 1.277000 |
| 5 | 0.000000 | 0.000000 | 0.000000 |
| 6 | 0.000000 | 0.000000 | 1.277000 |
| 7 | 1.277000 | 1.277000 | 1.277000 |
| 8 | 0.000000 | 0.000000 | 0.000000 |
| 9 | 0.000000 | 0.000000 | 0.000000 |
| 10 | 0.000000 | 0.000000 | 0.000000 |
| 11 | 0.000000 | 0.000000 | 0.000000 |
| 12 | 0.000000 | 0.000000 | 0.000000 |
| 13 | 1.277000 | 1.277000 | 1.277000 |
| 14 | 0.000000 | 0.000000 | 0.000000 |
| 15 | 0.702000 | 0.702000 | 0.702000 |
| 16 | 0.000000 | 0.000000 | 0.000000 |

Intact versus composition: 1 better, 15 tied and 0 worse terminal outcomes. Their ordered selection paths differ in 7 starts. A tied terminal result does not imply an identical path.

All sixteen starts and their overlapping specimens remain in the analysis. These are fixed-case descriptive criteria with a prospective 0.05 eV engineering margin. No population confidence interval or p-value is assigned.

## Measured wafer 7269

| Policy | Mean regret after 20 measurements (eV) |
|---|---:|
| Composition | 0.011000 |
| Intact XRD | 0.022000 |
| Local-shuffled XRD | 0.011000 |

| Descriptive contrast | Mean (eV) | Strict criterion | Result |
|---|---:|---:|---|
| Intact − composition | +0.011000 | < -0.05 | unmet |
| Intact − local shuffle | +0.011000 | < +0.00 | unmet |

| Start | Composition regret | Intact XRD regret | Local-shuffled regret |
|---|---:|---:|---:|
| 1 | 0.000000 | 0.000000 | 0.000000 |
| 2 | 0.000000 | 0.000000 | 0.000000 |
| 3 | 0.000000 | 0.000000 | 0.000000 |
| 4 | 0.000000 | 0.000000 | 0.000000 |
| 5 | 0.000000 | 0.000000 | 0.000000 |
| 6 | 0.176000 | 0.176000 | 0.176000 |
| 7 | 0.000000 | 0.000000 | 0.000000 |
| 8 | 0.000000 | 0.000000 | 0.000000 |
| 9 | 0.000000 | 0.000000 | 0.000000 |
| 10 | 0.000000 | 0.000000 | 0.000000 |
| 11 | 0.000000 | 0.176000 | 0.000000 |
| 12 | 0.000000 | 0.000000 | 0.000000 |
| 13 | 0.000000 | 0.000000 | 0.000000 |
| 14 | 0.000000 | 0.000000 | 0.000000 |
| 15 | 0.000000 | 0.000000 | 0.000000 |
| 16 | 0.000000 | 0.000000 | 0.000000 |

Intact versus composition: 0 better, 15 tied and 1 worse terminal outcomes. Their ordered selection paths differ in 16 starts. A tied terminal result does not imply an identical path.

All sixteen starts and their overlapping specimens remain in the analysis. These are fixed-case descriptive criteria with a prospective 0.05 eV engineering margin. No population confidence interval or p-value is assigned.

## Controlled spectral readouts

| Policy | Mean regret after 20 measurements (dimensionless) |
|---|---:|
| Composition | 0.015894 |
| Visible peaks | 0.013347 |
| Obscured peaks | 0.016925 |
| Independent peaks | 0.014936 |

| Registered contrast | Mean | Approximate simultaneous interval | Threshold | Result |
|---|---:|---|---:|---|
| visible minus composition | -0.002547 | [-0.008405, +0.001551] | -0.05 | excluded |
| visible minus independent | -0.001588 | [-0.006444, +0.001268] | +0.00 | unresolved |
| visible minus obscured | -0.003577 | [-0.012149, +0.001417] | +0.00 | unresolved |

The 64 independent clusters each contain two fixed composition geometries. Geometry-level effects are averaged within cluster before resampling. All three contrasts share the registered 20,000 bootstrap samples and Bonferroni interval family. Every ceiling and adverse outcome remains.

The property surface and geometry are unchanged across visible, obscured and independent readouts. Obscuring reduces only the signal-peak amplitudes. Independent readouts replace the signal field with an independent copy, preserving the visible-source marginal distribution in law. These are planted assumptions with correlated peaks, nuisance and noise. The fitted PCA/Gaussian representation remains approximate.

![Complete measured and synthetic curves and registered synthetic intervals](../studies/p5-htem-xrd-bridge/e71_results.png)

## Scope

The measured wafers are separate depositions from the same chemistry/provider lineage. Their recorded temperatures differ: 400°C for library 6701 and 25°C for library 7269. Process differences are context, rather than an isolated intervention. Local reassignment preserves within-leaf spectral multisets but only approximates composition conditioning. The study tests this particular acquired-spectrum model. Source loading, validation fit and changed selection paths are descriptive mechanisms; they do not establish a physical explanation of terminal performance. All conclusions use the complete twenty-measurement endpoint.

## Adaptive fits and ceiling context

| Setting / geometry / policy | Effective loading counts |
|---|---|
| measured / 0 / composition_ei | 0.0: 224 |
| measured / 0 / intact_xrd_ei | -0.5: 15, -0.9: 17, 0.0: 154, 0.5: 28, 0.9: 10 |
| measured / 0 / local_shuffled_xrd_ei | -0.5: 20, -0.9: 12, 0.0: 177, 0.5: 7, 0.9: 8 |
| measured / 1 / composition_ei | 0.0: 224 |
| measured / 1 / intact_xrd_ei | -0.5: 32, -0.9: 73, 0.0: 49, 0.5: 33, 0.9: 37 |
| measured / 1 / local_shuffled_xrd_ei | -0.5: 9, -0.9: 67, 0.0: 45, 0.5: 36, 0.9: 67 |
| synthetic / 0 / composition_ei | 0.0: 896 |
| synthetic / 0 / independent_xrd_ei | -0.5: 193, -0.9: 97, 0.0: 255, 0.5: 189, 0.9: 162 |
| synthetic / 0 / obscured_xrd_ei | -0.5: 177, -0.9: 144, 0.0: 303, 0.5: 138, 0.9: 134 |
| synthetic / 0 / visible_xrd_ei | -0.5: 118, -0.9: 160, 0.0: 139, 0.5: 231, 0.9: 248 |
| synthetic / 1 / composition_ei | 0.0: 896 |
| synthetic / 1 / independent_xrd_ei | -0.5: 180, -0.9: 75, 0.0: 295, 0.5: 181, 0.9: 165 |
| synthetic / 1 / obscured_xrd_ei | -0.5: 87, -0.9: 125, 0.0: 362, 0.5: 149, 0.9: 173 |
| synthetic / 1 / visible_xrd_ei | -0.5: 164, -0.9: 117, 0.0: 183, 0.5: 246, 0.9: 186 |

Loading counts concern fits at acquired counts 6 through 19. There is no extra fit after measurement 20.

Initial archive-optimum counts, with every such case retained: {"measured": [1, 1], "synthetic_by_geometry": [12, 10]}.

| Setting | Policy | Terminal optima found |
|---|---|---:|
| Measured 6701 | composition_ei | 11 / 16 |
| Measured 6701 | intact_xrd_ei | 12 / 16 |
| Measured 6701 | local_shuffled_xrd_ei | 10 / 16 |
| Measured 7269 | composition_ei | 15 / 16 |
| Measured 7269 | intact_xrd_ei | 14 / 16 |
| Measured 7269 | local_shuffled_xrd_ei | 15 / 16 |
| Synthetic geometry episodes | composition_ei | 110 / 128 |
| Synthetic geometry episodes | visible_xrd_ei | 112 / 128 |
| Synthetic geometry episodes | obscured_xrd_ei | 111 / 128 |
| Synthetic geometry episodes | independent_xrd_ei | 111 / 128 |

## Independent reconstruction provenance

The original verifier encountered a cross-platform floating-point discrepancy in two of 501,248 channel-noise innovations, each within one adjacent representable value. All 33,792 latent/row innovations matched bit for bit. The preserved original attempt and a narrowly scoped supplemental verifier are documented in [AUDITOR_COMPATIBILITY.md](../studies/p5-htem-xrd-bridge/AUDITOR_COMPATIBILITY.md). The supplemental rule affects only that innovation comparison. Producer outputs, model fitting, policy, registered statistics and other scientific checks remain unchanged. The linked independent certificate records the completed replay and numerical ambiguity counts.
