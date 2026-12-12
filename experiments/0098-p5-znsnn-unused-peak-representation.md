# Experiment 98: Does acquired raw or peak XRD help on unused Zn–Sn–N depositions?

- Experiment number: **98**
- Experiment key: `study:p5-znsnn-unused-peak-representation`
- Status: `science_complete`
- [Original report](../studies/p5-znsnn-unused-peak-representation/FINDINGS.md)
- Original report SHA-256: `5df7eb24e72b8da2c63fda4434ec769bc68645379bed5e2373d7647f597b636c`

Experiment 98 completed 176 measured replays comparing fixed peaks with raw XRD on one 156-site Zn–Sn–N task on four unused depositions. In pool A, composition EI regret was 0.04113 eV. Raw XRD gained +0.00319 eV over composition and -0.01506 eV over its maps. Peaks gained +0.01031 eV over composition and +0.00870 eV over their maps. Intact peaks gained +0.00713 eV over intact raw XRD, with a +0.02377 eV pairing shift and a +0.01664 eV change in mapped regret. The joint practical criterion was met in 0 of 2 task and representation combinations.

![Raw and peak XRD final-regret contrasts](../studies/p5-znsnn-unused-peak-representation/e98_results.png)

Points show paired mean effects. Spans show leave-one-start-out ranges. The dashed line marks the 0.05 eV practical direct-gain threshold. Composition found the archive optimum in 1/16 in pool A.

| Policy | Pool A mean final regret (eV) |
|---|---:|
| Composition EI | 0.04113 |
| Intact raw XRD | 0.03794 |
| Intact peaks | 0.03081 |
| Raw map 1 | 0.02138 |
| Raw map 2 | 0.02138 |
| Raw map 3 | 0.02150 |
| Raw map 4 | 0.02725 |
| Peak map 1 | 0.04656 |
| Peak map 2 | 0.02838 |
| Peak map 3 | 0.04788 |
| Peak map 4 | 0.03525 |

| Pool | Final contrast | Mean (eV) | Start omission range (eV) | Matched map omission range (eV) |
|---|---|---:|---:|---:|
| A | Raw XRD over composition | +0.00319 | [-0.00393, +0.01347] | [+0.00319, +0.00319] |
| A | Peaks over composition | +0.01031 | [+0.00340, +0.02853] | [+0.01031, +0.01031] |
| A | Raw XRD over its maps | -0.01506 | [-0.01760, -0.00007] | [-0.01652, -0.01456] |
| A | Peaks over their maps | +0.00870 | [-0.00093, +0.02312] | [+0.00592, +0.01242] |
| A | Intact peaks over intact raw | +0.00713 | [-0.00993, +0.02513] | [+0.00713, +0.00713] |
| A | Peak minus raw pairing gain | +0.02377 | [+0.00748, +0.04072] | [+0.02052, +0.02698] |
| A | Peak minus raw mapped regret | +0.01664 | [+0.01225, +0.01775] | [+0.01340, +0.01985] |

| Pool | Registered criterion | Full sample | Every start omission | Every map omission |
|---|---|---|---|---|
| A | Raw practical | No | No | No |
| A | Peak practical | No | No | No |
| A | Peaks over raw | Yes | No | Yes |

Practical gain requires more than 0.05 eV over composition and positive own-map pairing. Superiority of peaks over raw requires positive intact and pairing gains. The peak-minus-raw pairing shift is the intact gain plus the peak-minus-raw difference in mapped regret. Local mapping can retain some composition-associated information. Starts and maps describe sensitivity on the fixed measured search task.

[Design](../studies/p5-znsnn-unused-peak-representation/DESIGN.md) · [Data provenance](../studies/p5-znsnn-unused-peak-representation/DATA_PROVENANCE.md) · [Independent review](../studies/p5-znsnn-unused-peak-representation/POST_RUN_REVIEW.md) · [Terminal and omission contrasts](../studies/p5-znsnn-unused-peak-representation/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0098-znsnn-unused-peak-representation.zip)
