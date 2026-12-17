# Experiment 139: Can a paid lattice measurement improve formation-energy optimization in cubic oxynitrides?

- Experiment number: **139**
- Experiment key: `study:p5-oxynitride-strain-observation`
- Status: `science_complete`
- [Original report](../studies/p5-oxynitride-strain-observation/FINDINGS.md)
- Original report SHA-256: `c94c5660f2e9425184e1e6e84447c651189968780cadca58fa7c026e729e6d6a`


The measured-lattice correction increased confirmed regret on this archive. At assay 40 it left 12.00 meV/atom more regret than global composition EI, with a simultaneous 95% interval of [1.83, 23.50] for the increase. The pairing control passed on 22 of 24 starts, and the measured-lattice model frequently chose different recipes.

## Design

We tested 1,378 publicly calculated cubic oxynitride compositions and minimized the reported formation heat per atom. Twelve initial recipes were counted within the 40-assay limit. Every policy saw the same public nominal chemistry and reference bond mismatch. The measured-lattice model used the lattice parameter of each paid recipe to estimate excess mismatch and correct its observed formation heat. It evaluated unmeasured recipes with the nominal mismatch alone. A matched policy used the nominal mismatch for both observations and queries. A second matched policy reassigned paid excess mismatch among same-A recipes while preserving each recipe's nominal mismatch. All strain models shared the same nonnegative penalty prior and used the actual best paid formation heat for expected improvement.

The two controls qualified both windows on the separate 24 starting sets. Global composition EI and nominal mismatch left mean regret of 52.40 and 59.96 meV/atom over assays 13–20, and 21.50 and 31.17 at assay 40. [Plan review](../studies/p5-oxynitride-strain-observation/PLAN_REVIEW.md) · [Source qualification](../studies/p5-oxynitride-strain-observation/SOURCE_QUALIFICATION.md) · [Baseline gate](../studies/p5-oxynitride-strain-observation/headroom_gate.json)

## Confirmed simple regret

Lower is better. Units are meV/atom. Each reserved comparison used the same 24 starting sets and measurement budget.

| Policy | Assays 13–20 | Assay 40 |
| --- | ---: | ---: |
| Global composition EI | 57.04 | 26.50 |
| Nominal mismatch EI | 64.50 | 32.17 |
| Measured-lattice mismatch EI | 67.58 | 38.50 |
| Reassigned excess mismatch EI | 62.00 | 30.33 |

The adjusted early gain of measured lattice over nominal mismatch was −3.08 meV/atom [−17.13, 6.04]. The early gain relative to the reassigned control was −5.58 [−12.75, −0.31], and the final gain relative to global composition was −12.00 [−23.50, −1.83]. Every simultaneous upper gain bound was below the registered practical margin of +20 meV/atom. [Regret summary](../studies/p5-oxynitride-strain-observation/summary.json) · [Independent audit](../studies/p5-oxynitride-strain-observation/POST_RUN_REVIEW.md)

The measured model changed 423 of 672 choices relative to nominal mismatch and 313 relative to the reassigned model on identical paid histories. The pairing criterion passed on 496 of 672 decisions, including 146 of 192 early decisions. The posterior probability of a nonzero mismatch penalty averaged 0.34 across paid histories. The available lattice signal influenced acquisition, but this positive mismatch correction did not help select lower-energy compositions. The result is conditional on one calculated cubic archive and the registered radius-based proxy. [Execution receipt](../studies/p5-oxynitride-strain-observation/execution_receipt.json)

Two local baseline replay choices differed from Locust at machine-resolution expected-improvement ties. The tie sensitivity check reproduced all reported regret endpoints, intervals and decisions. [Numerical sensitivity check](../studies/p5-oxynitride-strain-observation/numerical_tie_sensitivity.json)
