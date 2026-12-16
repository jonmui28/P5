# Experiment 127: Soft XRD covariance attenuation under two acquisition rules

- Experiment number: **127**
- Experiment key: `study:p5-soft-xrd-covariance`
- Status: `science_complete`
- [Original report](../studies/p5-soft-xrd-covariance/FINDINGS.md)
- Original report SHA-256: `60b6ff7ca5a75069d2be35e13f21a33691fefff43925883a14115cb1fa6d3851`


No measured campaign met the registered improvement criterion. Allowing XRD to alter the property covariance changed many expected-improvement selections. The paired comparison did not establish that expected improvement or Thompson sampling made better use of XRD.

## Design

Experiment 127 tested whether acquired XRD can show a property Gaussian process where nearby recipes should share less information. The optimizer still proposes compositions under fixed processing. After each assay, a separate structure model learned up to two PCA scores from the XRD scans collected so far. It forecast the scores jointly from candidate composition and wafer context. Candidate property and XRD values stayed hidden until selection.

In the structure-aware arm, a recipe GP covariance was multiplied by a factor between 0.5 and 1. The factor is smaller when two recipes are predicted to produce different spectra. The agreement calculation propagated joint score uncertainty, including the covariance between a pair of predicted scores. Uncertainty shared by both recipes does little to change their predicted difference. The property and source GP hyperparameters were fixed in advance apart from the likelihood weights on the two property kernels. A common fixed prior covariance was used for the active standardized spectral scores.

Each property model ran with expected improvement and correlated Thompson sampling. Thompson sampling draws one plausible property surface on the remaining recipes and selects its maximum. The Thompson arms within a start shared the same random numbers at each step. Each acquisition had four model arms. The contextual recipe GP supplies the recipe baseline. Intact XRD supplies spectral score predictions. The zero-mean control retains the structural predictor's uncertainty, rank, scales and geometry. The rotated control reassigns the acquired spectra within each wafer and refits the same model.

The Cr–Mn–O and Ba–Cu–S development archives each had 132 pre-mapped composition sites and 24 common starting sets. Synthetic D provided four starting sets in each of eight archived libraries. One library had a repeated unordered start with separate policy randomness. Bootstrap resampling used eight libraries for synthetic results and matched starting sets for measured results. The initial 12 assays counted against the cap of 40.

## Campaign results

The cells show mean confirmed regret averaged over measurements 13–20 and at measurement 40. Measured units are eV. Synthetic units are fractions of the target range.

| Acquisition and model | Cr–Mn–O at 700 °C | Ba–Cu–S at 300 °C | Synthetic D |
| --- | ---: | ---: | ---: |
| EI, recipe | 0.1933 / 0.0722 | 0.2268 / 0.0483 | 0.3919 / 0.0594 |
| EI, intact XRD | 0.1988 / 0.0549 | 0.2258 / 0.0483 | 0.3815 / 0.0246 |
| EI, zero-mean control | 0.1953 / 0.0682 | 0.2295 / 0.0532 | 0.4001 / 0.0541 |
| EI, rotated XRD | 0.1997 / 0.0773 | 0.2168 / 0.0435 | 0.3923 / 0.0518 |
| Thompson, recipe | 0.1886 / 0.0717 | 0.2919 / 0.0950 | 0.3567 / 0.0397 |
| Thompson, intact XRD | 0.1976 / 0.0823 | 0.2907 / 0.0677 | 0.3600 / 0.0000 |
| Thompson, zero-mean control | 0.1942 / 0.0981 | 0.2982 / 0.0703 | 0.3539 / 0.0092 |
| Thompson, rotated XRD | 0.1989 / 0.1023 | 0.2915 / 0.0725 | 0.3580 / 0.0111 |

No measured archive met the registered improvement rule with either acquisition. The paired gains below are the comparator regret minus intact XRD regret. Intervals are the registered simultaneous 95% bootstrap intervals across 42 comparisons.

- **Cr–Mn–O.** With expected improvement, intact XRD lowered mean regret at 40 by 0.0173 eV versus recipe [−0.0469, 0.0781], 0.0133 eV versus the zero-mean control [−0.0455, 0.0720], and 0.0223 eV versus rotation [−0.0331, 0.0820]. Early mean improvement versus recipe was −0.0055 eV. Under Thompson sampling, terminal mean improvement versus recipe was −0.0106 eV. The terminal difference in XRD gains (Thompson minus EI) was −0.0279 eV [−0.1230, 0.0742].
- **Ba–Cu–S.** Intact XRD and recipe EI tied on mean regret at 40. Their early difference was under 0.001 eV. With Thompson sampling, intact XRD lowered the mean regret at 40 by 0.0274 eV over the recipe Thompson baseline [−0.0338, 0.1305]. The stronger recipe-EI baseline had 0.0483 eV remaining regret, compared with 0.0677 eV for intact XRD with Thompson sampling. The terminal difference in XRD gains (Thompson minus EI) was 0.0274 eV [−0.0409, 0.1354].
- **Synthetic D.** XRD with Thompson sampling reached the archived optimum in all 32 trajectories, compared with 28/32 for its recipe baseline and 31/32 for each structural control. Its terminal mean gain against recipe was 0.0397 of target range [0.0000, 0.1090], and the paired intervals against the structural controls also included zero. With EI, the mean gain against recipe was 0.0348 [−0.0074, 0.1028]. The paired interaction interval [−0.0476, 0.0998] included zero. This result supports descriptive follow-up only.

## What changed when structure was used

| Same-history result | Cr–Mn–O EI | Cr–Mn–O Thompson | Ba–Cu–S EI | Ba–Cu–S Thompson |
| --- | ---: | ---: | ---: | ---: |
| Starts passing the rotation adequacy rule | 24/24 | 24/24 | 24/24 | 24/24 |
| Choices changed by rotating acquired XRD | 221/672 | 63/672 | 181/672 | 57/672 |
| Choices changed by zeroing predicted score means | 185/672 | 94/672 | 153/672 | 77/672 |

The spectral covariance model changes choices much more often under EI than the upper-tail policy tested in Experiment 126. The measured campaigns still give no reliable evidence that those changes improved optimization, and the adjusted intervals do not support an advantage for either acquisition's use of XRD. A change in the expected spectral similarity can indicate where the property should be modeled differently, but only if the physical factors separating those spectra matter for the target at the relevant recipes. This experiment establishes sensitivity to the learned spectral geometry. It did not measure which latent spectral factors generated the measured property or establish a general data condition.

All 12 Locust tasks finished successfully under job 192717. The report includes the registered endpoints, adjusted contrasts, regret curves and an archive of the launch code and raw replay results.
