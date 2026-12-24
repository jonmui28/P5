# Experiment 217: Did the extra penalty suppress a useful XRD signal in local optimization?

- Experiment number: **217**
- Experiment key: `study:p5-local-xrd-penalty-ablation`
- Status: `science_complete`
- [Original report](../studies/p5-local-xrd-penalty-ablation/FINDINGS.md)
- Original report SHA-256: `8fcbe49464cc24868d1612fca8f1aec5025b445cde2553ccfb41503bd6296654`

**Removing the penalty made the model use its local correction more often. Correctly matched XRD still failed to deliver a reliable optimization gain.** The paired-XRD search took a different path from its penalized version on 46 of 72 matched starts. The most informative terminal target, Fe–Co–Ni coercivity, showed a small average improvement that the uniform geometry model also achieved. For Bi–Cu–V photocurrent the search fell behind composition EI early and caught up by 40.

## What changed

An independent prelaunch review verified all 72 prior panels. We removed the explicit penalty of local variance divided by 0.15 from the fitted score in each of three policies. Correctly paired spectra, uniform geometry and locally exchanged spectra each followed their own new adaptive path. The GP still fits its base length and noise, accounts for model complexity through the log determinant and can choose zero local strength. The representation, permitted strengths and expected improvement rule stayed fixed. The original composition-only policy has zero local covariance by construction, so we reused its verified trajectory for each start. [E216 parent](../studies/p5-local-xrd-contrasts/FINDINGS.md) · [Reviewed protocol](../studies/p5-local-xrd-penalty-ablation/DESIGN.md) · [Prelaunch decision](../studies/p5-local-xrd-penalty-ablation/independent-review.md)

The agents replayed **216 new paths** across 24 matched starts per target, plus 72 verified composition paths. Each starts with six recipes and uses 40 unique recipes in total. E215 supplied 921 Fe–Co–Ni sites with measured XRD, Kerr rotation and coercivity, and 288 Bi–Cu–V compositions with paired scans and measured photocurrent. The two magnetic targets share the same library. The policy only sees scans and property values acquired through its own choices.

## How much did the penalty matter?

Across all 2,448 adaptive decisions on the paired-XRD trajectories, positive local variance rose from **610 (24.9%) to 1,037 (42.4%)**. Before the best measured recipe had been found, activity rose from **22.4% to 48.4%**. On those same pre-optimum histories, paired XRD chose a different recipe from composition EI in 213 of 1,238 decisions (17.2%). It differed from **both** geometry and reassigned spectra in only 38 of 1,238 (3.1%), up from 16 of 1,257 (1.3%) in E216.

| Target | Active in E216 | Active in E217 | Choice differs from both local controls in E216 | In E217 |
|---|---:|---:|---:|---:|
| Kerr rotation | 3/104 | 9/98 | 0/104 | 0/98 |
| Coercivity | 173/756 | 314/723 | 14/756 | 23/723 |
| Photocurrent | 105/397 | 276/417 | 2/397 | 15/417 |

This table counts adaptive decisions before the archive maximum was observed on that policy's own path. The denominator changes as the methods visit different recipes. Comparing choices on a single common history measures which model changes the top-ranked recipe. The campaign results below allow each policy to follow its own recommendations. The optimizer receives no advance knowledge of the maximum. The pre-optimum split is an evaluator diagnostic.

## Which method found better recipes?

Regret is the archive maximum minus the best value measured by that point. Lower values are better. Each early row is the average over the indicated inclusive measurement counts, then over 24 starts. The primary comparison uses regret at count 40. Uniform geometry gives the same local features equal weights without consulting the spectra. Reassignment swaps XRD scans among acquired recipes using composition proximity.

| Target | Budget | XRD without penalty | XRD with penalty (E216) | Composition EI | Uniform geometry | Reassigned XRD |
|---|---|---:|---:|---:|---:|---:|
| Kerr rotation (mrad) | At 40 | 0 | 0 | 0 | 0 | 0 |
| Kerr rotation (mrad) | Mean 10–20 | 0.00486 | 0.006639 | 0.006266 | 0.00486 | 0.00486 |
| Kerr rotation (mrad) | Mean 13–20 | 0 | 0.0002603 | 0.0002603 | 0 | 0 |
| Coercivity (mT) | At 40 | 0.8579 | 0.9181 | 0.9504 | 0.835 | 0.8812 |
| Coercivity (mT) | Mean 10–20 | 2.514 | 2.585 | 2.569 | 2.296 | 2.5 |
| Coercivity (mT) | Mean 13–20 | 2.418 | 2.494 | 2.467 | 2.156 | 2.399 |
| Photocurrent (µA) | At 40 | 0 | 0 | 0 | 0.1677 | 0 |
| Photocurrent (µA) | Mean 10–20 | 8.12 | 6.995 | 6.669 | 7.01 | 7.435 |
| Photocurrent (µA) | Mean 13–20 | 6.574 | 5.563 | 5.177 | 5.463 | 6.09 |

![Optimization curves and paired regret gains across starts for the three properties](../studies/p5-local-xrd-penalty-ablation/regret.png)

**Coercivity.** At count 40, the unpenalized paired-XRD policy reached the exact maximum on 6/24 starts. Composition EI, geometry and the original paired policy each reached it on 4/24, and reassigned XRD on 5/24. The XRD method beat composition EI in 6 starts, tied in 12 and lost in 6. Uniform geometry had slightly lower average regret, with 4 paired wins for XRD, 16 ties and 4 losses. The average advantage over the original XRD formulation was 0.0602 mT, with an adjusted interval of [−0.505, 0.530] mT.

