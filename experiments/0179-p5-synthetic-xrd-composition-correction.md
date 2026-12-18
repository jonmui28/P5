# Experiment 179: Does acquired XRD improve optimization under synthetic composition errors?

- Experiment number: **179**
- Experiment key: `study:p5-synthetic-xrd-composition-correction`
- Status: `science_complete`
- [Original report](../studies/p5-synthetic-xrd-composition-correction/FINDINGS.md)
- Original report SHA-256: `089274f3d335b60a7a72ddededc0913986faee51331a25e5944bb319e69c34ea`


With imposed 5 atom-percentage-point composition swaps, XRD correction reduced mean confirmed regret over assays 13–20 from **0.179 to 0.165** of the archived target range against the matched property-only uncertainty model. The gain was **0.014** with a familywise 95% interval of **[−0.003, +0.052]**. The effect was more favorable with swaps than with the identity mapping. The experiment did not meet the prespecified 0.05 practical-gain criterion at either endpoint.

This is one controlled replay on eight previously archived Synthetic D worlds. Each has 80 nominal commands and 97 separate, property-blind calibration rows. The swap condition exchanges the achieved specimen at 40 disjoint pairs along one elemental substitution axis. Every achievable composition, spectrum and property tuple remains intact. The identity condition has the same attainable specimens and optimum. The policies share four 12-assay starting memberships per world and run to 40. Three policy comparisons distinguish correction of the input coordinate from generic uncertainty modeling, ordinary use of diffraction to predict the property and sensitivity to the pairing. An additional paid reference sees exact achieved composition after selecting a command. [Registered analysis](../studies/p5-synthetic-xrd-composition-correction/PREREGISTRATION.md) · [Independent plan review](../studies/p5-synthetic-xrd-composition-correction/PLAN_REVIEW.md) · [Source receipt](../studies/p5-synthetic-xrd-composition-correction/SOURCE_RECEIPT.json) · [Local execution receipt](../studies/p5-synthetic-xrd-composition-correction/EXECUTION_RECEIPT.json)

## Campaign results

Regret is normalized to the target range of each world's 80 achievable specimens. Lower is better. The early result averages assays 13–20. Each condition and arm includes 32 paths. Bootstrap estimates treat the eight worlds as the analysis units and preserve matched starts within each world.

| Policy | Identity early | Identity at 40 | Swaps early | Swaps at 40 |
|---|---:|---:|---:|---:|
| Nominal composition | 0.1651 | 0.0156 | 0.1856 | 0.0321 |
| Property-only input uncertainty | 0.1565 | 0.0041 | 0.1788 | 0.0178 |
| XRD-based correction | 0.1684 | 0.0000 | 0.1647 | 0.0151 |
| Reassigned XRD correction | 0.1709 | 0.0000 | 0.1897 | 0.0213 |
| Direct XRD-to-property residual | 0.1753 | 0.0068 | 0.2019 | 0.0645 |
| Exact achieved composition for paid commands | 0.1693 | 0.0095 | 0.1727 | 0.0269 |

![Mean confirmed regret after the twelve counted initial assays, under identity and swap mappings](../studies/p5-synthetic-xrd-composition-correction/regret.png)

Positive numbers below favor XRD correction. Values in brackets are familywise 95% intervals adjusted across the twelve registered contrasts.

| Registered contrast | Early gain | Gain at 40 |
|---|---:|---:|
| Swaps versus nominal composition | +0.0209 [+0.0001, +0.0575] | +0.0170 [0.0000, +0.0613] |
| Swaps versus property-only uncertainty | +0.0141 [−0.0033, +0.0521] | +0.0027 [0.0000, +0.0107] |
| Swaps versus reassigned XRD | +0.0250 [−0.0067, +0.0792] | +0.0062 [0.0000, +0.0186] |
| Swaps versus direct XRD residual | +0.0372 [−0.0009, +0.0989] | +0.0493 [+0.0096, +0.0913] |
| Swap-minus-identity gain versus property-only uncertainty | +0.0260 [+0.0017, +0.0686] | −0.0015 [−0.0166, +0.0107] |
| Swap-minus-identity gain versus direct XRD residual | +0.0303 [−0.0149, +0.0951] | +0.0425 [+0.0013, +0.0842] |

The early interaction with property-only uncertainty supports a small drift-specific advantage for this policy in the imposed comparison. The direct comparison with property-only uncertainty still spans zero, and both the nominal and matched point gains are below the practical threshold. At assay 40 under swaps, XRD correction found the exact optimum in 28/32 starts, compared with 27/32 for property-only uncertainty and 24/32 for nominal EI. Reassignment changed 281 of 896 same-history choices under swaps and 189 of 896 under identity. The weak paired regret contrast persists despite these differences in what the optimizer selected. [Machine-readable results](../studies/p5-synthetic-xrd-composition-correction/summary.json) · [Independent post-run review](../studies/p5-synthetic-xrd-composition-correction/POST_RUN_REVIEW.md)

## Mechanism and scope

The held-out calibration used a property-blind affine model fitted to the 97 separate reference recipes per world. The raw inversion predicted the direction of a swap correctly on 63.75% of the evaluated commands. Its mean absolute offset error was 9.30 atom-percentage points against a 5-point imposed shift. These diagnostics describe the unshrunk calibrated readout. The replay combined that readout with the shared bounded drift prior. The exact paid-composition reference also yielded little gain over matched property-only uncertainty early and higher mean regret at 40. It used the same fixed uncertainty model for untried recipes, which limits the interpretation of that diagnostic. The first-prefix nine-node sensitivity agreed with all 32 registered five-node decisions checked.

These results support two limited conclusions. Input correction can be more useful when intended and realized chemistry differ under this replay, and the tested policy did not deliver a registered practical advantage over its matched controls. The synthetic swaps preserve archived outcomes and provide no evidence about the size, variation or prevalence of composition errors in a physical synthesis process. [Reproduce the local replay](../studies/p5-synthetic-xrd-composition-correction/REPRODUCE.md) · [Evidence archive](../artifacts/p5-experiment-0179-p5-synthetic-xrd-composition-correction.zip)
