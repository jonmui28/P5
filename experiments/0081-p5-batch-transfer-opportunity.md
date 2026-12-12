# Experiment 81: Can acquired structural coupling help when target variation spans independent batches?

- Experiment number: **81**
- Experiment key: `study:p5-batch-transfer-opportunity`
- Status: `science_complete`
- [Original report](../studies/p5-batch-transfer-opportunity/FINDINGS.md)
- Original report SHA-256: `9a43af00c5abdae3e7e9969970fae053eb7f18cbaed8953db8b59693cb743a92`

Experiment 81 completed 4,096 independent synthetic worlds and 20,480 full-budget replays. With known coupling, the coupled source changed mean final regret by -0.0360 versus composition EI. Fitting coupling from acquired observations lowered mean regret by 0.0213. Known capability was excluded at the registered 0.05 threshold, and learned benefit was excluded at the registered 0.05 threshold.

![Paired final-regret effects after 20 observations](../studies/p5-batch-transfer-opportunity/e81_results.png)

| Policy | Mean final regret in generating target SD units |
|---|---:|
| Composition EI | 0.18326 |
| Known coupling, informative source | 0.14727 |
| Learned coupling, informative source | 0.16193 |
| Known zero coupling | 0.18326 |
| Learned coupling, independent source | 0.20853 |

| Contrast | Estimate | Paired pointwise 95% interval |
|---|---:|---:|
| Known coupled improvement | +0.03600 | [+0.02651, +0.04547] |
| Learned coupled improvement | +0.02133 | [+0.01223, +0.03043] |
| Known independent improvement | +0.00000 | [+0.00000, +0.00000] |
| Learned independent improvement | -0.02527 | [-0.03393, -0.01679] |
| Known pairing benefit | +0.03600 | [+0.02651, +0.04547] |
| Learned pairing benefit | +0.04660 | [+0.03653, +0.05668] |
| Known minus learned pairing benefit | -0.01060 | [-0.02173, +0.00053] |
| Known minus learned, coupled only | +0.01466 | [+0.00760, +0.02170] |

Composition EI had mean final regret 0.18326. Because regret is nonnegative, this is the largest mean gain any policy could achieve relative to the same baseline on these worlds. The baseline therefore left enough measured opportunity to test the registered 0.05 margin.

The registered estimation-bottleneck criterion was not met. See the direct coupled and pairing-gap intervals for the individual components of the decision. The learned pairing estimate includes the deterioration caused by fitting the independent source. Its direct gain over composition is the separate test of improved optimization. Known-zero-coupling EI exactly reproduced the composition-only trajectory in every world.

This replay uses public composition geometry from HTEM 10793 and entirely synthetic properties and structural readouts. Four fixed interleaved groups have independent latent variation across group boundaries, with unchanged covariance within each group. All policies know the public batch labels. E81 also covers every batch in its initial design. Compared with E80, both the joint law and the initial design changed. Both source conditions have the same marginal process and share the target, and all five policies share six initial sites and the full 20-measurement horizon. The known-coupling policy uses the true parameter as a benchmark. The learned policy estimates one parameter from its own acquired history. This compares the registered learning procedure for one synthetic law, including coupling uncertainty that a plug-in fit may discard. [Design](../studies/p5-batch-transfer-opportunity/DESIGN.md) · [Independent review](../studies/p5-batch-transfer-opportunity/POST_RUN_REVIEW.md)

The native results-analysis and next-experiment components selected this study based on the E80 evidence. The audited final-regret output passes to the same components for the next design. [Factory role record](../studies/p5-batch-transfer-opportunity/FACTORY_PROPOSAL.json) · [Terminal result evidence](../studies/p5-batch-transfer-opportunity/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0081-batch-transfer-opportunity.zip)
