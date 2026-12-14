# Experiment 114 — Phase-informed PIMA with counted campaign initialization

The GPSS measured development replay completed **84 trajectories with 40 counted observations each**. The phase-informed PIMA-style policy showed no XRD-specific advantage in final regret. Its correctly paired policy tied both mapped-spectrum controls at observation 40 on all 12 matched starts. The simple phase model reached lower mean final regret.

## Measured development results

The objective was the published corrected room-temperature ionic conductivity in log10(S/cm). Regret is the gap between the best eligible archive value and the best confirmed value found. Each policy started from the same 12 unordered and counted observations within each start. The other 28 observations were adaptive.

| Policy | Mean regret over observations 13–20 | Mean regret at 40 | Archive optimum found by 40 |
| --- | ---: | ---: | ---: |
| Recipe only | 0.40762 | 0.12480 | 5/12 |
| Simple phase | 0.38386 | 0.07892 | 7/12 |
| Joint PIMA | 0.39197 | 0.11765 | 5/12 |
| Simple phase, mean of two matched maps | 0.38279 | 0.08676 | 6/12 on each map |
| Joint PIMA, mean of two matched maps | 0.39428 | 0.11765 | 5/12 on each map |

For PIMA, the mean gain over recipe-only was +0.01566 log10(S/cm) over observations 13–20 and +0.00715 at 40. The paired-start 95% intervals were [−0.00255, +0.04721] and [0, +0.02146], respectively. Its gain over the mean matched control was +0.00232 [0, +0.00695] early and exactly zero at 40. Its terminal gain against the simple phase model was −0.03872 [−0.07892, 0]. The simple phase model's terminal gain over recipe-only was +0.04588 [0, +0.10039], and its gain over its matched maps was +0.00784 [0, +0.01926]. The early and terminal tables resample matched starts conditional on this single archive. The historical GPSS reference for a practically useful gain was 0.10 log10(S/cm).

![Full registered GPSS replay curves](../studies/p5-phase-informed-pima-campaign/campaign_regret.png)

## What this test can establish

The three intact policies took different paths on every start. The negligible PIMA pairing effect therefore arose in a replay where the methods could make different choices. The template provenance check established that the two rendered profiles were distinct on the public diffraction grid. In an exploratory check on 37 distinct sites used in the counted initial sets, median profile agreement was 0.070. Agreement is the maximum squared nonnegative correlation between a detrended scan and the allowed fixed-template mixture profiles. This low agreement is consistent with limited coverage by the two prototypes. Its effect on optimization remains unresolved.

The confirmed optimum and uncertainty belong to the finite 352-recipe GPSS archive. P5 previously used that archive in Experiment 108. It has no exact repeated nominal recipe keys, so the proposed condition comparing a recipe-induced phase shift with repeat-to-repeat variation was unavailable. The two map seeds have overlapping donors, with identical assignments at the shared initialization in two of 12 starts. The map controls operate on recipe proximity within the single publication campaign.

## Counted-start audit

The supplement compared all 37 distinct counted GPSS starting scans with the authors' manual phase refinements. Twenty-four lots had an additional fitted phase family outside the two E114 templates. In held-out recipe neighborhoods, the author-derived phase fraction improved conductivity prediction when the test specimen's own scan was available. Forecasting that fraction from recipe alone did not reproduce the gain. [Counted-start audit](../studies/p5-phase-informed-pima-campaign/counted-start-audit/AUDIT.md)

## Source qualification and execution

TEXplorer was the intended SnSe source. The ordinary public guest catalogue exposed only ten SnSe records across all nine available pages, fewer than the registered 12 initial observations. This disposition was outcome-blind. Same-final-lot linkage, independent preparation records, and coverage of the proposed 500 K assay remain unverified. GPSS was the prespecified measured development fallback. It supports the causal observation sequence in the replay and provides a scoped test of the model. Independent experimental validation of PIMA and the candidate dataset condition remains open. [TEXplorer methods](https://doi.org/10.1063/5.0137642) · [GPSS data provenance](https://github.com/jonmui28/P5/blob/main/studies/p5-gpss-long-horizon-xrd-replay/DATA_PROVENANCE.md)

The first Locust allocation, 192277, stopped at argument parsing before any trajectory ran. The corrected launch wrapper was the only changed file between the two private bundles. Retry 192279 completed with exit code 0. All 12 returned shards passed checksum and registration checks. Independent review recalculated 3,360 regret states and verified 2,352 adaptive choices and 51,408 model-input spectrum positions. These positions include repeated uses of paid spectra across acquisition steps.

[Registered development design](../studies/p5-phase-informed-pima-campaign/GPSS_DESIGN.md) · [Numerical results](../studies/p5-phase-informed-pima-campaign/summary.json) · [Execution and source receipts](../studies/p5-phase-informed-pima-campaign/)
