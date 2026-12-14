# Experiment 114 counted-start phase audit

## Scope

Assess why the GPSS development replay showed little benefit from correct XRD pairing. Use the 37 distinct physical lot IDs in the 12 registered, unordered 12-observation starts. There are 144 start entries drawn from one archive, including overlap between starts. Restrict all scan and conductivity analysis to those 37 lots and any fitted model to the permitted training subset of its own start. The previously published optimization outcomes remain fixed.

## Check the readout before scoring properties

Recompute the exact registered two-template log evidence and its profile-agreement score. Summarize the realized phase-grid evidence range and its mathematical upper bound under the implemented down-weighting rule. Preserve the distinction between a phase-family score and a quantitative physical fraction.

Match each paid lot to the corresponding manual phase refinement in the GPSS authors' pinned public release. Normalize the independently interpreted chloride spinel and LiCl phase labels, record any omitted families, and identify cases with missing or ambiguous refinement information. Use explicit reported weight fractions where the fit provides them. The authors' refinements interpret the same underlying scans and have their own uncertainty. They are comparison evidence for the decoder. The scope is the exact registered starting sites.

## Withhold a recipe neighborhood

Run a separate descriptive comparison inside each registered start. Group replicate compositions together and deterministically partition the 12 candidates into three geometry-local sets of four, minimizing within-set recipe distances. Keep groups with the same nominal normalized composition together. Use public recipe metadata, registration order, and no outcome values for this partition. If a start cannot form those folds, record its geometry limitation and preserve the other starts' estimates. Report how many unique sites and starts contribute.

Fit identical GP priors, likelihood weights, and target standardization on the other eight counted rows for each fold. Use the frozen experimental model and tuning constants. Compare three predictions on the same withheld lots:

1. Recipe-only posterior mean.
2. Joint PIMA posterior mean with its test phase distribution predicted from recipe and training scans. Withhold the test spectrum and property.
3. Joint PIMA posterior mean after updating each test phase distribution with that specimen's own XRD. Leave the property fit and weights unchanged and keep the test property hidden until scoring.

Use absolute error in log10(S/cm). Also compare the predicted spinel-family score with a phase-score reference when available. Report equal-weight means over start-level errors, ranges, and direction counts. Repeated starts and cross-validation folds overlap and are descriptive within this archive.

As a representation sensitivity, repeat the same prediction diagnostic with manually refined spinel-family fractions available on the corresponding paid rows. Use a fixed likelihood width of 0.20 on the zero-to-one fraction scale as a numerical sensitivity, with the same phase and property model. Use only completely mapped, quality-qualified starts as determined before reading their properties. Compare the manual spinel prediction with the training-fold mean fraction. Report eligibility and ranges separately. The manual fractions enter this diagnostic only. The primary comparison keeps the E114 two-template evidence fixed.

These diagnostics distinguish own-specimen information from information transferable to unmeasured recipes. The repeat-based dataset condition and across-preparation transfer remain outside the scope of this one archive. Optimization efficacy remains a full-campaign regret question.
