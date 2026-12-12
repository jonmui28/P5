# Experiment 94: Can six acquired pairs choose a useful structural fitting scope?

- Experiment number: **94**
- Experiment key: `study:p5-six-pair-prospective-scope`
- Status: `science_complete`
- [Original report](../studies/p5-six-pair-prospective-scope/FINDINGS.md)
- Original report SHA-256: `f9a5c614c52bb4871fdb941ab8a4aa786b1b9b8ca0f51834396c73c3a16709d4`

Experiment 94 tested the six-pair scope rule in 1,024 paired synthetic worlds. With both sign regimes weighted equally, its mean gains over full pooling and separate fits were +0.01389 and +0.00885 target SD. The registered advantage over both fixed fits was supported. The joint practical criterion was supported under uniform signs and unresolved under mixed signs.

![Paired final-regret gains for the six-pair scope rule](../studies/p5-six-pair-prospective-scope/e94_results.png)

Points show mean paired gains with pointwise 95% whole-world percentile intervals. Positive gains favor the scope rule in the figure. The dashed line marks 0.05 target SD in the practical panel.

The rule gained -0.01013 target SD over full pooling within the uniform regime and -0.00521 over separate fitting within the mixed regime. Its equal-regime advantage reflects the comparison with a single fixed scope used across both regimes.

| Policy | Uniform signs final regret | Mixed signs final regret | Equal-regime mean |
|---|---:|---:|---:|
| Composition EI | 0.21562 | 0.21562 | 0.21562 |
| Known loadings | 0.12568 | 0.12568 | 0.12568 |
| Known zero with independent source | 0.21562 | 0.21562 | 0.21562 |
| Full pooling | 0.13066 | 0.20682 | 0.16874 |
| Full pooling with independent source | 0.21509 | 0.22624 | 0.22066 |
| Separate fits | 0.16370 | 0.16370 | 0.16370 |
| Separate fits with independent source | 0.21760 | 0.21760 | 0.21760 |
| Six-pair scope rule | 0.14079 | 0.16892 | 0.15485 |
| Six-pair scope rule with independent source | 0.21455 | 0.22394 | 0.21925 |

| Sign regime | Source | Chose separate fitting after six pairs |
|---|---|---:|
| Uniform signs | Independent | 591 / 1,024 |
| Uniform signs | Informative | 217 / 1,024 |
| Mixed signs | Independent | 587 / 1,024 |
| Mixed signs | Informative | 748 / 1,024 |

The choice counts describe the gate. The optimization comparison uses only confirmed final regret at the twentieth property measurement.

