# Experiment 76: Does acquired XRD help optimize coercivity on the Sm–Fe–V wafer?

- Experiment number: **76**
- Experiment key: `study:p5-smfev-xrd`
- Status: `science_complete`
- [Original report](../studies/p5-smfev-xrd/FINDINGS.md)
- Original report SHA-256: `040cecbc6d3d0b3d7990b652ffecbee22a8291e6e6d38d74e273201550d182ff`

Experiment 76 ran 160 full-budget replays on 221 matched sites of one Sm–Fe–V wafer. At 20 measurements, raw and peak XRD changed mean regret relative to composition EI by -36.894 and -36.132 kA/m. Their differences from their own locally shuffled controls were +0.633 and +0.484 kA/m.

Each policy began from the same six sites within each of 32 starts and selected fourteen further sites. Only the public composition and previously measured observations guided choices. The replays use archived measurements. The property is the published external coercivity from pulsed polar MOKE. Site identities use the archive’s nominal coordinate registration, with the measurement-state and alignment limits documented at intake.

Both XRD pipelines use one learned component, and the shuffled arms draw the same fixed local donor assignment before transforming a scan. The raw scan intensities and measured angle grid are preserved. Peak smoothing and separation operate in recorded channels, and the bins are defined in actual degrees of 2θ. [Prespecified design](../studies/p5-smfev-xrd/DESIGN.md) · [Source QA](../studies/p5-smfev-xrd/source_only_QA.json) · [Independent audit](../studies/p5-smfev-xrd/independent_audit.json) · [Final review](../studies/p5-smfev-xrd/POST_RUN_REVIEW.md)

![Full optimization results and predictive diagnostics](../studies/p5-smfev-xrd/e76_results.png)

## Full-budget outcomes

| Policy | Mean final regret (kA/m) | Best recorded coercivity reached | Adaptive fits with nonzero XRD loading |
|---|---:|---:|---:|
| Composition EI | 42.792 | 20/32 | 0/448 |
| Raw XRD | 5.899 | 25/32 | 365/448 |
| Peak XRD | 6.661 | 24/32 | 318/448 |
| Raw XRD shuffled | 5.265 | 25/32 | 371/448 |
| Peak XRD shuffled | 6.177 | 24/32 | 341/448 |

The starting six sites already included a recorded optimum in 0/32 starts. Remaining composition regret bounds how much improvement any policy could achieve on each completed replay. This bound uses the known best property in the admitted archive.

| Comparison | Mean regret difference (kA/m) | Better / tied / worse starts | Changed paths |
|---|---:|---:|---:|
| Raw minus composition | -36.894 | 5 / 27 / 0 | 29/32 |
| Peak minus composition | -36.132 | 4 / 28 / 0 | 23/32 |
| Raw minus shuffled raw | +0.633 | 1 / 30 / 1 | 28/32 |
| Peak minus shuffled peak | +0.484 | 1 / 30 / 1 | 25/32 |
| Peak minus raw | +0.762 | 1 / 29 / 2 | 25/32 |

A negative difference favors the first policy. The starts overlap within one physical wafer. The comparisons describe this wafer, endpoint, fixed representations and budget. The peak-minus-shuffle contrast minus the raw-minus-shuffle contrast was -0.150 kA/m.

## Could XRD improve prediction from acquired sites?

The initial-six nested cross-validation omitted the held-out property and XRD from every fit. The later prequential diagnostic used the identical prior paid history for all three predictors and predicted the impending property at the composition policy’s committed choice. The candidate’s XRD was unavailable, and the forecasts entered no policy. Positive log-density gains favor XRD.

| Diagnostic window | Raw gain (nats) | Peak gain (nats) | Raw positive starts | Peak positive starts |
|---|---:|---:|---:|---:|
| Initial nested CV | -17.0344 | -16.3248 | 13/32 | 11/32 |
| Queries 7–12 | -1.8983 | -2.4028 | 26/32 | 25/32 |
| Queries 13–20 | +0.0113 | +0.0081 | 25/32 | 21/32 |
| Queries 7–20 | -0.8071 | -1.0251 | 26/32 | 25/32 |

Later predictive scores reflect both an increase in the measured sample count and changes in the sites the composition policy chose to visit. Predictive scores describe model learning. Full-budget terminal regret measures optimization efficacy.

## Final regret by matched start

| Start | Composition | Raw | Peak | Raw shuffled | Peak shuffled |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 2 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 3 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 4 | 29.176 | 29.176 | 29.176 | 29.176 | 29.176 |
| 5 | 29.176 | 29.176 | 29.176 | 0.000 | 0.000 |
| 6 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 7 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 8 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 9 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 10 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 11 | 1084.157 | 0.000 | 0.000 | 0.000 | 0.000 |
| 12 | 8.913 | 0.000 | 8.913 | 8.913 | 8.913 |
| 13 | 29.176 | 0.000 | 0.000 | 0.000 | 0.000 |
| 14 | 29.176 | 29.176 | 29.176 | 29.176 | 29.176 |
| 15 | 13.702 | 13.702 | 0.000 | 13.702 | 13.702 |
| 16 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 17 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 18 | 29.176 | 0.000 | 0.000 | 0.000 | 0.000 |
| 19 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 20 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 21 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 22 | 29.176 | 29.176 | 29.176 | 29.176 | 29.176 |
| 23 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 24 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 25 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 26 | 29.176 | 29.176 | 29.176 | 29.176 | 29.176 |
| 27 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 28 | 29.176 | 29.176 | 29.176 | 29.176 | 29.176 |
| 29 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 30 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 31 | 29.176 | 0.000 | 29.176 | 0.000 | 29.176 |
| 32 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |

Regrets in the table are in kA/m. [NOMAD dataset](https://doi.org/10.17172/nomad.8wfe-0shj) · [Published experimental methods](https://doi.org/10.1002/adem.70884)
