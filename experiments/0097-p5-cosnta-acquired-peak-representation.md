# Experiment 97: Do fixed peaks improve acquired-XRD optimization on Co–Sn–Ta?

- Experiment number: **97**
- Experiment key: `study:p5-cosnta-acquired-peak-representation`
- Status: `science_complete`
- [Original report](../studies/p5-cosnta-acquired-peak-representation/FINDINGS.md)
- Original report SHA-256: `704b25e7b9e2b42bbdfc0fc4993c2a78101451df4bbf34edad0bab604caf9615`

Experiment 97 completed 352 measured replays comparing fixed peaks with raw XRD on both earlier Co–Sn–Ta pools. In pool A, composition EI regret was 0.25631 eV. Raw XRD gained -0.02525 eV over composition and +0.15636 eV over its maps. Peaks gained -0.04131 eV over composition and -0.03542 eV over their maps. Intact peaks gained -0.01606 eV over intact raw XRD, with a -0.19178 eV pairing shift and a -0.17572 eV change in mapped regret. In pool B, composition EI regret was 0.00238 eV. Raw XRD gained -0.00025 eV over composition and +0.00153 eV over its maps. Peaks gained +0.00025 eV over composition and +0.01459 eV over their maps. Intact peaks gained +0.00050 eV over intact raw XRD, with a +0.01306 eV pairing shift and a +0.01256 eV change in mapped regret. The joint practical criterion was met in 0 of four pool and representation combinations.

![Raw and peak XRD final-regret contrasts](../studies/p5-cosnta-acquired-peak-representation/e97_results.png)

Points show paired mean effects. Spans show leave-one-start-out ranges. The dashed line marks the 0.05 eV practical direct-gain threshold. Composition found the archive optimum on 1/16 starts in A and 1/16 in B.

| Policy | Pool A mean final regret (eV) | Pool B mean final regret (eV) |
|---|---:|---:|
| Composition EI | 0.25631 | 0.00238 |
| Intact raw XRD | 0.28156 | 0.00263 |
| Intact peaks | 0.29763 | 0.00213 |
| Raw map 1 | 0.60775 | 0.00225 |
| Raw map 2 | 0.41581 | 0.00263 |
| Raw map 3 | 0.44356 | 0.00938 |
| Raw map 4 | 0.28456 | 0.00238 |
| Peak map 1 | 0.24594 | 0.01675 |
| Peak map 2 | 0.43025 | 0.01650 |
| Peak map 3 | 0.26613 | 0.01700 |
| Peak map 4 | 0.10650 | 0.01663 |

| Pool | Final contrast | Mean (eV) | Start omission range (eV) | Matched map omission range (eV) |
|---|---|---:|---:|---:|
| A | Raw XRD over composition | -0.02525 | [-0.02860, -0.01113] | [-0.02525, -0.02525] |
| A | Peaks over composition | -0.04131 | [-0.04540, -0.02827] | [-0.04131, -0.04131] |
| A | Raw XRD over its maps | +0.15636 | [+0.07550, +0.17872] | [+0.09975, +0.20748] |
| A | Peaks over their maps | -0.03542 | [-0.12242, +0.04538] | [-0.09144, +0.01648] |
| A | Intact peaks over intact raw | -0.01606 | [-0.03327, -0.00133] | [-0.01606, -0.01606] |
| A | Peak minus raw pairing gain | -0.19178 | [-0.21692, -0.12140] | [-0.25517, -0.12975] |
| A | Peak minus raw mapped regret | -0.17572 | [-0.19098, -0.10035] | [-0.23910, -0.11369] |
| B | Raw XRD over composition | -0.00025 | [-0.00027, +0.00000] | [-0.00025, -0.00025] |
| B | Peaks over composition | +0.00025 | [+0.00013, +0.00053] | [+0.00025, +0.00025] |
| B | Raw XRD over its maps | +0.00153 | [-0.00023, +0.00170] | [-0.00021, +0.00217] |
| B | Peaks over their maps | +0.01459 | [+0.00023, +0.01557] | [+0.01450, +0.01467] |
| B | Intact peaks over intact raw | +0.00050 | [+0.00040, +0.00053] | [+0.00050, +0.00050] |
| B | Peak minus raw pairing gain | +0.01306 | [+0.00047, +0.01393] | [+0.01242, +0.01471] |
| B | Peak minus raw mapped regret | +0.01256 | [+0.00007, +0.01343] | [+0.01192, +0.01421] |

| Pool | Registered criterion | Full sample | Every start omission | Every map omission |
|---|---|---|---|---|
| A | Raw practical | No | No | No |
| A | Peak practical | No | No | No |
| A | Peaks over raw | No | No | No |
| B | Raw practical | No | No | No |
| B | Peak practical | No | No | No |
| B | Peaks over raw | Yes | Yes | Yes |

Practical gain requires more than 0.05 eV over composition and positive own-map pairing. Superiority of peaks over raw requires positive intact and pairing gains. The peak-minus-raw pairing shift is the intact gain plus the peak-minus-raw difference in mapped regret. Local mapping can retain some composition-associated information. Starts and maps describe sensitivity on the two original measured surfaces.

[Design](../studies/p5-cosnta-acquired-peak-representation/DESIGN.md) · [Data provenance](../studies/p5-cosnta-acquired-peak-representation/DATA_PROVENANCE.md) · [Independent review](../studies/p5-cosnta-acquired-peak-representation/POST_RUN_REVIEW.md) · [Terminal and omission contrasts](../studies/p5-cosnta-acquired-peak-representation/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0097-cosnta-acquired-peak-representation.zip)
