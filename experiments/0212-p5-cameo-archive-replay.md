# Experiment 212: Does prior-free CAMEO improve optimization on P5's existing measured and synthetic archives?

- Experiment number: **212**
- Experiment key: `study:p5-cameo-archive-replay`
- Status: `science_complete`
- [Original report](../studies/p5-cameo-archive-replay/FINDINGS.md)
- Original report SHA-256: `61f8cafca8765d261e3568dd1b3370ffc4a05b49791474e46312af51e9d68bea`


Experiment 212 audited 104 matched starts across three measured archives and eight Synthetic D libraries. The no-prior CAMEO adaptation lowered regret against both composition-only controls on Cr–Mn–O at 700 °C (evaluation 40). At least one composition-only comparator had lower regret with simultaneous interval support on Ba–Cu–S at 300 °C (mean evaluations 13–20), Ba–Cu–S at 300 °C (evaluation 40), GPSS at 400 °C (evaluation 40).

The Fe–Ga–Pd implementation audit verified that the E212 adapter reproduces CAMEO phase mapping and the phase-to-property switch on identical measured histories. The property-stage choices diverged. E212 evaluates the P5 adaptation of CAMEO. [Implementation audit](../studies/p5-cameo-archive-replay/CAMEO-IMPLEMENTATION-AUDIT.md)

The authors’ MATLAB controller is now packaged as an offline CAMEO entry point. It matched the corrected author reference on 336 of 336 next-recipe choices and all 12 uninterrupted Fe–Ga–Pd paths. The paired P5 transfer remains a separate validation stage. [Runnable reference and verification](../studies/p5-cameo-archive-replay/DIRECT-CAMEO.md)

## Matched campaign design

The replay reused E205’s exact 12 counted starting recipes on each panel. Local MATLAB ran the CAMEO adaptation and a composition-only UCB policy for 28 further selections. The published E205 composition-EI paths supplied a second, independently reconstructed matched comparator. CAMEO began with the authors’ phase mapping and risk-minimizing selection and switched to the phase-region property UCB after the original map-stability criterion. The replay excludes full-library optical data and reads each paid diffraction pattern only after selection. The nominal graph uses the original Voronoi construction where feasible and a nearest-neighbor adaptation for Cr–Mn–O and GPSS. All 40 counted selections are retained, including paths that found an optimum earlier.

