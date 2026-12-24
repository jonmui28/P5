# Experiment 218: Where does CAMEO gain or lose measurements against composition-only search?

- Experiment number: **218**
- Experiment key: `study:p5-cameo-stage-attribution`
- Status: `science_complete`
- [Original report](../studies/p5-cameo-stage-attribution/FINDINGS.md)
- Original report SHA-256: `96ede6beb8171cfc9bc8fe20405d7a7e62cfe0c4a6dbe402b9bb3a745dc104db`


**Experiment 218 isolated a loss during CAMEO’s regional property search.** After identical phase mapping, switching to global composition GP-EI reduced mean regret at measurement 40 from 2.145 to 0.149 µA for photocurrent and from 1.106 to 0.537 mT for coercivity. Starting EI immediately gave 0.549 µA and 0.919 mT. The two EI variants remained statistically unresolved. For Kerr rotation, immediate EI reached the exact optimum by 20 from 23 of 24 starts, versus 4 for CAMEO. Correct XRD assignments changed decisions without a supported regret advantage over local swaps. Keep composition EI as the reference on these two libraries. This comparison finds no reliable net gain from CAMEO within 40 measurements.

## What changed when the phase map was ready?

**Photocurrent offers the clearest test.** The policies had identical measured recipes, properties and scans when the map was ready. Continuing with composition-only expected improvement (EI) then reached the maximum on 22 of 24 starts, compared with 9 for the full CAMEO controller. On 15 starts the EI continuation achieved a better final incumbent, and the other nine tied. Full CAMEO never finished ahead in this paired comparison. Its mean shortfall was 1.995 µA larger, with an adjusted interval of 0.839 to 3.226 µA. This places the loss after mapping. Early mapping yielded a small numerical advantage by count 40 under global EI, but the interval for that advantage spanned zero.

**Coercivity showed the same later cost.** All 24 starts still had room to improve at the switch. Given the same measured history, global EI finished ahead on 17 starts, tied on four and behind on three. Its mean advantage was 0.569 mT, with an adjusted interval of 0.077 to 1.256 mT. The comparison between the complete CAMEO campaign and immediate EI was inconclusive. The two stages partly offset one another in the sample means.

**Kerr rotation exposes an early cost that disappears at 40.** Immediate EI was already only 0.0167 mrad from the measured maximum at the matched switch, versus 0.195 mrad for the mapping campaigns. Mapping delayed improvement, and the regional policy added to that delay. Switching to EI after mapping recovered part of the gap, reaching the maximum from 16 starts by measurement 20. Every policy reached it from all 24 starts by 40.

**Diffraction influenced the search.** Exchanging acquired scans between nearby recipes changed the first property choice in 21 Kerr, 10 coercivity and 12 photocurrent campaigns. All 72 paired trajectories eventually diverged. Across the three targets and three windows, every adjusted interval for the gain from correct local XRD pairing included zero. These data distinguish a change in the chosen compositions from an improvement in the best measured property. The comparison leaves the value of broader phase information open because nearby swaps can preserve broad structure and both searches used the intact mapping history.

For a campaign on these archives, start with global composition EI. The regional strategy combines a restricted candidate set, separate property models, uncertainty weighting and a boundary preference. This comparison cannot assign the observed loss to a single component. A future structural policy would need to show that it improves choices while retaining access to promising compositions across the entire library. These results provide no advance rule for choosing a new dataset on which CAMEO will win.

![Regret trajectories and paired policy gains for the three targets](../studies/p5-cameo-stage-attribution/regret.png)

## Four searches from each starting set

We replayed 24 starting sets per target. Fe–Co–Ni provides 921 measured compositions and two magnetic properties with shared initial points and diffraction. Bi–Cu–V provides 288 compositions on plate 3928 with photocurrent at 1.15 V vs RHE. Those are two experimental libraries. The optimizer sees compositions in advance. Each selection reveals the corresponding measured property, and the structural policies also receive its measured XRD. All methods pay for the same six initial measurements and finish at 40 unique compositions. [E215 data and controller provenance](../studies/p5-cameo-experimental-boundaries/FINDINGS.md)

1. **Immediate EI** fits a global Gaussian process on two Cartesian coordinates of the composition triangle. At each step it uses the measured property values to refit the model and picks the largest expected improvement among unmeasured recipes. We reused every original E215 EI choice.
2. **Mapping then EI** buys exactly the same compositions as CAMEO until CAMEO switches to optimizing the property. It then applies the same global EI rule, keeping every property measured while mapping. This comparison shows what the early choices were worth even after a global optimizer had time to use them.
3. **Full CAMEO** uses measured XRD to infer regions and switches when the released controller judges the partition sufficiently stable. It fits composition GPs within predicted regions, prioritizes a promising region and uses an upper confidence bound with a boundary preference. The regional comparison changes all these decisions together. We used the E215 release settings and library-size convention without an external prior. These campaigns test transfer to measured archives under P5's initialization and budget. The original Ge–Sb–Te optical prior enters none of them. [Controller implementation and checks](../studies/p5-cameo-archive-replay/CAMEO-IMPLEMENTATION-AUDIT.md)
4. **Reassigned XRD** keeps the same mapping history. Starting at the first property choice, each refit exchanges acquired scans between disjoint nearest composition neighbors. Any unpaired site keeps its own scan. Measured properties stay with their original sites. This tests whether the exact local assignment matters once the mapping decisions are already paid for. Nearby samples can still have similar diffraction.

