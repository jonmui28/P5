# Experiment 109 design

Does acquired diffraction improve early search for high optical band gaps in
Cr–Mn–O even when the structure-aware and composition-only policies finish at
similar regret? The two fixed Cr–Mn–O tasks are independent of GPSS and come
from the already qualified HTEM source used in Experiment 100. This extends the
budget and evaluates the early trajectories on new matched starts. It reuses
the same measured specimens and requires zero new physical experiments.

Use both frozen 175-site pools and all 350 exact property/XRD pairs from the
Experiment 100 canonical snapshot. Preserve its direct optical band gap in
eV, 661-bin native XRD axis, normalized named XRF channels CrO and MnO, context
labels, and exact zero padding. No property magnitude enters pool admission,
initialization or donor construction. These two pools share HTEM lineage.

Each pool has 24 fresh ordered six-site starts. Use the Experiment 100 public
geometry routine with namespace E109 and distinct masters 202612130901 and
202612130902. For each ordered wafer choose one uniform site, then fill by
composition maximin. All arms within a case use the same initial sites. Freeze
four bijective within-wafer composition-local derangements for each pool and
reuse them in every start. Match the Experiment 100 composition EI, acquired
pooled PCA1 EI and four mapped PCA1 EI arms, including target-model capacity,
paid-history PCA and loading refits. Each arm selects, commits, reveals the
receiver's property and permitted source, and updates until 40 total
measurements, including six initial measurements. Spectra are revealed after
commitment. The composition policy receives no diffraction.

Primary endpoint is confirmed simple regret at 40 observations. Compare
intact XRD both with composition-only and with the mean of its four mapped
controls within each matched start. An early comparison averages confirmed
simple regret over counts 7 through 20, using complete trajectories. This
window spans the adaptive portion of a 20-measurement campaign and avoids
selection of a favorable single count. Report the full mean curves with
checkpoints at 10, 15, 20, 30 and 40. For the terminal and early summaries,
report gains with paired bootstrap intervals. Practical structure benefit
requires a lower bound above 0.05 eV over composition and above zero over
mapped spectra. Positive gain over composition alone shows a policy lead.
Report both pools and their equal-weight average. Resample the 24 starts
within each fixed pool, preserving all arm pairings. Use 20,000 replicates and
pointwise 95% percentile intervals with seed 202612130903. The intervals
describe within-bank replay variation.

For both exact archive optimum and within 0.05 eV of it, report each arm's
fraction reaching target by each checkpoint, and restricted time to first
target across all starts. Set the restricted count to 41 for a target unreached
by 40. Also report how often the intact policy arrived earlier, tied or
arrived later than composition, including unreached cases. The archive
optimum is evaluator-only. A difference at an unregistered count can be
described with the full curve as exploratory. Hold the locally mapped controls
fixed. These controls preserve geometry-local spectral distributions and
may retain some useful association. Across-pool transfer and dataset rules
remain hypotheses beyond this fixed-bank comparison.

The complete evidence contains 288 paths and 11,520 commitment/reveal rows.
Before submission, exercise the real runner and verify full receipts on
schema-equivalent fabricated arrays. After return, recompute all outcomes
from the archived properties and selected positions, validate every paid
receipt and donor, and independently reconstruct EI decisions for two
predeclared matched starts per pool (indices 0 and 17). Deliver the numbered
report and figure after evidence verification.
