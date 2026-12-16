# Experiment 126: XRD-assisted upper-tail classification for recipe selection

- Experiment number: **126**
- Experiment key: `study:p5-xrd-upper-tail-ei`
- Status: `science_complete`
- [Original report](../studies/p5-xrd-upper-tail-ei/FINDINGS.md)
- Original report SHA-256: `8527a8df987510d829bf632509399b703418ad59b586201aa97432a7373dc70e`


Experiment 126 tested whether a classifier trained on acquired XRD can identify promising compositions and improve a strong composition-only Bayesian optimization policy. Neither measured archive met the registered improvement criterion in the early window or at measurement 40. Applying the XRD classifier at every step also failed to establish a measured gain. The result extends Experiment 125 from replacing the composition input with a frozen XRD latent to giving XRD a bounded role in the acquisition rule.

## What was tested

The optimizer used composition as its sole adjustable input under fixed processing. At each decision, the property GP computed expected improvement from counted property assays and candidate recipes. For the upper-tail policies, a logistic classification head forecast the probability that a recipe's property would exceed the current 75th percentile. The XRD head used the same recipe features as the recipe head plus two forecast spectral PCA scores. The scores for an unassayed recipe came from a composition-based ridge forecast trained on acquired scans. No unassayed recipe's property or XRD was available to the optimizer.

Each fitting step used four geometry blocks to check whether the XRD head could predict high-property events better than the recipe head. Each held block's threshold and models were fit using the other three blocks. The XRD head tilted the contextual GP's expected improvement only when the block-averaged Brier score improved by at least 0.01 and XRD won at least three blocks. The multiplier was bounded between 0.5 and 2. When the XRD check failed, the policy followed the recipe-only rule. The recipe-only rule likewise required a Brier improvement of 0.01 over a training-prevalence predictor to tilt expected improvement. This tests whether XRD contributes to targeting good candidates while the property model retains its usual composition geometry.

There were 24 matched starts for each 132-site measured bank and four starts in each of eight archived Synthetic D libraries. Each policy used 12 counted starting samples and 40 total. The measured libraries are reused development archives, with pre-mapped composition and fixed processing. Synthetic D retains one duplicate unordered start in one of its libraries and is resampled by library.

## Confirmed campaign regret

The entries show mean confirmed simple regret averaged over measurements 13–20 and at measurement 40. Measured regret is in eV. Synthetic D regret is a fraction of each library's target range.

| Policy | Cr–Mn–O at 700 °C | Ba–Cu–S at 300 °C | Synthetic D |
| --- | ---: | ---: | ---: |
| Composition EI | 0.1906 / 0.1436 | 0.2700 / 0.0918 | 0.39187 / 0.05940 |
| Composition EI with wafer context | 0.1933 / 0.0722 | 0.2268 / 0.0483 | 0.39187 / 0.05940 |
| Recipe-only upper-tail tilt | 0.1903 / 0.0572 | 0.2461 / 0.0483 | 0.39188 / 0.05940 |
| Intact XRD, gated | 0.1903 / 0.0638 | 0.2425 / 0.0483 | 0.39188 / 0.05940 |
| Rotated XRD, gated | 0.1903 / 0.0572 | 0.2437 / 0.0435 | 0.39188 / 0.05940 |
| Intact XRD, always on | 0.1944 / 0.0574 | 0.2484 / 0.0435 | 0.38596 / 0.04303 |

- **Cr–Mn–O.** Compared with contextual composition, gated XRD gained 0.0030 eV early [0.0000, 0.0084] and 0.0084 eV at 40 [−0.0331, 0.0516]. The early regret was identical for all 24 starts to both the recipe-only tilt and rotated XRD. At 40, XRD had 0.0066 eV higher regret than either control, each with a simultaneous interval of [0.0000, 0.0331] for the excess. Gated XRD reached the archive optimum by 40 in 15/24 starts, compared with 14/24 with contextual composition and 16/24 with the recipe-only tilt.
- **Ba–Cu–S.** Gated XRD had 0.0158 eV higher early regret than contextual composition [−0.0250, 0.0838] and tied it in every start at 40. Gated XRD's early gain versus rotated XRD was 0.0012 eV [−0.0123, 0.0148]. The contextual baseline's remaining regret at 40 was 0.0483 eV, below the registered practical margin of 0.05 eV. Its early regret left room to measure the required gain.
- **Synthetic D.** Gated XRD tied the recipe-only tilt at both endpoints. Always-on XRD lowered terminal mean regret from 0.0594 to 0.0430 of target range relative to gated XRD. The paired gain of 0.0164 had a simultaneous interval of [−0.0170, 0.0640]. This arm had no always-on rotated counterpart or measured gain, so the difference does not establish a pairing advantage.

All intervals are the registered simultaneous bootstrap intervals. Neither measured endpoint qualified. Detailed contrasts and complete regret curves are included alongside this report.

## Why the probability signal did not establish a campaign gain

| Diagnostic | Cr–Mn–O | Ba–Cu–S | Synthetic D |
| --- | ---: | ---: | ---: |
| Steps using the intact XRD tilt | 180/672 | 226/672 | 8/896 |
| Mean Brier improvement over recipe head on the intact path | 0.0057 | 0.0077 | −0.0027 |
| Same-history next choices changed by spectrum rotation | 25/672 | 22/672 | 2/896 |
| Starts meeting the rotation perturbation threshold | 20/24 | 21/24 | 18/32 |

The rotation passed the registered adequacy requirement in both measured archives. Held-block predictions show that XRD sometimes improved detection of high-property candidates among the paid observations. Most actual selection decisions were insensitive to whether those spectra were matched correctly. The final acquisition multiplies by expected improvement, so a change in estimated exceedance probability can leave the top recipe unchanged. These diagnostics describe this fixed threshold, forecast head, and bounded tilt. They do not establish a dataset condition for useful XRD.

All 12 array tasks completed under Locust job 192705. The report includes the locked registration, launch and collection receipts, complete confirmed regret curves, and an archive of the implementation and shard outputs.
