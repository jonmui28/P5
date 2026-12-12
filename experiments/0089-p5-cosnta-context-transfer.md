# Experiment 89: Does wafer-specific XRD coupling transfer to prospectively formed Co–Sn–Ta pools?

- Experiment number: **89**
- Experiment key: `study:p5-cosnta-context-transfer`
- Status: `science_complete`
- [Original report](../studies/p5-cosnta-context-transfer/FINDINGS.md)
- Original report SHA-256: `3398453318e5ad2a011e74e19270274c2ca3fa37274d6eed07e62b890cc848c3`

Experiment 89 completed 352 measured replays on 2 disjoint Co–Sn–Ta tasks. Composition regret left room above 0.05 eV in 1 of 2 pools. Contextual fitting cleared all three registered margins in 0 of 2 pools, with 0 retaining all three under every single-start omission. The equal-pool mean contextual gains were -0.03803 eV over composition, +0.00127 eV over matched shuffles and -0.33547 eV over intact pooling. Pooling gained +0.29744 eV over composition on the same equal-pool scale.

![Composition opportunity and contextual final-regret gains](../studies/p5-cosnta-context-transfer/e89_results.png)

The dashed line marks 0.05 eV of composition-only regret. Positive differences in the right panel favor contextual XRD. The registered useful result requires more than 0.05 eV over composition and positive gains over both the contextual shuffles and pooled intact XRD.

| Pool | Sites | Composition regret (eV) | Composition optimum hits | Pooled gain over composition (eV) | Pooled gain over shuffles (eV) | Context gain over composition (eV) | Context gain over shuffles (eV) | Context gain over pooling (eV) | All contextual margins | Stable to single-start omission |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| A | 170 | 0.88025 | 1/16 | +0.59450 | +0.16356 | -0.07587 | -0.00081 | -0.67037 | No | No |
| B | 147 | 0.00375 | 2/16 | +0.00038 | +0.00009 | -0.00019 | +0.00334 | -0.00056 | No | No |

| Policy | A | B |
|---|---:|---:|
| Composition EI | 0.88025 | 0.00375 |
| Pooled intact XRD | 0.28575 | 0.00338 |
| Contextual intact XRD | 0.95613 | 0.00394 |
| Pooled shuffle 1 | 0.52369 | 0.00350 |
| Pooled shuffle 2 | 0.35188 | 0.00300 |
| Pooled shuffle 3 | 0.34706 | 0.00413 |
| Pooled shuffle 4 | 0.57463 | 0.00325 |
| Contextual shuffle 1 | 0.85306 | 0.01763 |
| Contextual shuffle 2 | 0.88588 | 0.00363 |
| Contextual shuffle 3 | 1.16875 | 0.00425 |
| Contextual shuffle 4 | 0.91356 | 0.00363 |

The policy table shows mean final regret in eV. Each start counts six initial and 14 adaptive property observations. Both XRD fits use the same raw-PCA1 procedure and the same 4 within-wafer maps. Averaging shuffles inside each start keeps pairing distinct from actual optimization gain. The change in pairing gain combines the intact gain over pooled XRD and the change in the shuffle mean.

| Pool | Paired final contrast | Mean (eV) | Leave-one-start-out range (eV) |
|---|---|---:|---:|
| A | Contextual gain over composition | -0.07587 | [-0.23533, +0.08900] |
| A | Pooled gain over composition | +0.59450 | [+0.46047, +0.63940] |
| A | Contextual gain over pooled XRD | -0.67037 | [-0.86947, -0.54140] |
| A | Contextual gain over its shuffles | -0.00081 | [-0.14033, +0.08243] |
| A | Pooled gain over its shuffles | +0.16356 | [+0.08760, +0.18237] |
| A | Contextual minus pooled pairing gain | -0.16437 | [-0.31480, -0.00517] |
| A | Contextual minus pooled shuffle regret | +0.50600 | [+0.37490, +0.69180] |
| B | Contextual gain over composition | -0.00019 | [-0.00047, +0.00013] |
| B | Pooled gain over composition | +0.00038 | [+0.00013, +0.00053] |
| B | Contextual gain over pooled XRD | -0.00056 | [-0.00087, -0.00027] |
| B | Contextual gain over its shuffles | +0.00334 | [-0.00037, +0.00390] |
| B | Pooled gain over its shuffles | +0.00009 | [-0.00012, +0.00025] |
| B | Contextual minus pooled pairing gain | +0.00325 | [-0.00050, +0.00387] |
| B | Contextual minus pooled shuffle regret | +0.00381 | [+0.00010, +0.00418] |

The two joint pools were frozen by source completeness and deposition ordering before the replays. Their wafers are disjoint and share HTEM lineage. Missing exact pairs can restrict the represented material domain. Matched starts and maps quantify sensitivity on these two task surfaces. Final regret leaves physical coupling signs unresolved. [Design](../studies/p5-cosnta-context-transfer/DESIGN.md) · [Data provenance](../studies/p5-cosnta-context-transfer/DATA_PROVENANCE.md) · [Independent review](../studies/p5-cosnta-context-transfer/POST_RUN_REVIEW.md)

[Canonical terminal contrasts and map sensitivities](../studies/p5-cosnta-context-transfer/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0089-cosnta-context-transfer.zip)
