# Experiment 41: p5-nonlinear-kg-e41-v1-block

- Experiment number: **41**
- Experiment key: `campaign:p5-nonlinear-kg-e41-v1-block`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-nonlinear-kg-ten-v1.md`.

Original record SHA-256: `772a9c8377443921b5d8b40cd08699300e789890ecb0587b61a5ac3c1e8a7e21`.

## Experiment 41: Does stable, higher-precision integration or a larger latent-function mixture recover prospective native scan value that the E40 approximation missed?

State: complete.

Factory analysis (local execution artifact)

- E41 did not establish that higher integration precision or a larger latent-function mixture recovered prospective native XRD scan value. Both high-precision methods met the action-agreement threshold and failed the readiness gate. The 64-particle result leaves a meaningful benefit plausible.
- E41 compared methods on the same 16 fresh synthetic libraries, with one registered start per library, prepaid initial spectra, and a common spending cap of 16.5. Native direct expected improvement (EI) spent 16.0 on average. The high-precision 16- and 64-particle scan policies spent 16.25 and 16.234, respectively. Each scan policy was compared with its own model’s direct EI. E40 used 64 different libraries and three starts per library, so differences between E40 and E41 cannot isolate the effect of precision.
- At 16 particles, native action agreement rose from 68.75% with Monte Carlo to 93.75% with low-precision Sobol integration and 100% with high-precision Sobol integration. High and low Sobol produced identical native confirmed regret, with a paired difference of 0 and simultaneous interval [0, 0]. High Sobol scanned in all 16 native starts and changed the property choice in 13, yet its mean regret was 0.0053 higher than its own direct EI, with interval [−0.0595, 0.0870].
- At 64 particles, high-precision Sobol reduced mean native regret by 0.0242 relative to its own direct EI. That exceeded the required 0.01 improvement in the point estimate, but the scan-minus-EI interval [−0.2426, 0.1002] included both benefit and harm. Native and null action agreement reached 81.25% and 93.75%. The native-minus-null interval [−0.2513, 0.0993] crossed zero, and the null-harm upper bound of 0.0446 exceeded the 0.02 margin. The raw native regret difference between the 64- and 16-particle policies was −0.0426 [−0.2608, 0.0382]. Increasing the particle count also changed the direct-EI baseline.
- Earlier results distinguish information in native spectra from the value of buying one scan. With 12 labels and access to every held-out native spectrum, the nonlinear model reduced recommendation regret by 0.202 relative to composition alone [−0.285, −0.122]. In E40’s prospective one-scan comparison, the native regret differences versus direct EI were −0.0038 [−0.0256, 0.0181] with empirical weighting and +0.0010 [−0.0222, 0.0242] with fixed weighting.
