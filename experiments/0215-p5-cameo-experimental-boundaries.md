# Experiment 215: Do measured diffraction boundaries predict when CAMEO helps optimization?

- Experiment number: **215**
- Experiment key: `study:p5-cameo-experimental-boundaries`
- Status: `science_complete`
- [Original report](../studies/p5-cameo-experimental-boundaries/FINDINGS.md)
- Original report SHA-256: `de5ea4bbf987ef8fd14866c0f5270fc20b92c081b006ba6207433a734a438fc2`

The released CAMEO controller did not establish an optimization improvement over composition-only GP-EI on any of the three measured targets. CAMEO had a clear early penalty for Fe–Co–Ni Kerr rotation and a terminal penalty for Bi–Cu–V photocurrent. Fe–Co–Ni coercivity was unresolved. The offline phase-boundary test found no reproducible excess in held-out composition-GP error for either Fe–Co–Ni target or for Bi–Cu–V photocurrent at 1.15 V vs RHE.


## Fe–Co–Ni and Bi–Cu–V campaign replays

Each method starts with the same six measured recipes and may select up to 40 unique recipes. Native CAMEO receives the measured XRD and target at each committed recipe. The comparison uses the same pinned author code and original target units as P5's earlier conformance checks, with no external prior and the library count in the published UCB formula. Starting sets are matched across the two target properties. This is a new replay on the public measured archive using six initial measurements. Wang et al. used one initial measurement and also compared additive GP-UCB. [Wang et al.](https://doi.org/10.1093/oxfmat/itac006) · [NIST release](https://github.com/usnistgov/remi/tree/nist-pages/data/Combinatorial%20Libraries/Fe-Co-Ni) · [CAMEO implementation audit](../studies/p5-cameo-archive-replay/CAMEO-IMPLEMENTATION-AUDIT.md)

