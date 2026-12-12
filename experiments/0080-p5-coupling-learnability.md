# Experiment 80: Can EI learn useful structural coupling within twenty measurements?

- Experiment number: **80**
- Experiment key: `study:p5-coupling-learnability`
- Status: `science_complete`
- [Original report](../studies/p5-coupling-learnability/FINDINGS.md)
- Original report SHA-256: `dd0b6890979a277fae80924d9950a700de478eaa19b8e6507628c8c995886eb5`

Experiment 80 completed 4,096 independent synthetic worlds and 20,480 full-budget replays. With known coupling, the coupled source changed mean final regret by -0.0009 versus composition EI. Fitting coupling from acquired observations raised mean regret by 0.0026. Known capability was excluded at the registered 0.05 threshold, and learned benefit was excluded at the registered 0.05 threshold.

![Paired final-regret effects after 20 observations](../studies/p5-coupling-learnability/e80_results.png)

| Policy | Mean final regret in generating target SD units |
|---|---:|
| Composition EI | 0.01194 |
| Known coupling, informative source | 0.01100 |
| Learned coupling, informative source | 0.01454 |
| Known zero coupling | 0.01194 |
| Learned coupling, independent source | 0.01487 |

| Contrast | Estimate | Paired pointwise 95% interval |
|---|---:|---:|
| Known coupled improvement | +0.00094 | [-0.00086, +0.00276] |
| Learned coupled improvement | -0.00261 | [-0.00479, -0.00045] |
| Known independent improvement | +0.00000 | [+0.00000, +0.00000] |
| Learned independent improvement | -0.00293 | [-0.00523, -0.00072] |
| Known pairing benefit | +0.00094 | [-0.00086, +0.00276] |
| Learned pairing benefit | +0.00032 | [-0.00209, +0.00273] |
| Known minus learned pairing benefit | +0.00062 | [-0.00220, +0.00340] |
| Known minus learned, coupled only | +0.00355 | [+0.00161, +0.00550] |

Composition EI had mean final regret 0.01194. Because regret is nonnegative, this is the largest mean gain any policy could achieve relative to the same baseline on these worlds. It is below the registered 0.05 margin.

The registered estimation-bottleneck criterion was not met. The direct coupled comparison favored known coupling, the interval for the pairing-benefit difference spanned zero, and known 0.05 capability was excluded. The direct coupled comparison separates a learning penalty from harm when a learned policy fits an independent source. Known-zero-coupling EI exactly reproduced the composition-only trajectory in every world.

The replay uses measured composition geometry from HTEM 10793 and entirely synthetic property fields and scalar structural readouts. Both source conditions have the same marginal process and share the target, and all five policies share six initial sites and the full 20-measurement horizon. The known-coupling policy uses the true parameter as a benchmark. The learned policy estimates one parameter from its own acquired history. This compares the registered learning procedure for one synthetic law, including coupling uncertainty that a plug-in fit may discard. [Design](../studies/p5-coupling-learnability/DESIGN.md) · [Independent review](../studies/p5-coupling-learnability/POST_RUN_REVIEW.md)

The native results-analysis and next-experiment components selected this study based on the E79 evidence. The audited final-regret output passes to the same components for the next design. [Factory role record](../studies/p5-coupling-learnability/FACTORY_PROPOSAL.json) · [Terminal result evidence](../studies/p5-coupling-learnability/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0080-coupling-learnability.zip)
