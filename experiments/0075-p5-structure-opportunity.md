# Experiment 75: When does acquired structural information help at a fixed measurement budget?

- Experiment number: **75**
- Experiment key: `study:p5-structure-opportunity`
- Status: `science_complete`
- [Original report](../studies/p5-structure-opportunity/FINDINGS.md)
- Original report SHA-256: `7464122ea3b3f7db3c2b848b359186fab633fae2121bbca278d2a9f8738c78db`

Experiment 75 completed 3,072 synthetic optimization episodes across 512 paired libraries. At twenty measurements, the informative source changed mean regret by -0.0498 with a flat public mean and +0.0006 with a concentrated public mean. The difference between effects was -0.0504 in synthetic property units. The registered joint claim was not established.

Each library compared composition-only expected improvement with informative and independent structural readouts under two public means. Both mean regimes used the same residual field, source covariance, candidate geometry and six starting materials. The concentrated prior assigned a +4 mean shift to 24 nearby candidates. All 351 candidates remained eligible before they were measured.

The informative scalar readout revealed the target’s long-range residual component with noise. The independent readout obeyed the same marginal law and its model used zero cross-covariance. Every source arrived after selection. All scalar covariance parameters were known to the respective models. [Prespecified design](../studies/p5-structure-opportunity/DESIGN.md) · [Independent audit](../studies/p5-structure-opportunity/independent_audit.json) · [Independent review](../studies/p5-structure-opportunity/POST_RUN_REVIEW.md)

![Full regret curves and the registered paired comparisons](../studies/p5-structure-opportunity/e75_results.png)

## Registered terminal comparisons

| Contrast | Mean | Approximate simultaneous interval | Required upper bound | Classification |
|---|---:|---:|---:|---|
| Flat mean effect | -0.0498 | [-0.0864, -0.0134] | < -0.05 | Unresolved |
| Flat minus concentrated effect | -0.0504 | [-0.0877, -0.0139] | < 0.00 | Supported |

Lower differences favor the informative source. The two intervals use paired resampling of independent libraries. The flat effect compares informative source with composition EI. The interaction subtracts the corresponding effect under the concentrated mean.

## Outcomes in each regime

| Public mean | Policy | Mean final regret | Recorded optimum reached | Mean measurements inside cap |
|---|---|---:|---:|---:|
| Flat public mean | Composition EI | 0.2676 | 222/512 | 0.29 |
| Flat public mean | Informative source EI | 0.2177 | 244/512 | 0.38 |
| Flat public mean | Independent source EI | 0.2676 | 222/512 | 0.29 |
| Concentrated public mean | Composition EI | 0.0108 | 480/512 | 13.97 |
| Concentrated public mean | Informative source EI | 0.0114 | 478/512 | 13.98 |
| Concentrated public mean | Independent source EI | 0.0108 | 480/512 | 13.97 |

The independent-source and composition policies selected the same complete paths under both public means.

| Public mean | Baseline regret > 0.05 | Initial optimum | Optimum inside cap | Informative vs. composition better / tied / worse | Changed paths |
|---|---:|---:|---:|---:|---:|
| Flat public mean | 270/512 | 22/512 | 24/512 | 129 / 288 / 95 | 512/512 |
| Concentrated public mean | 25/512 | 0/512 | 511/512 | 12 / 485 / 15 | 503/512 |

## What the structural readout resolved

These reductions compare uncertainty about the difference between two unmeasured candidates after the six matched initial observations. They are identical under the two public means because the covariance and history locations match. They describe ranking information under the registered model.

| Eligible pair locations | Pairs | Mean relative reduction in variance of property difference |
|---|---:|---:|
| All | 59,340 | 7.46% |
| Both inside cap | 276 | 1.63% |
| One inside cap | 7,704 | 6.04% |
| Both outside cap | 51,360 | 7.70% |

The concentration intervention changes the known mean and the objective landscape. It tests whether the value of the same source depends on where the promising candidates are. In this study the model already knew the signal law and received a scalar readout. Transfer to measured spectra or to models that have to learn that law remains open.
