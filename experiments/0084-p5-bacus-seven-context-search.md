# Experiment 84: Can acquired XRD help a joint search across seven measured Ba–Cu–S wafers?

- Experiment number: **84**
- Experiment key: `study:p5-bacus-seven-context-search`
- Status: `science_complete`
- [Original report](../studies/p5-bacus-seven-context-search/FINDINGS.md)
- Original report SHA-256: `5dad16c11b473b7fbc63f9a2e80920cfa8cdcfbf908f2135620854b94544ad5a`

Experiment 84 completed 320 replays on one 308-site Ba–Cu–S search task. Intact-minus-composition mean final regret was -0.00094 eV, and intact-minus-shuffled mean final regret was -0.00051 eV. Composition EI mean final regret was 0.00437 eV. Composition EI left too little mean final regret to reach the registered direct margin.

![Paired final regret in the seven-wafer joint task](../studies/p5-bacus-seven-context-search/e84_results.png)

Dots are matched starts. Diamonds show the full mean, and the segments show the range of means after omitting one start. Lower differences favor intact XRD. The direct margin is −0.05 eV and the pairing margin is zero.

| Policy | Mean final regret (eV) |
|---|---:|
| Composition EI | 0.00437 |
| Intact XRD | 0.00344 |
| Local map 1 | 0.00437 |
| Local map 2 | 0.00309 |
| Local map 3 | 0.00375 |
| Local map 4 | 0.00356 |
| Local map 5 | 0.00406 |
| Local map 6 | 0.00403 |
| Local map 7 | 0.00375 |
| Local map 8 | 0.00494 |

| Contrast | Paired mean (eV) | Range after omitting one start (eV) | Starts favoring intact |
|---|---:|---:|---:|
| Intact minus composition | -0.00094 | [-0.00129, -0.00065] | 4/32 |
| Intact minus mean local shuffle | -0.00051 | [-0.00073, -0.00033] | 8/32 |

Composition EI reached the recorded joint maximum in 18 of 32 starts. Its mean final regret is an upper bound on mean improvement. The pairing contrast averages the eight maps within each start before aggregating. Intact XRD beat 7 of eight individual map means. The pairing contrast favored intact XRD after every single-start omission.

The search reused the same seven measured wafers, model modules, XRD processing and within-wafer shuffles as E83. It joined all measured sites in one candidate pool with its own optimum. Each replay began from six sites on six sampled wafer contexts and reached 20 property observations. The number of starts omitting each wafer was 10037 (6), 10038 (8), 10044 (3), 10048 (5), 10049 (3), 10055 (3), 10056 (4). Different starts and shuffles quantify sensitivity within this one measured task. [Design](../studies/p5-bacus-seven-context-search/DESIGN.md) · [Source qualification](../studies/p5-bacus-seven-context-search/SOURCE_QUALIFICATION.md) · [Independent review](../studies/p5-bacus-seven-context-search/POST_RUN_REVIEW.md)

[Canonical terminal contrasts](../studies/p5-bacus-seven-context-search/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0084-bacus-seven-context-search.zip)
