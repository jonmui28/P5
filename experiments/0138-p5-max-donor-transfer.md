# Experiment 138: Can structural changes in measured recipes guide unmeasured carbide families?

- Experiment number: **138**
- Experiment key: `study:p5-max-donor-transfer`
- Status: `science_complete`
- [Original report](../studies/p5-max-donor-transfer/FINDINGS.md)
- Original report SHA-256: `c8b9b8bd0960de7964fe3f445d404f211fe6d925731f3f02735b452e2d1fdb87`


The new policy could use structural information across almost the entire recipe pool. Correctly paired structural weights still failed to improve confirmed regret over the matched property-only transfer. In the registered early window, its mean gain over property-only transfer was −3.71 meV/atom, with simultaneous 95% interval [−13.97, 0.00].

## Design

The replay reused the 1,298 calculated carbide recipes and the 48 starting sets from Experiment 137. Each paid donor pair supplies a signed A-site property contrast from two recipes with the same ordered metals. The property-only transfer weights donor contrasts by nominal chemical similarity. The intact policy additionally weights them by the change in normalized metal–A bond length between the two already paid donor recipes. It gives more influence to structurally quieter substitutions while preserving total weight. The reassigned arm swaps those weights among paid, chemistry-matched donor families. All methods can choose any recipe.

The first 24 starting sets qualified the registered practical window at assays 13–20. The mean regret of composition EI and property transfer was 146.56 and 134.57 meV/atom, respectively, exceeding the 20 meV/atom minimum. The unchanged global composition baseline was already known from E137 to leave less than 20 meV/atom of terminal regret on the reserved starts. Assay 40 remains an outcome and a check for harm. [Plan review](../studies/p5-max-donor-transfer/PLAN_REVIEW.md) · [Source qualification](../studies/p5-max-donor-transfer/SOURCE_QUALIFICATION.md) · [Baseline gate](../studies/p5-max-donor-transfer/headroom_gate.json)

## Confirmed simple regret

Lower is better. Units are meV/atom. Each reserved policy started on the same 24 sets and counted its 12 initial assays within the overall limit of 40.

| Policy | Assays 13–20 | Assay 40 |
| --- | ---: | ---: |
| Global composition EI | 90.48 | 17.37 |
| Property-only donor transfer | 68.25 | 15.16 |
| Intact bond-weighted donor transfer | 71.97 | 14.42 |
| Reassigned bond-weighted donor transfer | 67.16 | 13.68 |

The intact early gain over the global composition baseline was 18.51 meV/atom with adjusted interval [−0.42, 60.08]. Its early gain over reassigned structure was −4.80 [−18.34, 0.00]. At assay 40 the intact method's 0.74 meV/atom mean advantage over property transfer came from one win and 23 ties. Efficacy was registered for the early window. The two matched comparisons show that property-contrast transfer accounts for the apparent mean advantage over plain recipe EI in this campaign. [Numerical results](../studies/p5-max-donor-transfer/summary.json) · [Independent audit](../studies/p5-max-donor-transfer/POST_RUN_REVIEW.md)

Every one of the composition model's top eight EI candidates was eligible for transfer at all 672 intact-history decisions. The intact campaign chose 607 eligible recipes in families without a paid Al reference. Its choice differed from the matched property transfer 60 times and from the reassigned control 63 times. Of the 60 choices changed relative to property transfer, 43 were in families without a paid Al reference. Each intact history continued to use its six initial complete donor contrasts. The pairing control passed on 22 of 24 starts. Smaller-A donor substitutions averaged 0.49 structural reliability and larger-A substitutions averaged 0.89 under the registered rule. The reassignment therefore probes both chemistry-specific and directional alignment of the structural weights.

This experiment removes the reach limitation observed in E137 and supplies an active pairing comparison. The measured bond-change weighting did not improve this transfer rule on the reused archive. It supports moving the next comparison to an independent calculated materials family. [Execution receipt](../studies/p5-max-donor-transfer/execution_receipt.json)
