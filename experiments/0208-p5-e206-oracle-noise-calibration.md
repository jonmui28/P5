# Experiment 208: Does calibrating GP noise after an oracle XRD correction improve composition optimization?

- Experiment number: **208**
- Experiment key: `study:p5-e206-oracle-noise-calibration`
- Status: `science_complete`
- [Original report](../studies/p5-e206-oracle-noise-calibration/FINDINGS.md)
- Original report SHA-256: `1ed58f431a847e45af91ac25e24a7f2d0c6047d7f93f5546adb21553373a6ca7`


Experiment 208 reran the E206 oracle noise calibration across 32 matched Synthetic D panels. The calibrated oracle met the registered joint practical criterion in zero of eight coupled setting–endpoint comparisons. Adjusted intervals excluded a practical combined gain in one of eight. The largest combined point gain was +0.03144 with an adjusted 95% interval of −0.15049 to +0.19102 of the target range, at count 40 with gross noise SD 0.18 and coupling 0.85.

In that setting, reducing the GP noise lowered oracle terminal regret from 0.1793 to 0.0755. Reducing the GP noise on the raw property observations also lowered regret, from 0.1069 to 0.0839. At the same reduced GP noise, the XRD correction therefore added a point gain of 0.00842 with an adjusted 95% interval of −0.23645 to +0.14022. The large improvement within the oracle arm leaves the advantage attributable to XRD unresolved.

This experiment gives no positive basis for pursuing a learned XRD correction under the same simulator and acquisition. Comparisons with intervals that include a worthwhile gain remain unresolved.

## Test

E206 used the gross observation noise for every policy, including its oracle correction. In E208 the correction and the GP's assumed noise SD are varied separately. The exact E206 correction leaves residual SD equal to gross SD times the square root of one minus squared coupling. The raw/reduced arm keeps the original observations but supplies that lower noise to the GP. This isolates the effect of increased confidence without revealing structural information. The oracle correction is restricted to acquired recipes and uses simulator knowledge.

The 32 starts are matched within eight reused Synthetic D libraries. All arms retain the composition kernel, acquired-property-based latent EI incumbent, original target maps and 40-recipe cap. The metric is regret of the best latent expected property among acquired recipes, relative to the archive optimum and normalized by its target range. [Registered design](../studies/p5-e206-oracle-noise-calibration/DESIGN.md)

![Mean regret for the four factorial cells on the four coupled settings](../studies/p5-e206-oracle-noise-calibration/regret_curves.png)

The common starting sets are unordered, so the curves begin at 12. Shading marks evaluations 13–20.

## Regret and noise assumptions

Cells show mean regret over counts 13–20 / mean regret at 40. Lower is better.

| Gross noise SD | Coupling | Calibrated SD | Raw / original | Raw / reduced | Oracle / original | Oracle / reduced |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.06 | 0.00 | 0.0600 | 0.3426 / 0.0514 | 0.3426 / 0.0514 | 0.3426 / 0.0514 | 0.3426 / 0.0514 |
| 0.06 | 0.50 | 0.0520 | 0.3426 / 0.0514 | 0.3534 / 0.0208 | 0.3594 / 0.0259 | 0.3593 / 0.0313 |
| 0.06 | 0.85 | 0.0316 | 0.3426 / 0.0514 | 0.3435 / 0.0304 | 0.3678 / 0.0346 | 0.3545 / 0.0284 |
| 0.18 | 0.00 | 0.1800 | 0.3870 / 0.1069 | 0.3870 / 0.1069 | 0.3870 / 0.1069 | 0.3870 / 0.1069 |
| 0.18 | 0.50 | 0.1559 | 0.3870 / 0.1069 | 0.3867 / 0.1319 | 0.3952 / 0.1607 | 0.4000 / 0.1234 |
| 0.18 | 0.85 | 0.0948 | 0.3870 / 0.1069 | 0.3647 / 0.0839 | 0.3907 / 0.1793 | 0.3842 / 0.0755 |

## Paired contrasts

Positive values favor the tested change. Whole-library bootstrap intervals are simultaneous at 95% across 32 comparisons, retaining all four starts per library. Calibration after correction had a positive adjusted lower bound in 0 of eight settings by endpoint. A positive correction-specific calibration interaction accompanied that gain in 0 comparisons.

### Noise SD 0.06, coupling 0.50

