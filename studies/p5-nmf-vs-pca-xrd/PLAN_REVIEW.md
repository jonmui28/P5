# Experiment proposal

In one reviewed P5 Experiment 205, does replacing PCA with rank-two NMF of acquired XRD improve the same concatenated composition-and-spectrum-score property GP on already PCA-tested archives?

- Status `ready_for_review`
- Execution authorized **no**
- Measurement budget considered **1**
- Planning passes **2 of 3**

[Proposal record](proposal.json) · [Evidence snapshot](evidence.json)

## Results analysis

### Findings

- Experiment 205 remains unanswered. The supplied record establishes authorization and data availability for the matched NMF–PCA replay, but contains no completed E205 trajectories or regret estimates. No scientific null result can be inferred. (`e205-user-scope`, `e205-pca-dataset-custody`, `e205-new-direct-question`)
- The archived inputs support the planned 104 starting panels. The recovered E125 inputs contain 80 starts with 12 shared observations each, and the fixed 400 °C GPSS archive supplies 24 additional panels across 167 recipes. Realized matching across E205 policies remains unverified. (`e205-pca-dataset-custody`)
- Experiment 16 established the concatenated GP approach using measured PCA scores at acquired recipes and predicted scores at untested recipes. Experiment 112 compared PCA dimensions using a different model. Neither establishes the effect of replacing PCA with NMF. (`e205-representation-precedent`, `e205-new-direct-question`)
- Experiment 125 found that PCA had the lowest mean regret at both endpoints on Synthetic D, while neither measured library met its improvement criterion. Its frozen latent representation differs from the proposed adaptive concatenated comparison. (`p5-experiment-0125`, `e205-new-direct-question`)
- Experiments 203 and 204 show that improving a representation relative to another structural policy does not establish an advantage over composition-only optimization. In E204, retraining reduced early Ba–Cu–S regret versus frozen PIMA by 0.0307 eV, but incurred 0.0663 eV more regret than composition-only EI. (`p5-experiment-0203`, `p5-experiment-0204`, `p5-project-experiment-history`)
- The historical GPSS composition-only reference had approximately 0.195 log10 conductivity units of early regret and zero terminal regret. Those historical paths offer early headroom but no possible terminal improvement over that reference. (`e205-pca-dataset-custody`)

### Uncertainties

- No E205 execution receipt establishes whether preflight passed, execution began, or an authorized slot was consumed. No failed prerequisite or interrupted replay is documented.
- The realized starting memberships, random seeds, identical policy budgets, and completion of all 416 planned campaigns through 40 counted evaluations require verification.
- The evidence does not establish matched preprocessing, score scaling, ridge prediction, GP settings, NMF convergence, or exclusion of unacquired spectra and targets during E205 execution.
- Archive-specific confirmed regret curves, early means over evaluations 13–20, terminal regret at 40, optimum-hit counts, and simultaneous paired intervals are needed to assess practical gains against PCA, composition-only EI, and reassigned NMF.
- Pairing-control activity and actual baseline headroom remain unknown for E205. Historical GPSS saturation cannot establish the realized E205 endpoint.
- No independent E205 audit, numbered result report, or verified GitHub publication commit is supplied. Generalization beyond the reused archives and applicability to prospective laboratory campaigns remain unresolved.

### Competing explanations

- NMF could capture additive diffraction components that transfer more effectively across compositions than PCA. Lower matched campaign regret against PCA and adequately perturbed reassigned NMF would support this explanation.
- Any apparent NMF advantage could arise from altered feature geometry, numerical fitting behavior, or regularization. Matched scaling and fitting diagnostics would help distinguish these effects from physically informative spectral pairing.
- Acquired XRD may contain property-relevant information that the composition-to-score predictor cannot recover for unmeasured candidates. Forecast diagnostics alongside campaign regret would distinguish limited transfer from an uninformative representation.
- Similar terminal outcomes could reflect baseline saturation or convergence after an early advantage. The registered early window, full regret curves and optimum-hit counts would distinguish these possibilities.
- NMF could outperform PCA while still underperforming composition-only EI. Such a result would support a relative representation improvement while leaving the project's practical optimization objective unmet.

## Next-step proposal

Decision `propose`

