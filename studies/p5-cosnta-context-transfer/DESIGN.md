# Experiment 89 design

Test whether the measured contextual XRD result from E88 recurs on two prospectively formed Co–Sn–Ta pools. Keep the loading comparison and optimization horizon fixed. The exact measured archive and the sources used to qualify it are bound before any optimizer replay. [Data provenance](DATA_PROVENANCE.md)

| Pool | Wafer IDs in registered order | Eligible physical sites by wafer | Total sites |
|---|---|---|---:|
| A | 6684, 7345, 7361, 6693 | 41, 44, 44, 41 | 170 |
| B | 7412, 7181, 6679, 7446 | 36, 34, 35, 42 | 147 |

Use each qualified finite, exactly aligned record in the two frozen pools. Keep the order and identity of all 317 physical sites. The public wafer contexts are categorical. Normalize the three actual ordered measured XRF coordinates `TaO`, `CoO`, `SnO` for Euclidean composition distances. Preserve the common 661-channel native diffraction axis. Maximize the recorded direct optical gap in eV. The archive's original property and source values remain with the evaluator until the policy commits to a site.

Use 16 fresh matched starts per pool. Select one uniform geometry-only site per wafer in registered order, then add two sites by maximin distance in public composition space with lower canonical row resolving ties. Pin the start and map masters `202612128901` and `202612128902` before execution. Build four fixed within-wafer composition-local derangements using E88's rules, keeping all maps. Both XRD learners use the same map assignment for each matched control. Scope choices to the registered pool. No interpolation, filtering by magnitude, or unmeasured property is part of a run.

Use eleven arms per start: composition EI, pooled intact XRD, wafer-specific intact XRD, four pooled maps and four wafer-specific maps. Reuse E88's wafer-blocked covariance, raw acquired-only PCA1, leave-one-out preprocessing and fixed signed loading grid with its exact tie rule. The contextual estimator minimizes the same held-out fold scores within each wafer. The pooled estimator shares one signed loading. Keep the initial six observations within the complete 20-property budget and use the same acquired-information boundary in every arm. Confirmed simple regret after observation 20 is the sole optimization performance endpoint.

Report all 352 complete replays, absolute arm regrets and optimum hits, within-start matched gains over composition and each fit's own shuffle mean, and the intact contextual gain over pooling. Keep all start and individual matched-map sensitivities. A useful contextual result on a pool requires strict mean gains above 0.05 eV over composition, above zero over matched contextual shuffles, and above zero over pooled intact XRD. Check the same margins after each single-start omission and report results for both pools. Composition's final mean regret bounds the possible direct gain. Retain and report any pool where that bound puts the practical margin out of reach. Pairing differences can reflect both intact changes and changes in the shuffle regret. Summarize the two tasks with equal weights while retaining their separate results.

The prospective intake retained exact finite pairs and recorded missingness. The two disjoint pools share source lineage and use a fixed subset of the qualified inventory. Their qualifying criteria, process context, domain and matched-start variation govern the conclusions. This replay can test contextual optimizer performance and leaves attribution of physical relationship signs open.
