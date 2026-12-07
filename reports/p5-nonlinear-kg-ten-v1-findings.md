# Experiments 36–45: P5 nonlinear information and cost-aware KG: ten-experiment findings

<!-- research-factory:report-numbering -->
**Report coverage:** Experiments 36–45. Research experiment identifiers are separate from GitHub issue and Slurm job numbers.
<!-- /research-factory:report-numbering -->

**Experiments 36–45 completed and were analyzed. The ten-start budget is exhausted; no Experiment 46 is authorized.**

The sequence evaluated 12,256 simulated model/policy paths across 296 fresh library registrations. Starts, spectral conditions, methods and prices within a library are paired conditions, not additional independent libraries. No physical measurements were performed.

Native spectra contain useful nonlinear information, but that does not by itself show that purchasing spectra improves BO. Numerical integration, model approximation and the opportunity cost of displaced property assays were tested separately.

![Nonlinear information and charged acquisition results](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/reports/figures/nonlinear-model-cost-evidence.png)

## What changed the decision

- E36 passed the prespecified information gate: nonlinear oracle spectra reduced native held-out regret by 0.2019 versus composition alone, with a simultaneous interval of [−0.2851, −0.1222]. The oracle used unmeasured candidate spectra and is not a deployable policy. Predicting missing scores gave up about 0.112 regret units; the separately labeled posthoc paired interval was [0.0354, 0.1962].

- E40’s 64-library prospective continuation test did not establish a native benefit. The empirically weighted selector’s regret difference versus its own EI was −0.0038 [−0.0256, 0.0181]. Null upper bounds met the registered 0.02 harm margin, but native benefit and action stability failed. The analyst’s missing-margin uncertainty reflects what its snapshot exposed; the signed protocol contained that margin.

- E41 improved sampling stability without establishing outcome gains. E42’s direct conditional-network quadrature agreed on property choices at orders 32/48 in every tested state. More particles improved post-scan EI score accuracy, but better choices were not established.

- E43/E44 implemented an analytic conditional function-network KG. Network property assays require an observed spectral parent; this is an algorithmic restriction, while composition EI may assay properties without XRD. Both charged startup tests failed readiness. Spectral spending displaced property measurements, and null-spectrum harm was clear. These were one optimized information action plus confirmation/remainder EI, not a fully repeated-KG campaign.

## Final matched-price result

E45 held the total budget, library seeds, initial data, model fits and raw KG gains fixed across XRD prices 0.25 and 0.01, relative to a property assay cost of 1. Composition-only paths were identical. Lower prices could preserve more property assays.

| XRD price | Native KG − composition EI | Null KG − composition EI | Native KG − paired EI |
|---|---:|---:|---:|
| 0.25 | +0.0563 [-0.0098, +0.1306] | +0.0897 [+0.0293, +0.1639] | +0.0041 [-0.0124, +0.0325] |
| 0.01 | -0.0664 [-0.1272, -0.0148] | +0.0019 [-0.0356, +0.0429] | -0.0014 [-0.0073, +0.0003] |

Low-price readiness gate: **failed**. Negative differences favor KG. Brackets are the registered 11-family simultaneous intervals, not pooled across experiments.

The near-free native setting improved confirmed regret over composition EI by 0.0664, with a simultaneous interval of [0.0148, 0.1272] for the improvement. The native-minus-null interaction also favored native spectra. This supports useful spectral-model/measurement information when the spectral cost no longer displaces property assays.
The complete gate still failed: KG did not establish an advantage over paired EI (difference −0.0014 [−0.0073, 0.0003]), and the null-spectrum harm upper bound was 0.0429, exceeding the registered 0.02 margin. Action agreement passed in both conditions. The 0.25-price arm again showed clear null-spectrum harm and no established native benefit.
Keep composition-only EI as the operational baseline and keep the full repeated-KG rollout stopped. A future grant could independently replicate the near-free boundary against both composition EI and paired EI, with a stricter null-spectrum safeguard and a justified laboratory cost ratio. The present result supports the model/measurement direction more strongly than KG-specific acquisition value. It does not establish physical efficacy or refute cost-aware KG generally.

## Implementation and audit

The program implemented nonlinear Gaussian-mixture inference with likelihood reweighting; property-only updates within that approximation; a nonnegative KG control variate; Sobol fantasy integration; conditional-network quadrature; and analytic Gaussian-input kernel means with parent-observed paired/property updates. The initial encoder and empirical hyperparameters remain frozen assumptions.

All stages followed designer → plan reviewer (at most three passes) → Locust → analyst → next design. Original grants and pinned bundles were preserved. The older E37 reference reconstruction audit has 360 passed, 0 failed and 24 unresolved cross-platform initial-moment cases; later instrumented checks do not retrospectively resolve those 24.

[Full experiment analyses and provenance](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/reports/p5-nonlinear-kg-ten-v1.md) · [Artifact verification](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/reports/p5-nonlinear-kg-ten-v1-verification.json) · [E36 exploratory paired supplement](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/reports/p5-nonlinear-kg-e36-supplement.json)

Methodological sources: [partial-evaluation KG](https://proceedings.mlr.press/v235/buathong24a.html), [nonlinear information fusion](https://doi.org/10.1098/rspa.2016.0751), [two-step lookahead](https://proceedings.neurips.cc/paper_files/paper/2019/hash/2e6d9c6052e99fcdfa61d9b9da273ca2-Abstract.html). These were adaptations, not reproductions of their software or guarantees.
