# Experiment 167: How much of the archived regret gain survives a matched structure-free control?

- Experiment number: **167**
- Experiment key: `study:p5-archived-structure-attribution`
- Status: `science_complete`
- [Original report](../studies/p5-archived-structure-attribution/FINDINGS.md)
- Original report SHA-256: `7966f27c71f2fbe00d914d559dbce4f5c69b13d845a4b3567da3a3edd4b1b938`

Three of 42 comparable campaign cases met the audit's practical terminal gain criterion against standard composition EI. All three reused the full AFLOW recipe archive. The count dropped to zero against the matched property-only policy. Across assays 13–20, the audit found zero such gains against either baseline. In 31 of 42 early cases and 19 of 42 terminal cases, the adjusted upper limit against the matched policy was below 20 meV/atom. Among cases whose matched baseline left at least 20 meV/atom of mean regret, that upper limit held in 31 of 42 early cases and 10 of 32 terminal cases. [Numerical results](../studies/p5-archived-structure-attribution/campaign.json) · [Independent analysis](../studies/p5-archived-structure-attribution/POST_RUN_REVIEW.md)

![Point gains over ordinary composition EI and the matched property-only policy by source at both budgets](../studies/p5-archived-structure-attribution/benchmark_attribution.png)

Both axes are gains in confirmed regret in meV/atom, so positive values indicate lower regret with structure. Each point is one experiment and bank. The diagonal indicates the same gain against both comparators. The dashed line marks the 20 meV/atom reference where visible. Uncertainty is in the numerical results. [Figure code](../studies/p5-archived-structure-attribution/plot_attribution.py)

| Full AFLOW, assay 40 | Measured policy vs ordinary EI | Matched property-only policy vs ordinary EI | Added structure vs matched property-only |
| --- | ---: | ---: | ---: |
| E153 geometry metric | +160.30 | +167.42 | −7.13 [−112.80, 95.77] |
| E159 repeat avoidance | +150.43 | +103.95 | +46.48 [−101.57, 214.97] |
| E162 forest | +288.02 | +257.02 | +31.00 [−150.35, 215.70] |
| E164 forest, fresh starts | +226.08 | +240.83 | −14.75 [−292.16, 336.31] |

The table uses point gains and the reassessed paired intervals against the matched policy. In E165, on the AFLOW d-block and main-group stratum, adding structure increased regret relative to the matched policy by 72.33 meV/atom early and 47.44 at assay 40. In E166 the same stratum had a terminal increase of 60.39 meV/atom. All three comparisons had adjusted intervals on the adverse side of zero. Qualifying reassignment activity held in 12 of the 42 primary cases. The controls therefore distinguish some adverse and small effects while leaving exact structural attribution unresolved in many cases. [E165](https://github.com/jonmui28/P5/blob/main/experiments/0165-p5-repeat-avoidance-fresh-transfer.md) · [E166](https://github.com/jonmui28/P5/blob/main/experiments/0166-p5-paid-block-exploration-allocation.md)

## Scope and inference

The run reuses 19 archived calculated experiments exactly. It groups the 42 primary cases from 15 experiments into five source lineages. The 1,248 paired start incidences reduce to 288 distinct nominal-tape, outcome-tape and ordered-start combinations. The four E147–E150 ablations kept structural information, so they supply contextual contrasts. E156 generated synthetic mechanism maps and is outside this audit. All paths start from the same 12 counted observations within each case. [Registration](../studies/p5-archived-structure-attribution/registration.json) · [Scope and overlap audit](../studies/p5-archived-structure-attribution/independent_audit.json)

The interval procedure adjusts across all reported banks, contrasts and endpoints within each historical experiment. This retrospective analysis reuses earlier development choices and does not create cross-series confirmatory coverage. A practical gain requires a point gain of at least 20 meV/atom and an adjusted interval excluding zero. Ruling out a gain of that size uses the upper limit. Claims of a source-independent structural advantage require separate evidence. [Analysis code](../studies/p5-archived-structure-attribution/benchmark_attribution.py) · [Execution receipt](../studies/p5-archived-structure-attribution/execution_receipt.json)