**One archived replay with 104 matched starts and 4 live policies through a shared cap of 40. Compare [composition, rank-two NMF of acquired XRD], [composition, rank-two PCA of acquired XRD], recipe-only GP/EI and reassigned NMF. NMF and PCA use the same paid-only nonnegative offset when needed, the same composition-to-component ridge predictor, and matched score scaling and GP/EI. Refit on the current paid history for each adaptive choice. Do not expose unacquired scans or target outcomes. Report early 13–20 and final 40 regret by archive with prespecified matched controls. The user already authorized this archive substitution for E205 only. Verify and publish the exact run.**

Candidate measurement cost **1**.

Use the single remaining replay block to close the missing matched NMF–PCA comparison. E16 established the concatenated GP, E112 tested PCA dimensionality, and E125 found PCA had the lowest synthetic regret using a frozen latent representation. E203–E204 tested adaptive PIMA instead. E204's early improvement over frozen PIMA still left 0.0663 eV more regret than composition-only EI on Ba–Cu–S, making the composition baseline essential. No completed E205 comparison is documented.

The recovered checksummed E125 inputs supply 80 starts, and the locally available 400 °C GPSS archive supplies another 24. Before launch, verify the unused execution slot, artifact hashes, composition–XRD–property joins, exact starting memberships, seeds and availability of all 12 initial paired observations per panel. Preflight the exact implementation on fabricated and source-bound histories, checking leakage prevention, rank-two feasibility, convergence and degeneracy handling, paid-only offsets, matched score scaling, ridge prediction, GP/EI settings and reassignment activity.

Run all four policies from each matched start through 40 counted evaluations, totaling 416 campaigns and 16,640 virtual evaluations with zero physical measurements. Refit using only each policy's acquired history. Report archive-specific confirmed regret curves, means over counts 13–20, count-40 regret, optimum hits and realized baseline headroom. Use 30,000 paired resamples across starts within each measured archive and whole libraries for Synthetic D, with simultaneous intervals across all 24 registered contrasts. Assess practical gains against 0.05 eV for HTEM, 0.10 log10(S/cm) for GPSS and 0.02 of the Synthetic D target range. Independently audit the exact run before reporting and publication. Historical GPSS terminal saturation makes its early comparison especially informative. (`e205-user-scope`, `e205-pca-dataset-custody`, `e205-representation-precedent`, `e205-new-direct-question`, `p5-experiment-0016`, `p5-experiment-0112`, `p5-experiment-0115`, `p5-experiment-0125`, `p5-experiment-0203`, `p5-experiment-0204`, `p5-project-experiment-history`)

### Expected outcomes

- Lower NMF regret than matched PCA would support an advantage from substituting the representation within this GP design. Additional gains over composition-only EI and adequately perturbed reassigned NMF would support practical value from correctly paired XRD.
- An NMF advantage over PCA alone would establish a relative representation improvement while leaving the practical benefit over composition-only optimization unproven.
- Similar performance under intact and adequately reassigned NMF would weaken attribution to physical spectral pairing. Insufficient reassignment activity would leave that attribution unresolved.
- Poor composition-to-score forecasts alongside informative acquired scores would suggest a transfer limitation. Convergence failures or unequal feature scaling would complicate attribution to the representation itself.
- An early gain followed by terminal ties and high optimum-hit rates would support faster discovery with eventual convergence. Intervals excluding the practical margins where adequate headroom exists would rule out gains of that magnitude for the tested archives.
- A failed preflight, incomplete matched coverage or unsuccessful independent audit would leave the scientific comparison unanswered.

## Experimental design

- Methods e205-matched-nmf-pca
- New measurement budget **1**
- Primary metric Archive-specific mean paired gain in confirmed simple regret at evaluation 40, with matched PCA as the direct representation comparison. At count t, regret equals the best eligible archived target minus the best target confirmed in the policy’s first t counted evaluations. Normalize Synthetic D regret by that library’s target range in the evaluator. Gain equals comparator regret minus intact NMF regret, so positive values favor NMF. For the registered early endpoint, first average regret over counts 13–20 inclusive within each trajectory, then compute the paired gains.
- Stopping rule The factory and researcher retain execution setup and approval. Before submission, reconcile the unused slot and deployed artifacts with the sealed worker, inputs, decision rule and passing preflight. If an executable change is needed, return it for staging and review before spending the call. Once accepted, the single block exhausts the budget. Continue every trajectory through its 40th counted outcome, including early optimum hits, then stop. An incomplete block or failed independent audit leaves efficacy unanswered and permits no replacement call. For a complete block, independently reconcile all 416 paths and 16,640 counted evaluations, verify paid-only access, reproduce the 24 intervals and endpoint-specific activity counts, and publish the numbered E205 report with artifact hashes, seeds, execution receipt, audit and verified GitHub commit.

