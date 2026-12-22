# Experiment 207: Does fitting GP hyperparameters change the E205 XRD comparison?

- Experiment number: **207**
- Experiment key: `study:p5-e205-hyperparameter-sensitivity`
- Status: `science_complete`
- [Original report](../studies/p5-e205-hyperparameter-sensitivity/FINDINGS.md)
- Original report SHA-256: `83f3c9f05bd5256837e00e883cedb806af7b504a9000a5a5bcf305f7ea813824`


Supplement to [Experiment 205](0205-p5-nmf-vs-pca-xrd.md).

## Result

Neither refitted XRD policy met the practical gain criterion over refitted composition on any measured archive or endpoint.

The adjusted intervals excluded the registered practical gain in 7 of 12 measured XRD-versus-composition comparisons. The other comparisons require the individual estimates and uncertainty shown below.

The adjusted intervals for the change in gain excluded zero in 0 of 24 measured contrasts. The change in gain tests whether the fitting rule alters the relative value of XRD. For example, an improvement in the NMF arm accompanied by the same improvement in the composition arm produces a gain shift of zero.

Synthetic D was sensitive to the refit. Under MAP, PCA reduced early regret versus composition by 0.1477 [0.0611, 0.2442] of the target range. The shift in NMF's early gain over PCA was -0.1372 [-0.2066, -0.0648], favoring PCA. E205's synthetic evidence for NMF should be read as conditional on the original property GP settings.

![Confirmed regret for published E205 and campaign-MAP arms](../studies/p5-e205-hyperparameter-sensitivity/regret_curves.png)

Dashed curves show E205's fixed-length mixture. Solid curves show the refitted E207 paths. The shaded interval marks 13–20. The 12 starting measurements are unordered, so the curve starts at count 12.

## Protocol

The four E205 policies were replayed on the same 104 panels across three measured archives and eight Synthetic D libraries, yielding 416 refitted campaigns. Keep the E205 PCA and NMF scores, per-step score normalization, deterministic composition-to-score ridge map, spectrum reassignment, standardized observed target, Matérn-5/2 covariance and latent expected improvement. At each decision fit one composition length, a separate whole-score-block length where applicable, and the diagonal nugget variance on that arm's acquired targets. The GP signal variance stays at one. The starting designs and 40-recipe campaign limit are shared.

Length multipliers are measured relative to the public pool median composition distance. Their log-priors have mean zero and SD one. The nugget log-prior has mean log(0.10) and SD one. MAP uses three deterministic starts and bounds of 0.08–8 for each length multiplier and 0.002–1 for nugget variance. The registered design specifies the optimizer and preflight. The refit tests the property GP; the XRD representation and score forecast retain the original settings. [Registered design](../studies/p5-e205-hyperparameter-sensitivity/DESIGN.md)

### Rationale for the original E205 settings

