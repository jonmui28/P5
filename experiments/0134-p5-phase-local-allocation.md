# Experiment 134: Structure-guided allocation of local composition search

- Experiment number: **134**
- Experiment key: `study:p5-phase-local-allocation`
- Status: `science_complete`
- [Original report](../studies/p5-phase-local-allocation/FINDINGS.md)
- Original report SHA-256: `661369d30c13d2eb6304fb1a6ce77c51a6e982bbf144f02237aa6cf74bb8ff79`

The structural policy never activated on this cohort. **254 of 255 oxides retained the perovskite network.** Its one lost-network recipe supplies at most one example of that state anywhere in the archive. The rule requires two paid nonincumbent observations of each state. All 336 structural local slots therefore used the composition-only fallback, and the three local policies produced identical trajectories on all 24 reserved starts.

## Scientific comparison

Experiment 134 asks whether an acquired structural state can improve where a campaign searches locally. All policies use the same composition-only property model and expected improvement. On scheduled local assays, each local policy shortlists one recipe from each of four distance-matched pairs near the current best recipe. The structural policy uses predicted agreement with the incumbent's observed structural state to choose within each pair. Recipe-local and rotated-state controls use the same slots, candidate distances and shortlist sizes. Global composition search provides the fourth comparison.

The public archive contains 255 nominal Sr-based oxides with two distinct equimolar B-site elements. Each recipe has calculated decomposition enthalpy and a label from the same optimized structure indicating whether the corner-sharing perovskite network was retained. A policy can learn the label only for a counted recipe. Both nominal composition and precomputed tolerance factors are available to all arms before acquisition. The structural label describes a published DFT relaxation. [Dataset paper](https://doi.org/10.1038/s41597-023-02127-w) · [Public archive](https://contribs.materialsproject.org/projects/Multinary_Oxides)

## Matched replay

The 24 development starts qualified on adaptive baseline regret over assays 13–20. The global and recipe-local policies left 23.41 and 24.66 meV/atom respectively, above the registered 20 meV/atom margin. Their assay-40 regrets were 4.49 and 7.05 meV/atom. The campaign ran all four policies on the disjoint 24 reserved starts, with 12 counted initial recipes and a cap of 40. [Independent plan review](https://github.com/jonmui28/P5/blob/main/studies/p5-phase-local-allocation/PLAN_REVIEW.md)

| Policy | Mean regret, assays 13–20 (meV/atom) | Mean regret, assay 40 (meV/atom) |
| --- | ---: | ---: |
| Global composition EI | 27.170 | 8.653 |
| Composition local allocation | 25.567 | 6.913 |
| Structure local allocation | 25.567 | 6.913 |
| Rotated structure local allocation | 25.567 | 6.913 |

The intact policy gained 1.604 meV/atom early against global EI, with a simultaneous 95% interval of [−2.942, +6.212]. Its terminal gain was 1.740 meV/atom, with interval [−4.155, +8.046]. Gains were exactly zero against both matched local policies. The intervals resample whole paired starts and adjust over both endpoints and three comparators. Rotation changed zero shortlists and zero acquisitions. [Numerical summary](https://github.com/jonmui28/P5/blob/main/studies/p5-phase-local-allocation/summary.json)

The campaign identifies a bottleneck in the state-based policy. **The assay budget must expose enough examples of each state to support the allocator's prediction.** This fixed-Sr cohort cannot supply the required cases even with complete coverage. While the full public archive reports about 10% lost-network structures, this fixed-composition family had 0.4%. The performance of an active allocator remains unresolved. [Activation diagnostic](https://github.com/jonmui28/P5/blob/main/studies/p5-phase-local-allocation/activation_diagnostic.json) · [Publisher classification methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC10147628/)

## Execution and reproduction

Locust reset SSH before login. Both stages ran locally on Python 3.12 with NumPy 2.3.5 and SciPy 1.16.3. The archive contains both exact public source projections, the prepared dataset, preregistration, reviewed code, gate and trajectories. Independent implementations verified the source joins, paid assays and 4,032 adaptive choices across both panels. [Independent audit](https://github.com/jonmui28/P5/blob/main/studies/p5-phase-local-allocation/POST_RUN_REVIEW.md)

```sh
python prepare.py . assemble
python worker.py . preflight preflight.json
python worker.py . headroom headroom.json
python analyze.py . headroom
python worker.py . campaign campaign.json
python analyze.py . campaign
```
