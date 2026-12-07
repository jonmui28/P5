# Experiment 54: p5-spectral-replication-e54-v1-block

- Experiment number: **54**
- Experiment key: `campaign:p5-spectral-replication-e54-v1-block`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-spectral-replication-ten-v1.md`.

Original record SHA-256: `d4ddb8c7610a49860949189f84472bb29500b765e76448bca48e8fee7477c191`.

## Experiment 54: At the exact six-observation FeCoNi coercivity starting states from E52, does granting actual candidate-parent scores improve the frozen mixed-model EI forecasts and one-step choices relative to forecasting those scores?

State: complete.

Factory analysis (local execution artifact)

- Actual candidate-parent scores improved average coercivity prediction but worsened the frozen mixed model’s one-step choices. Across 32 matched starts, the oracle reduced held-out RMSE by 0.0627 mT on average, with lower RMSE in 24 cases. It changed the selected candidate in 27 cases and increased mean best-observed regret by 0.4261 mT, from 2.7639 to 3.1900 mT. The oracle produced 8 better outcomes, 11 ties and 13 worse outcomes. The median regret difference was zero.
- The comparison reused E52’s exact 32 anchors and six ordered initial observations per case without redrawing starts. Both mixed selectors used the same frozen encoder, fitted components, mixture weights and eligible rows. All 64 composition and mixed-forecast reference choices matched E52 exactly, and all commitment checks passed. Each mixed branch added one property assay and charged 7.07 normalized units in total under a 7.5 cap. The oracle also received 915 additional candidate spectra without charge, so the comparison isolates access to parent scores at a fixed assay horizon and cannot establish cost-effectiveness.
- Predictive uncertainty showed mixed results. The oracle improved Gaussian-moment negative log predictive density in 24 of 32 starts, yet larger losses in the other starts raised the mean by 0.1186. Mean coverage moved from 87.31% to 87.57% against a 90% target, while the mean absolute per-start deviation from target increased from 7.08 to 7.63 percentage points. The diagnostic variance floor of 1e-12 never bound. These scores approximate the mixture using its first two moments.
- Removing the composition component in the secondary diagnostic preserved the same pattern. Actual parent scores lowered nonlinear-only RMSE by 0.1502 mT on average and raised mean one-step regret by 0.2767 mT, with 11 better outcomes, 6 ties and 15 worse outcomes. This weakens the explanation that the mixture weight alone concealed a one-step advantage.
