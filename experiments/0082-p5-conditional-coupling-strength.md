# Experiment 82: Does stronger conditional coupling improve final regret on four-batch data?

- Experiment number: **82**
- Experiment key: `study:p5-conditional-coupling-strength`
- Status: `science_complete`
- [Original report](../studies/p5-conditional-coupling-strength/FINDINGS.md)
- Original report SHA-256: `e3a90cab2a67cfe77ddfd3445a0d30d3abea92dd44b1f49288da935f5520650b`

Experiment 82 compared 0.80 and 0.96 coupling on 2,048 matched synthetic worlds. The increase in coupling added +0.0231 in mean final-regret gain with known coupling and +0.0300 with learned coupling. Both paired 95% intervals excluded zero. At 0.96, gains over composition EI were +0.0586 for known coupling and +0.0531 for learned coupling. The registered joint strength and practical-gain criterion was unresolved for known coupling and unresolved for learned coupling at the 0.05 margin.

![Paired effects measured after 20 property observations](../studies/p5-conditional-coupling-strength/e82_results.png)

| Policy | Mean final regret in generating target SD units |
|---|---:|
| Composition EI | 0.18267 |
| Known coupling 0.80 | 0.14711 |
| Learned coupling 0.80 | 0.15953 |
| Known coupling 0.96 | 0.12403 |
| Learned coupling 0.96 | 0.12955 |
| Known zero | 0.18267 |
| Learned independent | 0.19255 |

| Contrast | Estimate | Paired pointwise 95% interval |
|---|---:|---:|
| 0.80 · Known, gain over composition | +0.03556 | [+0.02230, +0.04908] |
| 0.80 · Learned, gain over composition | +0.02314 | [+0.00909, +0.03703] |
| 0.80 · Known, gain over independent source | +0.03556 | [+0.02230, +0.04908] |
| 0.80 · Learned, gain over independent source | +0.03303 | [+0.01878, +0.04717] |
| 0.80 · Known minus learned direct gain | +0.01242 | [+0.00285, +0.02242] |
| 0.80 · Known minus learned pairing gain | +0.00254 | [-0.01287, +0.01834] |
| 0.96 · Known, gain over composition | +0.05864 | [+0.04481, +0.07252] |
| 0.96 · Learned, gain over composition | +0.05312 | [+0.03929, +0.06694] |
| 0.96 · Known, gain over independent source | +0.05864 | [+0.04481, +0.07252] |
| 0.96 · Learned, gain over independent source | +0.06300 | [+0.04842, +0.07771] |
| 0.96 · Known minus learned direct gain | +0.00552 | [-0.00194, +0.01296] |
| 0.96 · Known minus learned pairing gain | -0.00436 | [-0.01826, +0.00942] |
| Known zero, gain over composition | +0.00000 | [+0.00000, +0.00000] |
| Learned independent, gain over composition | -0.00988 | [-0.02220, +0.00233] |
| 0.96 minus 0.80, known direct gain | +0.02308 | [+0.01370, +0.03251] |
| 0.96 minus 0.80, learned direct gain | +0.02998 | [+0.01999, +0.04050] |
| 0.96 minus 0.80, known pairing gain | +0.02308 | [+0.01370, +0.03251] |
| 0.96 minus 0.80, learned pairing gain | +0.02998 | [+0.01999, +0.04050] |

The joint criterion requires both gains at 0.96 to clear 0.05 and both strength increments to clear zero. The intervals share worlds and comparisons. The two increments have the same estimand for each policy because the baseline and independent controls are shared across strengths. The known-zero policy reproduced composition EI's complete trajectory in every world. The learned-independent comparison quantifies the contribution of null-source fitting to the learned pairing gain.

The registered estimation-bottleneck conjunction at 0.96 was unresolved. The direct known-minus-learned contrast measures the effect of fitting coupling within the informative condition. The pairing gap incorporates both informative and independent conditions.

Within each synthetic world, both strengths shared the target, six starting measurements, and long-range innovations. Changing the mixing coefficient left the marginal source covariance fixed. All arms used 20 property measurements and saw a structural value only after committing to that site. Public HTEM composition geometry anchored the four-batch design. The result concerns this generated readout, with EI and a specified coupling fit. Transfer to measured XRD remains untested here. [Design](../studies/p5-conditional-coupling-strength/DESIGN.md) · [Independent review](../studies/p5-conditional-coupling-strength/POST_RUN_REVIEW.md)

The native results-analysis and next-experiment components selected this test after E81. [Factory role record](../studies/p5-conditional-coupling-strength/FACTORY_PROPOSAL.json) · [Terminal result evidence](../studies/p5-conditional-coupling-strength/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0082-conditional-coupling-strength.zip)
