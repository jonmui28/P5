# Experiment 206: Can acquired XRD reduce specimen-level property noise during composition optimization?

- Experiment number: **206**
- Experiment key: `study:p5-xrd-control-variate`
- Status: `science_complete`
- [Original report](../studies/p5-xrd-control-variate/FINDINGS.md)
- Original report SHA-256: `c4757943c7b6f7e5c061f8ac6dcfd5f8f8a47a596fc1c930ddb75e4e40dc5794`


The learned correction met the joint criterion in **0 of 8** coupled condition–endpoint comparisons. The criterion required a point gain of at least 0.02 of the target range over composition EI, positive adjusted lower bounds against composition EI and shuffled correction, and demonstrated pairing disruption on the same paid histories.

The higher-noise, strongest-coupling case shows the difference between reducing observation error and improving search. On the common 12-recipe starts, the learned correction lowered property error RMS from 0.18094 to 0.16634 in raw target units. By evaluation 40 it had 0.02292 more mean true regret than noise-aware composition EI on the range-normalized scale, with a paired gain interval of −0.08433 to +0.02243. The oracle reduced property error further, while its terminal regret varied across the six settings.

E206 reused eight Synthetic D latent target landscapes and four matched 12-recipe starts per library. Each path stopped at 40 distinct recipes. Simulated specimen fluctuations affected the observed target and a log ratio of two XRD bands. The noisy target tape stayed fixed across coupling conditions at each noise level. The practical policy estimated its correction from paid observations. The oracle is a mechanism diagnostic with access to the true paid perturbations and correction coefficient.

The sealed replay ran on a local CPU after both Locust connections reset before login. Independent reconstruction verified all 768 paths and 21,504 adaptive decisions. These results describe the fixed synthetic libraries and the registered policy. [Local execution receipt](../studies/p5-xrd-control-variate/execution206.json) · [Exact design](../studies/p5-xrd-control-variate/CONTROL_VARIATE_DESIGN.md) · [Factory analyst record](../studies/p5-xrd-control-variate/post-run-analysis.json)

## Campaign performance

Regret is the archive maximum minus the best latent property at a selected recipe, scaled by the library's target range. Each method cell gives regret over 13–20 / regret at 40 (exact optimum hits by 40). Lower is better.

| Property noise SD | Coupling ρ | Composition EI | Learned XRD correction | Shuffled correction | Oracle diagnostic |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0.06 | 0 | 0.3426 / 0.0514 (28/32) | 0.3407 / 0.0454 (28/32) | 0.3511 / 0.0281 (29/32) | 0.3426 / 0.0514 (28/32) |
| 0.06 | 0.5 | 0.3426 / 0.0514 (28/32) | 0.3455 / 0.0528 (28/32) | 0.3435 / 0.0518 (28/32) | 0.3594 / 0.0259 (30/32) |
| 0.06 | 0.85 | 0.3426 / 0.0514 (28/32) | 0.3508 / 0.0414 (28/32) | 0.3506 / 0.0374 (28/32) | 0.3678 / 0.0346 (29/32) |
| 0.18 | 0 | 0.3870 / 0.1069 (22/32) | 0.4069 / 0.1593 (19/32) | 0.3924 / 0.1180 (21/32) | 0.3870 / 0.1069 (22/32) |
| 0.18 | 0.5 | 0.3870 / 0.1069 (22/32) | 0.3948 / 0.1356 (20/32) | 0.4195 / 0.1723 (19/32) | 0.3952 / 0.1607 (18/32) |
| 0.18 | 0.85 | 0.3870 / 0.1069 (22/32) | 0.3953 / 0.1298 (20/32) | 0.4065 / 0.1370 (20/32) | 0.3907 / 0.1793 (20/32) |

![Mean latent regret for each policy across six registered noise and coupling settings](../studies/p5-xrd-control-variate/regret_curves.png)

## Paired effects

Positive gains favor the learned XRD correction. Intervals cover the 24 registered contrasts using Bonferroni-adjusted percentiles of 30,000 paired whole-library bootstrap draws. These intervals characterize variation across the eight reused synthetic libraries. The oracle is descriptive.

