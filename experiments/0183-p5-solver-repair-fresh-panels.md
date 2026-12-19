# Experiment 183: Does site-resolved displacement help on fresh starts after the matched solver is repaired?

- Experiment number: **183**
- Experiment key: `study:p5-solver-repair-fresh-panels`
- Status: `science_complete`
- [Original report](../studies/p5-solver-repair-fresh-panels/FINDINGS.md)
- Original report SHA-256: `99d689ee24cf8ea2327b7cc4bdab7a1a4138223764b4bba257c2767fe931a0cb`

On 24 fresh starts, site-resolved displacement gained **-11.99 [-33.56, 8.02] meV/atom** over the repaired property-only policy at evaluations 13–20 and **3.55 [0.00, 14.21]** at evaluation 40. The intervals adjust for all six registered contrasts.

## Confirmed regret on the fresh panels

| Policy | Mean at evaluations 13–20 | Evaluation 40 |
| --- | ---: | ---: |
| Site displacement | 84.13 | 0.00 |
| Repaired property-only | 72.14 | 3.55 |
| Reassigned displacement | 89.95 | 3.55 |
| E181 property-only | 67.67 | 2.04 |

All trajectories used the same counted 12 starting compositions within each panel and ran to 40 distinct
compositions. The reassignment activity qualified on 24 of 24 early
panels and 24 of 24 across the full adaptive window. The registered practical and attribution criteria remained unmet in the early window. The registered practical and attribution criteria remained unmet in evaluation 40.

| Comparator | Required gain in meV/atom | Interval at evaluations 13–20 | Interval at evaluation 40 |
| --- | ---: | --- | --- |
| Repaired property-only | 20 | excludes | excludes |
| Reassigned displacement | 0 | spans | spans |
| E181 property-only | 0 | spans | spans |

The paired summary reports optimum-hit counts by evaluations 20 and 40.
Each comparator's mean regret is the maximum possible mean gain against it at that endpoint.

## Solver audit on the original E182 panels

Only the seven nominal paths that originally fell back were reevaluated from their first fallback.
The seventeen unaffected paths retained their original results. Across all original starts, repairing the
property-only fit reduced average regret by 2.22 meV/atom
early and 2.03 at 40. These diagnostic starts do not
contribute to the fresh-panel intervals.

| First original fallback | Panels | Repaired early headroom | Repaired headroom at 40 | Recovered fits |
| --- | ---: | ---: | ---: | ---: |
| all | 24 | 80.91 | 3.40 | 591 |
| unchanged | 17 | 69.64 | 0.00 | 0 |
| early | 5 | 95.83 | 16.31 | 586 |
| late | 2 | 139.41 | 0.00 | 5 |

The result applies to these starts on the existing calculated FCC archive.
[Fresh memberships](../studies/p5-solver-repair-fresh-panels/fresh_starts.json) · [Full regret curves](../studies/p5-solver-repair-fresh-panels/regret_curves.csv) ·
[Paired and solver summaries](../studies/p5-solver-repair-fresh-panels/summary.json) · [Execution audit](../studies/p5-solver-repair-fresh-panels/POST_RUN_REVIEW.md)
