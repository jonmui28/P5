# Experiment 61: What the information-location study establishes

<!-- research-factory:report-numbering -->
**Report coverage:** Experiment 61. Labels 56–63 were assigned retrospectively on 6 December 2026; this is not a new execution.
[Open the numbered experiment report](../../experiments/0061-p5-information-location.md).
<!-- /research-factory:report-numbering -->

This interpretation reads saved summaries, records, diagnostics and hash-checked histories only. It introduces no draws, fits, reruns, changed horizons or new metrics. Locust job 182768 completed 256 episodes. Root's 1049 artifact/source/Slurm checks and the frozen independent audit passed, including 3584 adaptive choices, source reconstruction, forecast/argmax checks, null identities and the two registered bootstrap contrasts.

## The intended dataset intervention worked

The target realization and correct property prior are identical across all four arms in each library. Near, far and null structural observations have the same marginal GP law. Near/far information is relocated between two independent, otherwise identical regions; it is not created by changing target difficulty, structural noise or an encoder.

At the balanced six-experiment initialization, near and far have exactly matching global conditional variance reduction: **3.6173%** relative to the initial composition posterior. The regional reduction is **7.2345% in A and zero in B** for near, with those values reversed for far. This verifies the registered prior/geometry matching. The null structural channel adds no information and reproduces every composition-EI path exactly.

A was defined as prior-promising by a known mean shift before field generation. It actually contains the optimum in **54 of 64** libraries; **10 B-optimum libraries** remain in every primary analysis. Thus “near” means alignment with the predeclared prior-promising region, not oracle knowledge of the realized optimum. Initial observations can also make B posterior-promising.

## Terminal optimization trends favor near, but the primary claim is unresolved

| Arm | Mean confirmed regret after 20 experiments | Pool optima found |
|---|---:|---:|
| Composition EI | 0.400133 | 28/64 |
| Joint EI, near information | 0.316901 | 33/64 |
| Joint EI, far information | 0.353921 | 30/64 |
| Joint EI, null information | 0.400133 | 28/64 |

Regret is in dimensionless GP-property units. Both registered comparisons have favorable point estimates but unresolved adjusted intervals:

- **Near minus composition:** -0.083232, approximate simultaneous interval **[-0.251728, +0.065145]**; 17 better, 33 tied and 14 worse libraries.
- **Near minus far:** -0.037020, interval **[-0.228244, +0.156236]**; 18 better, 33 tied and 13 worse libraries.

The preregistered location-specific benefit claim required near to outperform both references with adjusted upper bounds below zero. It is **not established**. The results are compatible with a useful mean benefit, little difference, or some mean harm; they do not demonstrate equivalence or establish that a zero-effect null is true. The point ordering alone is insufficient to declare prior-promising information a sufficient dataset condition.

Ceiling effects are present but not universal: **119/256 episode records** finish at zero regret, including the duplicated null/composition outcomes, and only **1/64 libraries** starts with the optimum already observed. There is substantial remaining regret and both favorable and adverse cases. The wide intervals and mixed effects cannot simply be dismissed as every optimizer having solved every problem.

## Initial matching does not mean equal information collected later

The matching guarantee applies only to the mirrored initial state. Adaptive trajectories diverge. Near averages **16.17 experiments in A**, while far averages **3.94 in B**; these are their respective counts of structurally coupled readings. Both still receive exactly twenty structural readings and twenty properties. Coupled-reading counts are not measurements of cumulative information: redundancy depends on the sampled locations and posterior state.

Consequently, any eventual location effect includes how often the policy encounters informative structure and how that information transfers to later choices. It would not isolate the intrinsic value of location while holding the complete twenty-experiment information budget fixed. Far information is not automatically useless: it can help determine whether a lower-prior region is worth pursuing, including the retained worlds whose optimum is in B.

## Conditions learned—and not learned

Together with the preceding bridge, the controlled results distinguish three ideas: property/structure correlation, additional predictive information after the property history, and demonstrated optimization benefit. The first does not imply the second, and neither positive predictive information nor its placement in a prior-promising region has yet established an average twenty-experiment EI advantage here.

This study supports the validity of the location intervention and leaves a favorable but unconfirmed performance trend. It has **not identified a universal sufficient dataset condition**, a correlation threshold, an optimal spatial scale or a rule guaranteeing useful characterization. Nor does it show that location is irrelevant or that all acquisitions would fail.

Inference is conditional on 64 independent known-Gaussian libraries, one fixed mirrored initialization, the mean gap of one, noiseless co-located observations and analytic EI on the 702-row domain. Covariance and coupling are known; raw-spectrum encoding, parameter learning and physical-material transfer were not tested. Structural observations arrive only after synthesis, so their value must transfer to other untried candidates rather than screen the candidate already chosen.

Full experiment-count curves remain secondary. No earlier favorable checkpoint, B-optimum exclusion, alternative contrast or automatic cohort enlargement rescues the unresolved terminal claim. Any further study requires separate authorization and a new prospective question or precision plan; no follow-on execution follows this interpretation.

Evidence: `result/output/summary.json`, `primary_contrasts.json`, `initial_known_covariance_diagnostics.json`, `records.json` and their source-bound complete histories, together with the completed frozen trajectory and artifact audits. All registered sources and endpoints remain unchanged.