| Noise SD | ρ | Endpoint | Comparator or interaction | Paired gain | Adjusted 95% interval |
| ---: | ---: | --- | --- | ---: | --- |
| 0.06 | 0 | Mean at 13–20 | Noise-aware composition EI | +0.00194 | [-0.00481, +0.00885] |
| 0.06 | 0 | At 40 | Noise-aware composition EI | +0.00597 | [-0.02001, +0.03514] |
| 0.06 | 0.5 | Mean at 13–20 | Noise-aware composition EI | -0.00285 | [-0.02218, +0.01474] |
| 0.06 | 0.5 | Mean at 13–20 | Shuffled correction | -0.00204 | [-0.02606, +0.02360] |
| 0.06 | 0.5 | At 40 | Noise-aware composition EI | -0.00136 | [-0.00680, +0.00000] |
| 0.06 | 0.5 | At 40 | Shuffled correction | -0.00092 | [-0.02026, +0.02063] |
| 0.06 | 0.85 | Mean at 13–20 | Noise-aware composition EI | -0.00815 | [-0.01873, -0.00013] |
| 0.06 | 0.85 | Mean at 13–20 | Shuffled correction | -0.00018 | [-0.01626, +0.01547] |
| 0.06 | 0.85 | Mean at 13–20 | Composition gain at ρ=0.85 minus gain at ρ=0 | -0.01009 | [-0.02328, +0.00264] |
| 0.06 | 0.85 | At 40 | Noise-aware composition EI | +0.01001 | [-0.00544, +0.05548] |
| 0.06 | 0.85 | At 40 | Shuffled correction | -0.00402 | [-0.02026, +0.00691] |
| 0.06 | 0.85 | At 40 | Composition gain at ρ=0.85 minus gain at ρ=0 | +0.00403 | [-0.01890, +0.02934] |
| 0.18 | 0 | Mean at 13–20 | Noise-aware composition EI | -0.01988 | [-0.06212, +0.00811] |
| 0.18 | 0 | At 40 | Noise-aware composition EI | -0.05237 | [-0.11276, +0.00000] |
| 0.18 | 0.5 | Mean at 13–20 | Noise-aware composition EI | -0.00773 | [-0.01950, +0.00382] |
| 0.18 | 0.5 | Mean at 13–20 | Shuffled correction | +0.02470 | [-0.00976, +0.06101] |
| 0.18 | 0.5 | At 40 | Noise-aware composition EI | -0.02870 | [-0.08710, +0.00000] |
| 0.18 | 0.5 | At 40 | Shuffled correction | +0.03674 | [-0.00282, +0.14619] |
| 0.18 | 0.85 | Mean at 13–20 | Noise-aware composition EI | -0.00827 | [-0.02249, +0.00893] |
| 0.18 | 0.85 | Mean at 13–20 | Shuffled correction | +0.01118 | [-0.01949, +0.03928] |
| 0.18 | 0.85 | Mean at 13–20 | Composition gain at ρ=0.85 minus gain at ρ=0 | +0.01160 | [-0.01197, +0.04732] |
| 0.18 | 0.85 | At 40 | Noise-aware composition EI | -0.02292 | [-0.08433, +0.02243] |
| 0.18 | 0.85 | At 40 | Shuffled correction | +0.00718 | [-0.08182, +0.08788] |
| 0.18 | 0.85 | At 40 | Composition gain at ρ=0.85 minus gain at ρ=0 | +0.02945 | [-0.00878, +0.08224] |

## Pairing control on identical paid histories

The audit reran the local donor assignment on the exact recipes already paid for by the learned arm. A prefix qualified when at least one-third of fitted residuals moved by at least 0.15 paid residual standard deviations and the estimated residual–true error correlation fell by at least 0.10 after shuffling. Activity required at least 24 of 32 starts to qualify on two early prefixes or five through the full window. Correlations using the true assay error are evaluator-only diagnostics.

| Noise SD | ρ | Prefix window | Qualifying prefixes | Passing starts | True z / error correlation | Fitted residual / error correlation, intact → shuffled |
| ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 0.06 | 0 | 12–19 paid | 108/256 | 21/32 | +0.026 | +0.029 → +0.008 |
| 0.06 | 0 | 12–39 paid | 335/896 | 21/32 | +0.020 | +0.025 → +0.027 |
| 0.06 | 0.5 | 12–19 paid | 225/256 | 32/32 | +0.524 | +0.401 → -0.148 |
| 0.06 | 0.5 | 12–39 paid | 813/896 | 32/32 | +0.518 | +0.422 → -0.099 |
| 0.06 | 0.85 | 12–19 paid | 251/256 | 32/32 | +0.862 | +0.621 → -0.219 |
| 0.06 | 0.85 | 12–39 paid | 887/896 | 32/32 | +0.858 | +0.679 → -0.169 |
| 0.18 | 0 | 12–19 paid | 89/256 | 16/32 | +0.005 | +0.012 → +0.002 |
| 0.18 | 0 | 12–39 paid | 381/896 | 26/32 | +0.009 | +0.022 → -0.022 |
| 0.18 | 0.5 | 12–19 paid | 222/256 | 32/32 | +0.524 | +0.401 → -0.148 |
| 0.18 | 0.5 | 12–39 paid | 836/896 | 32/32 | +0.513 | +0.430 → -0.126 |
| 0.18 | 0.85 | 12–19 paid | 253/256 | 32/32 | +0.863 | +0.636 → -0.265 |
| 0.18 | 0.85 | 12–39 paid | 893/896 | 32/32 | +0.857 | +0.691 → -0.227 |

## Observation correction and recommendation diagnostics

The following RMS errors compare adjusted training observations with hidden latent values on the common 12-site starts. The learned coefficient was estimated on these same starts. The numerical results also report XRD residual RMSE at the starts and count 40 and the latent regret of the final paid recipe the model would recommend.

| Noise SD | ρ | Realized innovation correlation | Unadjusted RMS | Learned correction RMS | Shuffled RMS | Oracle RMS | Learned XRD residual RMSE |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.06 | 0 | -0.0179 | 0.06031 | 0.06020 | 0.05989 | 0.06031 | 0.15923 |
| 0.06 | 0.5 | +0.4908 | 0.06031 | 0.06010 | 0.05993 | 0.05093 | 0.16386 |
| 0.06 | 0.85 | +0.8492 | 0.06031 | 0.05876 | 0.05971 | 0.02964 | 0.17147 |
| 0.18 | 0 | -0.0179 | 0.18094 | 0.17794 | 0.17738 | 0.18094 | 0.15923 |
| 0.18 | 0.5 | +0.4908 | 0.18094 | 0.17479 | 0.17730 | 0.15280 | 0.16386 |
| 0.18 | 0.85 | +0.8492 | 0.18094 | 0.16634 | 0.17604 | 0.08893 | 0.17147 |

[Numerical results](../studies/p5-xrd-control-variate/summary.json) · [Regret curves](../studies/p5-xrd-control-variate/regret_curves.csv) · [Decision audit](../studies/p5-xrd-control-variate/audit206.json) · [Outcome audit](../studies/p5-xrd-control-variate/independent_audit.json) · [Source receipt](../studies/p5-xrd-control-variate/source206.json) · [Registration](../studies/p5-xrd-control-variate/registration206.json)
