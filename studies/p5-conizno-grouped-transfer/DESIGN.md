# Experiment 92 design

Test recurrence of pooling's measured performance across six Co–Ni–Zn–O joint search pools. E88 found sufficient composition-only regret in four joint tasks, with a favorable yet start-sensitive contextual result in one. On Co–Sn–Ta pool A, pooled XRD beat wafer-specific XRD in E89 and E91, while its comparison with matched shuffles changed sign with fresh starts. E92 uses all 31 qualified E72 wafers in predeclared joint tasks. [Data provenance](DATA_PROVENANCE.md)

Use the exact E72 archive. Each wafer provides 44 physical records with measured composition, raw diffraction and recorded direct optical gap in eV. Normalize the ordered three actual composition channels `CoO`, `NiO`, `ZnO` for the existing kernel; wafer ID is public and categorical. Preserve the source order of site IDs and integer position codes. Confirm the exact common 661-channel native axis before collapsing the stored broadcast axis. The stored background field remains unused. Maximize the recorded direct gap.

Within each recorded year, sort the eligible wafer IDs numerically and use fixed consecutive groups of sizes 6/6/6 for 2010 and 5/4/4 for 2012. The following assignment was frozen from source metadata and membership, without selecting by outcomes or tested regret.

| Pool | Recorded year | Registered wafer IDs in order | Sites |
|---|---:|---|---:|
| A | 2010 | 6651, 6710, 6876, 6923, 6931, 6940 | 264 |
| B | 2010 | 7113, 7123, 7150, 7188, 7360, 7523 | 264 |
| C | 2010 | 7536, 7540, 7541, 7542, 7561, 7564 | 264 |
| D | 2012 | 6662, 6719, 6861, 6908, 6943 | 220 |
| E | 2012 | 7097, 7167, 7182, 7291 | 176 |
| F | 2012 | 7392, 7421, 7579, 7580 | 176 |

Use four fresh geometry-only starts per pool. Select one uniform initial observation per wafer in registered order, then fill to exactly six by public composition maximin, with lower canonical candidate index resolving ties. Register start and shuffle masters `202612129201` and `202612129202`. Make four within-wafer composition-local derangements using the same E88 rule with the new streams. Keep the exact same maps for pooled and wafer-specific policies and share the ordered six sites across every arm in a start.

Use 11 arms per start: composition EI, pooled intact XRD, wafer-specific intact XRD, four pooled maps and four wafer-specific maps. Reuse the E88 wafer-blocked covariance and E87 signed fits, with common acquired-only raw PCA1, fold refits and exact grid and acquisition ties. No policy receives a property's value or appropriate source before the site is committed. Confirm 20 unique property observations by the end of every replay, including the six starts. The sole BO performance endpoint is final confirmed simple regret after observation 20.

Retain the absolute arm outcomes and optimum hits, every paired start and map, omit-one-start and matched-map sensitivity, and the average effect across equally weighted pools. Direct gains compare each intact fit with composition. Pairing gains compare each with its own four-shuffle mean averaged inside each start. A contextual useful result in a pool requires mean direct gain strictly above 0.05 eV, positive gain over its shuffles and positive gain over intact pooling. A pooled practical and pairing result requires strict >0.05 eV over composition and >0 over its shuffles. Evaluate both results per pool and report which conditions survive start and map omissions. Composition-only mean regret bounds potential direct improvement on these starts. Retain every pool and every registered start regardless of that bound or observed direction.

The six disjoint joint pools share source lineage and reuse E72's specimens. Year allocates groups and covaries with measured deposition context, so differences across years remain descriptive. Starts and maps measure within-surface sensitivity. Final regret compares acquisition policies and cannot determine the sign of a physical coupling.
