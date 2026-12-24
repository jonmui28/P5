# Experiment 216: Do local XRD contrasts improve the search beyond composition and geometry?

- Experiment number: **216**
- Experiment key: `study:p5-local-xrd-contrasts`
- Status: `science_complete`
- [Original report](../studies/p5-local-xrd-contrasts/FINDINGS.md)
- Original report SHA-256: `cbc7184d18da87bceff26ae19f3f8abdf9f01bf15684a602b2a51f370272f325`

**Paired XRD did not establish a reduction in optimization regret on any of the three measured targets.** By measurement 40, all four policies found the exact archive maximum in all 24 starts for Kerr rotation and all 24 starts for photocurrent. For coercivity the XRD-weighted model finished 0.0323 mT closer to the maximum on average than composition EI. The same local model with uniform weights captured most of that difference. Its mean gap to correctly paired XRD was 0.0051 mT.

## What changed in the model

Composition chooses the recipe. After each selection the evaluator discloses its property and diffraction scan. For two nearby measured recipes, a large difference in their normalized spectra lets the property model fit a sharper local change along the line connecting the two compositions. The observed properties supply the direction of that change. Expected improvement (EI) selects every recipe after the six shared starting measurements. The GP can turn the correction off at each decision. The experiment uses row-normalized measured XRD as the descriptor.

The agents ran 24 matched starts per target on 921 Fe–Co–Ni recipes and 288 Bi–Cu–V recipes on plate 3928. These are the same measured sites and six-recipe starts as Experiment 215. Kerr rotation and coercivity share one library. Each of the 288 campaigns measured 40 distinct recipes. All four policies use the same fitted composition GP. The geometry control gives all nearby pairs equal weight. The reassignment control swaps acquired spectra between nearby compositions and recalculates the weights. Comparing against both isolates the contribution of placing each scan with its actual recipe. The fitted composition baseline here uses the frozen Python prototype and differs from E215's MATLAB fit. [Prior study](../studies/p5-cameo-experimental-boundaries/FINDINGS.md) · [Frozen protocol](../studies/p5-local-xrd-contrasts/DESIGN.md) · [Independent review](../studies/p5-local-xrd-contrasts/independent-review.md)

## Measured campaign performance

Simple regret is the difference between the best property in the measured archive and the best value found by that count. Lower is better. The early rows average all counts in each inclusive window. The primary endpoint is measurement 40.

| Property | Budget | Paired XRD | Composition EI | Local geometry | Reassigned XRD |
|---|---|---:|---:|---:|---:|
| Kerr rotation (mrad) | Mean 10–20 | 0.006639 | 0.006266 | 0.006639 | 0.006639 |
| Kerr rotation (mrad) | Mean 13–20 | 0.0002603 | 0.0002603 | 0.0002603 | 0.0002603 |
| Kerr rotation (mrad) | At 40 | 0 | 0 | 0 | 0 |
| Coercivity (mT) | Mean 10–20 | 2.585 | 2.569 | 2.501 | 2.587 |
| Coercivity (mT) | Mean 13–20 | 2.494 | 2.467 | 2.382 | 2.498 |
| Coercivity (mT) | At 40 | 0.9181 | 0.9504 | 0.9233 | 1.122 |
| Photocurrent (µA) | Mean 10–20 | 6.995 | 6.669 | 6.995 | 6.995 |
| Photocurrent (µA) | Mean 13–20 | 5.563 | 5.177 | 5.563 | 5.563 |
| Photocurrent (µA) | At 40 | 0 | 0 | 0 | 0 |

![Mean regret over matched starts with point estimates and simultaneous intervals for all three comparisons on each target](../studies/p5-local-xrd-contrasts/regret.png)

## How much can be attributed to the spectra?

Positive gains mean paired XRD found a better material. The brackets show paired bootstrap intervals adjusted jointly for the 27 comparisons. Each estimate resamples 24 starting sets within an archive using 50,000 shared draws. Every interval contains zero. An interval of [0, 0] records identical regret across every sampled start at that endpoint. These intervals describe sensitivity to starting recipes on these two fixed archives.

