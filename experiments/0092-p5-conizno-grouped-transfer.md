# Experiment 92: Does pooled XRD loading recur across six Co–Ni–Zn–O joint searches?

- Experiment number: **92**
- Experiment key: `study:p5-conizno-grouped-transfer`
- Status: `science_complete`
- [Original report](../studies/p5-conizno-grouped-transfer/FINDINGS.md)
- Original report SHA-256: `54351c6ded343a2663ea6fcdd21c3be9529eae6992f012103914a70ec560ca37`

Experiment 92 completed 264 measured replays on 6 disjoint Co–Ni–Zn–O tasks. Composition regret left room above 0.05 eV in 4 of 6 pools. Contextual fitting cleared all three registered margins in 0 of 6 pools, with 0 retaining all three under every single-start omission. The equal-pool mean contextual gains were -0.00050 eV over composition, +0.00559 eV over matched shuffles and +0.01212 eV over intact pooling. Pooling gained -0.01262 eV over composition on the same equal-pool scale. Pooling cleared the practical direct and pairing margins in 0 of 6 pools, with 0 retaining both after every single-start and single-map omission. Contextual fitting had lower intact regret in 4, pooling in 1, and 1 tied.

![Composition opportunity and contextual final-regret gains](../studies/p5-conizno-grouped-transfer/e92_results.png)

The dashed line marks 0.05 eV of composition-only regret. Positive differences in the right panel favor contextual XRD. The registered useful result requires more than 0.05 eV over composition and positive gains over both the contextual shuffles and pooled intact XRD.

| Pool | Sites | Composition regret (eV) | Composition optimum hits | Pooled gain over composition (eV) | Pooled gain over shuffles (eV) | Context gain over composition (eV) | Context gain over shuffles (eV) | Context gain over pooling (eV) | All contextual margins | Stable to single-start omission |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| A | 264 | 0.71400 | 0/4 | -0.04000 | -0.03000 | +0.00000 | +0.02000 | +0.04000 | No | No |
| B | 264 | 0.21100 | 0/4 | +0.00000 | +0.00300 | +0.00000 | +0.00000 | +0.00000 | No | No |
| C | 264 | 0.12650 | 0/4 | +0.00050 | +0.00781 | +0.01125 | +0.01094 | +0.01075 | No | No |
| D | 220 | 0.05975 | 1/4 | -0.04200 | -0.01625 | -0.01325 | +0.01075 | +0.02875 | No | No |
| E | 176 | 0.04150 | 0/4 | -0.00150 | +0.00944 | +0.00000 | +0.00112 | +0.00150 | No | No |
| F | 176 | 0.01425 | 1/4 | +0.00725 | +0.00131 | -0.00100 | -0.00925 | -0.00825 | No | No |

| Pool | Fit | All fit-specific margins | Stable to each start omission | Stable to each map omission | Pairing range omitting one map (eV) |
|---|---|---|---|---|---:|
| A | Pooled | No | No | No | [-0.04000, -0.02667] |
| A | Contextual | No | No | No | [+0.01333, +0.02667] |
| B | Pooled | No | No | No | [+0.00200, +0.00400] |
| B | Contextual | No | No | No | [+0.00000, +0.00000] |
| C | Pooled | No | No | No | [+0.00158, +0.01550] |
| C | Contextual | No | No | No | [+0.00000, +0.01458] |
| D | Pooled | No | No | No | [-0.02800, -0.00767] |
| D | Contextual | No | No | No | [+0.00975, +0.01175] |
| E | Pooled | No | No | No | [-0.00050, +0.01308] |
| E | Contextual | No | No | No | [+0.00100, +0.00150] |
| F | Pooled | No | No | No | [+0.00025, +0.00292] |
| F | Contextual | No | No | No | [-0.00983, -0.00900] |

| Policy | A | B | C | D | E | F |
|---|---:|---:|---:|---:|---:|---:|
| Composition EI | 0.71400 | 0.21100 | 0.12650 | 0.05975 | 0.04150 | 0.01425 |
| Pooled intact XRD | 0.75400 | 0.21100 | 0.12600 | 0.10175 | 0.04300 | 0.00700 |
| Contextual intact XRD | 0.71400 | 0.21100 | 0.11525 | 0.07300 | 0.04150 | 0.01525 |
| Pooled shuffle 1 | 0.71400 | 0.21700 | 0.14575 | 0.07825 | 0.04300 | 0.00350 |
| Pooled shuffle 2 | 0.71400 | 0.21700 | 0.11075 | 0.12075 | 0.08225 | 0.01125 |
| Pooled shuffle 3 | 0.75400 | 0.21100 | 0.15250 | 0.08325 | 0.04300 | 0.01150 |
| Pooled shuffle 4 | 0.71400 | 0.21100 | 0.12625 | 0.05975 | 0.04150 | 0.00700 |
| Contextual shuffle 1 | 0.75400 | 0.21100 | 0.11525 | 0.08075 | 0.04150 | 0.00525 |
| Contextual shuffle 2 | 0.75400 | 0.21100 | 0.15900 | 0.08075 | 0.04300 | 0.00775 |
| Contextual shuffle 3 | 0.71400 | 0.21100 | 0.11525 | 0.08675 | 0.04300 | 0.00575 |
| Contextual shuffle 4 | 0.71400 | 0.21100 | 0.11525 | 0.08675 | 0.04300 | 0.00525 |

