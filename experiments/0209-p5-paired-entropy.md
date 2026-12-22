# Experiment 209: Does paired entropy search make acquired XRD useful for composition optimization?

- Experiment number: **209**
- Experiment key: `study:p5-paired-entropy`
- Status: `science_complete`
- [Original report](../studies/p5-paired-entropy/FINDINGS.md)
- Original report SHA-256: `89a90e67cebf72bad7178721a084248f6dae136bc0966ea5ad88e2daec4ed432`


Paired entropy search met the registered joint criterion at **0 of 4** archive and endpoint combinations. The criterion requires positive adjusted lower bounds against composition entropy, composition expected improvement (EI), paired EI and reassigned-XRD entropy. Both composition comparisons must also reach a point gain of 0.05 eV and the same-history pairing control must be active.

All four adjusted bounds against composition entropy excluded a 0.05 eV gain. On Cr–Mn–O, paired entropy's terminal regret was 0.09275 eV compared with 0.00663 eV under either EI policy. On Ba–Cu–S, paired entropy and composition entropy tied at 40. Composition EI had only 0.00483 eV mean terminal regret on Ba–Cu–S, which capped the potential gain at that endpoint.

The independent audit verified 240 full campaigns, 9,600 counted site values and 6,720 acquisition choices from archived decision scores. It reconstructed regret and reassignment and checked choices against the recorded acquisition vectors. Independent reconstruction of the GP posterior and entropy scores at each step was outside that audit. The policies began from the same unordered 12-site panel and selected among the existing archived compositions through an overall 40-site cap. Measured XRD values became available only after commitment.

Entropy search estimates expected information about the locations that maximize the property. The finite numerical estimate is approximate. It can favor an assay that resolves uncertainty about other candidates. The entropy arms use the appropriate matched EI at the final decision because no subsequent choice can benefit from exploring. Latent maximizer categories group nominally identical same-wafer compositions as specified in the design. Site identities remain distinct for eligibility, counting and regret.

![Measured campaign regret and adjusted matched gains](../studies/p5-paired-entropy/regret_curves.png)

Confirmed regret is the archive maximum minus the best target measured on a path. Positive paired gains favor paired entropy search. Intervals resample complete matched starts within each fixed archive with 30,000 draws and Bonferroni adjustment across 16 comparisons. Starting-panel uncertainty applies to the archived maps.

## Cr–Mn–O at 700 °C

| Policy | Mean regret 13–20 (eV) | Regret at 40 (eV) | Optimum hits at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 0.17574 | 0.00663 | 23/24 |
| Paired EI | 0.16914 | 0.00663 | 23/24 |
| Composition entropy | 0.15578 | 0.07950 | 12/24 |
| Paired entropy | 0.16226 | 0.09275 | 10/24 |
| Reassigned-XRD entropy | 0.16632 | 0.05963 | 15/24 |

| Endpoint | Comparator | Gain (eV) | Adjusted 95% interval | Wins / ties / losses |
| --- | --- | ---: | ---: | ---: |
| Mean at evaluations 13–20 | Composition entropy | -0.00647 | [-0.02927, +0.00396] | 2 / 17 / 5 |
| Mean at evaluations 13–20 | Reassigned-XRD entropy | +0.00407 | [-0.02454, +0.04288] | 2 / 20 / 2 |
| Mean at evaluations 13–20 | Paired EI | +0.00688 | [-0.03208, +0.04988] | 8 / 7 / 9 |
| Mean at evaluations 13–20 | Composition EI | +0.01349 | [-0.01667, +0.06073] | 6 / 7 / 11 |
| Evaluation 40 | Composition entropy | -0.01325 | [-0.05963, +0.03313] | 2 / 18 / 4 |
| Evaluation 40 | Reassigned-XRD entropy | -0.03313 | [-0.07950, +0.01325] | 1 / 17 / 6 |
| Evaluation 40 | Paired EI | -0.08613 | [-0.13250, -0.03975] | 0 / 11 / 13 |
| Evaluation 40 | Composition EI | -0.08613 | [-0.13250, -0.03975] | 0 / 11 / 13 |

| Endpoint | Active same-history changes | Starts passing | Joint criterion |
| --- | ---: | ---: | --- |
| Mean at evaluations 13–20 | 41/192 | 9/24 | Unmet |
| Evaluation 40 | 108/672 | 10/24 | Unmet |

An active same-history receipt requires at least one-third of the acquired spectra to move by the registered amount and a different acquisition choice under reassignment. The window requires two active choices early or five through count 40 in at least 18 of the 24 starts. The 16 registered contrasts and descriptive entropy-by-structure interaction are in the numerical summary.

