# Experiment 208. Calibrate the property GP after the E206 oracle correction

## Question

Does accounting for the smaller residual assay variance after the exact E206 correction allow XRD to improve recipe selection under the same acquisition? E206 gave every GP the original assay noise even after removing the oracle's known part of the realized error. That control left open whether the GP was too conservative after correction. This supplement tests the simulator mechanism using evaluator-supplied knowledge at acquired sites. It does not test a deployable XRD policy.

For latent target `f`, E206 observes `Y = f + sigma*e` and a planted XRD deviation `Z = 0.20*(rho*e + sqrt(1-rho^2)*eta)`, with independent standard normal `e` and `eta`. The oracle removes `(sigma*rho/0.20)*Z`. Its residual variance is `sigma^2*(1-rho^2)`, so the calibrated GP training noise SD is `sigma*sqrt(1-rho^2)`. The original and reduced noise models use the same actual error realization. Reduction is deliberately misspecified when applied to the raw observations and tests whether increased GP confidence alone changes regret.

## Fixed replay and analysis

Reuse the byte-identified E206 source, nuisance seeds, all eight fixed libraries, all four archived starting panels per library, and the 177-composition candidate grids. The 12 unordered starting recipes count toward 40 distinct recipes. Use the two original property noise SDs (0.06, 0.18) and the same three couplings (0, 0.50, 0.85). At a selected recipe, return either the raw observed target or the oracle-adjusted target, according to the arm. The property GP receives neither unselected readouts nor latent target truth. Maintain the original median-length composition Matérn-5/2 covariance, unit conventions, GP prior amplitude, fitted intercept, latent EI against the best posterior mean at acquired recipes, and tie rule. Only the paid target correction and the assumed GP training noise change.

The four cells cross raw or oracle-corrected observations with original or reduced GP noise SD. The two original-noise arms must reproduce the archived E206 baseline and oracle in all six settings. All four cells must coincide at zero coupling. The null is a numerical and scientific negative control. Each live arm keeps its own acquired history.

Calculate confirmed simple regret against the best expected property in the archive, in fractions of each library's target range. The two endpoints are the mean at counts 13–20 and regret at 40. Resample whole libraries with their four matched starts and all cells intact. Use 30,000 draws, seed 208 and simultaneous 95% Bonferroni percentile intervals across 32 contrasts. Each of the four coupled settings contributes two endpoints and four contrasts. Positive values favor the arm under test.

1. Raw/original minus corrected/reduced measures the combined oracle advantage against the correctly specified no-XRD baseline.
2. Raw/reduced minus corrected/reduced measures the correction advantage at the same assumed noise.
3. Corrected/original minus corrected/reduced measures the effect of calibrating noise once the correction is applied.
4. The preceding calibration gain minus raw/original plus raw/reduced measures the correction-by-noise interaction.

The oracle clears the registered practical criterion at a coupled endpoint if contrast 1 has a point estimate of at least 0.02 and a lower bound above zero, and contrast 2 has a lower bound above zero. An interval upper bound below 0.02 for contrast 1 excludes a practical combined gain. Otherwise uncertainty about gains of that size remains. A benefit specifically from noise calibration requires the contrast 3 lower bound above zero. A correction-specific calibration effect additionally requires contrast 4 above zero. Report all values, with no claim of equivalence from wide intervals. If no endpoint passes the joint criterion, this test gives no positive basis for pursuing a learned correction on the same setup. Even a positive oracle result would require further paid-only estimation and independent measured validation before informing actual campaigns.

## Verification

Before scoring, seal the design, source data, parent worker, archived E206 result digest and E208 audit/worker. Run a fabricated positive-noise check for analytical residual variance, equivalence of the inherited original-noise oracle fit, invariance to changes at unpaid sites, and distinct recipe counts. Independently reconstruct every locked E208 choice, acquisition score, paid adjusted target, and regret with the E206 audit formulas. Require exact agreement in the full original-noise paths against the archived E206 receipt. No new dataset, lab measurement, or resynthesis enters this supplement.
