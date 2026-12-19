# Experiment 185: Can paid relaxation profiles identify the more accurate composition model on the frozen panels?

- Experiment number: **185**
- Experiment key: `study:p5-displacement-local-expert-selection-replay`
- Status: `science_complete`
- [Original report](../studies/p5-displacement-local-expert-selection-replay/FINDINGS.md)
- Original report SHA-256: `b6672aee663574bea48db7d6c9732d11f0cfc9a7ad84ad639a27bb527e053712`


The early matched-minus-intact gain was -0.94 meV/atom with an adjusted interval of -3.60 to 0.03. At the early endpoint the adjusted interval against matched was -3.60 to 0.03 meV/atom, below the 20 meV/atom margin. The registered joint endpoint support criterion remained unmet. The terminal matched-minus-intact gain was -0.65 meV/atom with an adjusted interval of -2.59 to 0.00. At the terminal endpoint the adjusted interval against matched was -2.59 to 0.00 meV/atom, below the 20 meV/atom margin. The registered joint endpoint support criterion remained unmet. 18 of 48 panels met the reassignment criterion, against the required 36. Reassignment activity was insufficient to resolve attribution to the correct pairing. Inference covers starting sets on this fixed calculated alloy archive.

Positive gains favor intact displacement. The early endpoint averages counts 13 through 20 within each panel. Evaluation 40 is the primary endpoint.

| Comparator | Endpoint | Comparator mean regret | Mean paired gain | Adjusted interval | Classification |
|---|---|---:|---:|---:|---|
| matched | early | 76.12 | -0.94 | [-3.60, 0.03] | excludes margin |
| matched | terminal | 1.16 | -0.65 | [-2.59, 0.00] | excludes margin |
| reassigned | early | 75.82 | -1.25 | [-4.49, 0.43] | spans margin |
| reassigned | terminal | 1.46 | -0.34 | [-4.64, 3.80] | spans margin |
| e181 | early | 73.68 | -3.38 | [-12.46, 7.46] | spans margin |
| e181 | terminal | 0.44 | -1.36 | [-4.91, 0.00] | spans margin |

Comparator mean regret is the maximum possible mean gain at that endpoint, in meV/atom. Intervals use 100,000 paired whole-panel resamples and a tail probability of 0.05/12. All 48 panels contribute.

## Reassignment and solver checks

The early window had 20/384 qualifying decisions and 0/48 panels with at least five.

The full window had 177/1344 qualifying decisions and 18/48 panels with at least five.

The audit counted 0 failed factorization attempts before recovery and 0 unresolved solves.

## Held-out expert identification

| Paid count | Similarity | Panel mean absolute error (meV/atom) | Panel mean accuracy | Predicted ties |
|---:|---|---:|---:|---:|
| 12 | nominal | 57.464 | 0.5144 | 0 |
| 12 | forecast | 58.634 | 0.5268 | 0 |
| 12 | actual | 59.343 | 0.5285 | 0 |
| 20 | nominal | 63.746 | 0.6066 | 0 |
| 20 | forecast | 62.012 | 0.6115 | 0 |
| 20 | actual | 60.691 | 0.6261 | 0 |

At count 12, the pooled panel records contained 46178 usable held-out profiles, 46 unavailable profiles, and 0 true error ties.

At count 20, the pooled panel records contained 45794 usable held-out profiles, 46 unavailable profiles, and 0 true error ties.

Accuracy excludes true ties and awards half credit for a predicted tie. Actual-profile similarity uses held-out geometry only after trajectories freeze. Identification accuracy alone cannot establish the cause of a regret difference.

The JSON tables contain the panel-level and mean curves, optimum hits at 20 and 40, development headroom, and tie counts. The study reuses one calculated source and has no independent material-source replication.

[Tables and curves](../studies/p5-displacement-local-expert-selection-replay/summary.json) · [Post-run audit](../studies/p5-displacement-local-expert-selection-replay/POST_RUN_REVIEW.md) · [Formation-energy data](https://doi.org/10.5281/zenodo.10854500)
