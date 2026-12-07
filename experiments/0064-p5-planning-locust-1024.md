# Experiment 64: Locust-only fixed-fidelity planning study

- Experiment number: **64**
- Experiment key: `study:p5-planning-locust-1024`
- Status: `numerical_nonpass`
- [Original report](../studies/p5-planning-locust-1024/FINDINGS.md)
- Original report SHA-256: `3c2640c2233c1a12af6b38d044cd445ed0b58bdc086a7936d1b165cc4e20d78a`


Fixed-F1024 did not complete the held-out numerical gates. This is numerical approximation evidence, not a twenty-experiment optimizer result.

Locust validation job 184079 has a completed integrity audit and independently verified numerical outcome.

See VALIDATION_FINDINGS.md for audited gate outcomes, recorded and unrun contexts, target-only admission and any same-job full fake proof. The bounded workflow ended before the scientific comparison. No efficacy conclusion, automatic retry or follow-on experiment follows.

The failed context was heldout EI-history composition at observed count 12 (8 experiments remaining). Production nominated 572 and the independent reference nominated 416. At 262144 validation worlds (131072 independent antithetic pairs), mean reference-minus-production full-horizon utility was 0.01293809, standard error 0.00109897, and the adjusted upper bound 0.01616384, above 0.01. This is failure to certify the tolerance, not a confident finding that the true deficit exceeds it. The reference candidate was absent from the fixed 24-action production shortlist. More fantasies alone cannot make that candidate selectable under the unchanged shortlist. Coverage is implicated, but no best-of-shortlist counterfactual was evaluated, so the failure cannot be attributed solely to coverage or Monte Carlo noise. This composition-only failure does not show that structural information is harmful.

Recorded checks: DEV 2/2 and held out 3/8; 5 later contexts are unrecorded.

The selected 32-library target projection was 1932.94 seconds and the combined-job estimate 4600.13 seconds; its resource admission passed. The separate 64-library candidate remained prospectively I/O-excluded, not rejected by this numerical result.

![Saved numerical certification checks](../studies/p5-planning-locust-1024/validation_results.png)

This is a saved numerical-gate figure, not policy-performance curves.
