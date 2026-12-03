# P5 Phase 1 results — property-free Synthetic D

The eight scheduled histories supplied 168 scored pipelines with zero fit
failures. The training data contained 320 distinct composition–XRD pairs.
The evaluator used 176 distinct reserved spectra and simulated phase
fractions. No property arrays entered the study. Both charters used local
execution. See the [reviewed protocol](p5-phase1-structure.md).

## Composition-only prediction

Numbers are XRD NRMSE on the reserved compositions in original intensity
units, normalized by the measured spectrum norm. Lower is better. Averages
weight seeds within each history, then histories and maps equally.

| Training pairs | PCA plus ridge | PIMA K=1 | PIMA K=3 |
| ---: | ---: | ---: | ---: |
| 10 | 0.3020 | 0.2042 | 0.2065 |
| 20 | 0.1607 | 0.1340 | 0.1345 |
| 40 | 0.0795 | 0.1067 | 0.1068 |

Both PIMA variants had lower mean error at 10 and 20 pairs. PCA plus ridge
had lower mean error on the prespecified 40-pair endpoint. At 40 pairs in
the coexistence stratum, its NRMSE was 0.0345, versus 0.1088 for K=1 and
0.1098 for K=3. Its phase-distance correlation at that checkpoint was 0.971
overall and 0.985 in coexistence, versus 0.900 and 0.839 for K=1, and 0.898
and 0.844 for K=3.

At 40 pairs, supplying measured XRD reduced the PIMA reconstruction error
to 0.0337 for K=1 and 0.0349 for K=3, averaged across all reserved
compositions. It also increased the phase-distance correlation to 0.961
and 0.955. This shows that supplying the spectrum materially changes both
endpoints. An exact two-PC reconstruction in the paired PCA diagnostic is
expected on this rank-two spectral generator.

## Clustering and decision gates

All six K=3 composition-only partitions per map had at least three members
in each component. Still, none of the four maps satisfied the full
clustering rule. The minimum external ARI among the six partitions on
each map ranged from 0.223 to 0.397, below the required 0.50. Median
across-history ARI ranged from 0.414 to 0.932. The existence of occupied
components is compatible with variable partitions of continuous mixtures.

| Gate at 40 pairs | Passing maps |
| --- | ---: |
| K=3 prediction | 0/4 |
| K=3 clustering | 0/4 |
| K=1 prediction | 0/4 |
| K=1 geometry | 0/4 |
| Harder benchmark | 4/4 |

The reviewed decision is to carry forward PCA plus ridge as the reference
and propose a separate Synthetic D variant with composition-dependent
peak shifts. The 10- and 20-pair PIMA result is worth retaining as a
hypothesis about very small training budgets. This screen reused the four
phase maps and evaluator rows from the dense pilot. It does not establish
how any method transfers to fresh synthetic maps or measured XRD.

## Evidence and recovery

The original charter logged six blocks. Its seventh worker wrote a
complete response before a controller timeout with a negative duration.
The original failure and original response remain intact. The recovery
receipt verifies the original request, response identity, scheduled
pipelines, and response digests. A separate approved local charter
completed original block 8 with 21 successful fits. The combined result
contains the seven original responses and the one recovery response.
Block 7 has no completed factory event or MLflow run.

- Reviewed design: design-63d2fdfdf52c46878f9acc1ed59d52be.
- Original charter: p5-phase1-structure-v1 (SHA-256 prefix 2e5d45e941d5).
- Continuation charter: p5-phase1-structure-resume-v1 (SHA-256 prefix 56e58e5096b8).
- Continuation completion: 2026-12-02 23:52:56 UTC.
- Continuation MLflow run: c3cf2af76c264510aaec5a25437b3a08.
- Recovery receipt: runs/_recovery/p5-phase1-structure-resume-v1/recovery-inputs.json.
- Combined numerical record: runs/_recovery/p5-phase1-structure-resume-v1/phase1_summary/summary.json.