| Property | Budget | Gain over composition EI | Gain over local geometry | Gain over reassigned XRD |
|---|---|---:|---:|---:|
| Kerr rotation (mrad) | Mean 10–20 | -0.0003729 [-0.001308, 0] | 0 [0, 0] | 0 [0, 0] |
| Kerr rotation (mrad) | Mean 13–20 | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] |
| Kerr rotation (mrad) | At 40 | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] |
| Coercivity (mT) | Mean 10–20 | -0.01555 [-0.1315, 0.09667] | -0.08328 [-0.4068, 0.001364] | 0.002939 [0, 0.01424] |
| Coercivity (mT) | Mean 13–20 | -0.02662 [-0.1876, 0.1024] | -0.1114 [-0.5562, 0.001875] | 0.004041 [0, 0.01958] |
| Coercivity (mT) | At 40 | 0.0323 [-0.2149, 0.4185] | 0.005133 [-0.05754, 0.06505] | 0.2043 [0, 0.6682] |
| Photocurrent (µA) | Mean 10–20 | -0.326 [-1.508, 0] | 0 [0, 0] | 0 [0, 0] |
| Photocurrent (µA) | Mean 13–20 | -0.3852 [-1.758, 0] | 0 [0, 0] | 0 [0, 0] |
| Photocurrent (µA) | At 40 | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] |

For **coercivity**, the primary comparison with composition EI had 2 wins, 20 ties and 2 losses in 24 matched starts. Against geometry the split was 2 wins, 21 ties and 1 loss. Correctly paired XRD improved on reassigned spectra in 5 starts and tied in 19, with a lower interval endpoint of zero. This pattern is compatible with some cost to disturbing the spectra. It gives weak evidence for a benefit over simply modeling local changes using composition.

For **Kerr rotation and photocurrent**, all four methods exhausted the available headroom by measurement 40. Over counts 10–20, paired XRD lost to composition EI on two starts and tied on the other 22 for each target. The two local controls had identical paired regret to the intact arm on those early windows. A change in selected recipes can leave best-so-far performance unchanged.

## Did XRD change decisions while improvement was possible?

The local term was active on 610 of 2,448 selections along the paired-XRD histories. On 590 of those 610 decisions, the XRD-weighted covariance features differed from both controls. Reassignment changed the normalized feature Gram matrix in 2,248 of 2,448 histories. The optimizer picked a different recipe from the uniform geometry model 77 times and from reassigned XRD 63 times on identical histories. In 32 decisions the intact selection differed from **both** local controls. These are comparisons on the same evidence at a given step. The regret tables above compare the four independently evolving policies.

| Property | Active correction | Choice differs from composition | From geometry | From reassigned XRD | Differs from both local controls before finding the maximum | Differs from both after finding it |
|---|---:|---:|---:|---:|---:|---:|
| Kerr rotation | 5/816 | 4 | 2 | 1 | 0/104 | 1 |
| Coercivity | 192/816 | 70 | 40 | 29 | 14/756 | 4 |
| Photocurrent | 413/816 | 137 | 35 | 33 | 2/397 | 11 |

The split by time of finding the optimum is an exploratory analysis of the archived trajectories. Only **16 of 1,257** decisions taken while improvement remained possible differed from both local controls. Another 16 occurred after the maximum was already observed. The structural weights often changed the model, yet rarely produced a distinct choice while the property could still improve. This result applies to the signed local representation, its fixed shrinkage rule and these measured archives. The study supplies no validated rule for anticipating a structural gain on a fresh library.

## Verification

An independent agent checked 72 matched panels and 288 complete histories with 9,792 adaptive measurements. It separately refit 952 GP decisions, matched all 952 EI maxima, and recomputed the 27 paired estimates and intervals. [Audit receipt](../studies/p5-local-xrd-contrasts/independent-audit.json) · [Paired start results](../studies/p5-local-xrd-contrasts/paired.csv) · [Full curves and intervals](../studies/p5-local-xrd-contrasts/campaign-summary.json) · [Reproduction guide](../studies/p5-local-xrd-contrasts/REPRODUCE.md)
