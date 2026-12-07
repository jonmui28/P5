# Experiments 1–63: P5 results summary: when does structure help optimization?

<!-- research-factory:report-numbering -->
**Report coverage:** Experiments 1–63. Labels 56–63 were assigned retrospectively on 6 December 2026; this is not a new execution.
<!-- /research-factory:report-numbering -->

**Updated 6 December 2026.** This report summarizes completed P5 research through Locust validation job **183012**. It is a synthesis of saved, audited results; preparing it generated no new scientific data or optimization runs.

**Main finding:** useful structural information can improve optimization in particular synthetic settings, but a reliable general benefit on measured materials has not been established. The controlled studies identify a mechanism for additional information; they do not yet give sufficient dataset conditions for a finite-budget optimization gain.

## Research question and evaluation

P5 asks whether characterization such as XRD improves Bayesian optimization beyond composition and previously measured properties. EI means expected improvement; KG means knowledge gradient. The current target is the best **confirmed** property after a fixed number of synthesis/property experiments. Simple regret is the gap between the finite candidate pool's optimum and that confirmed best value; lower is better.

The recent full-episode studies count **20 synthesis/property experiments**, including six initial observations. A selected material's structure becomes available only after selecting it. Full trajectories are descriptive context; favorable earlier horizons are not substituted for the registered terminal endpoint. Characterization economics and isolated additional-measurement performance are not current research objectives.

## 1. Earlier synthetic benefits are real but conditional (Experiments 26–59)

The spectral-policy replication program established lower regret for paired EI on independent synthetic cohorts within its declared generator and model. Experiment 47 used 3,328 primary libraries; paired EI minus composition EI was **−0.06209**, with a simultaneous interval **[−0.07055, −0.05368]**. Experiment 49 replicated the direction on the full 177-candidate pool with 768 libraries: **−0.05839 [−0.07571, −0.04133]**. These are separate registered synthetic comparisons, not physical replications or an interval pooled across the adaptive program. Their historical budgets differ from the later fixed-20 studies.

An additional KG advantage was not established. In Experiment 47's matched 384-library subset, the tested one-information-action KG controller minus paired EI was **−0.00122 [−0.00563, +0.00228]**. That interval excluded the registered 0.01 worthwhile increment for this restricted controller; it does not rule out other KG policies.

The gains did not transfer to mean outcomes on the three reused measured pools in that program. Later fixed-count comparisons also remained limited:

| Fixed-20 comparison, 177 candidates | Composition EI | Intact paired EI / paired KG + terminal EI | Interpretation |
|---|---:|---:|---|
| Synthetic pool optima found | 10/12 cases | 12/12 cases for each | Shuffled paired EI also reached 12/12; intact spectral association is not established as the cause of this endpoint gain. |
| Measured FeCoNi mean terminal regret | 0.021 mT | 0.042 mT for each | Descriptive replay of one archive and two starts; no measured-data improvement or population inference. |

![Complete optimization trajectories at matched synthesis/property experiment counts](../studies/p5-experiment-count/experiment_count_trajectories.png)

*Figure 1 (Experiment 59). Full 20-experiment trajectories for the matched-count study. Curves are conditional family means without confidence bands. Synthetic targets and measured coercivity have different native units; the figure displays regret as a percentage of each pool's target range. Many endpoints reach the pool optimum, limiting discrimination.*

Sources: [spectral-policy replication](p5-spectral-replication-ten-v1-findings.md), [matched-count findings](../studies/p5-experiment-count/FINDINGS.md). The [experimental-style synthetic build](../studies/p5-realistic-synthetic/SUMMARY.md) used one reused FeCoNi source: matching spectral morphology does not validate its assumed property law or establish independent material libraries.

## 2. Correlation does not guarantee additional information (Experiment 60)

The controlled Gaussian study completed **768 episodes across 32 independent libraries and two fixed starts**. Structure and property can be strongly correlated at the same material yet be redundant after the observed properties are known. With matching component covariance patterns and noiseless paired observations, additional structure changed neither the posterior nor the EI trajectory: **256 redundant-control trajectories matched exactly**.

Different component correlation lengths made structure informative about untested properties. At the strongest coupling, initial property-variance reduction reached **14.768%**. Nevertheless, neither registered terminal-regret comparison established an optimization benefit:

| Structural coupling | Joint EI − composition EI terminal regret | Approximate simultaneous 95% interval |
|---|---:|---:|
| 0.5 | +0.015247 | [−0.058228, +0.092127] |
| 1.0 | −0.010869 | [−0.103643, +0.070587] |

![Controlled information mechanism, full trajectories and terminal comparisons](../studies/p5-structure-conditions/structure_conditions.png)

*Figure 2 (Experiment 60). Matching covariance patterns produce redundant information; different patterns can reduce predictive uncertainty. Both registered terminal intervals still cross zero. The variance panel is a mechanism diagnostic, not an isolated-action optimization endpoint. Curves do not establish an earlier-horizon efficacy claim.*

Source: [controlled-conditions findings](../studies/p5-structure-conditions/FINDINGS.md). Known priors, scalar characterization, noiseless observations and fixed initialization limit transfer to experimental spectra.

## 3. Information about promising materials: favorable means, unresolved benefit (Experiment 61)

