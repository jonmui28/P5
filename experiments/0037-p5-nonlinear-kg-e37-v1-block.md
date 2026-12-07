# Experiment 37: p5-nonlinear-kg-e37-v1-block

- Experiment number: **37**
- Experiment key: `campaign:p5-nonlinear-kg-e37-v1-block`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-nonlinear-kg-ten-v1.md`.

Original record SHA-256: `772a9c8377443921b5d8b40cd08699300e789890ecb0587b61a5ac3c1e8a7e21`.

## Experiment 37: Does a finite nonlinear joint approximation translate E36's spectral information into better recommendations after actual XRD observations while correctly integrating property-only observations?

State: complete.

Factory analysis (local execution artifact)

- E37 did not establish that one selected native XRD scan improved the recommendation. The finite nonlinear mixture’s mean realized gain was −0.00747, where positive means improvement. The simultaneous interval [−0.03884, 0.00898] allows both harm and a small benefit. After the scan, mixture-minus-composition regret was +0.00260 [−0.02432, 0.04631], where lower regret is better.
- E37 matched the 12 starting property observations by library and start, registered the simulation seeds, and committed branch choices before revealing outcomes. The 16 independent libraries each had three nested starts. Joint models also received paid initial scans. The XRD and property observations were separate one-action branches, and composition received no spectrum. These comparisons measure update quality under different assay access. They do not establish equal-budget policy performance.
- The property-only update conditioned on the observed property while integrating over the missing spectral score within the frozen finite mixture. On native data, the full and collapsed models had the same mean post-update recommendation regret, 0.2544, versus 0.2631 for composition. The full-mixture contrast was −0.00866 [−0.04329, 0]. Retaining the mixture improved mean negative log predictive density relative to collapsing it (−0.321 versus −0.127), while their recommendation regret remained tied on average.
- E36 established that native spectra can help when available across the held-out pool. At 12 labels, nonlinear oracle-minus-composition regret was −0.202 [−0.285, −0.122]. Predicting missing scores from composition yielded a smaller gain, −0.090 [−0.172, −0.007]. E37 tested the incremental value of one selected scan after initialization, a different question from E36’s held-out comparison.
- Independent XRD rankings agreed in 49.0% of E37 cases. The model predicted a mean native gain of +0.00043. Its predicted-minus-realized gain was +0.00789 [−0.00792, 0.03907], leaving native overprediction uncertain. For null spectra the residual was +0.01505 [0.000006, 0.04498], supporting overprediction in that control. These intervals belong to a separate four-contrast update family from the 24 primary regret contrasts.
