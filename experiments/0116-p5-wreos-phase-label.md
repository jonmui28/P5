# Experiment 116: Acquired phase labels in W–Re–Os composition optimization

- Experiment number: **116**
- Experiment key: `study:p5-wreos-phase-label`
- Status: `science_complete`
- [Original report](../studies/p5-wreos-phase-label/FINDINGS.md)
- Original report SHA-256: `7c3459f9a24cc8f1900a596797c0f947030b63a986447dcbb94c453556161f4a`


In the 496-patch W–Re–Os hardness replay, phase-assisted Bayesian optimization had **3.17 HV lower mean regret at observation 40** than composition-only optimization. The simultaneous interval was **[−0.50, +9.67] HV** for that gain. Phase-assisted optimization had **59.55 HV higher mean regret over observations 13–20**. The local controls rarely changed enough phase labels to support a mechanism claim.

## Results

| Policy | Mean regret over 13–20 (HV) | Mean regret at 40 (HV) | Exact optimum by 20 | Exact optimum by 40 |
| --- | ---: | ---: | ---: | ---: |
| Composition only | 82.49 | 14.83 | 0/12 | 3/12 |
| Acquired phase labels | 142.04 | 11.67 | 0/12 | 2/12 |
| Phase labels, local map 1 | 141.57 | 13.33 | 1/12 | 2/12 |
| Phase labels, local map 2 | 141.33 | 13.50 | 1/12 | 1/12 |

| Intact phase gain over | Mean gain over 13–20 (HV) | Simultaneous 95% interval | Mean gain at 40 (HV) | Simultaneous 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Composition only | −59.55 | [−198.52, +4.01] | +3.17 | [−0.50, +9.67] |
| Mean of two local maps | −0.59 | [−6.42, +3.33] | +1.75 | [−0.25, +6.83] |

Positive gain means lower regret with intact phase labels. The intervals describe variation across matched starts in this archive. All four contrasts include zero. The mean curves converged late. The early average disadvantage was concentrated in a few starts. Intact phase beat composition on five starts, tied on three, and lost on four, with one early loss of 557.5 HV. At observation 40 it beat composition on two, tied on nine, and lost on one. The terminal point estimate was below 10 HV, the smaller descriptive reference magnitude. Practical importance for a material application remains open. [Vickers hardness test method](https://doi.org/10.1520/E0092-23)

![Mean confirmed regret on matched W–Re–Os starts](../studies/p5-wreos-phase-label/campaign_regret.png)

## What the control showed

Both local maps paired every starting recipe, but initially changed an average of 15.3% of the assigned phase labels. At observation 30 on the same intact histories, the maps paired 94.4% of recipes and changed 10.6% and 12.8% of the labels. They disagreed on donor identities at 129 of 336 common histories and on the resulting phase labels at 36. Both controls met the prespecified perturbation convention on **2 of 12** starts, below the required 9. Thus the pairing contrast is inconclusive. Nearby recipes frequently shared the same coarse phase category, limiting how strongly this chemistry-matched control could perturb the model's inputs.

## Design and scope

The published fixed-process library contains 496 nominal W–Re–Os compositions with matched 25 °C Vickers hardness and five source-derived XRD phase categories. Every arm used the same 12 geometry-selected initial observations within each matched start and 40 observations in all. The phase policy estimated a candidate's uncertain phase from composition and phase labels of paid recipes, then averaged expected improvement across possible phases. The controls swapped already observed labels between one-hop recipes within their own trajectories. This independent archive tests phase-label transfer for a hardness-only objective. It supplies one library and representative diffraction traces. Whole-pattern transfer on a second archive, repeat-lot effects, and a dataset condition for useful structure remain open. [Published study](https://doi.org/10.1038/s41467-025-67301-7) · [Source qualification](../studies/p5-wreos-phase-label/QUALIFICATION.md)

Locust job 192442 completed with exit code 0, and all 12 returned shards passed checksum checks. [Analysis plan](../studies/p5-wreos-phase-label/ANALYSIS_PLAN.md) · [Numerical results](../studies/p5-wreos-phase-label/summary.json) · [Independent review](../studies/p5-wreos-phase-label/POST_RUN_REVIEW.md) · [Independent audit receipt](../studies/p5-wreos-phase-label/independent_audit_receipt.json) · [Evidence archive](../artifacts/p5-experiment-0116-p5-wreos-phase-label.zip)
