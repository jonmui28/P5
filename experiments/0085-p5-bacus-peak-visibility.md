# Experiment 85: Do fixed diffraction peak descriptors improve acquired XRD optimization on measured Ba–Cu–S?

- Experiment number: **85**
- Experiment key: `study:p5-bacus-peak-visibility`
- Status: `science_complete`
- [Original report](../studies/p5-bacus-peak-visibility/FINDINGS.md)
- Original report SHA-256: `b77d54ea9c2fa12488c0e6e0abe298d5b37e358bfbaf42f7bc0d43318374fabc`

Experiment 85 completed 608 matched replays comparing fixed peak descriptors and raw PCA1. In primary pool A, peak minus raw pairing gain was -0.01828 eV. The intact-search contribution was -0.00725 eV and the shuffle-control contribution was -0.01103 eV. Raw PCA1 had the larger pairing gain and lower intact final regret in pool A. In descriptive pool B, peak minus raw pairing gain was +0.00141 eV.

![Paired final-regret contributions by measured pool](../studies/p5-bacus-peak-visibility/e85_results.png)

Dots show matched starts and diamonds show means. A positive intact-search contribution means lower final regret with intact peak features. A positive shuffle-control contribution means higher final regret with the peak shuffles. The two contributions add to the pairing-gain difference.

| Pool | Raw gain over composition | Peak gain over composition | Raw pairing gain | Peak pairing gain | Peak minus raw pairing gain |
|---|---:|---:|---:|---:|---:|
| A (primary, 176 sites) | +0.00725 | +0.00000 | +0.00928 | -0.00900 | -0.01828 |
| B (descriptive, 132 sites) | -0.00094 | +0.00069 | -0.00117 | +0.00024 | +0.00141 |

| Pool | Raw intact − peak intact | Peak shuffle mean − raw shuffle mean | Primary contrast after omitting a start | Primary contrast after omitting a map |
|---|---:|---:|---:|---:|
| A (primary, 176 sites) | -0.00725 | -0.01103 | [-0.01950, -0.00673] | [-0.02089, -0.01200] |
| B (descriptive, 132 sites) | +0.00162 | -0.00021 | [+0.00072, +0.00227] | [+0.00129, +0.00152] |

All regret differences are in eV at observation 20. Composition EI reached the recorded optimum in 9 of 16 starts in pool A and 12 of 16 in pool B. Its mean final regret bounds the mean direct gain available to either representation on those starts.

| Policy | Pool A mean final regret (eV) | Pool B mean final regret (eV) |
|---|---:|---:|
| Composition EI | 0.06500 | 0.00219 |
| Raw PCA1 intact | 0.05775 | 0.00312 |
| Fixed peaks intact | 0.06500 | 0.00150 |
| Raw PCA1 map 1 | 0.09838 | 0.00094 |
| Raw PCA1 map 2 | 0.10563 | 0.00187 |
| Raw PCA1 map 3 | 0.04338 | 0.00250 |
| Raw PCA1 map 4 | 0.05775 | 0.00094 |
| Raw PCA1 map 5 | 0.05775 | 0.00187 |
| Raw PCA1 map 6 | 0.06500 | 0.00187 |
| Raw PCA1 map 7 | 0.06500 | 0.00250 |
| Raw PCA1 map 8 | 0.04338 | 0.00312 |
| Fixed peaks map 1 | 0.06500 | 0.00156 |
| Fixed peaks map 2 | 0.05063 | 0.00150 |
| Fixed peaks map 3 | 0.05063 | 0.00250 |
| Fixed peaks map 4 | 0.05775 | 0.00094 |
| Fixed peaks map 5 | 0.06500 | 0.00244 |
| Fixed peaks map 6 | 0.06500 | 0.00094 |
| Fixed peaks map 7 | 0.04338 | 0.00187 |
| Fixed peaks map 8 | 0.05063 | 0.00219 |

The study reused E83's measured surfaces, blocked model and local donor maps. The peak policy applied the fixed per-scan E73 descriptor to the acquired diffraction row before fitting the one-component representation. Both representations refitted from their own acquired histories. Pool A was selected using E83's results, and the new matched starts quantify sensitivity within the same surfaces. [Design](../studies/p5-bacus-peak-visibility/DESIGN.md) · [Source qualification](../studies/p5-bacus-peak-visibility/SOURCE_QUALIFICATION.md) · [Independent review](../studies/p5-bacus-peak-visibility/POST_RUN_REVIEW.md)

[Canonical terminal contrasts](../studies/p5-bacus-peak-visibility/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0085-bacus-peak-visibility.zip)
