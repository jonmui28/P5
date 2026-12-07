# Experiment 36: p5-nonlinear-kg-e36-v1-block

- Experiment number: **36**
- Experiment key: `campaign:p5-nonlinear-kg-e36-v1-block`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-nonlinear-kg-ten-v1.md`.

Original record SHA-256: `772a9c8377443921b5d8b40cd08699300e789890ecb0587b61a5ac3c1e8a7e21`.

## Experiment 36: Can native XRD improve held-out material recommendations under a flexible nonlinear model, and how much is lost when missing spectra are predicted from composition?

State: complete.

Factory analysis (local execution artifact)

- Yes. At the prespecified 12-label comparison, the nonlinear model with access to every held-out native XRD spectrum reduced mean recommendation regret from 0.6166 with composition alone to 0.4148. The difference was −0.2019, with a simultaneous interval of [−0.2851, −0.1222]. The native condition passed the gate. The nonlinear model also reduced regret at 6 and 24 labels, by 0.1021 and 0.1256 respectively, with both simultaneous intervals excluding zero.
- Predicting missing spectral scores from composition retained about 45% of the observed 12-label gain. Mean regret rose from 0.4148 with observed spectra to 0.5267 with predicted scores, a loss of 0.1119, or 55% of the gain. The predicted-score model still improved on composition alone by 0.0899, with a simultaneous interval for the regret difference of [−0.1724, −0.0070]. At 6 and 24 labels, prediction gave up 0.0736 and 0.0587 regret units respectively. At those label counts, the predicted-score intervals against composition included zero.
- Access to spectra alone did not reproduce the gain. At 12 labels, the linear model given native spectra had 0.0568 higher mean regret than composition alone [−0.0108, 0.1280]. With null spectra, the nonlinear model had 0.0602 higher mean regret [−0.0273, 0.1543] and failed the 12-label gate. At 24 labels, null spectra increased its regret by 0.1014 [0.0003, 0.2036].
- The diagnostic compared models at common label counts on the full 177-candidate pool. It used 32 independent simulated libraries, with three starts per library and nested label counts. Predictions were committed before scoring, and the 18 simultaneous intervals used paired whole-library resampling. The oracle received held-out spectra as an extra input. This design measures their predictive value under that access assumption. It recorded zero physical measurements.
