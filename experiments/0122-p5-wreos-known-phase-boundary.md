# Experiment 122: Measured W–Re–Os phase boundary and known-map hardness optimization

- Experiment number: **122**
- Experiment key: `study:p5-wreos-known-phase-boundary`
- Status: `science_complete`
- [Original report](../studies/p5-wreos-known-phase-boundary/FINDINGS.md)
- Original report SHA-256: `a755cb58a4accb8c8a2a91cb3f7e675cb4041193a0a42378554c8f1a58e55c58`

## Measured boundary diagnostic

The W–Re–Os archive pairs room-temperature Vickers hardness and XRD phase categories at 496 nominal compositions. Experiment 122 tested the HCP to HCP+BCT transition on 404 sites from one fixed-process library. Six disjoint composition strips with one-hop buffers supplied held-out data. Forty-three one-hop crossings were matched with nearby within-phase controls using the same exchange direction. [Source publication](https://doi.org/10.1038/s41467-025-67301-7) · [Archive qualification](https://github.com/jonmui28/P5/blob/606e3d3b7708c1b9f9b07b57d33f2516180e81cd/studies/p5-wreos-phase-label/QUALIFICATION.md)

The diagnostic GPs shared fitted composition and phase means, marginal residual scales and covariance hyperparameters. Changing the cross-phase covariance multiplier from 1.0 to 0.25 reduced held-out hardness-contrast MAE from **319.27 to 177.52 HV**, a **44.4% reduction**. All six strips improved. The lowest improvement after omitting one strip was 123.36 HV. Mean cross-minus-within standardized residual semivariance was +2.825, positive in five strips. Gaussian contrast log score improved by 2.506 nats per edge. All four registered checks passed.

## Conditional full-map replay

The replay used the same 404-site, phase-defined domain. The E116 starts included out-of-domain recipes, so the registration used 12 new geometry-selected sets of 12 counted starts within the 40-assay cap. Each arm received hardness only after selection. The true-map and rotated-map arms used a 50:50 mixture of the stationary GP and the corresponding known binary covariance partition. The E121 flexible property-only model estimated split weights from paid hardness.

| Policy | Mean regret at measurements 13–20 (HV) | Mean regret at 40 (HV) | Found the 1,529 HV maximum by 20 |
|---|---:|---:|---:|
| Stationary composition GP | 19.00 | 0.00 | 12/12 |
| Flexible property-only GP | 33.84 | 0.00 | 12/12 |
| True full phase map | 50.30 | 0.00 | 12/12 |
| Rotated phase map | 34.89 | 0.00 | 12/12 |

The true map increased early regret by **16.46 HV** versus the flexible property-only model, with a simultaneous 95% interval of **[6.06, 28.69] HV**, and by **15.42 HV [3.78, 28.47]** versus the rotated map. Intervals use paired-start bootstrap resampling adjusted across two comparators and two endpoints. Early property-only regret left room for the registered 10 HV benchmark gain. All paths had zero terminal regret. The 10 HV reference is a benchmark convention.

The rotated map passed its perturbation requirements. It changed 122 of 1,127 one-hop edge masks. It had 87 mixed-phase sites versus 93 in the true map and 84 cut edges versus 48 in the true map after the common domain restriction.

## Decision

The boundary improved local hardness-contrast prediction under the registered diagnostic model. Giving the optimizer the exact boundary increased early regret under the registered sequential model. The two tests use one archived library and a retrospectively phase-defined domain. The result closes this phase-boundary weighting branch on W–Re–Os under the registered criteria.
