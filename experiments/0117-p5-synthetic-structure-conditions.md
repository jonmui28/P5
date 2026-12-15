# Experiment 117: When can acquired structure guide composition optimization? A calibrated synthetic study

- Experiment number: **117**
- Experiment key: `study:p5-synthetic-structure-conditions`
- Status: `science_complete`
- [Original report](../studies/p5-synthetic-structure-conditions/FINDINGS.md)
- Original report SHA-256: `ec8de9770c2fec7a14d6cd778f0e1de7de1ead42d112d4a4013a8b51fec8198c`


The synthetic study created the intended separation between property relevance and how far structural information travels across compositions. In the condition with both factors high, the optimizer had slightly lower early regret and higher terminal regret than composition-only BO. The registered practical gain of 0.05 target standard deviations was **excluded at 40 measurements**, while the early result remained unresolved. A rule based on the first 12 counted samples provided no improvement on the held-out synthetic families.

## Full-campaign results

The composition-only benchmark was identical across conditions. Its mean regret was 0.66673 over measurements 13–20 and 0.06626 at 40. It reached the exact archive maximum on 51 of 64 families by 40.

| Property relevance | Transfer | Mean regret with structure, 13–20 | Mean regret with structure, 40 | Exact optimum at 40 |
| --- | --- | ---: | ---: | ---: |
| Absent | Low | 0.68804 | 0.05161 | 53/64 |
| Absent | High | 0.62163 | 0.09058 | 47/64 |
| High | Low | 0.63918 | 0.05791 | 53/64 |
| High | High | 0.63885 | 0.09847 | 48/64 |

| Registered contrast | Mean gain over 13–20 and simultaneous interval | Mean gain at 40 and simultaneous interval |
| --- | ---: | ---: |
| High relevance and high transfer, intact over composition only | +0.02788 [−0.03395, +0.09062] | −0.03221 [−0.09575, +0.02019] |
| High relevance and high transfer, intact over independent structure | +0.04147 [−0.03002, +0.13095] | −0.02201 [−0.08691, +0.03926] |
| Higher transfer, holding relevance high | +0.00805 [−0.10389, +0.13848] | −0.02125 [−0.12296, +0.07530] |
| Higher relevance, holding transfer high | −0.01722 [−0.09052, +0.05488] | −0.00789 [−0.06895, +0.04039] |

Positive gain favors using intact structure. The last two rows compare intact-over-independent gains between conditions. Intervals have nominal simultaneous 95% coverage across the eight registered contrasts, with resampling at the family level. At 40 the upper bound over composition alone fell below the 0.05 practical threshold. At the earlier endpoint both direct and pairing intervals included zero, with practical gain still within the direct interval. Neither conditional factor contrast established a benefit. Full per-cell results and pointwise comparisons appear in the numerical summary.

![Mean confirmed regret across the four matched conditions](../studies/p5-synthetic-structure-conditions/campaign_regret.png)

## What the first 12 samples could recover

| Property relevance | Transfer | Decoded phase correlation with own property residual | Correlation with neighboring property residual | Mean held-out property contrast gain with own scan | Mean contrast gain with scan hidden |
| --- | --- | ---: | ---: | ---: | ---: |
| Absent | Low | −0.008 | −0.004 | −0.00164 | −0.00020 |
| Absent | High | +0.013 | +0.011 | −0.01269 | −0.00002 |
| High | Low | +0.320 | −0.0003 | +0.01265 | +0.00009 |
| High | High | +0.227 | +0.209 | −0.00198 | −0.00017 |

The residual correlations and the own-scan diagnostic use evaluator information. The property-contrast gains are reductions in held-out mean absolute error in target SD. The binary decoder averaged 80.6% accuracy across the campaign worlds. In the high-relevance, low-transfer condition, the classifier helped discriminate outcomes with the held-out specimens' own scans, and the gain nearly disappeared when those scans were hidden. In the high-transfer case, the simulated signal had a meaningful one-hop correlation with the property residual, yet the early learner showed little phase forecast skill over the training-fold phase frequency. The global same-specimen correlations differ by condition after decoding and averaging over finite spatial fields, even though the high-relevance latent pointwise parameter was fixed at 0.60.

A descriptive geometry check shows why one-hop signal and the initial forecast address different distances. The median distance within a held-out pair was 0.047 in Hellinger composition distance. The median distance from a held-out site to its nearest training composition was 0.326. The diagnostic tested transfer to a new neighborhood from the other five dispersed pairs.

In the 32 held-out families the frozen rule selected structure on 11 high-relevance, high-transfer starts, compared with 14–16 in the other cells. Averaged equally across the four conditions, it gained −0.00359 [−0.02494, +0.01596] early and −0.01553 [−0.03468, −0.00092] at 40 versus always using composition. Against always using structure the corresponding gains were −0.02708 [−0.06938, +0.00759] and +0.00666 [−0.01175, +0.02592]. These are descriptive paired pointwise 95% intervals. The local control did perturb inputs, changing 35.2% of assigned labels on average in the high-relevance, high-transfer condition.

## Design and scope

The 64 independent synthetic families used the 496-site nominal W–Re–Os composition grid, six geometry-selected pairs as 12 shared counted starting samples, and 40 total selections per policy. Each family had an identical objective tape, optimum, and composition geometry across four cells. The generator varied which component of the common property residual correlated with a latent phase. A spatially shared component creates cross-recipe association in the high-transfer condition, and a site-specific component creates own-sample association in the low-transfer condition.

Aggregate statistics from 167 measured GPSS scans at 400 °C anchored the simulated diffraction axis, background, peak and noise scales and the conductivity range. The two representative synthetic signatures and the strength of the structural effects are modeling assumptions. A fixed decoder assigns a binary label from each noisy simulated scan. Policies receive that label after selecting its recipe. The independent condition uses a separate sensor with the same structural marginal law. Each local shuffle permutes only readings acquired on its own path. These are results for this generator and fitted phase-assisted policy. A dataset condition for physical campaigns still requires independent measured evidence.

Locust job 192480 completed with exit code 0 in 97 seconds. All 16 result shards and the evaluator tape passed checksum verification. [Analysis plan](../studies/p5-synthetic-structure-conditions/ANALYSIS_PLAN.md) · [Generator notes](../studies/p5-synthetic-structure-conditions/GENERATOR_NOTES.md) · [Numerical results](../studies/p5-synthetic-structure-conditions/summary.json) · [Independent review](../studies/p5-synthetic-structure-conditions/POST_RUN_REVIEW.md) · [Evidence archive](../artifacts/p5-experiment-0117-p5-synthetic-structure-conditions.zip)
