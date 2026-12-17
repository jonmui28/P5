# P5 Experiment 143 independent post-run review

The independent MXY_DB replay closed at its registered baseline gate. Both composition policies averaged 5.060 meV/atom confirmed regret over assays 13–20 and zero at assay 40. Neither endpoint met the common 20 meV/atom threshold. The reserved structural campaign did not run. [Audited baseline gate](headroom_gate.json) · [Independent headroom audit](independent_headroom_audit.json)

| Counted assays | Recipe EI reached archive optimum | Full VEC model reached archive optimum |
| --- | ---: | ---: |
| 12 | 6/24 | 6/24 |
| 13 | 14/24 | 14/24 |
| 15 | 24/24 | 24/24 |
| 20 | 24/24 | 24/24 |
| 40 | 24/24 | 24/24 |

The policies chose different full trajectories and still returned the same confirmed regret. On these starts, a policy reaching the archived optimum immediately after initialization could gain at most 5.060 meV/atom in mean early regret, and cannot improve on zero at 40. The experiment therefore did not estimate the value of acquired phase identity or availability. [Baseline paths](headroom.json) · [Plan review](PLAN_REVIEW.md)

An independent numerical replay reproduced every acquisition on all 48 actual baseline paths. The auditor separately joined the selected energies to the exact archived formulas and 1T/2H parent records, selected the lower signed formation energy in eV/atom and applied the registered unit and sign conversion once. It verified all confirmed rewards, both endpoint means and the exact false gate without decoding phase labels or availability. Locust job 192994 completed in four seconds with 51,144 KiB peak reported batch memory. [Independent audit code](independent_audit.py) · [Inherited independent GP routines](frozen_independent_audit.py) · [Inherited attribution routines](frozen_attribution_audit.py) · [Locust log](headroom-192994.log) · [Scheduler receipt](headroom-192994-sacct.txt)

Geometry qualification remains informative for archive eligibility: 84 of 126 recipes contain a geometrically distinguishable T-like/H-like pair in the archived relaxations. All 126 nominal compositions stayed in the baseline bank. The next independent replication needs both this kind of paid structural observation and sufficient residual regret after initial measurements. This MXY_DB cohort establishes the first requirement for many recipes but leaves too little opportunity to test the locked 20 meV/atom criterion. [Geometry-stage review](GEOMETRY_STAGE_REVIEW.md) · [Publisher source](https://doi.org/10.6084/m9.figshare.21308157.v1)
