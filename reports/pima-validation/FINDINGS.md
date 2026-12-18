# Validation of the archived P5 PIMA encoder

The property-free, single-component PIMA encoder from Experiment 125 passed implementation checks and retained out-of-sample diffraction information. On 167 measured GPSS recipes at 400 °C, its frozen composition-only embedding did not improve the optimization campaign. It increased early and terminal regret relative to the matched composition-and-property optimizer.

## Implementation and representation

The audit loaded the unmodified Experiment 125 encoder and acquisition code. The Gaussian product-of-experts mean and covariance agreed with independent precision-matrix calculations. The sampled prior KL and the teacher-to-student KL agreed with PyTorch distribution calculations. The archived preflight passed, including invariance to reordering the starting pairs or changing unacquired spectra and properties.

Five held-out batch splits with three 12-pair fits each gave the following mean errors. All values are lower-is-better. Reconstruction RMSE is in normalized spectral coordinates. Phase fractions are on a zero-to-one scale and use the authors’ refinements from the same scans as reference labels.

| Representation | XRD RMSE | Spinel fraction MAE | LiCl fraction MAE |
|---|---:|---:|---:|
| Training means | 0.00445 | 0.146 | 0.053 |
| Paired PIMA, own scan supplied | 0.00266 | 0.140 | 0.053 |
| Distilled PIMA, composition only | 0.00420 | 0.141 | 0.050 |
| Two-component PCA, own scan supplied | 0.00240 | 0.143 | 0.052 |

With the full training side of each fold, paired PIMA reached 0.00183 spectral RMSE versus 0.00199 for paired PCA. Those fits used more than the campaign’s 12 starting pairs. In a supplementary 12-pair sensitivity, rotating the training XRD increased composition-only PIMA’s spectral RMSE from 0.00420 to 0.00508. Correct pairing therefore contributed to transfer, although the intact student improved by only 5% over the training-mean forecast. The phase probes showed small and inconsistent improvements over training-mean phase fractions.

## Optimization

Each policy replayed the same 24 twelve-assay starts, with 28 additional adaptive choices per start. PIMA used only the 12 starting scans to fit its frozen composition-only embedding. Regret is the gap to the archive’s optimum log10 conductivity. The independent result check reproduced the regret from all 96 paths using the pinned public assay table.

| Policy | Mean regret at assays 13–20 | Mean regret at assay 40 |
|---|---:|---:|
| Composition and observed conductivity | 0.195 | 0.000 |
| PCA spectral embedding predicted from composition | 0.431 | 0.186 |
| Intact PIMA | 0.431 | 0.142 |
| Rotated-pair PIMA | 0.446 | 0.158 |

PIMA’s excess regret over composition was 0.237 [0.103, 0.381] early and 0.142 [0.046, 0.257] at assay 40. The composition baseline found the archive optimum in all 24 starts by assay 40. Its nonzero early regret left room for improvement during assays 13–20. Intervals are paired-start bootstrap intervals with Bonferroni adjustment for six contrasts. Rotating the training pairing changed 663 of 672 next choices on intact-PIMA histories. The estimated terminal gain from correct pairing was only 0.015 [−0.139, 0.170]. These observations apply to this finite archive and starting policy.

## Scope and verification

These results support correct operation of the fusion and distillation calculations in the archived single-component adaptation. That model used learned decoders, and the audit did not reproduce the original paper’s mixture-of-experts model. Held-out scan reconstruction establishes spectral compression. The rotation sensitivity also establishes a contribution from correct pairing to composition-only spectral prediction. The phase refinements do not establish reliable recovery of physical regimes at the campaign’s starting budget. The campaign result applies to the frozen student embedding and this acquisition rule.

The [protocol](PROTOCOL.md) specifies the fixed-temperature bank, eight-channel aggregation, 12-pair comparisons and campaign endpoints. Reproduction uses [validate.py](validate.py), [check_formulas.py](check_formulas.py), [pairing_sensitivity.py](pairing_sensitivity.py), and [check_results.py](check_results.py). The [representation scores](representation_results.json), [pairing sensitivity](pairing_sensitivity_results.json), and [campaign paths and summary](results.json) preserve individual results. The assay index is pinned to the [GPSS public release](https://github.com/CederGroupHub/alab_gpss_public/blob/1be61e7751553d6725d9bd1825dabf7ced186101/data/dataset.json). The underlying method and optimization wrapper are from [P5 Experiment 125](https://github.com/jonmui28/P5/blob/main/experiments/0125-p5-frozen-property-free-pima.md). The [original PIMA paper](https://arxiv.org/html/2202.03242#S2) describes the fusion, mixture, and distillation formulations.

The GPSS audit is a retrospective case study on previously published measured data. Keep it separate from the formal calculated-source benchmark and its 42 comparisons. This closes the use of this frozen, property-free latent as a replacement for composition coordinates on the available evidence. [Reproduction instructions](REPRODUCE.md)