## How close did each search get?

Simple regret is the best measured value in the complete archive minus the best value found so far. **Lower is better.** Each column uses the target's physical units. The two early windows average the best-so-far gap at each inclusive measurement count. Starts that found the maximum early remain in the comparison.

| Target | Count | Immediate EI | Mapping then EI | Full CAMEO | Reassigned XRD |
|---|---:|---:|---:|---:|---:|
| Kerr rotation (mrad) | 40 | 0 | 0 | 0 | 0 |
| Kerr rotation (mrad) | 10–20 | 0.0248 | 0.1354 | 0.1735 | 0.1572 |
| Kerr rotation (mrad) | 13–20 | 0.01421 | 0.1056 | 0.1574 | 0.1353 |
| Coercivity (mT) | 40 | 0.9192 | 0.537 | 1.106 | 1.095 |
| Coercivity (mT) | 10–20 | 2.367 | 2.043 | 2.312 | 2.231 |
| Coercivity (mT) | 13–20 | 2.223 | 1.678 | 2.04 | 1.929 |
| Photocurrent (µA) | 40 | 0.5494 | 0.1493 | 2.145 | 1.553 |
| Photocurrent (µA) | 10–20 | 12.4 | 13.38 | 13.26 | 11.05 |
| Photocurrent (µA) | 13–20 | 11.04 | 12.42 | 12.21 | 9.389 |

The following counts show how many of 24 starts reached the measured maximum by measurement 20 and by measurement 40, respectively.

| Target | Immediate EI | Mapping then EI | Full CAMEO | Reassigned XRD |
|---|---:|---:|---:|---:|
| Kerr rotation | 23 / 24 | 16 / 24 | 4 / 24 | 4 / 24 |
| Coercivity | 2 / 5 | 2 / 5 | 0 / 1 | 0 / 1 |
| Photocurrent | 9 / 21 | 6 / 22 | 2 / 9 | 2 / 13 |

## Where did the gain come from?

Each entry gives a mean paired reduction in regret and its adjusted interval. **Positive favors the named contribution.** The mapping column compares mapping then EI with immediate EI. Regional search compares full CAMEO with mapping then EI after exactly the same history. The pairing column compares full CAMEO with reassigned XRD. The overall gain against immediate EI equals the mapping gain plus the regional gain on each start, before rounding. Pairing is a separate control.

| Target | Count | Mapping | Regional search | Correct XRD pairing | Overall CAMEO gain |
|---|---:|---:|---:|---:|---:|
| Kerr rotation | 40 | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] |
| Kerr rotation | 10–20 | -0.1106 [-0.1562, -0.06029] | -0.03807 [-0.07042, -0.01223] | -0.01622 [-0.04922, 0.009745] | -0.1487 [-0.1982, -0.09047] |
| Kerr rotation | 13–20 | -0.09136 [-0.141, -0.04011] | -0.05178 [-0.09579, -0.01654] | -0.02201 [-0.0671, 0.01361] | -0.1431 [-0.195, -0.08135] |
| Coercivity | 40 | 0.3823 [-0.265, 1.563] | -0.5687 [-1.256, -0.07727] | -0.01077 [-0.83, 0.5923] | -0.1865 [-1.099, 1.003] |
| Coercivity | 10–20 | 0.3235 [-0.9317, 1.854] | -0.2686 [-0.7367, 0.01979] | -0.08047 [-0.2661, 0.02223] | 0.05493 [-1.357, 1.688] |
| Coercivity | 13–20 | 0.5448 [-0.8801, 2.236] | -0.362 [-0.9899, 0.02721] | -0.1106 [-0.3659, 0.03056] | 0.1828 [-1.352, 2.008] |
| Photocurrent | 40 | 0.4 [-0.2986, 1.553] | -1.995 [-3.226, -0.8392] | -0.5917 [-2.223, 1.168] | -1.595 [-2.853, -0.46] |
| Photocurrent | 10–20 | -0.9827 [-8.01, 6.893] | 0.1197 [-2.237, 3.078] | -2.215 [-6.841, 0.7543] | -0.8629 [-7.647, 6.76] |
| Photocurrent | 13–20 | -1.374 [-9.204, 6.8] | 0.2012 [-3.041, 4.264] | -2.825 [-8.621, 1.038] | -1.173 [-8.332, 6.548] |