The policy table shows mean final regret in eV. Each start counts six initial and 14 adaptive property observations. Both XRD fits use the same raw-PCA1 procedure and the same 4 within-wafer maps. Averaging shuffles inside each start keeps pairing distinct from actual optimization gain. The change in pairing gain combines the intact gain over pooled XRD and the change in the shuffle mean.

| Pool | Paired final contrast | Mean (eV) | Leave-one-start-out range (eV) |
|---|---|---:|---:|
| A | Contextual gain over composition | +0.00000 | [+0.00000, +0.00000] |
| A | Pooled gain over composition | -0.04000 | [-0.05333, +0.00000] |
| A | Contextual gain over pooled XRD | +0.04000 | [+0.00000, +0.05333] |
| A | Contextual gain over its shuffles | +0.02000 | [+0.00000, +0.02667] |
| A | Pooled gain over its shuffles | -0.03000 | [-0.04000, +0.00000] |
| A | Contextual minus pooled pairing gain | +0.05000 | [+0.00000, +0.06667] |
| A | Contextual minus pooled shuffle regret | +0.01000 | [+0.00000, +0.01333] |
| B | Contextual gain over composition | +0.00000 | [+0.00000, +0.00000] |
| B | Pooled gain over composition | +0.00000 | [+0.00000, +0.00000] |
| B | Contextual gain over pooled XRD | +0.00000 | [+0.00000, +0.00000] |
| B | Contextual gain over its shuffles | +0.00000 | [+0.00000, +0.00000] |
| B | Pooled gain over its shuffles | +0.00300 | [+0.00000, +0.00400] |
| B | Contextual minus pooled pairing gain | -0.00300 | [-0.00400, +0.00000] |
| B | Contextual minus pooled shuffle regret | -0.00300 | [-0.00400, +0.00000] |
| C | Contextual gain over composition | +0.01125 | [-0.01100, +0.02600] |
| C | Pooled gain over composition | +0.00050 | [-0.04333, +0.05900] |
| C | Contextual gain over pooled XRD | +0.01075 | [-0.04400, +0.05833] |
| C | Contextual gain over its shuffles | +0.01094 | [+0.00000, +0.01458] |
| C | Pooled gain over its shuffles | +0.00781 | [-0.00258, +0.02400] |
| C | Contextual minus pooled pairing gain | +0.00312 | [-0.02400, +0.01717] |
| C | Contextual minus pooled shuffle regret | -0.00763 | [-0.04317, +0.02000] |
| D | Contextual gain over composition | -0.01325 | [-0.02800, +0.01833] |
| D | Pooled gain over composition | -0.04200 | [-0.06400, -0.02000] |
| D | Contextual gain over pooled XRD | +0.02875 | [+0.01033, +0.03833] |
| D | Contextual gain over its shuffles | +0.01075 | [+0.00400, +0.01433] |
| D | Pooled gain over its shuffles | -0.01625 | [-0.02167, -0.00767] |
| D | Contextual minus pooled pairing gain | +0.02700 | [+0.02200, +0.03317] |
| D | Contextual minus pooled shuffle regret | -0.00175 | [-0.01117, +0.01167] |
| E | Contextual gain over composition | +0.00000 | [+0.00000, +0.00000] |
| E | Pooled gain over composition | -0.00150 | [-0.00200, +0.00000] |
| E | Contextual gain over pooled XRD | +0.00150 | [+0.00000, +0.00200] |
| E | Contextual gain over its shuffles | +0.00112 | [+0.00000, +0.00150] |
| E | Pooled gain over its shuffles | +0.00944 | [-0.00050, +0.01308] |
| E | Contextual minus pooled pairing gain | -0.00831 | [-0.01308, +0.00200] |
| E | Contextual minus pooled shuffle regret | -0.00981 | [-0.01308, +0.00000] |
| F | Contextual gain over composition | -0.00100 | [-0.01333, +0.00900] |
| F | Pooled gain over composition | +0.00725 | [-0.00233, +0.01200] |
| F | Contextual gain over pooled XRD | -0.00825 | [-0.01100, -0.00300] |
| F | Contextual gain over its shuffles | -0.00925 | [-0.01308, -0.00392] |
| F | Pooled gain over its shuffles | +0.00131 | [-0.00025, +0.00292] |
| F | Contextual minus pooled pairing gain | -0.01056 | [-0.01350, -0.00550] |
| F | Contextual minus pooled shuffle regret | -0.00231 | [-0.00250, -0.00183] |

The six disjoint joint tasks use E72's measured specimens. The year strata and group sizes were set from source metadata. Year covaries with deposition conditions, while matched starts and maps assess sensitivity within each fixed property surface. The results do not identify the physical coupling signs. [Design](../studies/p5-conizno-grouped-transfer/DESIGN.md) · [Data provenance](../studies/p5-conizno-grouped-transfer/DATA_PROVENANCE.md) · [Independent review](../studies/p5-conizno-grouped-transfer/POST_RUN_REVIEW.md)

[Canonical terminal contrasts and map sensitivities](../studies/p5-conizno-grouped-transfer/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0092-conizno-grouped-transfer.zip)