[Design](../studies/p5-cameo-archive-replay/DESIGN.md) · [Plan review](../studies/p5-cameo-archive-replay/review.json) · [Source E205](0205-p5-nmf-vs-pca-xrd.md) · [CAMEO paper](https://doi.org/10.1038/s41467-020-19597-w)

## Confirmed simple regret

![Post-initialization regret by archive and acquisition policy](../studies/p5-cameo-archive-replay/regret_curves.png)

Lower is better. Synthetic D is normalized by the target range within each library. The measured archive metrics retain their original units. The early column averages regret over evaluations 13–20.

| Archive | Policy | Early regret | Regret at 40 | Optimum hits at 40 |
| --- | --- | ---: | ---: | ---: |
| Cr–Mn–O at 700 °C (eV) | CAMEO | 0.18968 | 0.05421 | 18/24 |
| Cr–Mn–O at 700 °C (eV) | Composition UCB | 0.19015 | 0.16254 | 5/24 |
| Cr–Mn–O at 700 °C (eV) | E205 composition EI | 0.19057 | 0.14358 | 7/24 |
| Ba–Cu–S at 300 °C (eV) | CAMEO | 0.36983 | 0.18642 | 1/24 |
| Ba–Cu–S at 300 °C (eV) | Composition UCB | 0.25455 | 0.16675 | 0/24 |
| Ba–Cu–S at 300 °C (eV) | E205 composition EI | 0.27004 | 0.09183 | 5/24 |
| GPSS at 400 °C (log₁₀(S/cm)) | CAMEO | 0.28350 | 0.03915 | 13/24 |
| GPSS at 400 °C (log₁₀(S/cm)) | Composition UCB | 0.38851 | 0.04844 | 13/24 |
| GPSS at 400 °C (log₁₀(S/cm)) | E205 composition EI | 0.19495 | 0.00000 | 24/24 |
| Synthetic D (fraction of the target range) | CAMEO | 0.33581 | 0.02686 | 28/32 |
| Synthetic D (fraction of the target range) | Composition UCB | 0.41513 | 0.00639 | 30/32 |
| Synthetic D (fraction of the target range) | E205 composition EI | 0.39187 | 0.05940 | 25/32 |

Positive gains favor CAMEO. Intervals use 40,000 paired bootstrap resamples and a simultaneous 95% Bonferroni adjustment across 16 comparisons. Synthetic resampling uses whole libraries, keeping their four starts together.

| Archive | Endpoint | Comparator | Gain [adjusted interval] | Wins / ties / losses |
| --- | --- | --- | ---: | ---: |
| Cr–Mn–O at 700 °C | mean evaluations 13–20 | Composition UCB | +0.00046 [-0.04308, +0.04071] | 8 / 10 / 6 |
| Cr–Mn–O at 700 °C | mean evaluations 13–20 | E205 composition EI | +0.00089 [-0.02371, +0.02594] | 9 / 9 / 6 |
| Cr–Mn–O at 700 °C | evaluation 40 | Composition UCB | +0.10833 [+0.03717, +0.17144] | 17 / 6 / 1 |
| Cr–Mn–O at 700 °C | evaluation 40 | E205 composition EI | +0.08938 [+0.02629, +0.15515] | 12 / 9 / 3 |
| Ba–Cu–S at 300 °C | mean evaluations 13–20 | Composition UCB | -0.11529 [-0.21985, -0.02957] | 4 / 8 / 12 |
| Ba–Cu–S at 300 °C | mean evaluations 13–20 | E205 composition EI | -0.09980 [-0.16908, -0.03776] | 2 / 4 / 18 |
| Ba–Cu–S at 300 °C | evaluation 40 | Composition UCB | -0.01967 [-0.06967, +0.05227] | 4 / 4 / 16 |
| Ba–Cu–S at 300 °C | evaluation 40 | E205 composition EI | -0.09458 [-0.13317, -0.05142] | 1 / 0 / 23 |
| GPSS at 400 °C | mean evaluations 13–20 | Composition UCB | +0.10501 [-0.00468, +0.21935] | 14 / 5 / 5 |
| GPSS at 400 °C | mean evaluations 13–20 | E205 composition EI | -0.08854 [-0.19575, +0.04094] | 5 / 2 / 17 |
| GPSS at 400 °C | evaluation 40 | Composition UCB | +0.00929 [-0.09345, +0.11909] | 7 / 9 / 8 |
| GPSS at 400 °C | evaluation 40 | E205 composition EI | -0.03915 [-0.11714, -0.00315] | 0 / 13 / 11 |
| Synthetic D | mean evaluations 13–20 | Composition UCB | +0.07932 [-0.04394, +0.19355] | 16 / 2 / 14 |
| Synthetic D | mean evaluations 13–20 | E205 composition EI | +0.05605 [-0.08274, +0.19044] | 17 / 3 / 12 |
| Synthetic D | evaluation 40 | Composition UCB | -0.02047 [-0.08273, +0.01918] | 2 / 26 / 4 |
| Synthetic D | evaluation 40 | E205 composition EI | +0.03253 [-0.04939, +0.18326] | 7 / 21 / 4 |

## How much of the budget CAMEO spent mapping structure

| Archive | Median assays before property search | Never switched | Property-stage global fallbacks |
| --- | ---: | ---: | ---: |
| Cr–Mn–O at 700 °C | 5.0 | 0/24 | 0 |
| Ba–Cu–S at 300 °C | 5.0 | 0/24 | 0 |
| GPSS at 400 °C | 5.0 | 0/24 | 0 |
| Synthetic D | 5.5 | 0/32 | 0 |

These counts include queries to seed an unseen graph component before phase mapping. The two composition-only arms test whether the complete CAMEO workflow helps optimize the target over the allowed budget. They do not isolate the effect of phase mapping, regional fitting, or the boundary preference. Three experimental libraries and eight precomputed synthetic worlds support archive-specific comparison.

The original Voronoi solver raised numerical precision errors in some predicted regions. Completed paths were retained. Missing paths were retried from their identical starts using the registered distance to a phase edge on the nominal graph when Voronoi failed. The archived receipt names the affected worker blocks and hashes both adapter versions.

[Numerical results](../studies/p5-cameo-archive-replay/summary.json) · [Paired contrasts](../studies/p5-cameo-archive-replay/contrasts.csv) · [Audit](../studies/p5-cameo-archive-replay/audit.json) · [Technical recovery](../studies/p5-cameo-archive-replay/technical_recovery.json) · [Factory analysis](../studies/p5-cameo-archive-replay/factory-analysis.json) · [Reproduction](../studies/p5-cameo-archive-replay/REPRODUCE.md)
