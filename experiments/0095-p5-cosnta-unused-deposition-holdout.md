# Experiment 95: Does acquired XRD improve final regret on unused Co–Sn–Ta depositions?

- Experiment number: **95**
- Experiment key: `study:p5-cosnta-unused-deposition-holdout`
- Status: `science_complete`
- [Original report](../studies/p5-cosnta-unused-deposition-holdout/FINDINGS.md)
- Original report SHA-256: `6f1b58d182ff93cbd044578575b5d0d5eda7e09a8f6c209ce5d13d435e8fe1de`

Experiment 95 completed 176 measured replays on one Co–Sn–Ta holdout with 124 eligible sites. Composition EI had 0.000375 eV of mean final regret. Pooling gained -0.00037 eV over composition and +0.00009 eV over its matched shuffles. Wafer-specific fitting gained +0.00013 eV over composition, +0.00056 eV over its shuffles and +0.00050 eV over pooling. Pooling fell short of its joint practical criterion. Wafer-specific fitting fell short of its joint practical criterion. Composition-only regret capped the possible direct gain below the strict practical margin.

![Composition opportunity and paired final-regret gains](../studies/p5-cosnta-unused-deposition-holdout/e95_results.png)

The dashed line marks 0.05 eV of composition-only regret. Positive differences in the right panel favor the first policy named. The contextual criterion requires more than 0.05 eV over composition and positive gains over both the contextual shuffles and pooled intact XRD. The pooled criterion requires more than 0.05 eV over composition and a positive gain over the pooled shuffles.

| Pool | Sites | Composition regret (eV) | Composition optimum hits | Pooled gain over composition (eV) | Pooled gain over shuffles (eV) | Context gain over composition (eV) | Context gain over shuffles (eV) | Context gain over pooling (eV) | All contextual margins | Stable to single-start omission |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| A | 124 | 0.00037 | 14/16 | -0.00037 | +0.00009 | +0.00013 | +0.00056 | +0.00050 | No | No |

| Pool | Fit | All fit-specific margins | Stable to each start omission | Stable to each map omission | Pairing range omitting one map (eV) |
|---|---|---|---|---|---:|
| A | Pooled | No | No | No | [+0.00002, +0.00023] |
| A | Contextual | No | No | No | [+0.00052, +0.00067] |

| Policy | A |
|---|---:|
| Composition EI | 0.00037 |
| Pooled intact XRD | 0.00075 |
| Contextual intact XRD | 0.00025 |
| Pooled shuffle 1 | 0.00106 |
| Pooled shuffle 2 | 0.00044 |
| Pooled shuffle 3 | 0.00087 |
| Pooled shuffle 4 | 0.00100 |
| Contextual shuffle 1 | 0.00050 |
| Contextual shuffle 2 | 0.00094 |
| Contextual shuffle 3 | 0.00094 |
| Contextual shuffle 4 | 0.00087 |

The policy table shows mean final regret in eV. Each start counts six initial and 14 adaptive property observations. Both XRD fits use the same raw-PCA1 procedure and the same 4 within-wafer maps. Averaging shuffles inside each start keeps pairing distinct from actual optimization gain. The change in pairing gain combines the intact gain over pooled XRD and the change in the shuffle mean.

| Pool | Paired final contrast | Mean (eV) | Leave-one-start-out range (eV) |
|---|---|---:|---:|
| A | Contextual gain over composition | +0.00013 | [-0.00020, +0.00020] |
| A | Pooled gain over composition | -0.00037 | [-0.00067, -0.00007] |
| A | Contextual gain over pooled XRD | +0.00050 | [+0.00027, +0.00060] |
| A | Contextual gain over its shuffles | +0.00056 | [+0.00047, +0.00067] |
| A | Pooled gain over its shuffles | +0.00009 | [-0.00008, +0.00042] |
| A | Contextual minus pooled pairing gain | +0.00047 | [+0.00022, +0.00058] |
| A | Contextual minus pooled shuffle regret | -0.00003 | [-0.00013, +0.00013] |

The single holdout task includes unused libraries 7118, 7095 and 6706. The 124 eligible sites come from three depositions within the same archive campaign as E89 and E91. Matched starts and donor maps quantify sensitivity on this fixed search surface. The policy comparison leaves the physical relationship and transfer across campaigns open. [Design](../studies/p5-cosnta-unused-deposition-holdout/DESIGN.md) · [Data provenance](../studies/p5-cosnta-unused-deposition-holdout/DATA_PROVENANCE.md) · [Independent review](../studies/p5-cosnta-unused-deposition-holdout/POST_RUN_REVIEW.md)

[Canonical terminal contrasts and map sensitivities](../studies/p5-cosnta-unused-deposition-holdout/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0095-cosnta-unused-deposition-holdout.zip)
