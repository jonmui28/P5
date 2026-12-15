# GPSS Li₃YCl₆ mechanism comparison

## Scope and source

Use the published GPSS archive at commit `1be61e7751553d6725d9bd1825dabf7ced186101`, blob `aba95cc216eae5b1adfe4708ddfa64e12a840524`, SHA-256 `07590a714a214e87bc00371d98d6f68e0115111b28c1f31175cfb9fbe1448d97`. The preflight inspected nominal formulas, recorded synthesis temperatures and batches, and refinement labels. It left conductivity values unopened. Use public measured data and one paired synthetic design for this mechanism study, under the researcher's current instruction. [GPSS source table](https://github.com/CederGroupHub/alab_gpss_public/blob/1be61e7751553d6725d9bd1825dabf7ced186101/data/dataset.json) · [GPSS physical hypothesis](https://arxiv.org/html/2604.11957v1#S2.SS3)

Use nominal Y-bearing compositions processed at 400 °C. Retain all source records with a valid phase listing, a finite positive conductivity and a known batch code, including records with no fitted Li₃YCl₆. The primary signal is the reported relative weight fraction of `Li3YCl6 (P-3m1)` in the published XRD refinement. A valid listing without that phase receives a zero signal. The response is published room-temperature log₁₀[σ/(S/cm)]. The outcome-blind inventory gives 29 Y-bearing lots, 28 with batch codes across 10 groups. Treat batch codes as CV groups inside one adaptive campaign. Record any invalid measurements and absent joins. Use all admissible groups. As a sensitivity, remove specimens from the 37-lot E114 counted-start source list and rerun the same procedure if at least four batch groups remain. [Prior GPSS audit](https://github.com/jonmui28/P5/blob/main/studies/p5-phase-informed-pima-campaign/counted-start-audit/AUDIT.md)

## Frozen analysis

For each held-out archive batch, fit the composition baseline on the other batches. Represent recipes by nominal elemental fractions and use Hellinger distances. Use an equal mixture of radial kernels with length scales at 1, 2 and 4 times the training median nearest-neighbor distance. Select ridge penalty from 0.02, 0.10 and 0.50 using equal-batch mean MAE on nested training-group holdouts, then use the same penalty for all three property predictions. Fit an unrestricted intercept. For the two structural predictions, add one nonnegative coefficient of fitted Li₃YCl₆ fraction while allowing the chemistry kernel to account for the rest of the signal. Use a fixed ridge penalty of 0.10 on that scalar coefficient. Predict each held-out specimen in three ways using exactly the same training lots.

1. Composition alone.
2. Composition and the specimen's own fitted phase fraction. This is a retrospective diagnostic of property information at a known specimen.
3. Composition and a fraction estimated using only the training recipes and their measured phase fractions. Use up to five nearest training recipes with Gaussian distance weights at the farthest included distance and 20% shrinkage towards the training mean. Keep the held-out specimens' XRD and conductivity hidden until predictions are saved. Compare fraction prediction with the training mean.

Report equal-batch mean MAE and batch-wise gains for both property branches versus composition only, plus fraction MAE under the training mean and neighbor forecast. Report specimen-weighted sensitivity and the number of batches favoring each arm. Retain complete case-level predictions. This is a retrospective prediction diagnostic for one archive. Treat improvements as evidence within the tested design, with no population-level significance claim. A measured gain from the own-scan branch and an absent gain under the hidden-scan branch describe a relevance/transfer gap. A paired lookup of topology in GPSS is unavailable.

## Matched synthetic mechanism

Use the same admitted compositions, batch groups and phase signal in all synthetic cases. Treat the fitted weight fraction as a volume-fraction proxy by assuming equal densities for this synthetic construction. Draw 128 independent smooth matrix log-conductivity fields centered on −5.0 log₁₀(S/cm) with latent standard deviation 0.35 dex. Give each archive-like batch a 0.10 dex offset and each specimen 0.10 dex independent measurement noise. Fix seed 1192026 and a conducting-phase conductivity of 5.1 × 10⁻⁴ S/cm. The scale is a synthetic input anchored to published Li₃YCl₆ conductivity. Use the identical matrix, phase signal and additive log-noise draw for each of three matched cases. [Li₃YCl₆ conductivity](https://doi.org/10.1002/adma.201803075) · [Series and parallel mixing bounds](https://web.mit.edu/bazant/www/papers/pdf/Ferguson_Thesis.pdf#page=44)

| Case | Rule for effective conductivity |
| --- | --- |
| Matrix control | Matrix conductivity alone, with the same phase signal available to the model |
| Series-like bottleneck | Weighted harmonic mean of matrix and conducting-phase conductivity |
| Parallel-like path | Weighted arithmetic mean of matrix and conducting-phase conductivity |

Run the same three held-batch prediction branches and the same fraction forecast in all cases. Compare measured and synthetic diagnostics in native log conductivity units. Preserve the synthetic tapes and report per-world dispersion. The series and parallel limits are controlled connectivity contrasts. They do not identify GPSS microstructure or estimate an experimental phase threshold. This study stops at the mechanism diagnostic. Any optimization comparison would need a separate decision based on measured predictive transfer and archive eligibility.