### Controls

- Use the sealed E205 decision record, SHA-256 c0fcbd06226ca43d61550153913e46dcedde5cb5e5172996c90dbf86a0ec8e05. It binds worker 8f8dc9be916736cf918a0591956b09cc272327661f635909194f2467c3157674, input ef31cd117ac2f7a542e1c11ed6e3e6923701e7406d2ec528fb4cb00bb0a7d93b, preflight aa11558a45a5266278440fbc0adfb2ef041518e8720a23ff06178c4e8cb26857 and source receipt e3d1d0058242ace367cdfaad7600b7e3c564a3d22eaf90c065bbd38f4bf60659. The exact-worker preflight passed the fabricated signed-input, mutation, rank and reassignment checks and verified all 104 registered panels at runtime. The record contains zero E205 efficacy trajectories. [p5-e205-sealed-worker-and-rule]
- Reuse the 80 E125 panels from the public P5 artifact studies/p5-frozen-property-free-pima/input_receipt.json, assembled SHA-256 7634b66b95bd2de55bd5a6d876b01e5eaead1354a97ed374a06ba4d00adc832d. Cr–Mn–O A at 700 °C and Ba–Cu–S A at 300 °C each contribute 24 starts on 132 sites, with archived optical gap as the target. Eight 177-site Synthetic D libraries contribute four starts each, with their archived simulated targets. Preserve the registered memberships and seeds, including the repeated synthetic membership. Join composition, preprocessed XRD and target by site within wafer or library. Distinct HTEM sites can share a composition, so the measured HTEM estimand is site-selection performance on those fixed wafers. [e205-pca-dataset-custody] [p5-experiment-0125] [p5-experiment-0204]
- Reuse the 24 registered panels on the 167-recipe GPSS archive at 400 °C, from Zenodo record 19396297. Join XRD to the publisher’s corrected room-temperature ionic conductivity by synthesis-lot ID and maximize log10(S/cm). The E205-only authorization covers these three measured archives and the eight reused synthetic libraries. [e205-user-scope] [e205-pca-dataset-custody] [p5-experiment-0115]
- Within each panel, start recipe_ei, pca_joint, nmf_joint and nmf_shuffled_joint from the same unordered 12 counted candidate IDs. Each policy then chooses 28 distinct unused IDs from the same roster. Commit each choice before revealing its target and, for a structural arm, its scan. Each policy learns from its own paid history. One new replay call covers all 104 × 4 = 416 campaigns, including 4,992 initial and 11,648 adaptive virtual evaluations, for 16,640 total. All spectra and target values are reused. Physical measurements and newly generated benchmark outcomes both total zero.
- Refit before each choice at paid counts 12–39. Fit rank-two PCA or nonnegative matrix factorization (NMF) to acquired scans without property labels. Both use the same per-channel offset computed from current paid scans to ensure nonnegativity. All four archived inputs give zero offset. NMF uses coordinate descent, fixed NNDSVDa initialization, seed 205, tolerance 0.0001 and at most 5,000 updates. Log convergence and retain finite capped iterates as registered. Use the staged 8 GiB per shard. [p5-e205-sealed-worker-and-rule]
- For each structural arm, append the two measured scan scores to composition at paid candidates. At untested candidates, append scores forecast from public composition by the same closed-form radial-basis-function ridge predictor with penalty 0.01. Apply the same aggregate paid RMS score normalization. Match the property Gaussian process, property scaling, expected improvement (EI) and tie handling. The two fixed Matérn 5/2 lengths are 0.5 and 1.5 times the registered public composition median distance. The recipe_ei baseline uses composition and its paid targets. The live nmf_shuffled_joint control reassigns its own paid scans while preserving composition–target pairs, then makes its own adaptive choices. [e205-representation-precedent] [p5-e205-sealed-worker-and-rule]
- E16 supplies the concatenated measured-score and forecast-score GP precedent. E112 tested PCA dimension, and E125 found that frozen PCA had the lowest synthetic mean regret at both endpoints. E203–E204 tested retraining PIMA. On Ba–Cu–S, retraining improved early regret by 0.0307 eV against frozen PIMA but left 0.0663 eV more regret than recipe EI. E205 tests whether substituting an adaptive nonnegative representation helps within the matched GP and whether any gain extends to the composition baseline. Better transfer of additive diffraction components is a hypothesis. [p5-experiment-0016] [p5-experiment-0112] [p5-experiment-0125] [p5-experiment-0203] [p5-experiment-0204]
- Use 30,000 paired bootstrap draws with seed 205. Within each measured archive, resample whole starts. For Synthetic D, average the four starts within each library and resample the eight whole libraries. Keep all arms and both endpoints together in each draw. For each of the 24 mean gains (four archive groups × two endpoints × three comparators), take its bootstrap quantiles at 0.0010416666666666667 and 0.9989583333333333. These are the registered two-sided Bonferroni percentile bounds for nominal simultaneous 95% coverage. Retain ties, starting optimum hits and panels with weak perturbations. [p5-e205-sealed-worker-and-rule]
- Assess pairing on identical intact-NMF paid histories as well as measuring regret against the live shuffled arm. For each decision, apply the worker’s material-movement test to the reassignment: at least one third of paid scans must move materially under its 0.15 paid-scan RMS threshold, the kernel RMS change must meet 0.01, and the proposed candidate ID must change. An early panel requires at least two qualifying choices among evaluations 13–20. A terminal panel requires at least five among evaluations 13–40. Each endpoint requires at least 18 of 24 passing panels in its measured archive or 24 of 32 in Synthetic D. Report the observed counts for each window. Insufficient activity leaves attribution to correct scan pairing unresolved. [p5-e205-sealed-worker-and-rule]
- Apply the decision rule separately within each archive and endpoint. A simultaneous lower bound above zero against PCA supports preferring NMF within this GP policy. For practical margin m, a point gain ≥ m with lower bound > 0 qualifies as a practical point gain. A lower bound ≥ m establishes a gain of that size. An upper bound < m rules out that size. Use m = 0.05 eV for each HTEM archive, 0.10 log10(S/cm) for GPSS and 0.02 of the within-library target range for Synthetic D. Joint practical benefit from correctly paired XRD requires practical point gains against both PCA and recipe EI, a positive lower bound against live shuffled NMF, and adequate same-history perturbation in that endpoint’s window. [p5-e205-sealed-worker-and-rule]
- Report each arm’s absolute regret curve from count 12 through 40, both endpoint means, all three signed gains and intervals, and exact-optimum hits by counts 20 and 40. Each comparator’s mean regret bounds the attainable mean gain against it. Historical GPSS recipe EI left about 0.195 log10(S/cm) of early headroom and zero at 40. Report the live headroom and any supported early gain even if terminal paths converge. Realized headroom, pairing activity and efficacy remain unknown until execution. Inference is conditional on these finite pools and reused libraries. [e205-pca-dataset-custody] [p5-e205-sealed-worker-and-rule]