The separate Bi–Cu–V replay uses 288 physically matched recipes from ternary wafer 3928 and 24 independently generated, matched starts. The original archive pairs measured photocurrent interpolated at 1.15 V vs RHE with integrated and resampled experimental diffraction, on a shared 864-bin scattering vector grid. The four-plate offline panel has 335 samples. The reviewed campaign amendment restricts the recipe domain to the one ternary wafer. [Caltech MEAD diffraction release](https://data.caltech.edu/records/qba6n-ses41) · [Caltech measured photocurrent release](https://data.caltech.edu/records/dekcc-2tb35) · [Reviewed Bi–Cu–V amendment](../studies/p5-cameo-experimental-boundaries/bicuv-campaign-amendment-review.md)

Mean simple regret is the measured archive maximum minus the best property seen to date. Lower is better. Intervals resample the 24 matched starts within each objective and are pointwise. The second table gives counts within 1% of the measured maximum by each budget.

| Target | Total recipes | CAMEO | Composition GP-EI | Composition GP-UCB | Uniform | CAMEO minus EI [95% paired interval] |
|---|---:|---:|---:|---:|---:|---:|
| Fe–Co–Ni Kerr rotation (mrad) | Mean at 10–20 | 0.1735 | 0.0248 | 0.01915 | 0.1614 | 0.1487 [0.1135, 0.1808] |
| Fe–Co–Ni Kerr rotation (mrad) | 40 | 0 | 0 | 0 | 0.1069 | 0 [0, 0] |
| Fe–Co–Ni coercivity (mT) | Mean at 10–20 | 2.312 | 2.367 | 2.176 | 2.369 | -0.05493 [-1.035, 0.863] |
| Fe–Co–Ni coercivity (mT) | 40 | 1.106 | 0.9192 | 1.168 | 1.171 | 0.1865 [-0.4854, 0.7731] |
| Bi–Cu–V photocurrent (µA) | Mean at 10–20 | 13.26 | 12.4 | 11.26 | 14.78 | 0.8629 [-3.577, 5.19] |
| Bi–Cu–V photocurrent (µA) | 40 | 2.145 | 0.5494 | 1.065 | 6.333 | 1.595 [0.8679, 2.368] |

| Target | CAMEO | GP-EI | GP-UCB |
|---|---:|---:|---:|
| Fe–Co–Ni Kerr rotation | 4/24 at 20, 24/24 at 40 | 23/24 at 20, 24/24 at 40 | 24/24 at 20, 24/24 at 40 |
| Fe–Co–Ni coercivity | 0/24 at 20, 1/24 at 40 | 2/24 at 20, 5/24 at 40 | 1/24 at 20, 2/24 at 40 |
| Bi–Cu–V photocurrent | 2/24 at 20, 9/24 at 40 | 9/24 at 20, 21/24 at 40 | 6/24 at 20, 20/24 at 40 |

![Mean best-so-far simple regret against total unique recipes for Kerr rotation and coercivity](../studies/p5-cameo-experimental-boundaries/regret.png)

![Mean best-so-far simple regret against total unique recipes for Bi–Cu–V photocurrent](../studies/p5-cameo-experimental-boundaries/bicuv-regret.png)

## Offline diffraction-boundary test

Each triplet links one anchor to two composition neighbors at comparable distances. One neighbor shares the structural label and the other differs. When wafer IDs are available the three recipes come from the same wafer. A composition-only GP predicts the target difference between the anchor and each neighbor after holding out their entire composition block. The reported excess is the absolute difference-prediction error across regimes minus the error within a regime. Its uncertainty is a descriptive block bootstrap on a fixed holdout analysis. Fe–Co–Ni labels come from outcome-blind clustering of measured spectra over 42.6–47.0° 2θ. They identify diffraction regimes. Bi–Cu–V labels come from XRD-derived phase fractions, and its photocurrent is measured and interpolated at a fixed 1.15 V vs RHE. [Bi–Cu–V data](https://data.caltech.edu/records/dekcc-2tb35) · [Phase-synergy paper](https://doi.org/10.1038/s41524-022-00747-1)

| Target | Matched triplets | Spatial blocks | Across-regime error | Within-regime error | Excess error [95% block interval] | Shifted-grid excess |
|---|---:|---:|---:|---:|---:|---:|
| Kerr rotation (mrad) | 358 | 8 | 0.0204 | 0.02057 | -0.0001642 [-0.005193, 0.005102] | -0.000827 [-0.008338, 0.004818] |
| Magnetic coercivity (mT) | 358 | 8 | 0.6525 | 0.4983 | 0.1542 [-0.009451, 0.3172] | -0.06065 [-0.1641, 0.01745] |
| Measured photocurrent (µA) | 230 | 6 | 3.553 | 3.644 | -0.09134 [-0.8382, 0.4156] | 0.3702 [-0.2502, 1.35] |

## Interpretation

**Kerr rotation.** Across measurements 10–20, CAMEO had 0.149 mrad more mean regret than GP-EI, with a paired 95% interval of [0.113, 0.181] mrad. Only 4 of 24 CAMEO paths were within 1% of the optimum by measurement 20, compared with 23 of 24 for EI and all 24 for UCB. All three methods found the exact archive maximum from every start by measurement 40. CAMEO began property-directed selection at measurement 16 in the median run, with a range of 12–23. Through the preceding selections it acquired both measurements at each recipe and prioritized its phase map. The identical phase-stage paths for both properties on all 24 starts confirm where the policy allocated those early measurements. The experiment did not isolate the phase-to-property rule with a separate ablation.

**Coercivity.** The mean CAMEO-minus-EI regret difference was −0.055 mT [−1.035, +0.863] over measurements 10–20 and +0.186 mT [−0.485, +0.773] at measurement 40. Across-regime measured differences were larger than distance-matched within-regime differences under both spatial tilings, by 0.460 and 0.263 mT. The excess difference error after the composition GP was fit changed from +0.154 to −0.061 mT when the spatial tiling shifted. That instability leaves the proposed structure-specific signal unresolved even in the rougher property. The XRD regimes come from a narrow diffraction window, and the archive does not give the expert phase labels used for benchmark interpretation.

**Bi–Cu–V photocurrent.** At measurement 40, CAMEO had 1.595 µA more mean regret than composition GP-EI [0.868, 2.368]. CAMEO found the exact measured maximum from 9 of 24 starts, versus 21 of 24 for EI and 20 of 24 for UCB. The early CAMEO-minus-EI contrast was +0.863 µA [−3.577, +5.190]. The median first property-mode selection was measurement 14. General phase-mixture changes had a near-zero primary difference in GP error. An exploratory contrast focused on BiVO₄ together with Cu₂V₂O₇ or CuV₂O₆ gave +0.596 µA in excess error. Its 108 anchors came from three spatial blocks on one wafer, with 75% from one block, so the protocol yielded no block uncertainty interval for that contrast. The result leaves open a localized physical relationship like the one reported in the source study. The first public DRNets file checked was from a different wafer. The final replay used the original companion MEAD archive with an exact physical match.

All 192 Fe–Co–Ni and 96 Bi–Cu–V paths completed through 40 unique recipes. The MATLAB logs included automatic adjustments to low GP noise settings and rank-deficient phase fits. The released controller continued and returned all requested measurements. This study evaluates fixed archives. The targets on the shared Fe–Co–Ni grid describe sensitivity to property choice within one material system. The block results summarize local property differences across the archive. These comparisons do not establish a rule for deciding before a new campaign whether CAMEO will help.

[Reviewed design](../studies/p5-cameo-experimental-boundaries/DESIGN.md) · [Independent design review](../studies/p5-cameo-experimental-boundaries/independent-review.md) · [Fe–Co–Ni campaign data](../studies/p5-cameo-experimental-boundaries/campaign-summary.json) · [Bi–Cu–V campaign data](../studies/p5-cameo-experimental-boundaries/bicuv-campaign-summary.json) · [Mechanism data](../studies/p5-cameo-experimental-boundaries/mechanism-summary.json) · [Photocurrent provenance](../studies/p5-cameo-experimental-boundaries/bicuv-provenance.json) · [Diffraction provenance](../studies/p5-cameo-experimental-boundaries/bicuv-campaign-provenance.json) · [Reproduction](../studies/p5-cameo-experimental-boundaries/REPRODUCE.md)
