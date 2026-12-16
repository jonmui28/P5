# Experiment 123: Acquired XRD as a near-tied expected-improvement reranker

- Experiment number: **123**
- Experiment key: `study:p5-xrd-acquisition-reranking`
- Status: `science_complete`
- [Original report](../studies/p5-xrd-acquisition-reranking/FINDINGS.md)
- Original report SHA-256: `6aba79dfcfdcc32b19a5f1c7fc7759ea7dcd2448d626a11d9c27d29095a63b18`

## Design

Experiment 123 put acquired XRD into the acquisition rule only. All four policies fit the same stationary E121 composition-only property GP. The rerankers considered up to 12 unused candidates whose expected improvement (EI) was at least 90% of the maximum. The XRD arm favored candidates near four paid recipes with greater weighted pairwise spectral dispersion. The geometry arm substituted composition distances at the same step. The control rotated paid spectra within a measured wafer or used an independently decoded structural stream in the synthetic cases. Every trajectory started with 12 counted observations and continued to 40, with no unseen properties or XRD entering the optimizer.

The fixed measured pools were Ba–Cu–S A, with 132 sites from three wafers deposited at 300 °C, and Cr–Mn–O A, with 132 sites from three wafers deposited at 700 °C. The synthetic comparison reused 32 E117 archives with identical objective tapes and starts across its two marker conditions. Its binary decoded marker tests local structural mixing. These are retrospective development replays. [Ba–Cu–S source](https://github.com/jonmui28/P5/blob/86e4d2219afd8bbc62bd8b2545abb2cb79206673/studies/p5-bacus-cross-process-search/SOURCE_QUALIFICATION.md) · [Cr–Mn–O source](https://github.com/jonmui28/P5/blob/86e4d2219afd8bbc62bd8b2545abb2cb79206673/experiments/0110-p5-htem-xrd-timing-replication.md) · [Synthetic source](https://github.com/jonmui28/P5/blob/86e4d2219afd8bbc62bd8b2545abb2cb79206673/experiments/0117-p5-synthetic-structure-conditions.md)

## Confirmed regret

| Case and window | Plain EI | Geometry rerank | Intact XRD rerank | Control rerank |
|---|---:|---:|---:|---:|
| Ba–Cu–S, 13–20 (eV) | 0.2268 | 0.2064 | 0.2124 | 0.2378 |
| Ba–Cu–S, 40 (eV) | 0.0483 | 0.0290 | 0.0387 | 0.0242 |
| Cr–Mn–O, 13–20 (eV) | 0.1933 | 0.1820 | 0.1854 | 0.1884 |
| Cr–Mn–O, 40 (eV) | 0.0722 | 0.0690 | 0.0767 | 0.0840 |
| E117 unrelated marker, 13–20 (target SD) | 0.6242 | 0.6167 | 0.5919 | 0.5792 |
| E117 unrelated marker, 40 (target SD) | 0.0919 | 0.0963 | 0.0911 | 0.1124 |
| E117 related marker, 13–20 (target SD) | 0.6242 | 0.6167 | 0.6154 | 0.5792 |
| E117 related marker, 40 (target SD) | 0.0919 | 0.0963 | 0.1182 | 0.1124 |

The geometry reranker gave lower measured mean regret than intact XRD at both endpoints in both pools. For intact XRD over geometry, the early paired gain was −0.0060 eV [−0.0308, +0.0128] on Ba–Cu–S and −0.0034 eV [−0.0319, +0.0183] on Cr–Mn–O. Terminal upper bounds over geometry were 0.0000 and +0.0415 eV. Simultaneous 95% intervals adjust across 24 registered contrasts. These upper bounds fall below the registered 0.05 eV practical improvement in both measured windows. The observed gain versus plain EI was positive early on both measured pools, with intervals spanning zero. No case qualified for a pairing-specific practical benefit.

## Acquisition checks

Both measured controls met the registered perturbation criterion. Swapping the paid spectral assignment changed the decision on 64 of 141 eligible same-history near-tie opportunities in Ba–Cu–S and 146 of 340 in Cr–Mn–O. Seventeen and 24 of the respective 24 starts met the marker-displacement and choice-change rule. On its own histories, intact XRD selected a different recipe from highest EI on 84 and 217 of 672 adaptive decisions. Mean retained EI was 99.33% and 98.43% of the composition-GP maximum. The controls demonstrate activity and enough perturbation to test spatial pairing for this policy.

The observed differences in spectral structure could alter a near-tied choice. Generic spread in composition space gave similar or better measured campaign results. The tested structure signal favors a heterogeneous paid neighborhood. It does not establish that a candidate's yet-unmeasured structure, or the neighborhood's property maximum, lies in a new regime. The 448 completed trajectories bound this particular reranking policy on the archived pools and leave other uses of XRD open.
