# Experiment 115 independent post-run review

Locust job 192421 completed successfully. I verified all twelve returned result hashes against the collection manifest and matched the launch files, registration and pinned GPSS inputs to their recorded hashes. The fixed 400 °C bank contains 167 distinct nominal compositions. The 12 registered common starts span 48 distinct compositions.

I independently recalculated the 1,344 selected expected-improvement values and maximizing candidate choices using direct Gaussian covariance solves with the registered scan fingerprints. Every choice agreed. I verified all 48 complete trajectories, all 1,920 confirmed regret values, and 25,704 model-input spectrum positions. The 672 control prefixes used exactly the registered geometry-local derangements of the then-paid scans. Every policy started with the same designated 12 measurements and stopped at 40.

| Endpoint | Gain over composition only | Gain over average mapped XRD |
|---|---:|---:|
| Mean regret, observations 13–20 | +0.03582 [−0.01139, +0.08924] | +0.04729 [−0.00317, +0.09933] |
| Regret at observation 40 | 0.00000 [0.00000, 0.00000] | 0.00000 [0.00000, 0.00000] |

Effects are in log₁₀(S/cm), and brackets are the registered simultaneous intervals conditional on this archive and start design. I independently reproduced the pointwise and simultaneous intervals from 20,000 paired-start resamples. Every arm reached the archive optimum on all 12 trajectories by observation 40. The joint practical criterion was excluded at both endpoints, including the early endpoint where the upper direct bound was below 0.10.

I also reproduced all 36 initial-only diagnostic folds. Composition-local prediction reduced held-out fingerprint mean squared error by 0.00185 feature-distance units on average relative to the training-fold mean, with positive start-level reductions on all 12 starts. This result describes spectral transfer within the reused archive. A locally validated phase boundary, repeatability across independent preparations, and generalization to other measured campaigns remain open.