## Ba–Cu–S at 300 °C

| Policy | Mean regret 13–20 (eV) | Regret at 40 (eV) | Optimum hits at 40 |
| --- | ---: | ---: | ---: |
| Composition EI | 0.11760 | 0.00483 | 23/24 |
| Paired EI | 0.11760 | 0.00483 | 23/24 |
| Composition entropy | 0.14797 | 0.00967 | 22/24 |
| Paired entropy | 0.14523 | 0.00967 | 22/24 |
| Reassigned-XRD entropy | 0.14797 | 0.00967 | 22/24 |

| Endpoint | Comparator | Gain (eV) | Adjusted 95% interval | Wins / ties / losses |
| --- | --- | ---: | ---: | ---: |
| Mean at evaluations 13–20 | Composition entropy | +0.00274 | [+0.00000, +0.01370] | 1 / 23 / 0 |
| Mean at evaluations 13–20 | Reassigned-XRD entropy | +0.00274 | [+0.00000, +0.01370] | 1 / 23 / 0 |
| Mean at evaluations 13–20 | Paired EI | -0.02763 | [-0.07478, +0.02333] | 7 / 2 / 15 |
| Mean at evaluations 13–20 | Composition EI | -0.02763 | [-0.07478, +0.02333] | 7 / 2 / 15 |
| Evaluation 40 | Composition entropy | +0.00000 | [+0.00000, +0.00000] | 0 / 24 / 0 |
| Evaluation 40 | Reassigned-XRD entropy | +0.00000 | [+0.00000, +0.00000] | 0 / 24 / 0 |
| Evaluation 40 | Paired EI | -0.00483 | [-0.02900, +0.01933] | 1 / 21 / 2 |
| Evaluation 40 | Composition EI | -0.00483 | [-0.02900, +0.01933] | 1 / 21 / 2 |

| Endpoint | Active same-history changes | Starts passing | Joint criterion |
| --- | ---: | ---: | --- |
| Mean at evaluations 13–20 | 1/192 | 0/24 | Unmet |
| Evaluation 40 | 7/672 | 0/24 | Unmet |

An active same-history receipt requires at least one-third of the acquired spectra to move by the registered amount and a different acquisition choice under reassignment. The window requires two active choices early or five through count 40 in at least 18 of the 24 starts. The 16 registered contrasts and descriptive entropy-by-structure interaction are in the numerical summary.

## Numerical sensitivity and scope

A post-run check recomputed intact paired-entropy decisions at counts 12, 19, 29 and 38 on every saved history. The registered 768-draw scores reproduced the saved acquisition vectors. With 1,536 draws, the selected recipe stayed the same on 33 of 96 Cr–Mn–O prefixes and 45 of 96 Ba–Cu–S prefixes. The median loss in acquisition score under the larger-draw estimate for retaining the original choice was 0.00225 and 0.00048 nats, respectively. Many selections were numerically close. The diagnostic evaluates the stability of these entropy estimates on identical histories. It supplies no estimate of campaign regret at the larger draw count. [Draw sensitivity](../studies/p5-paired-entropy/draw_sensitivity.json)

The fitted XRD coupling was zero on 206 of 672 paired entropy fits on Cr–Mn–O and on 434 of 672 on Ba–Cu–S. Reassignment moved enough scores on 669 of 672 Cr–Mn–O histories, but changed the choice on only 108. On Ba–Cu–S, 411 histories had sufficient movement and seven had both sufficient movement and a changed choice. The pairing perturbation fell below the registered activity criterion in both archives. These limitations constrain attribution to correctly paired XRD and the outcome applies to the tested GP and entropy approximation on the two fixed archives.

## Related designs

E112 tested a related paid-only multi-output covariance on Cr–Mn–O. E59 integrated unknown structural scores under a conditional model and compared paired EI and KG under a shorter counted budget. E148 used a structural information proxy for phase readouts. E209 keeps both information channels in the entropy calculation and compares them against independently matched composition-only, EI and reassignment controls. [E112](0112-p5-pca-component-dimension-corrected-replay.md) · [E59](0059-p5-experiment-count.md) · [E148](0148-p5-structural-information.md)

[Design](../studies/p5-paired-entropy/DESIGN.md) · [Numerical results](../studies/p5-paired-entropy/summary.json) · [Paired contrasts](../studies/p5-paired-entropy/contrasts.csv) · [Independent audit](../studies/p5-paired-entropy/audit.json)