**Photocurrent.** Over counts 10–20, composition EI was closer to the maximum by 1.451 µA on average [0.129, 3.423]. Over the overlapping 13–20 window, the gap was 1.397 µA [0.094, 3.186] in the same direction. These were the two adjusted comparisons that excluded zero. Both early windows compared the same 24 starting sets. The direct early comparison with penalized XRD remained uncertain. Paired XRD, composition EI and reassigned XRD each found the maximum in all starts by 40, and geometry reached it in 23/24.

**Kerr rotation.** All policies found the maximum in all starts by 20. The three unpenalized local arms had identical regret over the early windows. Correct XRD pairing produced no distinct choice versus both local controls before reaching the maximum.

## Separating a flexible local model from a benefit of XRD

This table compares each method with its own earlier penalized run. Positive numbers are mean reductions in regret at 40. The final column counts starts with at least one recipe choice changed at any time through 40. These are descriptive changes.

| Target | Paired XRD | Geometry | Reassigned XRD | Paired XRD sequences changed |
|---|---:|---:|---:|---:|
| Kerr rotation (mrad) | 0 | 0 | 0 | 5/24 |
| Coercivity (mT) | 0.06021 | 0.08828 | 0.2412 | 17/24 |
| Photocurrent (µA) | 0 | -0.1677 | 0 | 24/24 |

On coercivity, uniform geometry and reassignment each improved by more on average than intact XRD after the penalty was removed. This pattern supports local flexibility as a possible explanation of the gain. The activation increase also translated into relatively few new decisions attributable to the correct scan pairing. The XRD weights distribute flexibility across nearby measured pairs. When only one such pair has positive weight, normalization cancels its absolute intensity contrast. This limitation persists for every choice of the penalty.

## Uncertainty and decision

Gains below equal comparator regret minus unpenalized paired-XRD regret. Positive favors paired XRD. The brackets use 50,000 resamples of the 24 paired start indices and Bonferroni percentile limits across 36 comparisons, targeting 95% familywise coverage. Exact ties on every start give [0, 0]. Uncertainty covers starts within the fixed archives. A penalty-suppressed XRD gain requires favorable lower limits against all four comparators on the same target and window. Every lower limit was at or below zero.

| Target | Budget | Gain vs E216 XRD | Gain vs composition | Gain vs geometry | Gain vs reassignment |
|---|---|---:|---:|---:|---:|
| Kerr rotation (mrad) | At 40 | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] |
| Kerr rotation (mrad) | Mean 10–20 | 0.00178 [0, 0.007208] | 0.001407 [0, 0.005773] | 0 [0, 0] | 0 [0, 0] |
| Kerr rotation (mrad) | Mean 13–20 | 0.0002603 [0, 0.001302] | 0.0002603 [0, 0.001302] | 0 [0, 0] | 0 [0, 0] |
| Coercivity (mT) | At 40 | 0.06021 [-0.5054, 0.5303] | 0.09251 [-0.2576, 0.4987] | -0.02293 [-0.4928, 0.3992] | 0.02328 [-0.154, 0.1947] |
| Coercivity (mT) | Mean 10–20 | 0.07071 [-0.142, 0.3994] | 0.05516 [-0.1724, 0.3949] | -0.2175 [-1.192, 0.1951] | -0.01358 [-0.1248, 0.05878] |
| Coercivity (mT) | Mean 13–20 | 0.07565 [-0.1192, 0.4] | 0.04903 [-0.1707, 0.3976] | -0.2614 [-1.34, 0.1715] | -0.01867 [-0.1716, 0.08082] |
| Photocurrent (µA) | At 40 | 0 [0, 0] | 0 [0, 0] | 0.1677 [0, 0.8386] | 0 [0, 0] |
| Photocurrent (µA) | Mean 10–20 | -1.125 [-3.16, 0.2456] | -1.451 [-3.423, -0.1288] | -1.11 [-3.346, 0.3486] | -0.6855 [-2.977, 0.5439] |
| Photocurrent (µA) | Mean 13–20 | -1.012 [-2.686, 0.09484] | -1.397 [-3.186, -0.09395] | -1.111 [-3.425, 0.4234] | -0.4843 [-2.047, 0.7388] |

**Close this local XRD weighting approach.** The extra penalty constrained activation and changed the search, but removing it gave no evidence of a reproducible XRD-specific advantage on these development archives. This conclusion applies to the current representation of pairwise spectral distances, with the fixed GP and acquisition rule tested here.

## Verification and files

Independent verification covered 288 complete paths, including 72 reused controls. The auditor checked all 7,344 fresh adaptive measurements and their strength fits, reconstructed the original penalized score grids, and matched 967 of 967 expected-improvement selections with independent GP refits. The verifier also recomputed the 36 adjusted comparisons.

[Audit](../studies/p5-local-xrd-penalty-ablation/independent-audit.json) · [Paired start table](../studies/p5-local-xrd-penalty-ablation/paired.csv) · [Policy curves and uncertainty](../studies/p5-local-xrd-penalty-ablation/campaign-summary.json) · [Reproduction](../studies/p5-local-xrd-penalty-ablation/REPRODUCE.md) · [Frozen model](../studies/p5-local-xrd-penalty-ablation/local_contrast_gp.py)
