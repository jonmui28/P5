# Experiment 77: Does correct XRD pairing improve terminal regret on Sm–Fe–V?

- Experiment number: **77**
- Experiment key: `study:p5-pairing-replication`
- Status: `science_complete`
- [Original report](../studies/p5-pairing-replication/FINDINGS.md)
- Original report SHA-256: `67fc4b7f45536ac058e256018b387fd1994cdf0c358f5cf44c8709e34e0e2aec`

Experiment 77 completed 320 replays on one Sm–Fe–V wafer. After 20 measurements, mean intact-minus-composition regret was -36.894 kA/m and intact-minus-mean-local-shuffle regret was +0.679 kA/m. The joint descriptive criterion was not met. Lower regret is better.

![Terminal mean regret by arm on the Sm–Fe–V wafer](../studies/p5-pairing-replication/e77_results.png)

| Arm | Mean final regret (kA/m) | Recorded optimum reached out of 32 |
|---|---:|---:|
| Composition EI | 42.792 | 20 |
| Intact XRD | 5.899 | 25 |
| Mean of eight maps | 5.219 | — |
| Local map 1 | 5.899 | 25 |
| Local map 2 | 5.749 | 25 |
| Local map 3 | 4.987 | 26 |
| Local map 4 | 4.987 | 26 |
| Local map 5 | 5.265 | 25 |
| Local map 6 | 4.559 | 27 |
| Local map 7 | 5.471 | 26 |
| Local map 8 | 4.837 | 26 |

| Paired contrast | Mean difference (kA/m) | Intact better | Tied | Intact worse |
|---|---:|---:|---:|---:|
| Intact minus composition EI | -36.894 | 5 | 27 | 0 |
| Intact minus mean of eight maps | +0.679 | 3 | 27 | 2 |

Intact XRD had lower mean regret than 0 of eight maps and tied 1. The eight shuffle means range from 4.559 to 5.899 kA/m. Against composition, start 11 contributed -1084.157 kA/m and 91.8% of the total absolute paired differences. Against mean local shuffle, start 5 contributed +29.176 kA/m and 58.0% of the total absolute paired differences. All 32 starts contributed to every comparison.

## Design and interpretation

Experiment 77 reused the 221 sites, 32 starting sets and raw-XRD PCA1 policy from E76. All arms started with the same six sites for each replay and selected 14 more sites by expected improvement. The XRD arms gained access to spectra only after a site was selected. The eight controls each reassigned spectra within composition-local groups using a fixed one-to-one map. The primary shuffled comparator averages the eight **terminal** regrets within each start, then averages over starts. Local shuffling can retain broad composition-associated spectral patterns, and the map means describe assignment sensitivity within a single wafer. The starts and maps share that wafer.

The Fe–Co–V intake recovered public property tables. The verified export lacked raw XRD and physical wafer/site identifiers for exact joins, so Experiment 77 used the prespecified Sm–Fe–V fallback. The dataset-qualification evidence and statistical scope are recorded alongside the plan. [Source qualification](../studies/p5-pairing-replication/SOURCE_QUALIFICATION.md) · [Reviewed design](../studies/p5-pairing-replication/DESIGN.md) · [Independent post-run review](../studies/p5-pairing-replication/POST_RUN_REVIEW.md)

Locust job `189690` completed the retrospective replays. Final regret after 20 measurements was the sole BO performance metric. The archive preserves the full run and review receipts. [Evidence archive](../artifacts/p5-experiment-0077-pairing-replication.zip)
