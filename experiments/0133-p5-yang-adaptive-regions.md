# Experiment 133: Do acquired cell-shape regions improve adaptive Yang search?

- Experiment number: **133**
- Experiment key: `study:p5-yang-adaptive-regions`
- Status: `science_complete`
- [Original report](../studies/p5-yang-adaptive-regions/FINDINGS.md)
- Original report SHA-256: `917cc63beefaa699f6d15d38abf7484e90cbacaa5c4e7674fe1ecbe96b40009a`

The adaptive replay excluded the registered **2-point early SLME gain** from Yang's cell-shape regions. With more than 4.5 points of mean early regret on both nonstructural policies, the structure policy improved by **0.0078 points** versus radius-aware composition and **0.0452 points** versus property-derived regions. All 96 trajectories reached the archive optimum by assay 40.

## Design

Experiment 133 tests the adaptive policy that Experiment 132 left unevaluated. Experiment 132 measured candidate ranking after a single 12-recipe starting history. Experiment 133 qualified a new sequential comparison by measuring adaptive baseline regret, on the original development starts. It uses the same four policies and the separate start panel originally reserved for adaptive evaluation. [Experiment 132](https://github.com/jonmui28/P5/blob/main/experiments/0132-p5-predicted-structure-regions.md) · [Independent plan review](https://github.com/jonmui28/P5/blob/main/studies/p5-yang-adaptive-regions/PLAN_REVIEW.md)

The dataset comprises 76 public calculated pure-Cs PBE perovskite recipes from Yang. The target is spectroscopic limited maximum efficiency (SLME) at 5 µm, in absolute percentage points. The structural observation is the source author's average deviation from cubicity, calculated from five cell-shape fields. The shape data were revealed only after the structural policy chose each recipe. Each policy used the same starting 12 target values and the same assay cap of 40. [Yang data descriptor](https://doi.org/10.1039/D3DD00015J)

The composition-only policy uses radius-aware recipe inputs. The matched property-region policy learns its region feature from already observed SLME values. The structural policy learns the region feature from acquired cell shape. The rotation control keeps the same size and distribution of paid shape data while reassigning them within the paid history. All four use the Experiment 132 expected-improvement implementation. The primary outcome averages confirmed simple regret over assays 13–20. The terminal endpoint is assay 40.

## Baseline qualification and reserved campaign

The first 24 starting sets supplied baseline-only qualification. Composition and property-derived regions left 3.9654 and 4.0278 points of early regret respectively. Both exceeded the 2-point feasibility threshold, so the four-policy campaign ran on the separate 24 reserved starts. The two qualification policies used only nominal recipes and SLME values. [Qualification receipt](https://github.com/jonmui28/P5/blob/main/studies/p5-yang-adaptive-regions/headroom_gate.json)

| Policy | Mean regret, assays 13–20 (SLME points) | Mean regret, assay 40 | Starts at optimum by assay 20 |
| --- | ---: | ---: | ---: |
| Radius-aware composition | 4.50417 | 0 | 3/24 |
| Property-derived regions | 4.54157 | 0 | 3/24 |
| Acquired cell-shape regions | 4.49639 | 0 | 3/24 |
| Rotated cell-shape regions | 4.53589 | 0 | 3/24 |

The 95% simultaneous intervals come from 30,000 whole-start paired bootstrap draws, adjusted over three comparators and both endpoints. Positive gain favors intact cell shape. All terminal gains and intervals were exactly zero on the evaluated starts.

| Comparator | Early SLME-point gain | Simultaneous 95% interval |
| --- | ---: | ---: |
| Radius-aware composition | +0.00779 | [0.00000, +0.02090] |
| Property-derived regions | +0.04518 | [−0.04309, +0.23571] |
| Rotated cell-shape regions | +0.03950 | [−0.00616, +0.12783] |

Mean regret of both nonstructural comparators exceeded 4.5 points on the reserved starts. Each retained at least 2 points of early regret on 22 of 24 starts. The simultaneous upper bounds were below 2 points against both primary comparators. The terminal noninferiority criterion passed on the finite bank. [Numerical summary](https://github.com/jonmui28/P5/blob/main/studies/p5-yang-adaptive-regions/summary.json)

## Pairing and scope

The paid rotation met the activity criterion on all 24 starts and 649 of 672 same-history decisions. It changed the selected recipe on 130 same-history comparisons. The 0.0395-point early gain versus the rotated policy had an adjusted interval spanning zero. The model responded to the structure, while its adaptive regret remained close to all controls.

This closes the tested Yang scalar cell-shape branch. The result covers a frozen policy, one reused calculated composition bank, and fresh starting trajectories from that bank. A CAMEO-style claim about crystal-phase regions would require an eligible archive with identifiable phases, a matched property, and practical sequential headroom. This study measured calculated cell shape and SLME.

## Execution and reproducibility

Locust reset the SSH connection before login, and the reviewed worker ran locally. The independent implementation reproduced all adaptive decisions and comparisons and checked the corresponding archived assays. The study archive includes the exact input bank, original and new registrations, frozen worker, new driver, audits, results and continuation receipt. Reproduce from the extracted study directory with Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. [Independent audit](https://github.com/jonmui28/P5/blob/main/studies/p5-yang-adaptive-regions/POST_RUN_REVIEW.md)

```sh
python run_replay.py . preflight preflight.json
python run_replay.py . headroom headroom.json
python analyze.py . headroom
python run_replay.py . campaign campaign.json
python analyze.py . campaign
```
