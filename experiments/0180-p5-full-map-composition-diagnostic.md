# Experiment 180: Does knowing achieved composition before selection improve optimization?

- Experiment number: **180**
- Experiment key: `study:p5-full-map-composition-diagnostic`
- Status: `science_complete`
- [Original report](../studies/p5-full-map-composition-diagnostic/FINDINGS.md)
- Original report SHA-256: `e147a13c3882b0726de384e99ae7caef95bc9a13c03f1caea2218ae4a56920e0`


Giving the optimizer exact achieved compositions for all candidates reduced early regret by **0.004** of the target range relative to knowing exact achieved compositions only after selection. The adjusted 95% interval was **[−0.040, +0.044]**. The interval rules out the preregistered practical gain of 0.05 for this optimizer and synthetic benchmark. The gain against the matched property-only optimizer was **0.010 [−0.018, +0.046]**. [Preregistration](../studies/p5-full-map-composition-diagnostic/PREREGISTRATION.md) · [Independent post-run review](../studies/p5-full-map-composition-diagnostic/POST_RUN_REVIEW.md)

## Comparison and results

The new arm adds the exact achieved composition of untried commands to the paid exact-composition reference from Experiment 179. It retains the same nominal coordinates, two kernel length scales, property standardization and expected improvement. The original archive maps each of 80 commands to one of the same attainable specimens under identity or ±5-atom-percentage-point swaps. All candidate properties and spectra remain hidden. The property of each selected command is revealed after acquisition. The 64 new paths use the same four twelve-assay starts per world and count through assay 40. The identity condition reproduced the archived nominal-composition paths in all 32 starts. [Experiment 179](0179-p5-synthetic-xrd-composition-correction.md) · [Independent plan review](../studies/p5-full-map-composition-diagnostic/PLAN_REVIEW.md) · [Execution receipt](../studies/p5-full-map-composition-diagnostic/EXECUTION_RECEIPT.json)

Regret is a fraction of the original 80-specimen target range in each world. Lower is better. The early window averages assays 13–20.

| Policy | Identity early | Identity at 40 | Swaps early | Swaps at 40 |
|---|---:|---:|---:|---:|
| Nominal composition | 0.1651 | 0.0156 | 0.1856 | 0.0321 |
| Matched property-only uncertainty | 0.1565 | 0.0041 | 0.1788 | 0.0178 |
| XRD correction | 0.1684 | 0.0000 | 0.1647 | 0.0151 |
| Exact achieved composition for paid specimens | 0.1693 | 0.0095 | 0.1727 | 0.0269 |
| Exact achieved composition for all candidates and paid specimens | 0.1651 | 0.0156 | 0.1688 | 0.0180 |

![Confirmed regret under identity mapping and composition swaps, after the twelve counted initial assays](../studies/p5-full-map-composition-diagnostic/regret.png)

Positive gains below favor the full map. Brackets show 95% paired world-bootstrap intervals adjusted across the six registered comparisons.

| Contrast | Gain over assays 13–20 | Gain at assay 40 |
|---|---:|---:|
| Swaps versus exact paid only | +0.0039 [−0.0399, +0.0443] | +0.0089 [0.0000, +0.0350] |
| Swaps versus matched property-only | +0.0101 [−0.0178, +0.0464] | −0.0002 [−0.0051, +0.0041] |
| Swap-minus-identity gain versus exact paid only | −0.0003 [−0.0411, +0.0400] | +0.0150 [0.0000, +0.0343] |

The full-map, paid-only and matched property-only policies each found the archive optimum in 27 of 32 swap starts by assay 40. At that endpoint, the matched property-only baseline had 0.0178 mean regret and the paid-only reference had 0.0269. Even zero regret would fall short of the 0.05 gain versus either comparator. The early window had sufficient baseline headroom. [Machine-readable results](../studies/p5-full-map-composition-diagnostic/summary.json) · [Independent verification](../studies/p5-full-map-composition-diagnostic/independent_audit.json)

## Interpretation

This diagnostic isolated exact knowledge of future achieved compositions from the accuracy of XRD calibration. Exact candidate geometry did little for this policy in the early window, where both comparators still had room to improve. Together with Experiment 179, it provides little reason to improve the diffraction decoder for this particular model and Synthetic D mapping. The full map is privileged composition information, and its result concerns this optimizer and the imposed synthetic offsets. [Reproduction instructions](../studies/p5-full-map-composition-diagnostic/REPRODUCE.md) · [Evidence archive](../artifacts/p5-experiment-0180-p5-full-map-composition-diagnostic.zip)
