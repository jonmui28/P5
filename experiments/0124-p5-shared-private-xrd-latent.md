# Experiment 124: Can a shared-private XRD latent improve property transfer?

- Experiment number: **124**
- Experiment key: `study:p5-shared-private-xrd-latent`
- Status: `science_complete`
- [Original report](../studies/p5-shared-private-xrd-latent/FINDINGS.md)
- Original report SHA-256: `69fe7f34f485c9fbf4c9c32a7ca02d17545be20374ca1c48f44e62522244ee03`

## Comparison

Experiment 124 tested a low-rank Gaussian latent model inspired by PIMA. Two factors contributed to the same observed angular XRD channels. The shared/private arm used one composition-dependent factor with a property loading and one scan-specific factor with zero property loading. The equal-rank alternative used the same decoder and allowed both factors to share across compositions and inform the property. The recipe-only GP kept the same marginal property kernel. A paid-spectrum rotation controlled the assignment of measured spectra to recipes.

The measured cases were the fixed-process Cr–Mn–O A and Ba–Cu–S A archives and the fixed-400 °C GPSS subset. Within each held-out wafer or GPSS composition region, all compared arms used common geometry-only tapes of 12 or 24 counted samples from the other groups. The primary score was mean absolute error (MAE) in local property contrasts among the ten recipes with the strongest composition-only predictions in each holdout. Both endpoints' own scans and properties were withheld for this score. The own-scan diagnostic used each held-out specimen's scan separately after prediction. All spectral and property scaling beyond the deterministic per-scan 12-bin input transform was fitted within the paid tape. [Prior PIMA audit](https://github.com/jonmui28/P5/blob/643cd00a7a460fb47e082be5710ce6a155ebbe9f/studies/p5-phase-informed-pima-campaign/counted-start-audit/AUDIT.md)

## Scan-hidden results

| Case at 24 paid observations | Recipe-only contrast MAE | Both-shared contrast MAE | Shared/private contrast MAE | Rotated-pair contrast MAE |
|---|---:|---:|---:|---:|
| Cr–Mn–O A (eV) | 0.299620 | 0.299617 | 0.299621 | 0.299619 |
| Ba–Cu–S A (eV) | 0.137044 | 0.137026 | 0.137013 | 0.137017 |
| GPSS (log10 S/cm) | 0.412812 | 0.412935 | 0.412888 | 0.412861 |

Cr–Mn–O was registered as the primary case. At 12 paid observations, recipe-only contrast MAE was 0.319191 eV and shared/private MAE was 0.319190 eV. At 24 the shared/private model's error was about 0.000002 eV higher than recipe-only, and it had no advantage over either structural control. Its own-scan diagnostic was 0.299532 eV at 24. The rotation materially shifted the paid fingerprints in every primary fold. The mean absolute change it induced in the model's 24-observation contrast predictions was only 0.000015 eV. Zero of 24 starts reached the registered 0.001 eV response criterion. None of the six primary checks passed, so the conditional 40-observation optimization replay remained closed.

The exact archived E117 objectives and two existing marker streams provided a separate mixture check. The same objective was used at both rates of added nuisance. At the higher nuisance scale and 24 observed pairs, allowing one factor to be private reduced held-out reconstruction RMSE from 2.013 to 1.867 in the artificial spectral coordinates. Shared/private property-contrast MAE was 0.512886 target SD, versus 0.512884 for the recipe-only GP. This test supports the narrower claim that the model treated mixed marker variation differently. It supplies little evidence that the separated variation helped predict properties at new recipes.

## Mechanism and scope

The implementation gives the transferable factor and the marginal property GP the same composition covariance kernel. On a common paid set with kernel matrix \(K\), target-assay nugget \(\tau\), and candidate-to-paid covariance \(k_*\), the residual covariance between the candidate property and a paid spectral channel after conditioning on paid properties is proportional to \(\tau k_* (K+\tau I)^{-1}\). The property loading and spectral scale supply the proportionality factor. This vanishes in the noiseless limit even if the two readouts are correlated before conditioning. This restriction limits how much extra cross-recipe information the tested model can use when property and XRD are observed on the same recipes.

The fabricated tests verified overlapping decoder columns, exact zero-coupling parity, and timing. The 488 archive folds are repeated holdouts within registered pools. The results apply to this coarse spectral basis, stochastic model and information schedule. The primary output is a transfer diagnostic, with no estimate of campaign regret for this model.
