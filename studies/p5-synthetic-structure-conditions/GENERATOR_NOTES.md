# Experiment 117 synthetic generator

## Experimental anchors

All families use the same 496 nominal W–Re–Os recipes, at the original
3 at.% exchange spacing. The generator reconstructs the lattice from its
integer definition and checks exact agreement with E116's public nominal
recipe file. The axes represent generic ternary fractions in this synthetic
study. The generator uses no W–Re–Os phase labels or hardness values.
[W–Re–Os library](https://doi.org/10.1038/s41467-025-67301-7)

`calibrate.py` binds to the hashes of the prior public and evaluator GPSS
arrays and computes summary scales on the 167 fixed-400 °C rows. The phase
simulator uses the resulting 8,282-channel angular span of 10.0094–99.9944°
2θ, the eight-bin median count background, median prominent-peak width of
0.377°, and count scales for prominent and strongest peaks. Typical median
background is 887 counts and the median high-frequency noise proxy is 35
counts. The synthetic property uses the GPSS median log₁₀ conductivity as
its origin and the GPSS IQR-equivalent SD of 0.793 log₁₀(S/cm) as its scale.
This calibrates signal dimensions and rough instrument scales. Phase-specific
peak assignments and uncertainty parameters are constructed design settings.
[GPSS data release](https://zenodo.org/records/19396297)

## Factorial construction

At each nominal recipe, a smooth recipe-only response and a latent residual
contribute to the simulated property. The residual is the equal-variance
mix of a smooth Gaussian field and an independent per-recipe normal draw.
A further independent measurement term is applied once per recipe. The
recipe trend, residual, measurement term, exact objective tape and optimum
are shared across all four cells within a family. The variance weights for
these terms are 0.68, 0.30 and 0.02. These are generator assumptions.

The phase is the sign of a normally distributed latent score. In the
strong-relevance cells it has a pointwise Gaussian correlation of 0.60 with
the property residual before thresholding. In the zero-relevance cells the
phase score is independent of the residual. High transport draws the latent
score from fields with Matérn spatial covariance over Hellinger recipe
distance, with length 0.19. Low transport uses uncorrelated draws across
recipes. At fixed relevance, the prior same-recipe correlation is the same
for both transport levels. The relevant, high-transport cell shares the
smooth residual field with phase, which also creates cross-recipe
phase–property association. The relevant, low-transport cell shares only
the independent per-recipe residual component. The independent synthetic
phase comparator uses the same phase covariance regime.

## Counted structural readout

A synthetic scan includes composition-independent background shaped by the
GPSS summary, common and phase-specific pseudo-Voigt peaks, sample-to-sample
texture, peak shifts, Poisson counts and interfering peaks on a subset of
samples. The two phase-specific marker pairs and the interference rule are
prespecified assumptions. Raw GPSS scans do not supply these marker
positions or ground-truth misclassification rates. A frozen two-template
decoder compares background-subtracted peak intensity in the two marker
pairs and emits a binary category. Each policy receives the decoded
category only after counting that recipe, where its assigned arm permits
the readout. The latent phase and residual are evaluator-only. This is
a noisy phase-label experiment with realistic-scale simulated diffraction.

The eight disjoint calibration families (117001–117008) verify that the raw
simulated scans reproduce the decoder output and that objective values are
exactly held fixed across cells. Mean decoder accuracy stayed near 80%.
Across those families, strong-relevance same-site decoded association was
0.299 at low transport and 0.204 at high transport. The corresponding
one-hop associations were −0.014 and 0.185. The finite-domain centered
realizations can differ from the matched pointwise prior. The run reports
these diagnostics for the registered families and retains those with
constant class vectors. Correlations for constant vectors are recorded as
missing. The calibration did not use a Bayesian optimization run.
