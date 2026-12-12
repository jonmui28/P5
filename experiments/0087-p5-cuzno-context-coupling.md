# Experiment 87: Does wafer-specific XRD coupling improve optimization on a measured Cu–Zn–O search?

- Experiment number: **87**
- Experiment key: `study:p5-cuzno-context-coupling`
- Status: `science_complete`
- [Original report](../studies/p5-cuzno-context-coupling/FINDINGS.md)
- Original report SHA-256: `1665951673a77b008cda4da16c80d57b4cabc3c7e9c377b0602981a53b8be5a4`

Experiment 87 completed 608 measured replays on one 88-site Cu–Zn–O search. Contextual XRD gained +0.00000 eV versus composition, +0.00174 eV versus its shuffle mean and -0.00278 eV versus pooled intact XRD. Composition EI left 0.01391 eV of mean final regret. Composition EI left insufficient final regret to clear the practical direct-gain margin.

![Matched-start final-regret effects](../studies/p5-cuzno-context-coupling/e87_results.png)

Dots show matched starts and diamonds show means. The dashed mark is the 0.05 eV practical margin for the contextual gain over composition.

| Final contrast after 20 properties | Mean (eV) | Leave-one-start-out range (eV) | Positive starts |
|---|---:|---:|---:|
| Contextual gain over composition | +0.00000 | [-0.00287, +0.00287] | 2/32 |
| Pooled gain over composition | +0.00278 | [+0.00000, +0.00287] | 1/32 |
| Contextual gain over pooled XRD | -0.00278 | [-0.00574, +0.00000] | 1/32 |
| Contextual gain over its shuffles | +0.00174 | [-0.00036, +0.00431] | 8/32 |
| Pooled gain over its shuffles | +0.00452 | [+0.00323, +0.00646] | 9/32 |
| Contextual minus pooled pairing gain | -0.00278 | [-0.00574, +0.00072] | 5/32 |
| Contextual minus pooled shuffle regret | +0.00000 | [-0.00108, +0.00072] | 4/32 |

| Policy | Mean terminal regret (eV) | Optimum hits |
|---|---:|---:|
| Composition EI | 0.01391 | 27/32 |
| Pooled intact XRD | 0.01112 | 28/32 |
| Contextual intact XRD | 0.01391 | 27/32 |
| Pooled shuffle 1 | 0.02225 | 24/32 |
| Pooled shuffle 2 | 0.01947 | 25/32 |
| Pooled shuffle 3 | 0.01112 | 28/32 |
| Pooled shuffle 4 | 0.02225 | 24/32 |
| Pooled shuffle 5 | 0.01112 | 28/32 |
| Pooled shuffle 6 | 0.01112 | 28/32 |
| Pooled shuffle 7 | 0.02225 | 24/32 |
| Pooled shuffle 8 | 0.00556 | 30/32 |
| Contextual shuffle 1 | 0.02503 | 23/32 |
| Contextual shuffle 2 | 0.01669 | 26/32 |
| Contextual shuffle 3 | 0.01669 | 26/32 |
| Contextual shuffle 4 | 0.02225 | 24/32 |
| Contextual shuffle 5 | 0.00556 | 30/32 |
| Contextual shuffle 6 | 0.00834 | 29/32 |
| Contextual shuffle 7 | 0.02225 | 24/32 |
| Contextual shuffle 8 | 0.00834 | 29/32 |

The pairing comparisons average eight shuffles within each start. Individual mapped effects and matched-map omission results are available in the canonical evidence. The change in pairing gain is the sum of the intact contextual gain over pooling and the change in the shuffle mean. The absolute composition regret bounds what either XRD method could gain on this task. [Canonical contrasts](../studies/p5-cuzno-context-coupling/result/evidence/primary_contrasts.json)

Both XRD models used acquired-only PCA1, the same process-blocked marginal covariances and the same eight within-wafer maps. The contextual model changed only how each wafer's signed coupling was fitted. This replay used two same-campaign depositions as one property surface. Repeated starts and maps assess within-task sensitivity. [Design](../studies/p5-cuzno-context-coupling/DESIGN.md) · [Source provenance](../studies/p5-cuzno-context-coupling/DATA_PROVENANCE.md) · [Independent review](../studies/p5-cuzno-context-coupling/POST_RUN_REVIEW.md) · [Evidence archive](../artifacts/p5-experiment-0087-cuzno-context-coupling.zip)
