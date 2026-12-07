# Experiment 60: What the controlled study learned about useful structure

<!-- research-factory:report-numbering -->
**Report coverage:** Experiment 60. Labels 56–63 were assigned retrospectively on 6 December 2026; this is not a new execution.
[Open the numbered experiment report](../../experiments/0060-p5-structure-conditions.md).
<!-- /research-factory:report-numbering -->

This interpretation uses saved results and hash-checked histories only; it adds no GP draws, fits, reruns or metric changes. Locust job 182736 completed all 768 twenty-experiment episodes. Root's 2617 artifact/source/Slurm checks and the frozen independent scientific audit passed, including generation consistency, known-prior posterior algebra and the registered library-level bootstrap.

## Conditions identified within this model

**Correlation alone is insufficient.** The strongest coupling has same-location property/structure correlation about 0.707 in both covariance regimes. Nevertheless, when the two property components have proportional covariance kernels, structure adds no predictive information after the co-located property observations are known. The derived conditional cross-covariance is zero, and the recorded complete optimizer paths match exactly. The rho-zero controls also match exactly. These are verified consequences of the registered Gaussian model, not an empirical claim that all correlated structural measurements are useless.

**Structure must add information beyond the current property history to change the correctly specified property posterior.** Distinct component scales produce that nonredundancy here. Across the two fixed initial designs, the mean initial property-variance reduction is approximately **2.323% at rho=0.5** and **14.768% at rho=1**. Those are known-prior information diagnostics averaged over unmeasured candidates, not optimizer-performance endpoints or guaranteed information about the optimum.

**Additional predictive information was not sufficient to establish better twenty-experiment optimization.** The informative joint policy changes all 64 full candidate sequences at each nonzero rho. Thus the information is used and decisions change; the result is not that the auxiliary channel was silently ignored. But improvements and losses across realizations offset at the registered terminal endpoint.

| Distinct-scale coupling | Mean terminal regret, composition EI | Mean terminal regret, joint EI | Joint minus composition | Approximate simultaneous interval |
|---|---:|---:|---:|---|
| rho=0.5 | 0.145212 | 0.160459 | +0.015247 | [-0.058228, +0.092127] |
| rho=1 | 0.145212 | 0.134342 | -0.010869 | [-0.103643, +0.070587] |

Values are dimensionless GP-property units; negative differences favor joint EI. Both preregistered, library-cluster intervals include zero. Moderate coupling is slightly adverse in the point estimate and strong coupling slightly favorable, but neither establishes an average terminal benefit, harm or equivalence. In particular, the study does not locate a coupling threshold above which structure reliably improves EI.

## Ceiling, variation and statistical scope

The endpoint is not universally saturated. There are **400 zero-regret episode records out of 768**, including repeated algebraically identical controls. Only **4 of 128 distinct library/regime/start contexts** contain the optimum initially. In the informative cells, composition reaches the optimum in 42/64 episodes and joint EI in 41/64 at either nonzero rho.

At the start level, rho=0.5 yields 8 better, 48 tied and 8 worse terminal joint outcomes; rho=1 yields 11 better, 42 tied and 11 worse. Not all ties are ceiling ties: eleven moderate-coupling and eight strong-coupling pairs tie at positive regret. There is genuine endpoint variation, so saturation alone does not explain the unresolved mean benefit. These counts are descriptive; the independent inferential units remain **32 GP-field libraries**, with the two starts averaged within each library.

Full count curves can show different learning speeds, including earlier progress under strong coupling. They do not replace the count-twenty endpoint or authorize choosing an earlier horizon after seeing the curves. The composition baseline is also easier in the distinct-scale law than in the proportional law (mean regret about 0.145 versus 0.431), because the property spatial covariance changes. Only the matched within-regime comparisons hold the property realization fixed across rho.

## What this does not establish

The conditional-information criterion is exact for this **known-prior, jointly Gaussian, noiseless, co-located observation model**. Unknown covariance parameters could create value through parameter learning, additional observation locations would change the conditioning set, and nonlinear relationships can carry information with zero linear cross-covariance. These mechanisms were not tested.

The result therefore identifies a distinction, not universal dataset requirements: structure can be correlated yet redundant; nonredundant structure can reduce predictive uncertainty yet fail to produce a demonstrated mean optimization gain for EI at a particular horizon. Information about high-value regions, the acquisition policy and the available experiment count remain possible influences on practical usefulness, not proven causes of the present mixed outcomes.

No raw spectra, encoder learning, measured-material transfer or physical noise calibration was tested. The two globally fixed initial schedules and the 351-row geometry also limit generalization. No real dataset has been shown to satisfy a sufficient usefulness condition, and no economic conclusion follows. A future study would need separate authorization and should retain complete experiment-count evaluation; no follow-on, unchanged-cohort enlargement or favorable-horizon search occurs automatically.

Evidence: `result/output/summary.json`, `primary_contrasts.json`, `mechanistic_known_covariance_diagnostics.json`, `records.json` and their source-bound complete histories; the completed source/resource and frozen scientific audit certificates. All registered sources and endpoints remain unchanged.