| Count | Contrast | Gain [adjusted 95% interval] |
| --- | --- | ---: |
| 13–20 | Combined oracle gain | -0.01666 [-0.06269, +0.01842] |
| 13–20 | Correction gain at reduced noise | -0.00595 [-0.04727, +0.03376] |
| 13–20 | Calibration gain after correction | +0.00014 [-0.02036, +0.02026] |
| 13–20 | Correction-by-noise interaction | +0.01085 [-0.02671, +0.06346] |
| 40 | Combined oracle gain | +0.02011 [-0.02236, +0.11168] |
| 40 | Correction gain at reduced noise | -0.01053 [-0.06480, +0.02020] |
| 40 | Calibration gain after correction | -0.00537 [-0.02502, +0.00544] |
| 40 | Correction-by-noise interaction | -0.03602 [-0.12413, +0.00000] |

### Noise SD 0.06, coupling 0.85

| Count | Contrast | Gain [adjusted 95% interval] |
| --- | --- | ---: |
| 13–20 | Combined oracle gain | -0.01190 [-0.12686, +0.07713] |
| 13–20 | Correction gain at reduced noise | -0.01105 [-0.11901, +0.07807] |
| 13–20 | Calibration gain after correction | +0.01327 [-0.03070, +0.04466] |
| 13–20 | Correction-by-noise interaction | +0.01412 [-0.03028, +0.04575] |
| 40 | Combined oracle gain | +0.02306 [-0.01628, +0.11372] |
| 40 | Correction gain at reduced noise | +0.00207 [-0.01628, +0.02663] |
| 40 | Calibration gain after correction | +0.00621 [+0.00000, +0.02963] |
| 40 | Correction-by-noise interaction | -0.01478 [-0.10872, +0.03620] |

### Noise SD 0.18, coupling 0.50

| Count | Contrast | Gain [adjusted 95% interval] |
| --- | --- | ---: |
| 13–20 | Combined oracle gain | -0.01297 [-0.06407, +0.03923] |
| 13–20 | Correction gain at reduced noise | -0.01335 [-0.06872, +0.03661] |
| 13–20 | Calibration gain after correction | -0.00484 [-0.04260, +0.02710] |
| 13–20 | Correction-by-noise interaction | -0.00521 [-0.04630, +0.02908] |
| 40 | Combined oracle gain | -0.01650 [-0.08596, +0.03297] |
| 40 | Correction gain at reduced noise | +0.00853 [-0.07221, +0.06136] |
| 40 | Calibration gain after correction | +0.03736 [-0.02903, +0.11018] |
| 40 | Correction-by-noise interaction | +0.06238 [-0.01979, +0.12694] |

### Noise SD 0.18, coupling 0.85

| Count | Contrast | Gain [adjusted 95% interval] |
| --- | --- | ---: |
| 13–20 | Combined oracle gain | +0.00287 [-0.08220, +0.09495] |
| 13–20 | Correction gain at reduced noise | -0.01944 [-0.09032, +0.04882] |
| 13–20 | Calibration gain after correction | +0.00657 [-0.02637, +0.04916] |
| 13–20 | Correction-by-noise interaction | -0.01574 [-0.03514, +0.01652] |
| 40 | Combined oracle gain | +0.03144 [-0.15049, +0.19102] |
| 40 | Correction gain at reduced noise | +0.00842 [-0.23645, +0.14022] |
| 40 | Calibration gain after correction | +0.10381 [+0.00000, +0.24458] |
| 40 | Correction-by-noise interaction | +0.08080 [-0.02134, +0.19846] |

## Verification and scope

An independent reconstruction verified all 768 paths and 21,504 adaptive decisions. The 384 original-noise paths matched their archived E206 trajectories exactly. At zero coupling all four arms took identical paths across all 64 matched noise–panel instances. This analysis addresses one calibration assumption on eight reused synthetic landscapes. No new experimental material or learned correction was tested.

[Numerical results](../studies/p5-e206-oracle-noise-calibration/summary.json) · [Paired effects CSV](../studies/p5-e206-oracle-noise-calibration/contrasts.csv) · [Audit](../studies/p5-e206-oracle-noise-calibration/audit.json) · [Registration](../studies/p5-e206-oracle-noise-calibration/registration.json) · [E206 parent experiment](0206-p5-xrd-control-variate.md)