- **Matérn-5/2 covariance.** This kernel represents a smooth property surface while allowing more local variation than a squared-exponential kernel. Snoek, Larochelle and Adams used Matérn-5/2 for practical BO, and Bull analyzed EI with fixed Matérn-family priors under specific smoothness and noiselessness assumptions. That theory supports studying fixed kernels and applies under its own assumptions. [Snoek et al. (2012), §3.1](https://proceedings.neurips.cc/paper_files/paper/2012/file/05311655a15b75fab86956663e1819cd-Paper.pdf) · [Bull (2011)](https://www.jmlr.org/papers/v12/bull11a.html)
- **Length scales of 0.5 and 1.5 times the median composition distance.** Length scale determines how quickly prior correlation falls with input distance. The median nonzero pairwise distance of the public composition pool gives a reference in each pool’s own units without reading any target or candidate spectrum. At a separation of one such median in the kernel input, these settings give prior signal correlations of approximately 0.14 and 0.73. The two multipliers therefore represent substantially different degrees of borrowing at a typical composition separation. The augmented arms use the same composition-derived reference and the same procedure for scaling the PCA and NMF score blocks. The exact multipliers are E205 design choices. [Rasmussen and Williams (2006), §§4.2 and 5.1](https://gaussianprocess.org/gpml/chapters/) · [E205 registration](../studies/p5-nmf-vs-pca-xrd/registration205.json)
- **Marginal-likelihood weights and expected improvement.** E205 assigns equal prior mass to the two scales and updates each component’s weight from the acquired targets at every step. It then computes a weighted sum of the two component EIs. This is the exact average within the specified two-point length-scale model, conditional on the standardized history and current representation. Snoek et al. integrate EI over a continuous hyperparameter posterior, which gives the general precedent for averaging acquisition scores under hyperparameter uncertainty. [Rasmussen and Williams (2006), §5.2](https://gaussianprocess.org/gpml/chapters/RW5.pdf) · [Snoek et al. (2012), Eq. 6](https://proceedings.neurips.cc/paper_files/paper/2012/file/05311655a15b75fab86956663e1819cd-Paper.pdf#page=4)
- **Unit signal variance and a 0.10 diagonal nugget.** E205 standardized the acquired target at each step, giving a common scale for the fixed variances. A positive nugget permits scatter around the latent surface, including among sites with coinciding composition coordinates. Gramacy and Lee describe statistical reasons to include a positive nugget, even for some deterministic simulators. The E205 value denotes working residual variance equal to one tenth of the unit signal variance. It was shared across the arms as a modeling assumption. The registered comparison supplies no independent calibration of that value as an experimental noise variance. [Gramacy and Lee (2012)](https://doi.org/10.1007/s11222-010-9224-x) · [Rasmussen and Williams (2006), §5.1](https://gaussianprocess.org/gpml/chapters/RW5.pdf)

The references support these modeling principles. The exact multipliers and nugget were E205 design choices. This supplement tests their influence by allowing the property GP lengths and nugget to adapt during each campaign. [Full methods rationale](../studies/p5-e205-hyperparameter-sensitivity/METHODS_RATIONALE.md)

## Confirmed regret

Values are mean confirmed simple regret over counts 13–20 / at 40. Lower is better. Each archive uses its own units.

| Archive | Policy | E205 fixed | E207 MAP | Optimum hits at 40, fixed / MAP |
| --- | --- | ---: | ---: | ---: |
| Cr–Mn–O at 700 °C | Composition | 0.1906 / 0.1436 | 0.1994 / 0.1460 | 7 / 3 |
| Cr–Mn–O at 700 °C | PCA | 0.1970 / 0.1393 | 0.2003 / 0.1460 | 7 / 6 |
| Cr–Mn–O at 700 °C | NMF | 0.1895 / 0.1346 | 0.1827 / 0.1059 | 8 / 10 |
| Cr–Mn–O at 700 °C | Reassigned NMF | 0.1988 / 0.1289 | 0.1917 / 0.0918 | 8 / 13 |
| Ba–Cu–S at 300 °C | Composition | 0.2700 / 0.0918 | 0.2357 / 0.1015 | 5 / 3 |
| Ba–Cu–S at 300 °C | PCA | 0.3388 / 0.1365 | 0.2746 / 0.1015 | 1 / 3 |
| Ba–Cu–S at 300 °C | NMF | 0.3179 / 0.1198 | 0.2927 / 0.1213 | 2 / 0 |
| Ba–Cu–S at 300 °C | Reassigned NMF | 0.3076 / 0.1063 | 0.3122 / 0.0826 | 2 / 8 |
| GPSS at 400 °C | Composition | 0.1950 / 0.0000 | 0.2629 / 0.0000 | 24 / 24 |
| GPSS at 400 °C | PCA | 0.2315 / 0.0000 | 0.3035 / 0.0005 | 24 / 23 |
| GPSS at 400 °C | NMF | 0.2148 / 0.0000 | 0.2445 / 0.0000 | 24 / 24 |
| GPSS at 400 °C | Reassigned NMF | 0.3119 / 0.0000 | 0.2531 / 0.0000 | 24 / 24 |
| Synthetic D | Composition | 0.3919 / 0.0594 | 0.3856 / 0.0064 | 25 / 29 |
| Synthetic D | PCA | 0.3127 / 0.0000 | 0.2379 / 0.0000 | 32 / 32 |
| Synthetic D | NMF | 0.3171 / 0.0043 | 0.3794 / 0.0573 | 31 / 21 |
| Synthetic D | Reassigned NMF | 0.3743 / 0.1060 | 0.3913 / 0.0237 | 20 / 27 |

## Paired gains and sensitivity

Gain is comparator regret minus focal-policy regret. Gain shift is MAP gain minus fixed-setting gain on the same start. Positive values favor the focal policy. Intervals are simultaneous 95% intervals across 64 estimates from 30,000 paired bootstrap draws. Measured starts are resampled within their own archive. Synthetic D resamples whole libraries. A gain meets the practical criterion when its point estimate reaches the margin and its lower bound exceeds zero. A practical gain is excluded when the upper bound lies below that margin.

### Cr–Mn–O at 700 °C

Unit is eV. The registered practical margin is 0.05.

| Count | Focal vs comparator | E205 gain | MAP gain [95% interval] | Gain shift [95% interval] |
| --- | --- | ---: | ---: | ---: |
| 13–20 | NMF vs Composition | +0.0011 | +0.0167 [-0.0086, +0.0596] | +0.0156 [-0.0190, +0.0608] |
| 13–20 | PCA vs Composition | -0.0065 | -0.0009 [-0.0174, +0.0166] | +0.0056 [-0.0188, +0.0349] |
| 13–20 | NMF vs PCA | +0.0075 | +0.0176 [-0.0058, +0.0576] | +0.0101 [-0.0299, +0.0541] |
| 13–20 | NMF vs Reassigned NMF | +0.0093 | +0.0090 [-0.0292, +0.0405] | -0.0003 [-0.0593, +0.0529] |
| 40 | NMF vs Composition | +0.0090 | +0.0401 [-0.0104, +0.1008] | +0.0311 [-0.0664, +0.1431] |
| 40 | PCA vs Composition | +0.0043 | -0.0001 [-0.0408, +0.0513] | -0.0044 [-0.0942, +0.0821] |
| 40 | NMF vs PCA | +0.0046 | +0.0402 [-0.0282, +0.1173] | +0.0355 [-0.0705, +0.1532] |
| 40 | NMF vs Reassigned NMF | -0.0057 | -0.0141 [-0.0798, +0.0507] | -0.0084 [-0.1085, +0.0850] |

On identical intact NMF histories, reassignment altered the data and covariance enough to change the next recipe in 636/672 decisions across the full campaign. The original panel-activity threshold was reached on 24/24 panels, with 18 required.

### Ba–Cu–S at 300 °C

Unit is eV. The registered practical margin is 0.05.

| Count | Focal vs comparator | E205 gain | MAP gain [95% interval] | Gain shift [95% interval] |
| --- | --- | ---: | ---: | ---: |
| 13–20 | NMF vs Composition | -0.0479 | -0.0570 [-0.1470, +0.0270] | -0.0091 [-0.1626, +0.1128] |
| 13–20 | PCA vs Composition | -0.0687 | -0.0389 [-0.1670, +0.0903] | +0.0298 [-0.0869, +0.1474] |
| 13–20 | NMF vs PCA | +0.0209 | -0.0181 [-0.1016, +0.0819] | -0.0389 [-0.1568, +0.0701] |
| 13–20 | NMF vs Reassigned NMF | -0.0103 | +0.0195 [-0.0648, +0.1028] | +0.0298 [-0.0779, +0.1526] |
| 40 | NMF vs Composition | -0.0279 | -0.0197 [-0.0592, +0.0000] | +0.0082 [-0.0443, +0.0831] |
| 40 | PCA vs Composition | -0.0447 | +0.0000 [-0.0387, +0.0387] | +0.0447 [-0.0104, +0.1296] |
| 40 | NMF vs PCA | +0.0168 | -0.0197 [-0.0588, +0.0000] | -0.0365 [-0.1404, +0.0408] |
| 40 | NMF vs Reassigned NMF | -0.0134 | -0.0387 [-0.0778, -0.0018] | -0.0253 [-0.0915, +0.0350] |

On identical intact NMF histories, reassignment altered the data and covariance enough to change the next recipe in 597/672 decisions across the full campaign. The original panel-activity threshold was reached on 24/24 panels, with 18 required.

### GPSS at 400 °C

Unit is log₁₀(S/cm). The registered practical margin is 0.10.

| Count | Focal vs comparator | E205 gain | MAP gain [95% interval] | Gain shift [95% interval] |
| --- | --- | ---: | ---: | ---: |
| 13–20 | NMF vs Composition | -0.0198 | +0.0184 [-0.0917, +0.1594] | +0.0382 [-0.0699, +0.1722] |
| 13–20 | PCA vs Composition | -0.0365 | -0.0406 [-0.1768, +0.0493] | -0.0040 [-0.1401, +0.1237] |
| 13–20 | NMF vs PCA | +0.0167 | +0.0589 [-0.0390, +0.1949] | +0.0422 [-0.0611, +0.1579] |
| 13–20 | NMF vs Reassigned NMF | +0.0971 | +0.0086 [-0.0790, +0.1236] | -0.0885 [-0.2678, +0.1051] |
| 40 | NMF vs Composition | +0.0000 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| 40 | PCA vs Composition | +0.0000 | -0.0005 [-0.0031, +0.0000] | -0.0005 [-0.0031, +0.0000] |
| 40 | NMF vs PCA | +0.0000 | +0.0005 [+0.0000, +0.0031] | +0.0005 [+0.0000, +0.0031] |
| 40 | NMF vs Reassigned NMF | +0.0000 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |

On identical intact NMF histories, reassignment altered the data and covariance enough to change the next recipe in 323/672 decisions across the full campaign. The original panel-activity threshold was reached on 24/24 panels, with 18 required.

### Synthetic D

Unit is fraction of target range. The registered practical margin is 0.02.

| Count | Focal vs comparator | E205 gain | MAP gain [95% interval] | Gain shift [95% interval] |
| --- | --- | ---: | ---: | ---: |
| 13–20 | NMF vs Composition | +0.0748 | +0.0062 [-0.0815, +0.1290] | -0.0686 [-0.1757, +0.0166] |
| 13–20 | PCA vs Composition | +0.0791 | +0.1477 [+0.0611, +0.2442] | +0.0686 [-0.0048, +0.1714] |
| 13–20 | NMF vs PCA | -0.0043 | -0.1415 [-0.2124, -0.0574] | -0.1372 [-0.2066, -0.0648] |
| 13–20 | NMF vs Reassigned NMF | +0.0572 | +0.0119 [-0.0915, +0.1253] | -0.0454 [-0.2385, +0.1165] |
| 40 | NMF vs Composition | +0.0551 | -0.0510 [-0.1259, +0.0202] | -0.1061 [-0.2687, +0.0107] |
| 40 | PCA vs Composition | +0.0594 | +0.0064 [+0.0000, +0.0319] | -0.0530 [-0.2158, +0.0255] |
| 40 | NMF vs PCA | -0.0043 | -0.0573 [-0.1259, -0.0019] | -0.0531 [-0.1202, -0.0019] |
| 40 | NMF vs Reassigned NMF | +0.1017 | -0.0336 [-0.1201, +0.0690] | -0.1353 [-0.2134, -0.0262] |

On identical intact NMF histories, reassignment altered the data and covariance enough to change the next recipe in 857/896 decisions across the full campaign. The original panel-activity threshold was reached on 32/32 panels, with 24 required.

## Fitting and audit

The table reports the median across all adaptive fits. Lengths are multiples of the median public composition distance. The final column is the maximum bound-hit fraction among the parameters of that arm, and every individual fraction appears in the numerical summary.

| Archive | Policy | Composition length | Score-block length | Nugget variance | Largest bound-hit fraction |
| --- | --- | ---: | ---: | ---: | ---: |
| Cr–Mn–O at 700 °C | Composition | 1.606 | — | 0.841 | 0.4% |
| Cr–Mn–O at 700 °C | PCA | 0.798 | 0.328 | 0.134 | 0.0% |
| Cr–Mn–O at 700 °C | NMF | 0.673 | 0.345 | 0.213 | 8.2% |
| Cr–Mn–O at 700 °C | Reassigned NMF | 0.502 | 0.406 | 0.224 | 5.2% |
| Ba–Cu–S at 300 °C | Composition | 0.494 | — | 0.392 | 0.1% |
| Ba–Cu–S at 300 °C | PCA | 1.016 | 0.594 | 0.206 | 1.5% |
| Ba–Cu–S at 300 °C | NMF | 1.189 | 0.731 | 0.332 | 0.0% |
| Ba–Cu–S at 300 °C | Reassigned NMF | 1.048 | 0.758 | 0.290 | 1.6% |
| GPSS at 400 °C | Composition | 0.787 | — | 0.049 | 0.0% |
| GPSS at 400 °C | PCA | 0.806 | 2.400 | 0.053 | 0.0% |
| GPSS at 400 °C | NMF | 0.780 | 2.673 | 0.051 | 0.0% |
| GPSS at 400 °C | Reassigned NMF | 0.772 | 3.349 | 0.053 | 0.0% |
| Synthetic D | Composition | 0.443 | — | 0.152 | 0.0% |
| Synthetic D | PCA | 4.959 | 0.442 | 0.021 | 1.6% |
| Synthetic D | NMF | 2.904 | 0.340 | 0.044 | 0.0% |
| Synthetic D | Reassigned NMF | 0.346 | 1.784 | 0.104 | 0.2% |

An independent calculation verified 33,280 target observations, 11,648 executed EI selections and 2,912 same-history decisions, and recomputed 144 representation fits. There were 0 reconstructed acquisition score ties at the audit tolerance. The NMF solver reached its registered iteration cap in 23/8,736 live and same-history fits. These finite capped fits were retained, following E205.

The original runs used scikit-learn 1.9.0 on Locust and the supplementary replay used 1.6.1 on Windows. A local bridge replay recovered 414 of 416 published fixed-scale trajectories exactly. Both path differences were on GPSS. The only change in any fixed-arm mean endpoint was a 0.00250 log₁₀(S/cm) decrease in early regret for composition EI. The registered tables use the published fixed-arm results. Repeating the comparison against the local fixed paths gave the same GPSS inference. [Same-runtime sensitivity estimates](../studies/p5-e205-hyperparameter-sensitivity/matched_runtime.json)

The measured conclusions are conditional on these archival starts and candidate pools. At histories where the archive optimum has already been found, terminal regret has no remaining headroom. This supplement quantifies sensitivity to the registered continuous MAP property-GP fit and its specified priors. It gives no new transfer test on unseen materials.

[Numerical summary](../studies/p5-e205-hyperparameter-sensitivity/summary.json) · [Contrast table](../studies/p5-e205-hyperparameter-sensitivity/contrasts.csv) · [Registration and source checksums](../studies/p5-e205-hyperparameter-sensitivity/registration.json) · [Execution receipt](../studies/p5-e205-hyperparameter-sensitivity/execution.json) · [Runtime bridge](../studies/p5-e205-hyperparameter-sensitivity/runtime_bridge.json)