The information-location study completed **256 episodes across 64 independent libraries**, using 702 candidates and one fixed mirrored initialization. All policies shared the same realized property landscape. Useful characterization was assigned either to the region with a higher known prior mean (Near) or to the other region (Far); initial global variance reduction was matched.

| Policy | Mean terminal regret after 20 experiments |
|---|---:|
| Composition EI | 0.400133 |
| Near: information in the prior-promising region | 0.316901 |
| Far: information in the other region | 0.353921 |
| Independent null information | 0.400133 |

Near's mean advantage over composition was **0.083232**, but Near minus composition had interval **[−0.251728, +0.065145]**. Near minus Far was **−0.037020 [−0.228244, +0.156236]**. Both approximate simultaneous 95% intervals cross zero. These results leave the registered location-specific benefit unresolved.

![Information location, full episodes, registered intervals and regional allocation](../studies/p5-information-location/information_location.png)

*Figure 3 (Experiment 61). Favorable Near point means coexist with broad terminal uncertainty. Independent libraries are the inferential units. All worlds were retained, including the ten whose actual optimum lay outside the prior-promising region. Matching initial information does not impose equal information after adaptive paths diverge.*

Source: [information-location findings](../studies/p5-information-location/FINDINGS.md).

## 4. Latest planning validation: no setting passed both requirements (Experiment 63)

The next proposed comparison added full-remaining-horizon EI-base rollout, with and without structure, alongside the two EI policies. Before scientific execution, the numerical procedure checked whether a production planner selected an action close enough in expected terminal utility to an independently nominated, finite approximate reference.

Locust job **183012 completed successfully in 8 minutes 15 seconds**. Its independent audit verified evidence integrity and reproduced a legitimate numerical/resource stop. This was not a scheduler crash or a completed optimizer-efficacy comparison.

| Production simulated futures | Near final estimated reference loss | Adjusted one-sided upper bound | Development accuracy | Registered local resource eligibility |
|---:|---:|---:|---|---|
| 64 | 0.031356 | 0.034194 | Not certified | Eligible |
| 256 | 0.028985 | 0.031842 | Not certified | Eligible at 32 libraries |
| 1,024 | −0.001675 | 0.000741 | Certified | Excluded |

The tolerance was **0.01 native GP-property units**. The table gives final estimates from 262,144 validation futures, analyzed as 131,072 independent antithetic pairs. The 1,024 setting first certified earlier, at 16,384 validation futures; its original certificate was preserved. Composition certified all three fidelities, but selected the same action at each, so those are not three independent replications.

![Near planning accuracy and separate local versus Locust runtime projections](figures/p5-planning-validation-summary-2026-12-06.png)

*Figure 4 (Experiment 63). Left: final mean losses and multiplicity-adjusted one-sided upper bounds, not two-sided confidence intervals. Right: projected four-arm, 32-library comparison times against the 2,000-second resource ceiling. The 1,024 local projection is a completed-arm lower bound with the remaining arm unrun. It was not timed on Locust.*

The 64/256 losses remain about 0.03 with standard errors about 0.001, so their failure in this context is more than the previous screen's wide-uncertainty problem. However, 1,024 was excluded by the predeclared requirement to fit both local and Locust resource checks: its **local lower bound was 2,420.97 seconds**. This does **not** establish that 1,024 cannot fit on Locust; that runtime was never measured.

No fidelity met accuracy and resource requirements together. **No held-out contexts were opened, no scientific cohort was selected, and no four-arm scientific comparison ran.** The result supplies no new efficacy evidence for or against structural information or an optimal planner.

Sources: [validation findings](../studies/p5-planning-validation-v2/VALIDATION_FINDINGS.md), [independent post-run review](../studies/p5-planning-validation-v2/POST_RUN_REVIEW.md), [saved figure data](figures/p5-planning-validation-summary-2026-12-06.json), [figure reproduction script](figures/p5-planning-validation-summary-2026-12-06.py). The reference is approximate; the check is not a uniform policy-error guarantee.

## What conditions are actually supported?

Within the controlled known-prior model, structure must add information about **untested properties conditional on acquired property observations** to change the objective posterior. Different covariance patterns provide one demonstrated mechanism. Pointwise structure/property correlation alone is not a sufficient criterion.

Turning that information into an optimization benefit additionally depends on what the fitted model can learn, where information is acquired, the remaining horizon and the policy's numerical accuracy. These are plausible contributors supported to different degrees by the studies, **not a validated sufficient-condition checklist**. Information in promising regions remains an unresolved hypothesis; more lookahead has not yet received the planned scientific test.

There is no established universal dataset-only threshold, reliable measured-material improvement, or proof that EI is the sole bottleneck. Conversely, the nulls and validation stops do not prove structural information is useless. Model learning, information content and the ability to exploit that information remain distinct questions.

## Evidence and preservation

Earlier numbered experiments through 55 and subsequent custom studies remain preserved. No result is promoted from an oracle diagnostic or selected hypothetical branch into a full-episode or physical-material claim. No new physical measurements were made. Scientific conclusions above come from saved reports and their audits; intervals retain their original within-study scope.

The repository's [archive manifest](../artifacts/manifest.json) indexes eight verified evidence archives as of this summary, with checksums and byte counts. [Experiment history](../experiment_history.md) records the sequence. Figures 1–3 are the original saved study figures. Figure 4 is a new rendering of existing audited values, with source hashes recorded alongside it; it generates no new fields, fits or optimizer results.
