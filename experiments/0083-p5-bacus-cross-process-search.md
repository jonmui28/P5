# Experiment 83: Can acquired XRD improve measured Ba–Cu–S search across deposition wafers?

- Experiment number: **83**
- Experiment key: `study:p5-bacus-cross-process-search`
- Status: `science_complete`
- [Original report](../studies/p5-bacus-cross-process-search/FINDINGS.md)
- Original report SHA-256: `d55ac532e6479c63c0e5c8faa2db3e4ef56f74a4f4d092bac9b7b098bd7fee75`

Experiment 83 completed 640 replays on two disjoint measured Ba–Cu–S pools. At measurement 20, intact-minus-composition mean regret was -0.07728 eV in pool A and +0.00031 eV in pool B. Intact-minus-shuffled mean regret was -0.00849 and +0.00025 eV. Pool A cleared both registered margins after every single-start omission. Composition EI left insufficient room to clear the direct margin in pool B.

![Paired terminal regret by measured pool and start](../studies/p5-bacus-cross-process-search/e83_results.png)

Each dot is one matched start. Diamonds show the full mean, and the short segments span the leave-one-start-out means. Negative differences favor intact XRD. The direct threshold is −0.05 eV, and the pairing threshold is zero.

| Pool | Composition mean regret (eV) | Composition optimum hits | Intact − composition (eV) | Intact − mean shuffle (eV) | Both margins stable to dropping any start |
|---|---:|---:|---:|---:|---|
| A (176 sites) | 0.09178 | 22/32 | -0.07728 | -0.00849 | Yes |
| B (132 sites) | 0.00156 | 25/32 | +0.00031 | +0.00025 | No |

| Pool | Direct mean range over omitted starts (eV) | Pairing mean range over omitted starts (eV) |
|---|---:|---:|
| A (176 sites) | [-0.07977, -0.05881] | [-0.00877, -0.00354] |
| B (132 sites) | [+0.00000, +0.00065] | [-0.00006, +0.00042] |

Composition EI reached mean final regret at or below 0.05 eV in B (132 sites). Nonnegative regret makes the registered direct gain mathematically unreachable for those observed starts.

| Pool | Intact − map 1 | Intact − map 2 | Intact − map 3 | Intact − map 4 | Intact − map 5 | Intact − map 6 | Intact − map 7 | Intact − map 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A (176 sites) | +0.00000 | +0.00000 | -0.01081 | -0.01663 | +0.00000 | -0.02025 | -0.02025 | +0.00000 |
| B (132 sites) | -0.00031 | +0.00031 | +0.00031 | +0.00000 | +0.00062 | +0.00016 | +0.00031 | +0.00062 |

In pool A, intact XRD beat the map ensemble in 4/32 starts and matched 4/8 individual map means. In pool B, intact XRD beat the map ensemble in 3/32 starts and matched 1/8 individual map means.

Both pools used their own measured property surface and public wafer context. Within each replay, all policies shared six geometry-selected initial observations and the same 20-property budget. The acquired PCA1 residual policies learned from their own measured histories, and each local sample shuffle stayed within its wafer. Local shuffling can preserve composition-associated information. Results concern the registered representation, empirical loading fit and wafer-blocked working covariance. [Design](../studies/p5-bacus-cross-process-search/DESIGN.md) · [Source qualification](../studies/p5-bacus-cross-process-search/SOURCE_QUALIFICATION.md)

The two pools are descriptive measured settings. The 32 starts share each pool's surface and the eight maps reuse the same measured spectra. The composition coverage, pool size and deposition context mix differ between pools, so differences cannot isolate any one of those conditions. [Independent review](../studies/p5-bacus-cross-process-search/POST_RUN_REVIEW.md) · [Canonical terminal contrasts](../studies/p5-bacus-cross-process-search/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0083-bacus-cross-process-search.zip)