Uncertainty reflects the choice of starting recipes on these fixed libraries. We used 50,000 matched bootstrap resamples with shared indices for the linked Fe–Co–Ni targets. Percentile tails use 0.05 divided by twice the 36 planned comparisons. Early windows overlap. The archived substitution below uses the same draws. The design requires support against both the common-history EI continuation and the reassignment control to claim an XRD-specific benefit. Net benefit also requires beating immediate EI at that endpoint. [Original design](../studies/p5-cameo-stage-attribution/DESIGN.md)

## What happened at the switch?

The first property count includes the new choice. Remaining headroom is the mean regret immediately before that choice. Each EI comparator has paid the identical number of measurements for that start. A positive mapping cost means EI had found a better incumbent on average by then. This switch diagnostic and the later effect of those mapping choices under a common EI continuation answer different questions.

| Target | Median first property count | Starts with room to improve | Mapping regret | Same-count EI regret | Mapping cost |
|---|---:|---:|---:|---:|---:|
| Kerr rotation (mrad) | 16 | 24 | 0.1947 | 0.01674 | 0.178 |
| Coercivity (mT) | 16 | 24 | 2.238 | 2.328 | -0.08978 |
| Photocurrent (µA) | 14 | 23 | 14.94 | 13.22 | 1.723 |

The first four columns below count changes on a shared history at the first property fit. The last two count divergence at any later point including the switch. Each denominator is 24. Partition comparisons ignore numeric label names. The eligibility check counts changes in which recipes the regional controller considered.

| Target | Changed phase map | Changed eligible recipes | Changed first choice | Changed first choice with room | Paths split before optimum | Paths ever split |
|---|---:|---:|---:|---:|---:|---:|
| Kerr rotation | 24 | 24 | 21 | 21 | 24 | 24 |
| Coercivity | 24 | 23 | 10 | 10 | 24 | 24 |
| Photocurrent | 22 | 22 | 12 | 11 | 23 | 24 |

## Native replay and sensitivity

The original worker stopped one comparison after panel 04 completed its 40 native choices. At measurement 36 the replay chose recipe 596 and the archive chose 721. Both had already reached the optimum. We kept the full paid history and separately recorded the first completed comparison after review. The released graph-cut code seeds its own random ordering from the clock. Restoring the MATLAB generator leaves that variability in play, so a changed query alone cannot establish an XRD effect. [Retained amendment](../studies/p5-cameo-stage-attribution/AMENDMENT.md) · [Independent review](../studies/p5-cameo-stage-attribution/amendment-review.md)

All 72 native histories agree with E215 through the first property choice. 71 match every recipe through 40. The final best value changed on 0 starts. The sensitivity table replaces the current intact CAMEO path with the archived E215 path on all 72 comparisons. The mapping and EI policies are identical in both calculations. [Individual discrepancies](../studies/p5-cameo-stage-attribution/campaign-summary.json)

| Target | Count | Regional search | Correct XRD pairing | Overall CAMEO gain |
|---|---:|---:|---:|---:|
| Kerr rotation | 40 | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] |
| Kerr rotation | 10–20 | -0.03807 [-0.07042, -0.01223] | -0.01622 [-0.04922, 0.009745] | -0.1487 [-0.1982, -0.09047] |
| Kerr rotation | 13–20 | -0.05178 [-0.09579, -0.01654] | -0.02201 [-0.0671, 0.01361] | -0.1431 [-0.195, -0.08135] |
| Coercivity | 40 | -0.5687 [-1.256, -0.07727] | -0.01077 [-0.83, 0.5923] | -0.1865 [-1.099, 1.003] |
| Coercivity | 10–20 | -0.2686 [-0.7367, 0.01979] | -0.08047 [-0.2661, 0.02223] | 0.05493 [-1.357, 1.688] |
| Coercivity | 13–20 | -0.362 [-0.9899, 0.02721] | -0.1106 [-0.3659, 0.03056] | 0.1828 [-1.352, 2.008] |
| Photocurrent | 40 | -1.995 [-3.226, -0.8392] | -0.5917 [-2.223, 1.168] | -1.595 [-2.853, -0.46] |
| Photocurrent | 10–20 | 0.1197 [-2.237, 3.078] | -2.215 [-6.841, 0.7543] | -0.8629 [-7.647, 6.76] |
| Photocurrent | 13–20 | 0.2012 [-3.041, 4.264] | -2.825 [-8.621, 1.038] | -1.173 [-8.332, 6.548] |

## Evidence

The independent verifier checked 288 histories, 9,792 adaptive choices and the corresponding measured properties. It reconstructed the local scan reassignments, inspected the pre-fit state and eligible regional scores, and recomputed the paired estimates and uncertainty limits. The results describe variation across starts on two previously examined experimental libraries. They leave transfer to a new materials system open.

[Independent audit](../studies/p5-cameo-stage-attribution/independent-audit.json) · [Paired starts](../studies/p5-cameo-stage-attribution/paired.csv) · [Numerical results](../studies/p5-cameo-stage-attribution/campaign-summary.json) · [Reproduction and archived trajectories](../studies/p5-cameo-stage-attribution/REPRODUCE.md)
