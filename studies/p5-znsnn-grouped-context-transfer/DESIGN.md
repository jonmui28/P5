# Experiment 88 design

Test whether E87's acquired-XRD comparison transfers to larger measured joint searches with distinct chemistry. E87's composition-only mean final regret was 0.01391 eV, below the registered 0.05 eV target. E88 uses every source-qualified Zn–Sn–N wafer from E79, in new multi-wafer search tasks frozen without using target rankings or any previous policy outcome. The material is new to the E87 comparison and was previously used in P5 as individual-wafer tasks. [Source qualification](DATA_PROVENANCE.md)

## Fixed measured tasks

Use the exact original E79 array archive with 22 wafers, 44 physical sites per wafer, 661 native diffraction channels and the recorded direct optical gap objective in eV. The public composition input is the two measured Zn/Sn cation fractions. Row-normalize and append an exact zero for the common distance interface. Keep physical identifiers distinct when rounded compositions coincide. The public categorical context is physical wafer. Sort the published library IDs in increasing order and partition them once as follows.

| Pool | Wafers | Sites |
|---|---|---:|
| A | 6648, 6867, 6975, 7002, 7031, 7073 | 264 |
| B | 7077, 7086, 7286, 7287, 7321, 7363 | 264 |
| C | 7417, 7473, 7622, 7708, 7771 | 220 |
| D | 7797, 7857, 7906, 8622, 9990 | 220 |

Each of six fresh matched starts per pool uses one uniform geometry-selected site per wafer in pool order. In five-wafer pools, fill the sixth site by maximin distance to the initial sites in public composition coordinates, preferring the lower canonical row on ties. Fix the start and shuffle master seeds at `202612128801` and `202612128802`, respectively. Register the exact SHA256/PCG64 stream names in the worker and audit. Generate four fixed within-wafer compatibility maps by E87's composition partition and registered within-leaf derangements. Every arm uses the same ordered six sites and each mapped policy uses the same realized map as its counterpart in the other fitting scope.

Run eleven arms per start in order: composition EI, pooled intact XRD, contextual intact XRD, pooled maps 1–4, contextual maps 1–4. Reuse E87's wafer-blocked marginal GP model and fit PCA1 and loading only on the arm's own acquired observations. The pooled estimator selects one signed loading using all acquired-fold scores. The contextual estimator selects a loading per observed wafer using the folds whose held-out observation belongs to that wafer. Keep the E87 signed grid and deterministic zero-first tie rule. With one initial observation in a wafer, its first local held-out forecast has zero within-wafer training receipts; the loading tie is an estimator consequence, separate from the evaluation endpoint. Target and source are only revealed after the candidate is committed. Score only final confirmed regret after 20 distinct properties, counting all six initial observations.

Report all 264 complete replays, absolute terminal regret and optimum hits by arm and pool, per-start and map results, and omission sensitivities. Compare contextual and pooled intact gains versus composition, gains versus matching within-start means of the four shuffles, and contextual intact gain versus pooled intact. Report the pairing difference with its intact and shuffle components. A useful contextual result in a pool requires strict mean gain >0.05 eV versus composition, >0 versus its own shuffles, and >0 versus intact pooling. Retain each pool even if composition mean regret makes the practical target mathematically unreachable. Report the equal-pool descriptive means alongside all pool-level results. Shared dataset lineage, distinct baseline opportunity and the fixed grouping constrain the interpretation. Repeated starts and maps assess within-pool sensitivity. This study neither fits a dataset classifier nor identifies a physical coupling sign.
