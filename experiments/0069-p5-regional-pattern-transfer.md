# Experiment 69: Does structure help when covariance patterns vary by region?

- Experiment number: **69**
- Experiment key: `study:p5-regional-pattern-transfer`
- Status: `science_complete`
- [Original report](../studies/p5-regional-pattern-transfer/FINDINGS.md)
- Original report SHA-256: `9ae725d60cda406017680847ccbf79c403d2ab3ec166eb280b52e65663db02a9`

Experiment 69 compared global and regional pattern sharing across 256 paired libraries. The regional source effect after 20 measurements was -0.037419 (simultaneous interval [-0.077335, -0.000668]); the predefined 0.05-unit worthwhile gain was unresolved. The regional interval lies entirely below zero, supporting a favorable effect direction. The regional-minus-global source-effect interaction was -0.018649 ([-0.065528, +0.025939]), classified unresolved. All four policies learned continuously. This study tests regional transfer under fixed known kernels and acquired-only structure; physical relevance and broader dataset conditions remain open.

Independent audit: [independent_audit.json](../studies/p5-regional-pattern-transfer/independent_audit.json).

The four composition regions contain 87, 88, 88 and 88 candidates. The common six-point initial design supplies 1, 2, 2 and 1 observations. Both settings use the same spatial blocks, conditionally independent given the pattern labels. A global unknown pattern is shared across blocks; regional unknown patterns are independently drawn. Property-only and assisted policies use the matching exact inference model and continually updated EI. Eight structural fields are observed after committing each selected synthesis/property experiment.

| Setting and information | Mean regret after 20 | Terminal optimum count |
|---|---:|---:|
| Global · property only | 0.154983 | 168/256 |
| Global · 8 sources | 0.136213 | 171/256 |
| Regional · property only | 0.245788 | 134/256 |
| Regional · 8 sources | 0.208369 | 140/256 |

The global source effect is -0.018770, descriptive only. Initial-optimum counts were 20 global and 12 regional; all were retained.

| Registered paired contrast | Mean | Simultaneous interval | Classification |
|---|---:|---|---|
| Regional source effect; worthwhile threshold −0.05 | -0.037419 | [-0.077335, -0.000668] | unresolved |
| Regional minus global effect; threshold 0 | -0.018649 | [-0.065528, +0.025939] | unresolved |

Both comparisons must pass for the combined worthwhile-regional-benefit and stronger-regional-effect claim. An interaction can reflect harm in the global setting; the absolute regional contrast addresses that possibility. The regional effect's direction and its predefined worthwhile magnitude are separate conclusions. The interaction interval determines whether a larger regional effect is established.

![Full count curves and registered regional-transfer contrasts](../studies/p5-regional-pattern-transfer/e69_results.png)

## Pattern learning and region visits

| Policy | Weighted entropy after 6 | After 20 | Weighted true-pattern log score after 6 | After 20 |
|---|---:|---:|---:|---:|
| Global · property only | 0.673025 | 0.00513929 | -0.654164 | -0.00108993 |
| Global · 8 sources | 0.564761 | 3.06874e-20 | -0.583132 | 0 |
| Regional · property only | 0.689096 | 0.415274 | -0.68243 | -0.424464 |
| Regional · 8 sources | 0.659793 | 0.275009 | -0.664467 | -0.289325 |

Entropy and evaluator-only pattern scores are weighted by candidate counts per region. They describe remaining local ambiguity on a comparable per-candidate scale. Initial locations match; subsequent choices and information collection can differ. Pattern learning and visitation are mechanism descriptions; the registered efficacy endpoint remains confirmed regret after twenty measurements.

Global · property only, mean measurements in regions 0–3: 4.62, 5.15, 5.62, 4.61.

Global · 8 sources, mean measurements in regions 0–3: 4.57, 5.16, 5.63, 4.64.

Regional · property only, mean measurements in regions 0–3: 4.49, 4.86, 5.72, 4.92.

Regional · 8 sources, mean measurements in regions 0–3: 4.37, 4.89, 6.02, 4.72.

## Paired outcomes and scope

Global: assisted better/tied/worse = 26/212/18; ordered selection paths changed in 224/256 libraries.

Regional: assisted better/tied/worse = 41/185/30; ordered selection paths changed in 241/256 libraries.

Each within-setting comparison shares its exact target field. Region marginals, target means and pairwise covariances match across settings; higher-order joint dependence and realized surfaces change. The interaction therefore concerns this statistical-sharing condition under the fixed partition and policy. The global control here uses regional blocks and differs from earlier connected-domain controls.

All ceilings, adverse cases and ties are retained. Complete curves are secondary. The 256-library cohort was chosen from literal output bounds before outcomes; power depends on paired variability, and percentile-bootstrap simultaneous coverage is approximate. The result applies to the known-kernel shared-pattern model and matched twenty-measurement budget. Relating it to experimental materials requires independent evidence for regional boundaries, covariance transfer and characterization dependence.
