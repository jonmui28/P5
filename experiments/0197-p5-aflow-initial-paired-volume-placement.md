# Experiment 197: Does initial paired-volume separation improve AFLOW composition search?

- Experiment number: **197**
- Experiment key: `study:p5-aflow-initial-paired-volume-placement`
- Status: `science_complete`
- [Original report](../studies/p5-aflow-initial-paired-volume-placement/FINDINGS.md)
- Original report SHA-256: `9c81281282e167cb534cd34d388925fea7112b5221d9010b9189131591ebdff3`


E197 audited 192 trajectories on 48 matched AFLOW panels. At count 40, mean intact regret was 720.69 meV/atom. Comparator-minus-intact gains with adjusted intervals were -48.60 [-168.39, +77.54] for ordinary EI, +50.10 [-68.24, +175.91] for residual placement and +8.16 [-126.93, +145.50] for exchanged placement. The terminal practical assessment was unresolved and placement attribution was unresolved. The early practical assessment was joint margin excluded and placement attribution was unresolved. Inference covers starting-panel variation on this fixed calculated archive.

One replay block counted 2,304 starting and 5,376 adaptive recipe observations. Every trajectory continued through 40 distinct recipes. All 48 panels contributed equally, including initialization hits, ties and inactive panels.

## Confirmed regret and discovery

| Arm | Mean at 13–20 | Mean at 40 | Exact hits at 40 | Above 100 at 40 | Within 20 at 12 | Never within 20 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ordinary | 972.49 | 672.09 | 1 | 47 | 1 | 47 |
| residual | 988.61 | 770.79 | 1 | 47 | 1 | 47 |
| intact | 980.84 | 720.69 | 1 | 47 | 1 | 47 |
| exchanged | 968.12 | 728.84 | 1 | 47 | 1 | 47 |

Regret is measured in meV/atom against the best eligible archived reward. The early endpoint averages counts 13–20 within each panel. Initialization attainment is recorded at 12. The trajectory table includes every count through 40.

## Gains relative to intact placement

| Endpoint | Comparator | Mean and adjusted interval | Intact wins | Ties | Intact losses |
| --- | --- | ---: | ---: | ---: | ---: |
| early | ordinary | -8.35 [-42.08, +16.53] | 11 | 31 | 6 |
| early | residual | +7.77 [-18.50, +34.28] | 11 | 33 | 4 |
| early | exchanged | -12.72 [-53.55, +17.59] | 8 | 29 | 11 |
| final | ordinary | -48.60 [-168.39, +77.54] | 5 | 34 | 9 |
| final | residual | +50.10 [-68.24, +175.91] | 9 | 35 | 4 |
| final | exchanged | +8.16 [-126.93, +145.50] | 8 | 33 | 7 |

Positive comparator-minus-intact gains favor intact placement. A single PCG64 stream seeded 197 resampled 48 whole panels 30,000 times for all six contrasts. Linear percentile bounds at 0.05/12 and 1 − 0.05/12 provide nominal 95% Bonferroni familywise coverage.

## Registered assessments

Practical support requires both nonstructural mean gains to reach 20 meV/atom and both adjusted lower bounds to exceed zero. With adequate comparator headroom, an upper bound below 20 against either control excludes the joint margin. Attribution also requires a positive exchange lower bound and at least five changed proposals on at least 36 intact-history panels.

- For early, the practical assessment was joint margin excluded and placement attribution was unresolved. Ordinary and residual headroom was 972.49 and 988.61 meV/atom. Exchange changed 221 proposals, with at least five changes on 26 of 48 panels.
- For final, the practical assessment was unresolved and placement attribution was unresolved. Ordinary and residual headroom was 672.09 and 770.79 meV/atom. Exchange changed 864 proposals, with at least five changes on 48 of 48 panels.

Exchange proposals were recomputed using identical paid histories without querying their outcomes. Geometry was released after twelve payments to the intact and exchanged arms only. Six labels remained fixed through count 40. Every arm updated its scalar model and incumbent with every paid reward.

## Severe terminal misses

| Comparator | Comparator only | Intact only | Both | Neither |
| --- | ---: | ---: | ---: | ---: |
| ordinary | 0 (+0.00) | 0 (+0.00) | 47 (-48.60) | 1 (+0.00) |
| residual | 0 (+0.00) | 0 (+0.00) | 47 (+50.10) | 1 (+0.00) |
| exchanged | 0 (+0.00) | 0 (+0.00) | 47 (+8.16) | 1 (+0.00) |

Each cell gives the panel count and contribution in meV/atom. Severe misses exceed 100. Category sums divided by 48 add to the terminal mean gain before rounding.

## Scope and records

The archive contains 1,036 eligible AFLOW binary compositions and 2,072 existing relaxations. Historical trajectories supplied qualification evidence only. Physical phase identity and performance in experimental campaigns remain open.

[Public E146 artifact](https://github.com/jonmui28/P5/blob/4127979b92c8ccb66a74afe088254423e3275370/artifacts/p5-experiment-0146-p5-aflow-pilot-selector.zip) · [Source](../studies/p5-aflow-initial-paired-volume-placement/source_receipt.json) · [Preflight](../studies/p5-aflow-initial-paired-volume-placement/preflight.json) · [Audit](../studies/p5-aflow-initial-paired-volume-placement/independent_audit.json) · [Review](../studies/p5-aflow-initial-paired-volume-placement/POST_RUN_REVIEW.md) · [Summary](../studies/p5-aflow-initial-paired-volume-placement/summary.json) · [Trajectories](../studies/p5-aflow-initial-paired-volume-placement/trajectories.csv) · [Contrasts](../studies/p5-aflow-initial-paired-volume-placement/paired_contrasts.csv) · [Leave-one-panel-out gains](../studies/p5-aflow-initial-paired-volume-placement/leave_one_out.csv) · [Activity](../studies/p5-aflow-initial-paired-volume-placement/activity.csv) · [Severe misses](../studies/p5-aflow-initial-paired-volume-placement/severe_misses.csv)