| Regime | Final contrast | Gain (target SD) | Pointwise 95% interval |
|---|---|---:|---:|
| Uniform signs | Separate fits over their independent source | +0.05389 | [+0.03126, +0.07721] |
| Uniform signs | Scope rule over its independent source | +0.07377 | [+0.05054, +0.09755] |
| Uniform signs | B gate minus context | +0.01987 | [+0.00357, +0.03631] |
| Uniform signs | B gate minus pooled | -0.01067 | [-0.03027, +0.00890] |
| Uniform signs | Known informative over known zero | +0.08994 | [+0.06844, +0.11203] |
| Uniform signs | Full pooling over its independent source | +0.08443 | [+0.06301, +0.10628] |
| Uniform signs | Separate fits over composition EI | +0.05192 | [+0.03203, +0.07212] |
| Uniform signs | Independent-source separate fits over composition EI | -0.00198 | [-0.02365, +0.01974] |
| Uniform signs | Scope rule over composition EI | +0.07484 | [+0.05365, +0.09677] |
| Uniform signs | Independent-source scope rule over composition EI | +0.00107 | [-0.01971, +0.02186] |
| Uniform signs | D gate independent minus context independent | +0.00305 | [-0.00820, +0.01419] |
| Uniform signs | D gate independent minus pooled independent | +0.00054 | [-0.01655, +0.01783] |
| Uniform signs | Scope rule over separate fits | +0.02292 | [+0.01147, +0.03508] |
| Uniform signs | Scope rule over full pooling | -0.01013 | [-0.02024, -0.00008] |
| Uniform signs | Known loadings over composition EI | +0.08994 | [+0.06844, +0.11203] |
| Uniform signs | Known loadings over scope rule | +0.01510 | [+0.00324, +0.02705] |
| Uniform signs | Full pooling over composition EI | +0.08496 | [+0.06428, +0.10650] |
| Uniform signs | Independent-source full pooling over composition EI | +0.00053 | [-0.01785, +0.01923] |
| Equal-regime average | Separate fits over their independent source | +0.05389 | [+0.03126, +0.07721] |
| Equal-regime average | Scope rule over its independent source | +0.06440 | [+0.04452, +0.08464] |
| Equal-regime average | B gate minus context | +0.01050 | [-0.00174, +0.02234] |
| Equal-regime average | B gate minus pooled | +0.01247 | [-0.00532, +0.03031] |
| Equal-regime average | Known informative over known zero | +0.08994 | [+0.06844, +0.11203] |
| Equal-regime average | Full pooling over its independent source | +0.05192 | [+0.03599, +0.06831] |
| Equal-regime average | Separate fits over composition EI | +0.05192 | [+0.03203, +0.07212] |
| Equal-regime average | Independent-source separate fits over composition EI | -0.00198 | [-0.02365, +0.01974] |
| Equal-regime average | Scope rule over composition EI | +0.06077 | [+0.04147, +0.08060] |
| Equal-regime average | Independent-source scope rule over composition EI | -0.00363 | [-0.02268, +0.01557] |
| Equal-regime average | D gate independent minus context independent | -0.00165 | [-0.01122, +0.00824] |
| Equal-regime average | D gate independent minus pooled independent | +0.00142 | [-0.01237, +0.01504] |
| Equal-regime average | Scope rule over separate fits | +0.00885 | [+0.00124, +0.01661] |
| Equal-regime average | Scope rule over full pooling | +0.01389 | [+0.00252, +0.02538] |
| Equal-regime average | Known loadings over composition EI | +0.08994 | [+0.06844, +0.11203] |
| Equal-regime average | Known loadings over scope rule | +0.02917 | [+0.01632, +0.04213] |
| Equal-regime average | Full pooling over composition EI | +0.04688 | [+0.02926, +0.06529] |
| Equal-regime average | Independent-source full pooling over composition EI | -0.00504 | [-0.02074, +0.01099] |
| Mixed signs | Separate fits over their independent source | +0.05389 | [+0.03126, +0.07721] |
| Mixed signs | Scope rule over its independent source | +0.05502 | [+0.03323, +0.07674] |
| Mixed signs | B gate minus context | +0.00113 | [-0.01490, +0.01691] |
| Mixed signs | B gate minus pooled | +0.03561 | [+0.01073, +0.06028] |
| Mixed signs | Known informative over known zero | +0.08994 | [+0.06844, +0.11203] |
| Mixed signs | Full pooling over its independent source | +0.01942 | [-0.00242, +0.04102] |
| Mixed signs | Separate fits over composition EI | +0.05192 | [+0.03203, +0.07212] |
| Mixed signs | Independent-source separate fits over composition EI | -0.00198 | [-0.02365, +0.01974] |
| Mixed signs | Scope rule over composition EI | +0.04670 | [+0.02676, +0.06674] |
| Mixed signs | Independent-source scope rule over composition EI | -0.00832 | [-0.02892, +0.01257] |
| Mixed signs | D gate independent minus context independent | -0.00634 | [-0.02040, +0.00768] |
| Mixed signs | D gate independent minus pooled independent | +0.00230 | [-0.01471, +0.01942] |
| Mixed signs | Scope rule over separate fits | -0.00521 | [-0.01467, +0.00398] |
| Mixed signs | Scope rule over full pooling | +0.03791 | [+0.02011, +0.05577] |
| Mixed signs | Known loadings over composition EI | +0.08994 | [+0.06844, +0.11203] |
| Mixed signs | Known loadings over scope rule | +0.04323 | [+0.02641, +0.06055] |
| Mixed signs | Full pooling over composition EI | +0.00880 | [-0.01151, +0.02969] |
| Mixed signs | Independent-source full pooling over composition EI | -0.01062 | [-0.02951, +0.00870] |

After the six common starts, the rule compares the one-loading and four-loading marginal likelihoods using uniform grid priors and equal prior odds. The gate chooses the four-loading fit only when its log evidence is higher. The selected scope stays fixed and its parameters still refit on subsequent acquisitions. The informative and independent-source versions choose separately using their own acquired pairs. The final archived gate paths refer to the exact fixed trajectories selected by the pre-query rule.

This test uses generated relations in the E86 public geometry. It measures whether one acquired-data rule chooses between full pooling and separate fitting on that law. Measured transfer and discovery of intermediate groupings require additional evidence. [Design](../studies/p5-six-pair-prospective-scope/DESIGN.md) · [Independent review](../studies/p5-six-pair-prospective-scope/POST_RUN_REVIEW.md)

[Terminal evidence](../studies/p5-six-pair-prospective-scope/result/evidence/primary_contrasts.json) · [Scope grid receipt](../studies/p5-six-pair-prospective-scope/result/evidence/scope_grid_receipt.json) · [Evidence archive](../artifacts/p5-experiment-0094-six-pair-prospective-scope.zip)
