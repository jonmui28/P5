# Experiment 188: Can paid displacement profiles correct composition-based predictions of alloy reward?

- Experiment number: **188**
- Experiment key: `study:p5-displacement-residual-transfer`
- Status: `science_complete`
- [Original report](../studies/p5-displacement-residual-transfer/FINDINGS.md)
- Original report SHA-256: `809cc7be59ec04a5dce2192bee00a866b1ec86ac620593f715f406f021f5f6f0`


Positive control-minus-intact gains favor displacement transfer. Values and simultaneous intervals are in meV/atom. Inference covers starting-set variation on this calculated archive.

| Window | Control | Headroom | Gain | Adjusted interval | Wins / ties / losses | Direction | Registered margin |
|---|---|---:|---:|---|---|---|---|
| 13-20 | ordinary | 73.680 | -6.327 | [-13.574, 0.792] | 11 / 9 / 28 | unresolved | 20 excluded |
| 13-20 | matched | 74.385 | -5.622 | [-12.139, 0.501] | 10 / 12 / 26 | unresolved | 20 excluded |
| 13-20 | reassigned | 76.716 | -3.292 | [-9.186, 2.146] | 14 / 9 / 25 | unresolved | 0 unresolved |
| 40 | ordinary | 0.443 | -2.274 | [-7.295, 0.000] | 0 / 46 / 2 | unresolved | 20 excluded |
| 40 | matched | 1.463 | -1.255 | [-5.021, 0.000] | 0 / 47 / 1 | unresolved | 20 excluded |
| 40 | reassigned | 2.111 | -0.607 | [-2.429, 0.000] | 0 / 47 / 1 | unresolved | 0 unresolved |

E188 completed 192 trajectories in one submission. At count 40 the intact arm averaged 2.718 meV/atom regret and ordinary EI averaged 0.443. Window 13-20 did not meet the structural-support criteria, with reassignment active on 6/48 panels. Weak reassignment leaves pairing attribution unresolved. Window 40 did not meet the structural-support criteria, with reassignment active on 45/48 panels.

| Paid count | Model | All-row MAE | Top-decile MAE | Changed proposals / 48 | Mean selected improvement | Fallbacks |
|---:|---|---:|---:|---:|---:|---:|
| 12 | ordinary | 87.273 | 88.290 | 0 | 29.663 | 0 |
| 12 | matched | 87.057 | 87.657 | 13 | 28.422 | 0 |
| 12 | intact | 87.020 | 88.843 | 17 | 25.040 | 0 |
| 12 | own_profile | 79.914 | 85.438 | 37 | 21.242 | 0 |
| 20 | ordinary | 80.419 | 86.620 | 0 | 9.539 | 0 |
| 20 | matched | 80.266 | 87.324 | 10 | 9.998 | 0 |
| 20 | intact | 80.036 | 87.497 | 13 | 9.699 | 0 |
| 20 | own_profile | 74.652 | 82.723 | 24 | 11.876 | 0 |

The numerical results include diagnostic denominators, optimum hits at each count, fallback counts and all 48 leave-one-panel-out estimates per contrast.

[Calculated alloy data](https://doi.org/10.5281/zenodo.10854500) · [Independent audit](../studies/p5-displacement-residual-transfer/independent_audit.json) · [Numerical results](../studies/p5-displacement-residual-transfer/summary.json)
