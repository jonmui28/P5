# Experiment 58: Independent full-budget post-run review

<!-- research-factory:report-numbering -->
**Report coverage:** Experiment 58. Labels 56–63 were assigned retrospectively on 6 December 2026; this is not a new execution.
[Open the numbered experiment report](../../experiments/0058-p5-repeated-kg.md).
<!-- /research-factory:report-numbering -->

Status: **completed and verified; the registered terminal endpoint is ceiling-
limited for all primary policy comparisons**.

This review reads saved complete histories, curves, records and certificates.
It performs no GP/PCA refits, policy reruns, retrospective changes to the pool,
budget or endpoint, or edits to frozen scientific sources. Single-additional-
measurement outcomes are not used as optimizer-performance evidence or gates.

## Execution and source verification

Locust job **182110** completed 0:0 in 2:52. Worker elapsed time was **167.53
seconds**, with **132,828 KiB** peak resident memory. All **579** source, input,
output and resource checks passed. The frozen independent trajectory verifier
passed **140 complete episodes, 3,781 paid receipts and 2,941 adaptive decisions**,
without GP/PCA refitting. This reviewer confirmed its current/frozen/certificate
hashes and episode-index binding, and that every final-audit flag is true.

The study executed the registered complete select/observe/update/repeat loops.
All source measurements and closing assays were paid. The independent audit
checks receipt identities, affordability, known-parent restrictions, full saved
action tables, state chains, repeated KG, initial model matching, confirmed
best-so-far, terminal finite-pool regret and cumulative-cost curves. No free
candidate-wide XRD or unconfirmed recommendation was credited to performance.

## Terminal outcomes and initialization

| Policy | Episodes | Initial pool optimum present | Terminal pool optimum found |
|---|---:|---:|---:|
| Composition EI | 28 | 0 | 28 |
| Paired EI, intact | 28 | 0 | 28 |
| Paired EI, shuffled | 28 | 0 | 28 |
| Repeated KG, intact | 28 | 0 | 28 |
| Repeated KG, shuffled | 28 | 0 | 24 |

None of the **14 unique dataset/start initial sets** contained the pool optimum;
consequently none of the 140 episodes began at the ceiling. Successful episodes
found the optimum through actual paid observations after initialization. The
terminal tie is therefore not an initialization-optimum artifact.

Nevertheless, composition EI, intact paired EI and intact KG all reach **zero
terminal confirmed simple regret in every dataset/start/price cell**. Shuffled
paired EI also does so. The 49-row pool and 20.5-cost horizon are consequently
nondiscriminating at the registered terminal endpoint for the primary contrasts
on these fixed cases. The small pool, property-assay coverage and landscapes are
relevant context, not a proven causal account of why the endpoint saturates.

This establishes neither policy equivalence nor a general KG failure. It also
does not show that spectra improve terminal performance: composition reaches
the same feasible optimum. Preserve the complete cost curves as registered
secondary descriptions of early and delayed gains; do not select a favorable
intermediate cost retrospectively as a new primary budget or advancement gate.

The four shuffled-KG misses all occur in source-conditioned seed 61002: both
clean starts at price 0.25, and leading-signal start 0 at prices 0.01 and 0.25.
They demonstrate adverse outcomes of this particular shuffled policy on those
cases. They do not establish intact KG superiority over composition or intact
paired EI, nor a population effect of structural information. The shuffle is
one fixed within-pool assignment, not an independently replicated null family.

The primary ceiling remains the **registered 49-row feasible pool**. On measured
FeCoNi its maximum is 10.056 mT; the full-archive ceiling is 0.878 mT higher.
Zero pool regret must not be described as finding the full 921-row optimum.

## Paid allocation and numerical behavior

At price 0.01, both KG variants buy all **49 spectra and 20 properties**, spending
20.49. At price 0.25, intact KG buys **17–37 spectra and 11–16 properties**;
shuffled KG buys **17–41 spectra and 10–16 properties**. These are per-episode
ranges, distinct from the family averages in the findings. Composition buys 20
properties at either price; paired EI buys 20 at 0.01 and 16 at 0.25. Allocation
differences are genuine paid-policy behavior, but do not establish a terminal
benefit when every primary arm reaches the ceiling.

Saved KG numerical diagnostics are:

| Price / pairing | KG decisions | All action gains exactly zero | Selected score has an exact tie | First 64/128-fantasy action agreement |
|---|---:|---:|---:|---:|
| 0.01 intact | 643 | 468 | 459 | 12/14 |
| 0.01 shuffled | 663 | 500 | 493 | 14/14 |
| 0.25 intact | 228 | 103 | 103 | 13/14 |
| 0.25 shuffled | 287 | 174 | 174 | 14/14 |

Across **1,821** KG decisions, **1,245** have all estimated gains exactly zero
and **1,229** have a tied selected score. Of the zero-gain decisions, **1,028**
occur after the paid history already contains the evaluator-known pool optimum;
217 occur before it. These are retrospective numerical/trajectory checks, not
new isolated-measurement performance endpoints.

The registered tie rule favors lower-cost actions. Together with continuing
through the budget rather than stopping on small estimated gain, this helps
explain scan saturation at the cheap price. Buying every spectrum is not proof
that each scan had useful information value. Exact zero in a finite-fantasy
estimate is also not proof that the true expected information value is zero.
The independent larger-fantasy ranking agrees at **53/56 first KG decisions**;
only that first decision is audited, so agreement does not establish accuracy
of all later action rankings. No numerical rule is changed after these outcomes.

## Qualified conclusion

The authorized study successfully evaluated complete paid sequential optimizers
and verified their recorded updates and costs. Its primary terminal comparisons
remain unresolved by a ceiling-limited design: intact KG, intact paired EI and
composition EI all attain the finite-pool optimum, while shuffled KG has a few
adverse source-conditioned outcomes. The cost curves and allocation records
remain informative secondary observations, without demonstrating a general
advantage or equivalence.

Two starts overlap in four of six initial rows, and the synthetic seeds and
measured replay share the same FeCoNi source. This is a bounded conditional
pilot, not independent physical replication. Prices are sensitivity assumptions;
the frozen two-PC empirical network, known-parent property restriction,
initial 1e-8 latent covariance residual and finite-fantasy KG remain algorithmic
limitations. Physical costs/noise, unrestricted KG and independent measured
transfer are not established.

The budget, source subset, registered endpoint and all outcomes remain intact.
No automatic rerun, harder-case selection, budget change or further study is
authorized by this review.
