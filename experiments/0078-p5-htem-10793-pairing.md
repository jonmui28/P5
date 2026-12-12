# Experiment 78: Does correct XRD pairing improve band-gap optimization on HTEM 10793?

- Experiment number: **78**
- Experiment key: `study:p5-htem-10793-pairing`
- Status: `science_complete`
- [Original report](../studies/p5-htem-10793-pairing/FINDINGS.md)
- Original report SHA-256: `fd31cf6548b9af66579395eead7c89a37f2401bb44693269a6db8cb990c9fe84`

Experiment 78 completed 320 replays on the 177-site HTEM 10793 library. After 20 measurements, mean intact-minus-composition regret was -0.00106 eV and intact-minus-mean-local-shuffle regret was -0.00066 eV. The joint descriptive criterion was met. Lower regret is better.

![Terminal mean regret by arm on HTEM library 10793](../studies/p5-htem-10793-pairing/e78_results.png)

| Arm | Mean final regret (eV) | Recorded optimum reached out of 32 |
|---|---:|---:|
| Composition EI | 0.01706 | 2 |
| Intact XRD | 0.01600 | 2 |
| Mean of eight maps | 0.01666 | — |
| Local map 1 | 0.01816 | 3 |
| Local map 2 | 0.01669 | 4 |
| Local map 3 | 0.01628 | 2 |
| Local map 4 | 0.01672 | 2 |
| Local map 5 | 0.01456 | 4 |
| Local map 6 | 0.01656 | 3 |
| Local map 7 | 0.01584 | 4 |
| Local map 8 | 0.01850 | 1 |

| Paired contrast | Mean difference (eV) | Intact better | Tied | Intact worse |
|---|---:|---:|---:|---:|
| Intact minus composition EI | -0.00106 | 13 | 12 | 7 |
| Intact minus mean of eight maps | -0.00066 | 15 | 2 | 15 |

Intact XRD had lower mean regret than 6 of eight maps and tied 0. The eight shuffle means range from 0.01456 to 0.01850 eV. Against composition, start 13 contributed -0.03600 eV and 14.8% of the total absolute paired differences. Against mean local shuffle, start 6 contributed +0.03413 eV and 17.1% of the total absolute paired differences. All 32 starts contributed to every comparison.

The mean differences were small. Omitting one start at a time gave ranges of -2.097 to +0.065 meV against composition and -1.786 to +0.073 meV against the shuffle average. Both ranges crossed zero. The registered comparisons retain all 32 starts.

## Design and interpretation

Experiment 78 used 177 composition, XRD and optical-gap records from one measured library, with 32 new target-blind starts and the same raw-XRD PCA1 policy as E77. All arms started with the same six sites for each replay and selected 14 more sites by expected improvement. The XRD arms gained access to spectra only after a site was selected. The eight controls each reassigned spectra within composition-local groups using a fixed one-to-one map. The primary shuffled comparator averages the eight **terminal** regrets within each start, then averages over starts. Local shuffling can retain broad composition-associated spectral patterns, and the map means describe assignment sensitivity within a single wafer. The starts and maps share that wafer.

The objective maximizes the direct optical band-gap scalar reported by the HTEM API. The estimator version and exact crosswalk to the published interlaboratory wafer were unavailable. Nine scans required a paired angle–intensity sort. All 177 sites share the exact native angular grid. This tests transfer of the optimizer to a different material and assay on one measured library. [Source qualification](../studies/p5-htem-10793-pairing/SOURCE_QUALIFICATION.md) · [Reviewed design](../studies/p5-htem-10793-pairing/DESIGN.md) · [Independent post-run review](../studies/p5-htem-10793-pairing/POST_RUN_REVIEW.md)

Locust job `189717` completed the retrospective replays. Final regret after 20 measurements was the sole BO performance metric. The archive preserves the full run and review receipts. [Evidence archive](../artifacts/p5-experiment-0078-pairing-replication.zip)
