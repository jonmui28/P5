# Experiment 110 design

Test whether the exact-optimum timing lead from Experiment 109 repeats on two
held-out HTEM measured band-gap pools. The pools use distinct depositions and
physical site identities from the discovery data and from one another. The
same archive and apparatus limit external transfer claims. All assignments,
required modalities, native axis, and admissible XRF channels are registered
in the [qualification plan](QUALIFICATION_PLAN.json). Use both pools only
after the source-only gate passes. Report the third deposition target in the
2012 cohort as provenance while retaining exact measured channel names.

Use 24 matched ordered six-site starts per pool and four fixed within-wafer
composition-local derangements, generated with the E109 public geometry
routine under namespace `E110` and separate start and map masters
`202612131101` and `202612131102`. Reuse E109's composition EI, intact acquired
pooled PCA1 EI, and four mapped PCA1 EI arms with unchanged paid-history fit,
refits, initial-site rules and acquisition. Each run stops at 40 property
observations including its six starts. Each step commits a previously
unmeasured receiver before its property and permitted source reveal. The
archive optimum belongs to the evaluator.

The primary endpoint is the restricted count to first hit of the exact
archive optimum. Count a miss at 40 as 41. Compare observations saved by
intact XRD against composition and against the four local maps averaged
within each matched start. Use 20,000 percentile bootstrap draws from whole
matched starts within fixed pools, seed `202612131103`, and report pointwise
95% intervals. Report each pool and the equal-weight mean across pools. A
repeatable lead requires both equal-pool lower interval bounds above zero and
the mean advantage over both comparisons in each pool. Report the same
statistics for the secondary target within 0.05 eV. Display full regret and
target-attainment curves, the matched average simple regret over counts 7–20,
and final confirmed regret at 40. These intervals describe variation within
the qualified pools.

Require fabricated-data preflight, one native-reviewed Locust allocation,
and an audit of all mapped donor/property receipts and regret rows. The
separate audit reconstructs adaptive decisions for starts zero and 17 in each
pool with the fixed model. Publish the numbered result only after audit.
