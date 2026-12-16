# Experiment 122 measured mechanism diagnostic

The study reused the public W–Re–Os archive, which pairs XRD phase categories with same-patch Vickers hardness at 496 nominal compositions. The named interface is HCP to HCP+BCT. Its test domain contains 311 HCP and 93 HCP+BCT patches prepared under the same published deposition settings. The diagnostic concerns residual predictive dependence after accounting for phase-associated average hardness and residual scale. [Source study](https://doi.org/10.1038/s41467-025-67301-7) · [Experiment 116 provenance](https://github.com/jonmui28/P5/blob/606e3d3b7708c1b9f9b07b57d33f2516180e81cd/studies/p5-wreos-phase-label/QUALIFICATION.md)

The fixed design held out six disjoint composition strips with a one-hop training buffer. It matched 43 of the 48 one-hop crossings with nearby within-phase edges in both phases using the same exchange direction. In each training fold the two GPs shared the composition trend, phase offset, phase residual scales and selected covariance hyperparameters. The compared covariance multipliers across the interface were 1.0 and 0.25.

| Diagnostic | Result |
|---|---:|
| Cross-minus-within standardized residual semivariance | +2.825, positive in 5/6 strips |
| Held-out hardness-contrast MAE, shared covariance | 319.27 HV |
| Held-out hardness-contrast MAE, attenuated covariance | 177.52 HV |
| Relative contrast MAE reduction | 44.4%, improvement in 6/6 strips |
| Minimum contrast MAE reduction after omitting one strip | 123.36 HV |
| Improvement in Gaussian contrast log score | +2.506 nats per edge |

All four registered checks passed. Attenuating residual covariance across the measured phase boundary improved prediction under the registered shared mean and variance treatment. The design has one deposited library and spatial holdouts. It supplies evidence of a predictive separation within this archive and leaves causal and repeat-lot interpretations open. The mechanism check and the full-campaign regret comparison answer separate questions.