## Design review

Reviewer verdict `ready`

### Findings

- The revision resolves the previous review. The cited sealed record identifies the worker, inputs, decision rule and passing preflight for all 104 panels. The draft matches its 24-contrast interval procedure and distinguishes a positive gain, a point estimate reaching the practical margin and a lower bound establishing that margin.
- Matched rank-two PCA isolates the representation change within the joint GP. Both policies fit acquired scans and forecast untested scores from composition using the same ridge predictor, scaling and EI rule. Recipe-only EI tests the gain over composition search. Attribution to correct XRD pairing also requires a positive lower bound against live shuffled NMF and adequate same-history perturbation in the applicable window.
- The single replay call covers 416 campaigns and 16,640 virtual evaluations. Each path counts 12 shared initial observations and 28 adaptive choices. All scans and targets come from the authorized archives, with zero new physical measurements or benchmark outcomes.
- Mean regret over counts 13–20 can detect an early advantage even if both policies reach the optimum by count 40. Paired starts within each measured archive and whole-library resampling for Synthetic D preserve the comparison units. HTEM conclusions concern site selection on the fixed wafers, where distinct sites can share a composition.
- The cited E16, E112, E125 and E203–E204 records support the rationale and leave the adaptive NMF–PCA comparison open. The preflight establishes readiness. Efficacy, realized baseline headroom and pairing activity await the independently audited replay.

## Planning history

- Pass 1 · `needs_revision` · `e205-matched-nmf-pca`
- Pass 2 · `ready_for_review` · `e205-matched-nmf-pca`

A future experiment requires separate approval.
