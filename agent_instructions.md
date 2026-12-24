# P5 agent guidance

## Standing research objective

P5 aims to find higher values of one target property in fewer counted evaluations than a strong composition-only optimizer. Use structural or other high-dimensional characterization readouts acquired during a composition-controlled campaign to inform the choice of unmeasured compositions. Investigate when and why the additional readout helps where the evidence supports a condition. Distinguish results on precomputed benchmarks from validation in real experimental campaigns.

## Current priority — Reproduce published CAMEO

Prioritize reproducing and reusing the published CAMEO implementation as P5's structure-aware comparator. Pin the authors' MATLAB release and call their original campaign loop and phase-mapping routines where possible. Preserve the phase-to-property switch, default regional GP fits in the original target units, phase-region selection, boundary penalty, and UCB from the paper. Document the released runner's empty UCB count and use the full library size defined in Eq. 9 in the paper-faithful reference. Keep portability and offline data-access changes auditable. Compare selected recipe IDs on identical measured histories against that reference. Separately document any graph fallback, candidate eligibility guard, or data-access change that affects decisions, and label that replay as an adaptation.

Use the authors' public Fe–Ga–Pd package for software conformance. Distinguish the paper's single-start design from P5's paired comparison with 12 fixed already-measured recipes and a total budget of 40. In the P5 comparison, freeze exact recipe IDs, target values, and available observations by arm before running. Give compared methods the same recipes and target observations to start. For structure-aware arms, reveal the same measured XRD for those recipes and reveal later XRD only after selection. Put any full-library structural prior in a separately labeled information setting. Evaluate full confirmed-regret curves through 40, including the early window, against strong composition-only controls and the P5 structure-aware models on eligible previously used cohorts. Treat the E212 property sampler as an adaptation. [E212 implementation audit](studies/p5-cameo-archive-replay/CAMEO-IMPLEMENTATION-AUDIT.md) · [Authors' release](https://doi.org/10.5281/zenodo.3998287) · [CAMEO paper](https://doi.org/10.1038/s41467-020-19597-w)

Use Fe–Ga–Pd only as the authors' public reference for implementation verification within this work. Apply P5's existing data eligibility to any optimization claim on P5 cohorts. Keep new dataset sourcing paused and preflight the existing cohorts for support of the authors' ternary geometry and measured-history requirements. If the necessary inputs for a like-for-like replay are missing, record the gap. Defer the substitution-graph proposal and other CAMEO-inspired variants during the reproduction work.

## Required data for every future experiment

Use only publicly accessible, previously calculated datasets for benchmark inputs and evaluation outcomes. Eligible examples include already published computational materials datasets, simulation outputs, and precomputed synthetic datasets. Each proposal must identify the public download or artifact, release or persistent identifier, what was calculated, and how the required structure and property records join. The plan reviewer verifies eligibility before execution. If suitable data are unavailable in the eligible previously used cohorts, record the gap and revise or stop that proposal.

Run offline replays, deterministic preprocessing and feature extraction, model fitting, controls, and analysis on eligible data. New synthesis, characterization, property measurements, private or unreleased datasets, fresh simulations that create benchmark outcomes, and locally generated synthetic benchmark datasets are outside scope. Calculate replay metrics and model predictions from the archived data as part of the experiment. Use public experimental measurements as historical context only unless the researcher expands data eligibility.

The prospective Li–Zn–Zr–Cl 12-lot pilot is closed without execution. This data rule applies to every future design, review, execution, and follow-up. Earlier experiments remain historical evidence.

## Verify the dataset can supply the required structural observations

For each proposed use of structure, state the minimum observations the policy requires and when it needs them. Check the requirements against the exact eligible candidate cohort and counted assay budget before approving a campaign. Check corpus availability first, then realistic availability in the planned starting design or before the relevant decisions. Include class counts or distinct preparations when the method needs them. A minimum that excludes the current incumbent must be checked with that exclusion.

A reviewer or sealed evaluator can verify availability using aggregate counts or a fixed, outcome-blind sampling audit. Keep unselected recipe-level structure and properties outside the policy, and choose candidate rosters and starting sets without access to their unrevealed outcomes. Report which activation requirements were verified and any uncertainty about adaptive coverage. Keep ranking, reconstruction and map prediction scores as mechanism diagnostics. Assess optimization gains by confirmed campaign regret.

If the inputs cannot meet the method's minimum or make activation implausible within the planned budget, choose a representation or policy that works with the available observations or switch to another eligible previously used cohort. Match the comparison and review any revised design before execution. For E134, the fixed-Sr cohort contained only one lost-network observation, while the allocator required at least two outside the incumbent. A type of structure that exists elsewhere in an archive can still be missing from the actual search domain. [E134 audit](studies/p5-phase-local-allocation/POST_RUN_REVIEW.md)

When a suitable archive is unavailable, a synthetic design can isolate the mechanism. Control how often informative structural states are observable and how they relate to the target at other recipes. Use the standing public precomputed data rule for benchmark inputs. Establish experimental applicability with an eligible experimental archive and compatible observation timing. Treat synthetic evidence as evidence about the mechanism under the simulated conditions.

## Check the full experiment record before proposing a test

Before suggesting a next experiment, screen the complete P5 record, including the numbered reports under `experiments/`, the project history, and relevant study designs and code. The numbered index helps navigation. Include reports outside that index and earlier unnumbered work. Consider successful, null, inconclusive, and stopped studies, and identify comparable designs by how they work even when their names differ. Distinguish a scientific result from an implementation, data-access, or execution stop.

For each proposal, cite the closest experiment numbers and explain what those experiments established, which question remains open, and how the proposed comparison would answer it. Compare the mechanism, information available to each policy, data lineage, initialization, budget, controls, and registered outcomes. Reuse archived evidence or existing trajectories when they can answer the question. Remove redundant tests before presenting recommendations. Label deliberate replications and state what independent validation or uncertainty they address.

The next-step proposer and experimental designer do this check before presenting a test. The plan reviewer verifies it independently and requests revision for unresolved overlap or unsupported novelty. The factory history packet includes numbered report excerpts and the project narrative. Use the full source reports for the closest matches when available. Flag gaps in the evidence when the overlap cannot be resolved. The coordinator refreshes the packet from current reports before planning when the catalog has changed.

## Composition as the synthesis control

Use nominal composition as the sole adjustable synthesis input in P5's primary experiments. Hold processing settings such as firing temperature, dwell, and route fixed within each comparison. Use production and measurement metadata to assess comparability and variability. Give every policy the same known composition inputs and observation budget. Every policy can use the target-property measurements it has already paid for. Advance each campaign by choosing unmeasured compositions. Models may account for variability within a nominal composition without allocating evaluations to repeat assays.

Define the materials problem, target property, and controllable composition domain before comparing policies. Judge each policy on how well it optimizes that property inside the same domain and measurement budget.

Propose a different synthesis control only when a specific physical mechanism gives a reason to expect that acquired structure could better inform future choices. Explain how the control affects property-relevant structure and what can be learned before selecting an unmade recipe. Compare that rationale with the composition-only case.

## Mechanism studies using archived calculations

Select publicly released precomputed benchmarks that capture relevant composition geometry, structural variation, property scale, and information available at each selection. Use existing variation or prespecified archived subsets to study how much structure explains property differences beyond composition and how well structure from observed recipes transfers to unseen recipes. Document which mechanisms the archived data actually cover. Keep hidden ground truth and unselected structural readouts in evaluator diagnostics.

Test early criteria on independent eligible held-out groups. Judge campaign performance by full confirmed regret curves, with 12 matched counted starts, the registered early window of observations 13–20 and the primary endpoint at 40. Compare with a strong composition-only baseline and a paid-data control that demonstrably perturbs the structural information.

## Scope for method design

P5's search space includes different representations, property models, acquisition rules, and ways to organize a composition search. PIMA, PCA, Gaussian processes, and expected improvement are options. The designer may propose other surrogates, local or global search, adaptive allocation among search policies, and structure in an auxiliary prediction, a physical prior, or an observation model. Use public physical references or independently calculated structure priors when the proposal verifies their availability before selection. Compare a prior with and without updates from acquired characterization to attribute its contribution. XRD is one possible readout. The counted campaign observations supply the learning data for each policy. An unselected recipe's archived characterization and property are available only to the evaluator.

When choosing a direction, consider mechanisms that differ in what they learn from characterization and how that information changes a recipe choice. For example, test whether a readout helps distinguish physical explanations for a promising region or supports a search strategy when whole spectra are hard to forecast. These are starting points for proposal generation. Check each candidate against the full P5 record and the closest published methods before making a novelty claim.

Identify which bottleneck each proposal tests. Useful distinctions include physical relevance of a scan, transfer of the structural signal before choosing a recipe, identification from the counted observations, and the ability of a policy to exploit the signal within the remaining budget. Use prior results to choose the smallest comparison that distinguishes those explanations. Include a strong composition-only counterpart and, where applicable, a matched structural perturbation that measurably changes the input. Screen baseline regret for room to detect the planned gain. Use eligible independent sources for generalization claims. Establish lineage, nominal-recipe and property joins, and the distinction between independent preparations and repeat readings of one specimen. An audit of an already used archive can support method design when it resolves a choice of mechanism or confirms that a cohort has the necessary observations.

Single-property campaign performance is confirmed simple regret at equal numbers of counted evaluations, including the shared unordered starting set. Evaluate the full post-initialization trajectory, the registered early window at evaluations 13–20, and evaluation 40 when the design reaches that cap. Report any supported early gain even if both policies converge by evaluation 40. Use a strong, comparably flexible composition-only optimizer to test what the acquired characterization adds.

Use static candidate rankings, shortlist enrichment, structural-map accuracy, and other prediction or reconstruction metrics to diagnose mechanisms. Approve a feasible adaptive replay regardless of the direction or size of those diagnostic changes. A policy can improve exploration or use uncertainty even when its initial ranking stays the same. Plan review qualifies the archive and information boundary, the matched budget and controls, and room for a practical gain at a registered regret endpoint. Use campaign regret to assess the proposed policy. Maintain the registered data and history requirements. Follow an unsuccessful method with a different mechanism, a specific supported repair, a confirmatory replication, or a documented evidence gap.

The campaign audit found isolated measured wins with no confirmed practical recurrence on independent preparations under a matched strong recipe comparison. Check the audited source overlap and baseline headroom before choosing a new campaign. [Campaign and repeat-assay audit](reports/p5-campaign-and-repeat-assay-audit.md)

### Earlier PIMA work

Experiment 124 tested shared and scan-specific spectral factors and evaluated hidden-scan transfer. Experiment 125 tested a frozen property-free PIMA encoder. PIMA remains a candidate when a proposal identifies a distinct mechanism or validation question. [Experiment 124](experiments/0124-p5-shared-private-xrd-latent.md) · [Experiment 125](experiments/0125-p5-frozen-property-free-pima.md)

The retrospective GPSS audit verified the archived encoder and found early optimization harm when the frozen latent replaced composition. Close that replacement branch on the available evidence. A future PIMA proposal must identify a distinct mechanism and distinguish it from the earlier experiment controls. [Retrospective audit](reports/pima-validation/FINDINGS.md)

## Campaign approval and retrospective diagnostics

Judge feasible plans by their archive, paid information, matched controls, and room for a practical regret gain. A pilot score, coverage diagnostic that the policy can safely handle, forecast score, or next-assay metric cannot veto a feasible campaign. The six-sample rule in E99 missed a measured pool where always using XRD improved regret. Audit false negatives before proposing any diagnostic as a decision rule. Confirmed campaign regret remains the efficacy measure. [Researcher guidance](studies/p5-paid-anchor-portfolio/STEERING.md)

## Experiment 218 closed

**Experiment 218 isolated a loss during CAMEO’s regional property search.** After identical phase mapping, switching to global composition GP-EI reduced mean regret at measurement 40 from 2.145 to 0.149 µA for photocurrent and from 1.106 to 0.537 mT for coercivity. Starting EI immediately gave 0.549 µA and 0.919 mT. The two EI variants remained statistically unresolved. For Kerr rotation, immediate EI reached the exact optimum by 20 from 23 of 24 starts, versus 4 for CAMEO. Correct XRD assignments changed decisions without a supported regret advantage over local swaps. Keep composition EI as the reference on these two libraries. This comparison finds no reliable net gain from CAMEO within 40 measurements.

[Numbered report](experiments/0218-p5-cameo-stage-attribution.md)

## Experiment 217 closed

Experiment 217 removed the extra local-variance penalty and retained the option of zero weight. While improvement remained possible, the local term activated on 599/1,238 decisions (48.4%) versus 281/1,257 (22.4%) in E216. Correct XRD pairing changed the choice relative to both local controls on 38/1,238 decisions. No registered comparison established a benefit. At 40, coercivity regret averaged 0.858 mT for paired XRD, 0.835 for uniform geometry and 0.950 for composition EI. Paired XRD incurred 1.45 µA more mean photocurrent regret than composition EI over counts 10–20 [0.13, 3.42]. Close this local covariance design and retain composition EI as the reference for these archives.

[Numbered report](experiments/0217-p5-local-xrd-penalty-ablation.md)

## Experiment 216 closed

Experiment 216 compared local GP-EI using paired XRD against composition EI, uniform local geometry, and locally reassigned diffraction. All 288 paths completed 40 counted recipes. Kerr rotation and photocurrent reached the measured maximum for every policy in all 24 starts by 40. On coercivity, paired XRD reduced terminal regret by 0.0323 mT versus composition [−0.215, 0.419] and 0.0051 mT versus uniform geometry [−0.058, 0.065]. None of the 27 adjusted contrasts established a gain. Of 2,448 adaptive decisions on intact histories, 610 used positive local variance and 32 chose a different recipe from both local controls. These results leave composition GP-EI as the working default for these archives.

[Numbered report](experiments/0216-p5-local-xrd-contrasts.md)

## Experiment 215 closed

Experiment 215 used the released CAMEO controller on measured spectra and properties from 921 Fe–Co–Ni recipes and 288 recipes on Bi–Cu–V wafer 3928. All 288 policy paths completed through 40 recipes, with 24 matched six-recipe starts per objective and four policy arms. CAMEO had more mean regret than composition GP-EI over measurements 10–20 for Kerr rotation by 0.149 mrad [0.113, 0.181], then tied at 40. The coercivity contrasts were unresolved. On Bi–Cu–V photocurrent, CAMEO had 1.595 µA more mean regret at 40 [0.868, 2.368] and found the measured maximum from 9 of 24 starts versus 21 of 24 for GP-EI. The offline matched-neighbor analysis found no robust increase in the composition-GP's held-out property-difference error across diffraction or phase regimes for any of the three measured properties. The archived measurements were used for this authorized benchmark.

[Numbered report](experiments/0215-p5-cameo-experimental-boundaries.md)

## Experiment 214 closed

Experiment 214 checked the public Fe–Ga–Pd benchmark on 100 matched one-measurement starts. The comparison showed recovery of the early lag, with the later lead unresolved. In the paired CAMEO-minus-GP-UCB contrast, mean percent deviation differed by +8.04 [+2.09, +13.98] percentage points at measurement 5 and by -0.55 [-1.37, +0.26] over measurements 15–20. The original-code fixture matched with and without the AFLOW graph prior.

[Numbered report](experiments/0214-p5-cameo-fegapd-benchmark.md)

## Experiment 213 closed

Experiment 213 ran the verified public CAMEO controller on 64 matched panels from Synthetic D and the Fe–Co–Ni semisynthetic archive, with one or twelve shared starting recipes. All 288 paired and archived trajectories were audited through 40 observations. CAMEO had lower mean regret on Synthetic D over evaluations 13–20, with simultaneous intervals that included zero against both fitted-GP controls. GP-EI and reconstructed paper GP-UCB had lower mean early and terminal regret in the Fe–Co–Ni family under both starting protocols. CAMEO had lower mean terminal regret than uniform random in all four groups. Neither family established a CAMEO advantage over both fitted-GP controls at evaluation 40.

[Numbered report](experiments/0213-p5-direct-cameo-comparison.md)

## Experiment 212 closed

Experiment 212 audited 104 matched starts across three measured archives and eight Synthetic D libraries. The no-prior CAMEO adaptation lowered regret against both composition-only controls on Cr–Mn–O at 700 °C (evaluation 40). At least one composition-only comparator had lower regret with simultaneous interval support on Ba–Cu–S at 300 °C (mean evaluations 13–20), Ba–Cu–S at 300 °C (evaluation 40), GPSS at 400 °C (evaluation 40).

The Fe–Ga–Pd implementation audit verified that the E212 adapter reproduces CAMEO phase mapping and the phase-to-property switch on identical measured histories. The property-stage choices diverged. E212 evaluates the P5 adaptation of CAMEO. [Implementation audit](studies/p5-cameo-archive-replay/CAMEO-IMPLEMENTATION-AUDIT.md)

The authors’ MATLAB controller is now packaged as an offline CAMEO entry point. It matched the corrected author reference on 336 of 336 next-recipe choices and all 12 uninterrupted Fe–Ga–Pd paths. The paired P5 transfer remains a separate validation stage. [Runnable reference and verification](studies/p5-cameo-archive-replay/DIRECT-CAMEO.md)

[Numbered report](experiments/0212-p5-cameo-archive-replay.md)

## Experiment 211 closed

Experiment 211 completed 144 audited Locust campaigns on the public calculated E136 selenium-oxide archive. Using an observed topology change to accelerate a local shrink or restart did not achieve the registered regret benefit. Early regret was 144.67 meV/atom with intact topology versus 145.18 for the matched property-only regional policy and 144.65 for the rate-matched policy. The adjusted intervals excluded a 20 meV/atom gain against all composition-only controls at both endpoints. Same-history topology reassignment changed 13 choices through evaluation 20 and 71 through evaluation 40. At evaluation 40 the global composition forest averaged 70.30 meV/atom regret, versus 111.40 for intact topology. These results describe the tested policy and reused, fixed calculated archive.

[Numbered report](experiments/0211-p5-structure-triggered-restart.md)

## Experiment 210 closed

Experiment 210 did not improve composition optimization with acquired XRD. On the 98-formula public calculated JARVIS archive, XRD-guided recombination had 151.93 meV/atom of mean regret over evaluations 13–20 versus 100.38 for composition EI and 117.44 for the same recombination rule driven by nominal chemistry. The adjusted interval versus composition EI confirmed higher regret, and all four composition-only comparisons excluded a 20 meV/atom early gain. Reassigning paid diffraction changed at least one early choice on 39/48 starts, so the structural input could affect selection. Its early regret contrast with live reassignment was unresolved. The two calculated archives support an inference about this mechanism and search policy, with no physical measurements.

[Numbered report](experiments/0210-p5-xrd-parent-recombination.md)

The sealed Locust rerun reproduced the primary early-regret comparison exactly. The same recipe sequence was selected in 574 of 576 campaigns and the registered decision was unchanged. [Locust reproduction](studies/p5-xrd-parent-recombination/LOCUST_REPLAY.md)

## Experiment 209 closed

Experiment 209 completed 240 independently checked campaigns on the two previously used measured XRD archives. Paired entropy search passed the registered joint criterion in none of four archive–endpoint comparisons. The adjusted intervals against matching composition entropy excluded a 0.05 eV gain in all four. On Cr–Mn–O, paired entropy had 0.08613 eV more regret than either EI policy at count 40. Ba–Cu–S paired entropy and composition entropy tied at count 40. The reassignment control did not meet the activity criterion on either archive, and doubling the posterior draws changed the selected recipe on 114 of 192 checked histories. The finding is conditional on the tested predictor, numerical approximation and archived pools.

[Numbered report](experiments/0209-p5-paired-entropy.md)

## Experiment 208 closed

Experiment 208 reran the E206 oracle noise calibration across 32 matched Synthetic D panels. The calibrated oracle met the registered joint practical criterion in zero of eight coupled setting–endpoint comparisons. An adjusted interval excluded a practical combined gain in one comparison. At the strongest coupling and highest noise, the terminal gain over the original composition baseline was +0.03144 with an adjusted 95% interval of −0.15049 to +0.19102 of the target range. Applying the same reduced GP noise to raw observations captured most of that point gain. The incremental benefit attributable to XRD remained unresolved.

[Numbered report](experiments/0208-p5-e206-oracle-noise-calibration.md)

## Experiment 207 closed

Experiment 207 ran the E205 hyperparameter sensitivity supplement on 104 matched archived starting panels. Neither refitted XRD policy met the practical gain criterion over refitted composition on any measured archive or endpoint. Adjusted intervals excluded a practical gain in 7/12 measured XRD-versus-composition comparisons. Synthetic D was sensitive to the refit. PCA had lower early regret than both composition and NMF under MAP.

[Numbered report](experiments/0207-p5-e205-hyperparameter-sensitivity.md)

## Experiment 206 closed

Experiment 206 tested a paid-only XRD control variate on eight reused Synthetic D landscapes. All 768 paired campaigns completed and passed their independent audits. The learned adjustment met the registered joint regret criterion at none of the eight coupled noise-by-endpoint comparisons, and the reassignment control was active in every coupled window. At the strongest planted coupling and higher noise, the correction reduced the common-start property error RMS from 0.18094 to 0.16634 but produced 0.02292 more terminal latent regret than noise-aware composition EI, in fractions of the target range. The adjusted gain interval was −0.08433 to +0.02243. The oracle reduced observation error further and had inconsistent regret across settings. The controlled result concerns this learner, fixed acquisition rule, and the simulated within-specimen noise. The sealed replay ran on local CPU after Locust reset both SSH connections before login.

[Numbered report](experiments/0206-p5-xrd-control-variate.md)

## Experiment 205 closed

Experiment 205 compared rank-two NMF and PCA inside the same concatenated composition and XRD score GP. The independently audited replay covered 104 matched starts and 416 campaigns across three measured archives and eight Synthetic D libraries. No archive showed a clear NMF advantage over matched PCA at either endpoint. Synthetic D showed a 0.07481 reduction in early regret relative to composition EI on the target-range scale, with an adjusted interval of 0.01807 to 0.13327. The synthetic terminal interval favored correct pairing against live reassignment, while the PCA arm found all 32 optima by count 40. The registered joint criterion was unmet throughout. The NMF solver reached its iteration cap in 53 of 8,736 live and shadow NMF fits. All runs used the finite-iteration procedure registered before launch.

[Numbered report](experiments/0205-p5-nmf-vs-pca-xrd.md)

## Experiment 204 closed

Experiment 204 carried out the adaptive PIMA comparison on the two previously used measured HTEM archives. Both audits verified 192 matched campaign replays through count 40. Retraining reduced early mean regret versus frozen PIMA on Ba–Cu–S by 0.0307 eV, with an adjusted 95% interval of 0.0052 to 0.0783 eV. On that archive, retrained PIMA had 0.0663 eV more early regret than composition-only expected improvement, and its adjusted terminal interval excluded a 0.05 eV gain over that baseline. The retraining effect versus frozen PIMA remained unresolved on Cr–Mn–O at both endpoints and on Ba–Cu–S at 40. Neither archive met the joint criterion for a structural optimization gain. The comparisons describe site selection within the two fixed measured archives.

[Numbered report](experiments/0204-p5-adaptive-pima-measured-xrd.md)

## Experiment 203 closed

Experiment 203 tested whether refitting both stages of PIMA after each paid measurement improves optimization. Across 32 matched starts on eight previously used Synthetic D libraries, retrained PIMA had higher mean regret than frozen PIMA at measurements 13–20 and at 40. The adjusted early interval excludes an improvement of two percentage points of the target range from retraining versus freezing. The terminal interval leaves that size of improvement possible. Correctly paired XRD did improve early regret over the retrained shuffled-XRD control. The registered improvement over composition-only expected improvement was unresolved at both endpoints. The results apply to these simulated libraries.

[Numbered report](experiments/0203-p5-adaptive-pima-retraining.md)

## Experiment 202 closed

E202 ran 240 confirmed-replay trajectories on the previously used AFLOW cohort. At evaluation 40, intact paid-volume interaction selection averaged 926.62 meV/atom regret, versus 872.43 for matched reward-only selection, 672.09 for ordinary composition EI, and 420.08 for the property-only forest. Paired structure added no demonstrated optimization benefit on this archive. The full report includes the paired intervals and reassignment activity.

[Numbered report](experiments/0202-p5-aflow-paid-volume-interaction-selection.md)

## Experiment 201 closed

E201 audited 192 logical Li64 paths with 190 unique executions and 144 archived references. At count 40, far minus near regret was +37.97 [+11.35, +71.45] meV/atom on 40 matched panels and three minus two swaps gave +6.12 [-20.63, +32.66] on 42 matched panels. Distance attribution did not pass and strength attribution did not pass. The six-panel interaction is descriptive. Inference covers initialization variation on the fixed calculated archive.

[Numbered report](experiments/0201-p5-li64-matched-readability-exchanges.md)

## Experiment 200 closed

E200 audited 192 new and 96 archived Li64 trajectories across 48 panels. At count 40, EI minus intact regret was +45.90 [+18.65, +75.11] meV/atom and fixed-quota medoids minus intact was +125.66 [+103.67, +143.07]. Practical incremental benefit passed. Strict exchange sensitivity did not pass and augmented exchange sensitivity passed. Fixed-quota retention was material loss and measured-quota retention was material loss. Early incremental benefit did not pass. Inference covers starting-panel variation on this fixed archive.

[Numbered report](experiments/0200-p5-li64-readability-coverage.md)

## Experiment 199 closed

E199 audited 144 new and 192 archived Li64 trajectories across 48 matched panels. At count 40, fully nominal minus intact regret was +78.16 [+46.02, +107.91] meV/atom and measured quota minus intact was +64.78 [+37.83, +92.50]. Incremental readability support was supported. Chemistry-constrained placement was insufficient activity with 32 adequate panels. Early incremental support was joint margin excluded. Inference covers variation in starting panels on this fixed archive.

[Numbered report](experiments/0199-p5-li64-chemistry-controlled-readability.md)

## Experiment 198 closed

E198 audited 288 new and 144 archived trajectories on 48 matched Li64 panels. At count 40, fixed-quota volume minus readability regret was +123.59 [+96.00, +146.66] meV/atom. Fixed-quota retention was material loss and placement was unresolved. Conditional volume retention was material loss. Early fixed-quota retention was within margin without practical support. Inference covers starting-panel variation on this fixed calculated archive.

[Numbered report](experiments/0198-p5-li64-initial-volume-placement.md)

## Experiment 197 closed

E197 audited 192 trajectories on 48 matched AFLOW panels. At count 40, mean intact regret was 720.69 meV/atom. Comparator-minus-intact gains with adjusted intervals were -48.60 [-168.39, +77.54] for ordinary EI, +50.10 [-68.24, +175.91] for residual placement and +8.16 [-126.93, +145.50] for exchanged placement. The terminal practical assessment was unresolved and placement attribution was unresolved. The early practical assessment was joint margin excluded and placement attribution was unresolved. Inference covers starting-panel variation on this fixed calculated archive.

[Numbered report](experiments/0197-p5-aflow-initial-paired-volume-placement.md)

## Experiment 196 closed

E196 audited 288 trajectories on 48 fresh matched Li64 panels. Initial-only minus continuous regret at count 40 was +1.14 [-4.12, +10.62] meV/atom with an adjusted 99.5% interval. The retention assessment was retained. The timing assessment was unresolved. Inference covers starting-panel variation on this fixed calculated archive.

[Numbered report](experiments/0196-p5-li64-initial-readability-retention.md)

## Experiment 195 closed

E195 audited 120 new paths and 120 E194 references on 24 matched Li64 panels. Initial-only minus continuous regret at count 40 was -2.88 [-45.00, +39.24] meV/atom with a simultaneous 95% interval. The initial-only retention assessment was unresolved. Severe misses occurred on 0 initial-only and 0 continuous panels. These results concern starting-panel variation on one fixed calculated archive.

[Numbered report](experiments/0195-p5-li64-readability-timing.md)

## Experiment 194 closed

E194 audited 120 fresh Li64 paths on 24 matched panels. Exchanged minus intact regret was +61.40 [+26.70, +96.10] meV/atom at count 40 and +1.05 [-33.65, +35.75] over counts 13–20, with simultaneous 95% intervals. The terminal benefit replicated. The early comparison had insufficient exchange activity for attribution. These findings concern initialization on the fixed calculated archive.

[Numbered report](experiments/0194-p5-li64-fresh-availability-placement.md)

## Experiment 193 closed

E193 audited all 168 Li64 paths across 24 matched starts. Exchanged-mask minus intact-mask regret was +47.77 [+12.58, +82.95] meV/atom at count 40 and +3.52 [-31.66, +38.71] early, with simultaneous 95% intervals. The placement benefit is supported at count 40 and unresolved under the registered positive-lower-bound rule early. Inference is limited to the calculated paired-relaxation archive.

[Numbered report](experiments/0193-p5-li64-availability-placement.md)

## Experiment 192 closed

E192 completed 192 audited Castelli paths. Gains over the matched property-only interaction were -1.43 [-12.76, +9.91] early and +2.75 [-8.58, +14.08] at 40 in meV/atom.

[Numbered report](experiments/0192-p5-castelli-signed-lattice-interactions.md)

## Experiment 191 failed

Experiment 191 consumed one authorized slot when Locust accepted job 193468. The scheduler reported a terminal execution failure. This experiment yielded no auditable performance comparison.

[Numbered report](experiments/0191-p5-portable-displacement-omission-ei.md)

## Experiment 190 failed

E190 ran on Locust. A separate reconstruction recovered 8 of eight disputed proposals and 4 of their weight vectors. The independent audit remained incomplete, so this submission consumed one slot with efficacy estimates withheld.

[Numbered report](experiments/0190-p5-composition-matched-displacement-omission-ei.md)

## Experiment 189 closed

On 48 starting sets, intact grouping gained -2.038 meV/atom over ordinary EI at count 40 (simultaneous interval -6.115 to 0.000). E189 did not meet the registered terminal support criterion and did not meet the early criterion. Reassignment was active on 7 early panels and 46 full-window panels. Inference covers starting-set variation on this calculated alloy archive. [Results](studies/p5-triplet-omission-ei/summary.json)

[Numbered report](experiments/0189-p5-triplet-omission-ei.md)

## Experiment 188 closed

E188 completed 192 trajectories in one submission. At count 40 the intact arm averaged 2.718 meV/atom regret and ordinary EI averaged 0.443. Window 13-20 did not meet the structural-support criteria, with reassignment active on 6/48 panels. Weak reassignment leaves pairing attribution unresolved. Window 40 did not meet the structural-support criteria, with reassignment active on 45/48 panels.

[Numbered report](experiments/0188-p5-displacement-residual-transfer.md)

## Experiment 187 closed

E187 completed 336 trajectories and 13,440 counted evaluations. At count 40, the paired gain over widened nominal ranking was 1.947 meV/atom (adjusted interval -10.137 to 11.760). At count 40, widened reassignment qualified on 48/48 panels. The practical structural attribution criteria did not pass. At counts 13–20, widened reassignment qualified on 43/48 panels. The practical structural attribution criteria did not pass.

[Numbered report](experiments/0187-p5-displacement-ranking-shortlist-width.md)

## Experiment 186 closed

At the primary endpoint of 40 evaluations, the intact ranker did not meet the structural attribution criteria. Mean gain against archived EI was -2.45 meV/atom. Reassignment qualified at least five times in 47/48 panels (36 required). Over evaluations 13–20, the intact ranker did not meet the structural attribution criteria. Mean gain against archived EI was 0.80 meV/atom. Reassignment qualified at least five times in 23/48 panels (36 required). Inference covers starting-set variation on this fixed calculated alloy archive.

[Numbered report](experiments/0186-p5-displacement-selected-pairwise-ranking.md)

## Experiment 185 closed

The early matched-minus-intact gain was -0.94 meV/atom with an adjusted interval of -3.60 to 0.03. At the early endpoint the adjusted interval against matched was -3.60 to 0.03 meV/atom, below the 20 meV/atom margin. The registered joint endpoint support criterion remained unmet. The terminal matched-minus-intact gain was -0.65 meV/atom with an adjusted interval of -2.59 to 0.00. At the terminal endpoint the adjusted interval against matched was -2.59 to 0.00 meV/atom, below the 20 meV/atom margin. The registered joint endpoint support criterion remained unmet. 18 of 48 panels met the reassignment criterion, against the required 36. Reassignment activity was insufficient to resolve attribution to the correct pairing. Inference covers starting sets on this fixed calculated alloy archive.

[Numbered report](experiments/0185-p5-displacement-local-expert-selection-replay.md)

## Experiment 184 failed

**Experiment 184 recorded a launch failure.** Locust job 193435 stopped before opening the evaluator. The batch supplied a `.part` filename and the worker required a `.json` suffix. The job consumed one authorized slot and produced no observations or performance comparison.

[Numbered report](experiments/0184-p5-displacement-local-expert-selection.md)

## Experiment 183 closed

**Experiment 183 completed.** On 24 fresh starts, site-resolved displacement gained **-11.99 [-33.56, 8.02] meV/atom** over the repaired property-only policy at evaluations 13–20 and **3.55 [0.00, 14.21]** at evaluation 40. The intervals adjust for all six registered contrasts.

[Numbered report](experiments/0183-p5-solver-repair-fresh-panels.md)

## Experiment 182 closed

**Experiment 182 completed.** Site-resolved relaxation gained 8.36 [-12.64, 28.38] meV/atom over its matched property control at evaluations 13–20 and -2.34 [-15.77, 10.62] at 40. The nominal optimizer used ordinary-EI fallback on 31 of 672 adaptive decisions.

[Numbered report](experiments/0182-p5-site-relaxation.md)

## Experiment 181 closed

**Experiment 181 completed.** Acquired element-pair relaxation gained 3.54 [−10.40, 17.19] meV/atom over a same-capacity composition-only policy at evaluations 13–20 and 2.04 [0.00, 8.15] at 40. Active within-recipe rotation changed many choices, and the gains fell short of the 20 meV/atom practical target on the 975-composition archive.

[Numbered report](experiments/0181-p5-element-pair-relaxation.md)

## Experiment 178 closed

**Experiment 178 completed the ten-report program. The reproducible manuscript evidence package separates gains from changing the optimizer, hindsight structural opportunity, and the held-out paid-pilot results.**

[Numbered report](experiments/0178-p5-benchmark-manuscript-evidence.md)

## Experiment 177 closed

**Experiment 177 completed. Twelve comparisons passed structural reassignment activity, and none established a practical gain versus either matched property-only or reassigned structure.**

[Numbered report](experiments/0177-p5-archived-pairing-control-activity.md)

## Experiment 176 closed

**Experiment 176 completed. Excluding AFLOW reduced the descriptive assay-40 gain over ordinary EI from 33.92 to 0.71 meV/atom across the remaining archived cases.**

[Numbered report](experiments/0176-p5-archived-source-lineage-sensitivity.md)

## Experiment 175 closed

**Experiment 175 completed. All early cases had enough baseline headroom for a practical gain, and archived continuations still fell below the threshold in 38 of 42.**

[Numbered report](experiments/0175-p5-archived-headroom-and-continuation.md)

## Experiment 174 closed

**Experiment 174 completed. Late AFLOW gains over ordinary EI often grew without a corresponding gain over the matched property-only policy.**

[Numbered report](experiments/0174-p5-archived-regret-timing.md)

## Experiment 173 closed

**Experiment 173 completed. A frozen structural pilot did not establish lower campaign regret than its matched property-input pilot on disjoint AFLOW starting memberships.**

[Numbered report](experiments/0173-p5-paid-pilot-held-out-starts.md)

## Experiment 172 closed

**Experiment 172 completed. A rounded-up 10% cap retained all four early and eleven terminal practical hindsight opportunities on AFLOW.**

[Numbered report](experiments/0172-p5-switch-opportunity-activation-quota.md)

## Experiment 171 closed

**Experiment 171 completed. Relaxing companion-window protection added no 20 meV/atom hindsight opportunities. Every terminal case at a 10 meV/atom target still came from AFLOW.**

[Numbered report](experiments/0171-p5-switch-opportunity-margin-sensitivity.md)

## Experiment 170 closed

**Experiment 170 completed. Single-control removal restored three threshold-reaching hindsight opportunities, all on AFLOW.**

[Numbered report](experiments/0170-p5-switch-opportunity-control-constraints.md)

## Experiment 169 closed

**Experiment 169 completed. Eight of eleven terminal AFLOW hindsight opportunities survived every single-start deletion after reoptimization.**

[Numbered report](experiments/0169-p5-switch-opportunity-influence.md)

## Experiment 168 closed

**Experiment 168 completed. Hindsight switching against four controls had practical early and terminal opportunities only in the AFLOW archive family. The archived benchmark program is complete.**

[Numbered report](experiments/0168-p5-archived-pilot-switch-ceiling.md)

## Experiment 167 closed

**Experiment 167 completed. The archive audit found three practical terminal gains against standard EI and zero against the matched property-only optimizer. All three gains against standard EI reused the full AFLOW recipe archive.**

[Numbered report](experiments/0167-p5-archived-structure-attribution.md)

## Experiment 166 closed

**Experiment 166 completed the ten-experiment run. Adaptation from completed assay blocks did not establish a practical structural regret gain.**

[Numbered report](experiments/0166-p5-paid-block-exploration-allocation.md)

## Experiment 165 closed

**Experiment 165 completed. Repeat avoidance left the fresh-start AFLOW gain unresolved and increased regret in the d-block and main-group chemistry stratum.**

[Numbered report](experiments/0165-p5-repeat-avoidance-fresh-transfer.md)

## Experiment 164 closed

**Experiment 164 completed. A fresh-start AFLOW forest comparison left the incremental structural gain unresolved.**

[Numbered report](experiments/0164-p5-forest-fresh-start-transfer.md)

## Experiment 163 closed

**Experiment 163 completed. The structure-compatibility bonus did not establish a practical benefit for composition interpolation.**

[Numbered report](experiments/0163-p5-structure-compatible-interpolation.md)

## Experiment 162 closed

**Experiment 162 completed. The forest lowered AFLOW terminal regret against standard EI, with incremental structural value unresolved. It performed worse than recipe EI on FCC alloys.**

[Numbered report](experiments/0162-p5-structure-supervised-forest.md)

## Experiment 161 closed

**Experiment 161 completed. Structural weighting of paid property contrasts changed selections without establishing practical regret gains.**

[Numbered report](experiments/0161-p5-structure-weighted-property-contrasts.md)

## Experiment 160 closed

**Experiment 160 completed. Paid structural calibration of exploration uncertainty did not establish a practical regret gain.**

[Numbered report](experiments/0160-p5-structural-confidence-calibration.md)

## Experiment 159 closed

**Experiment 159 completed. Structural repeat avoidance improved AFLOW regret against standard EI, with incremental structural benefit unresolved.**

[Numbered report](experiments/0159-p5-structural-repeat-avoidance.md)

## Experiment 158 closed

**Experiment 158 completed. Using lattice gradients to favor geometrically stable composition directions did not improve regret.**

[Numbered report](experiments/0158-p5-structure-tangent-steps.md)

## Experiment 157 closed

**Experiment 157 completed. Using paid structure to alternate local search anchors did not establish a practical regret gain.**

[Numbered report](experiments/0157-p5-paid-anchor-portfolio.md)

## Experiment 156 closed

**Experiment 156 completed the ten-experiment run. Known synthetic topology–reward coupling did not produce consistent regret gains for the joint GP.**

[Numbered report](experiments/0156-p5-synthetic-topology-coupling.md)

## Experiment 155 closed

**Experiment 155 completed. The joint topology GP did not meet the improvement criterion on any of three calculated archives.**

[Numbered report](experiments/0155-p5-joint-topology-gp.md)

## Experiment 154 closed

**Experiment 154 completed. The geometry supplement did not improve campaign regret in either AFLOW chemistry group.**

[Numbered report](experiments/0154-p5-aflow-chemistry-strata.md)

## Experiment 153 closed

**Experiment 153 completed the geometry supplement to the property chemistry metric.** AFLOW terminal gain versus composition EI was 160.30 [36.40, 334.80] meV/atom. The geometry supplement showed no AFLOW gain over the same metric learned from property alone.

[Numbered report](experiments/0153-p5-geometry-supplemented-metric.md)

## Experiment 152 closed

**Experiment 152 completed the joint phase-and-reward Thompson sampling comparison.** AFLOW and Li64 had positive terminal estimates against composition EI, but matched recipe-only sampling explained the AFLOW point gain and nearly matched Li64. No registered practical gain was established.

[Numbered report](experiments/0152-p5-joint-phase-thompson.md)

## Experiment 151 closed

**Experiment 151 completed the geometry-informed chemistry metric test.** On AFLOW the terminal point gain over composition EI was 82.70 meV/atom, with an interval spanning zero and a larger point gain for the property-only metric. Li64 had a smaller favorable early comparison against property-only. No roster passed the registered criterion.

[Numbered report](experiments/0151-p5-geometry-chemistry-metric.md)

## Experiment 150 closed

**Experiment 150 completed the online phase-trust test.** Feedback produced no registered practical gain. Terminal regret was exactly equal to the fixed-weight control on every AFLOW and Li27 start.

[Numbered report](experiments/0150-p5-online-phase-trust.md)

## Experiment 149 closed

**Experiment 149 completed the paid volume-gradient kernel test.** AFLOW had a +25.88 meV/atom terminal point gain over recipe EI, with an adjusted interval from −34.12 to 101.51. Reassigned contrasts and the activity check left structure-specific attribution unresolved, and no roster met the registered criterion.

[Numbered report](experiments/0149-p5-volume-gradient-kernel.md)

## Experiment 148 closed

**Experiment 148 completed the bounded structural-information acquisition test.** Terminal estimates versus composition EI were +10.72 meV/atom on Li64, −3.24 on Li27, and +13.12 on AFLOW. The prespecified practical criterion was unmet on all rosters, and mean early regret was higher on every roster.

[Numbered report](experiments/0148-p5-structural-information.md)

## Experiment 147 closed

**Experiment 147 completed the shared phase GP test on three archived rosters.** The measured-label approach missed the practical gain threshold on every roster. On AFLOW, an active phase-label reassignment achieved lower terminal regret than the measured labels.

[Numbered report](experiments/0147-p5-shared-phase-mixture.md)

## Experiment 146 closed

**Experiment 146 completed the external pilot-selector test on AFLOW and the frozen rule failed its registered criteria.** Every pilot had 12 readable observations. Both cutoffs therefore selected phase on all 48 starts. The resulting policy increased early regret by 24.19 [3.65, 53.07] meV/atom over composition EI. At assay 40, phase averaged 731.86 meV/atom regret and composition EI averaged 690.97. A hindsight selector could have gained 69.59 meV/atom over composition EI on those same terminal paths.

[Numbered report](experiments/0146-p5-aflow-pilot-selector.md)

## Experiment 145 closed

**Experiment 145 completed the two-cohort upper-bound ablation and closed the ten-experiment budget.** On the favorable E142 cohort, retaining the bound improved terminal regret by 11.58 [0.99, 25.74] meV/atom with availability-matched nominal labels. The original gain mostly survived without the bound when phase labels were measured. The larger E144 cohort gave smaller early effects for both label sources, with adjusted intervals spanning zero and upper limits below the 20 meV/atom practical scale.

[Numbered report](experiments/0145-p5-phase-censor-mechanism.md)

## Experiment 144 closed

**Experiment 144 completed the early-window transfer test on 968 paired alloy compositions.** Intact phase and geometry-availability coding gained 0.18 and 0.31 meV/atom over composition EI, respectively. Their adjusted upper bounds were 8.28 and 8.43, below the registered practical gain of 20. The terminal endpoint lacked headroom in the development runs. No paid history had enough recognized labels to make the exact-phase reassignment adequate.

[Numbered report](experiments/0144-p5-alloy-phase-replication.md)

## Experiment 143 closed

**Experiment 143 completed its independently reviewed qualification on 126 dichalcogenide recipes.** Both composition baselines averaged 5.06 meV/atom confirmed regret across assays 13–20 and reached the exact optimum by assay 40 in all 24 starting panels. The predeclared 20 meV/atom minimum headroom condition did not pass, so this archive did not test the reserved structural policies.

[Numbered report](experiments/0143-p5-tmd-phase-replication.md)

## Experiment 142 closed

**Experiment 142 completed its reviewed Locust replay, exactly reproducing all 96 Experiment 141 paths.** Mean confirmed regret at assay 40 was 47.04 meV/atom for composition EI, 1.43 for measured phase labels, 4.00 for availability-matched nominal labels and 6.86 for stronger reassignment. All availability-aware variants removed the large terminal misses seen with composition EI. The measured-label advantage against either new control remains unresolved, and stronger reassignment was adequately active in 11 of 24 starts.

[Numbered report](experiments/0142-p5-phase-attribution.md)

## Experiment 141 closed

**Experiment 141 completed both reviewed Locust stages on 281 paired archived alloy compositions.** The intact two-surface policy averaged 1.43 meV/atom final regret, versus 47.04 for composition EI, 60.69 for nominal two-surface EI and 4.16 for reassigned phase labels. Its adjusted terminal gain over composition EI was 45.61 [10.64, 87.27]. The gain over the reassigned-label control was 2.72 [−0.03, 8.19], and pairing passed on only six of 24 starts. The terminal performance motivates a matched test of geometry eligibility and phase identity.

[Numbered report](experiments/0141-p5-censored-phase-ei.md)

## Experiment 140 closed

**Experiment 140 completed on Locust with 975 calculated ternary alloy recipes.** Measured-displacement leverage averaged 70.57 meV/atom regret over assays 13–20 versus 71.91 for global composition EI, a gain of 1.35 [−6.13, 7.16]. Both policies and the matched nominal-disorder policy reached the archive optimum on every reserved start by assay 40. The displacement reassignment passed on 15 of 24 starts. The analysis excludes a practical early gain for the tested leverage rule and leaves pairing-specific attribution limited.

[Numbered report](experiments/0140-p5-sqs-observation-leverage.md)

## Experiment 139 closed

**Experiment 139 completed both reviewed Locust stages on 1,378 calculated cubic oxynitride recipes.** The measured-lattice correction changed 423 of 672 choices relative to nominal mismatch, and the pairing control passed on 22 of 24 starts. Mean verified regret at assay 40 was 38.50 meV/atom with measured lattice, 32.17 with nominal mismatch and 26.50 with global composition EI. The adjusted measured-vs-composition gain was −12.00 meV/atom [−23.50, −1.83]. The direct cubic mismatch correction did not establish practical benefit despite headroom and an active structural control.

[Numbered report](experiments/0139-p5-oxynitride-strain-observation.md)

## Experiment 138 closed

**Experiment 138 completed both reviewed Locust stages on 1,298 calculated layered carbides.** The donor weighting applied to every top-eight composition-EI candidate, and the pairing control passed on 22 of 24 starts. Intact bond weighting averaged 71.97 meV/atom regret across assays 13–20, versus 68.25 for property-only transfer and 67.16 for reassigned bond weights. The adjusted intact gain versus property transfer was −3.71 meV/atom [−13.97, 0.00]. At assay 40 the same three policies averaged 14.42, 15.16 and 13.68 meV/atom. Broader reach and an active control did not establish a practical gain from the acquired bond weights.

[Numbered report](experiments/0138-p5-max-donor-transfer.md)

## Experiment 137 closed

**Experiment 137 completed both reviewed Locust stages on 1,298 calculated layered carbide recipes.** Intact structure averaged 90.84 meV/atom regret over assays 13–20 and 18.11 at assay 40, compared with 90.53 and 17.37 for the matched property-only direction. Only five of 24 starts met the structural pairing criterion. The directional intervention reached 0.67 of the eight highest composition-EI candidates per decision on average, and intact structure changed just 19 of 672 same-history decisions versus the matched property policy. The measured Al bond did not establish a practical gain. Broader transfer without a paid target-family Al reference is an open test.

[Numbered report](experiments/0137-p5-max-a-direction.md)

## Experiment 136 closed

**Experiment 136 completed two reviewed Locust stages on 3,526 mixed-cation Se(IV) oxides.** The baselines qualified both regret windows, and topology changed 198 of 336 same-history decisions versus matched composition-only selection. The pairing control passed on all 24 starts. At assay 40 the intact topology policy averaged 104.10 meV/atom confirmed regret versus 84.90 for the matched composition-only local policy. The adjusted paired gain was −19.19 meV/atom [−41.36, −1.35]. The larger cohort and active control resolve the prior test limitations for this allocator, with no practical benefit on the registered endpoints. The next design can change the mechanism and use an independent calculated archive.

[Numbered report](experiments/0136-p5-mixed-se-topology-local.md)

## Experiment 135 closed

**Experiment 135 completed Se⁴⁺ topology qualification and a separately reviewed descriptive replay.** The composition baselines left 2.15 and 2.63 meV/atom of early regret, below the registered 20 meV/atom practical margin. The original confirmatory gate stayed closed. On the unchanged 24 reserved starts the topology allocator activated in 229 of 336 local decisions and changed 142 versus matched recipe-only selection on identical histories. Early regret was 3.615 meV/atom with topology, 3.374 with global composition, 4.799 with local composition, and 3.637 with rotated topology. Paid-state coverage enabled the policy to act. The weak attribution control and small regret differences leave a practical topology-specific benefit unresolved.

[Numbered report](experiments/0135-p5-se-topology-local.md)

## Experiment 134 closed

**Experiment 134 completed the structure-guided local-search replay on 255 Sr-based oxides.** There were 254 retained networks and one lost network. The policy required two paid nonincumbent examples per class, so it fell back to composition on all 336 local slots. Intact, rotated and recipe-local trajectories were identical, with 25.57 meV/atom of early regret and 6.91 at assay 40. Both nonstructural baselines had qualified on early adaptive regret. This establishes a state-coverage limit for this policy on this cohort. The value of the allocator when it can use both states remains open.

[Numbered report](experiments/0134-p5-phase-local-allocation.md)

## Experiment 133 closed

**Experiment 133 completed the reserved adaptive Yang replay.** With 24 matched starts and 40 assays, acquired cell-shape regions improved mean confirmed regret over assays 13–20 by 0.00779 SLME points versus radius-aware composition and 0.04518 versus the matched property-region policy. Both adjusted upper bounds were below the 2-point practical gain despite more than 4.5 points of baseline early regret. All 96 trajectories reached the archive optimum by assay 40. The active rotation changed 130 of 672 same-history choices. This closes the tested Yang scalar cell-shape branch and leaves the case for identifiable phase regions open.

[Numbered report](experiments/0133-p5-yang-adaptive-regions.md)

## Experiment 132 closed

**Experiment 132 completed a CAMEO-inspired held-out region screen on Yang.** After 12 counted observations, predicted cell-shape regions improved average precision by 0.00313 over radius-aware composition and 0.00287 over an equally flexible property-region model. The adjusted upper bounds were below the registered 0.05 gain. All four policies had 70.31% precision in their eight-recipe shortlists. The shape pairing control was active on 23 of 24 starts, but the learned deformation map had higher Brier error than a constant probability forecast on hidden labels. The 40-assay campaign did not advance. The result applies to predicted cell-shape regions in the reused calculated bank and leaves the benefit of identifiable phase regions open.

[Numbered report](experiments/0132-p5-predicted-structure-regions.md)

## Experiment 131 closed

**Experiment 131 completed the Yang lattice-prior replay and a separate public precomputed Homm mechanism check.** Over assays 13–20, the combination gained 0.076 SLME percentage points over composition alone (simultaneous 95% interval −0.043 to +0.323), below the 2-point target despite 3.747 points of composition-only regret. Every policy found the archive optimum by assay 40. The pairing rotation changed 505 of 672 same-history choices. In 325 matched Homm recipe pairs, the radius prior improved cell-length forecasts, while lattice deviations showed near-zero association with same-recipe energy differences. P5 has evidence that the prior improves lattice prediction and that acquired lattice shifts selections in this replay. A practical campaign gain and a transferable condition for experimental XRD remain open.

[Numbered report](experiments/0131-p5-yang-lattice-prior.md)

## Experiment 130 closed

**Experiment 130 completed the Homm archive qualification screen.** Composition-only expected improvement reached the best archived recipe by assay 14 on all 24 starts. Confirmed simple regret averaged 0.0058 meV per atom over assays 13–20 and zero at assay 40. Both values fell below the registered 1 meV per atom threshold for running the paired physics-prior and acquired-lattice comparison. Homm had exact composition, lattice and property linkage. The result leaves the method’s efficacy unmeasured.

[Numbered report](experiments/0130-p5-homm-physics-prior.md)

## Experiment 129 closed

Experiment 129 qualified published PBE cell summaries and a recipe-derived ionic-size prior on 76 pure-Cs halide perovskites. With 12 counted lattice observations, the prior-residual GP achieved 0.0669 Å held-out lattice MAE versus 0.1211 Å for the recipe GP. The composition-EI baseline left 3.6603 percentage points of mean SLME regret over measurements 13–20 and zero at 40, when it reached the archive optimum in all 24 replays. The full four-policy XRD benefit remains unevaluated. The Yang geometry source lacks a verified per-recipe native diffraction or raw-coordinate join. An alternate Homm fixed-Pnma archive supplies coordinate–energy joins for 71 ternary ratios and awaits a headroom check. The qualification ran locally after Locust reset both SSH connections.

[Numbered report](experiments/0129-p5-physics-prior-qualification.md)

## Experiment 128 closed

Experiment 128 tested whether actual XRD improves identification of high-property neighbors beyond matched composition distance and direction. Across covered wafers, the hit rate moved from 42.5% to 40.9% in Cr–Mn–O and from 42.7% to 49.7% in Ba–Cu–S. Ba gained 6.9 percentage points versus recipe distance and 6.5 points versus spatially reassigned spectra. Its recipe gain fell below the registered 10-point threshold. The evaluator had access to both neighbors' archived spectra. No optimizer replay ran. CAMEO provides related prior work on phase-map-guided search.

[Numbered report](experiments/0128-p5-xrd-local-search-screen.md)

## Experiment 127 closed

Experiment 127 compared paid-XRD covariance attenuation with matched recipe, zero-mean and rotated-spectrum models under both expected improvement and correlated Thompson sampling. Across 640 replays, no measured archive passed the registered improvement criterion and no adjusted contrast established an acquisition interaction. At measurement 40, XRD with EI reduced Cr–Mn–O mean regret from 0.0722 to 0.0549 eV. XRD with Thompson sampling reduced Ba–Cu–S regret from 0.0950 to 0.0677 eV versus its matched Thompson baseline, while recipe EI averaged 0.0483 eV. All measured rotation controls passed. Synthetic D reached its optimum on all 32 intact-XRD Thompson trajectories, with uncertainty versus the rotated and zero-mean controls.

[Numbered report](experiments/0127-p5-soft-xrd-covariance.md)

## Experiment 126 closed

Experiment 126 completed 480 offline campaigns testing whether a paid-only XRD classifier for high-property recipes improves acquisition while retaining the contextual composition GP. No measured endpoint met the registered criterion. At 40, gated XRD and contextual composition had 0.064 and 0.072 eV mean regret on Cr–Mn–O and identical 0.048 eV regret on Ba–Cu–S. The matched recipe-only tilt reached 0.057 eV on Cr–Mn–O. Both measured pairing controls passed, and rotation changed under 4% of same-history selections. Synthetic D's structural gate activated at 8/896 decisions. This experiment tests the bounded upper-tail tilt on reused archives.

[Numbered report](experiments/0126-p5-xrd-upper-tail-ei.md)

## Experiment 125 closed

Experiment 125 completed 480 matched-policy campaign trajectories on two measured composition libraries and eight archived Synthetic D libraries. It froze a two-dimensional, property-free PIMA-style encoder after 12 starting composition–XRD pairs, then ran a property GP on only the latent coordinates through 40 counted assays. Neither measured library met the registered improvement criterion. Cr–Mn–O averaged 0.105 eV terminal regret with PIMA, 0.144 eV with plain composition, and 0.072 eV with wafer-context composition. Ba–Cu–S averaged 0.121, 0.092, and 0.048 eV, respectively. Synthetic D benefited from correctly paired spectra compared with rotated pairing, and PCA had the lowest mean regret there. The evidence covers finite-bank search with the frozen encoder and the registered acquisition policy.

[Numbered report](experiments/0125-p5-frozen-property-free-pima.md)

## Experiment 124 closed

Experiment 124 completed 488 held-out fits comparing an overlapping shared/private XRD latent with an equally sized both-shared model and matched recipe-only and paired-spectrum controls. At 24 counted samples, Cr–Mn–O held-out property contrast MAE was 0.299620 eV with recipe alone and 0.299621 eV with the shared/private latent. The paid-spectrum perturbation changed predicted contrasts by only 0.000015 eV on average. None of the registered primary transfer checks passed, so the conditional full campaign was not run. On the high-nuisance archived synthetic slice the split improved reconstruction without improving hidden-scan property contrast error.

[Numbered report](experiments/0124-p5-shared-private-xrd-latent.md)

## Experiment 123 closed

Experiment 123 tested acquired XRD as a near-tied expected-improvement reranker while keeping the property GP composition-only. It completed 448 trajectories across two fixed-temperature measured archives and two marker conditions from the same 32 synthetic worlds. Geometry-only reranking gave lower observed mean regret than intact XRD in both measured pools over counts 13–20 and at 40. The simultaneous upper bounds against geometry were below the registered 0.05 eV margin at both measured endpoints, and both measured pairing controls passed. No case met the registered practical benefit criterion.

[Numbered report](experiments/0123-p5-xrd-acquisition-reranking.md)

## Experiment 122 closed

Experiment 122 tested the HCP to HCP+BCT boundary on 404 measured W–Re–Os compositions. Reducing cross-phase covariance lowered held-out hardness-contrast MAE from 319.27 to 177.52 HV with shared fitted means and residual scales. The full-map replay completed 48 trajectories. The true phase map increased mean early regret by 16.46 HV versus the flexible property-only GP, with a simultaneous 95% interval of [6.06, 28.69] HV for that increase. Every policy reached the archive maximum by measurement 20 on all 12 starts. The rotated control passed its perturbation checks. The registered result closes this boundary-weighting branch on W–Re–Os.

[Numbered report](experiments/0122-p5-wreos-known-phase-boundary.md)

## Experiment 121 closed

Experiment 121 ran 544 trajectories on three reused measured pools and two structural conditions from the same 32 archived synthetic worlds. It compared XRD-guided composition boundaries with the identical boundary GP using property alone. Across the measured pools, the upper bounds on direct gains fell below the practical margins both early and at 40. Property-only boundaries improved mean regret over a stationary GP in Ba–Cu–S A and Nb–Mo–Ta–W. Local swaps passed on 1, 0 and 1 of 24 measured starts, leaving pairing attribution unresolved. The archived synthetic stress test remained inconclusive, and its generator had no true break of the modeled form.

[Numbered report](experiments/0121-p5-xrd-guided-boundary-replay.md)

## Experiment 120 closed

Experiment 120 completed 96 trajectories across 24 matched starts on the independent 342-site Nb–Mo–Ta–W hardness archive. Acquired (110) line width improved early regret by 0.0015 GPa and final regret by 0.0083 GPa versus composition alone. The simultaneous terminal interval [0.0000, 0.0250] GPa excluded the registered practical gain of 0.05 GPa for this wafer and policy. Eight starts met the local-swap adequacy rule, leaving pairing attribution unresolved. In six composition holdouts, the model could forecast line width, while including the site's own measured width left pooled hardness prediction error essentially unchanged.

[Numbered report](experiments/0120-p5-nbmotaw-width-replay.md)

## Experiment 119 closed

Experiment 119 tested the named Li₃YCl₆ secondary phase on 28 measured GPSS lots at 400 °C across 10 archived batch groups. The held-batch mean conductivity error was 0.21372 log₁₀(S/cm) for composition alone, 0.23079 with the specimen's own phase fraction and 0.21446 with a phase forecast. In matched synthetic series and parallel mixing cases, the parallel case produced a mean gain of 0.31062 log₁₀(S/cm) with the own phase fraction, and the gain disappeared when it was forecast from chemistry. The measured archive failed the predictive check for this descriptor. The study closed at the mechanism diagnostic.

[Numbered report](experiments/0119-p5-gpss-li3ycl6-mechanism.md)

## Experiment 118 closed

Experiment 118 replayed archived diffraction in two JARVIS nominal ABO₃ chemistry strata, with 173 distinct formulas and 96 matched search trajectories. Correctly paired peaks changed mean regret over observations 13–20 by −0.000528 eV/atom versus composition only [−0.004957, +0.003901]. Every policy reached the archive minimum by observation 40 on all 24 starts. Formation-energy contrast error increased with the tested structural representation both when held-out peaks were supplied and when they were hidden. The replay yielded no evidence of an archive-search advantage or a transferable early dataset rule.

[Numbered report](experiments/0118-p5-jarvis-formation-energy-xrd.md)

## Experiment 117 closed

Experiment 117 used 64 matched synthetic families on the W–Re–Os composition grid with GPSS-calibrated diffraction scales. Strong property relevance and cross-recipe structural transfer produced an early gain of +0.02788 target SD with a simultaneous interval spanning zero, and a terminal gain of −0.03221 [−0.09575, +0.02019] versus composition alone. The registered practical terminal gain of 0.05 target SD was excluded for this design. The frozen 12-sample rule also failed to improve held-out synthetic campaigns. A usable condition for measured campaigns remains unestablished.

[Numbered report](experiments/0117-p5-synthetic-structure-conditions.md)

## Experiment 116 closed

Experiment 116 replayed 496 fixed-process W–Re–Os compositions with published XRD phase labels and Vickers hardness. Intact phase-assisted BO lowered mean terminal regret from 14.83 to 11.67 HV with a simultaneous interval on improvement of [−0.50, +9.67] HV. It had higher mean regret over observations 13–20 (142.04 versus 82.49 HV). Local swaps passed the phase-change convention on 2 of 12 starts. A phase-specific benefit and a dataset selection rule remain unestablished.

[Numbered report](experiments/0116-p5-wreos-phase-label.md)

## Experiment 115 development replay closed

Experiment 115 compared composition-only Bayesian optimization with whole-pattern XRD at a fixed 400 °C firing setpoint on 167 GPSS compositions. Intact XRD reduced mean regret over observations 13–20 from 0.16504 to 0.12922 log₁₀(S/cm). The simultaneous interval on direct improvement was [−0.01139, +0.08924], below the registered 0.10 practical benchmark at its upper end. Every arm found the archive optimum on all 12 starts by observation 40. The reused archive and sparse validated phase annotations leave the dataset condition open.

[Numbered report](experiments/0115-p5-gpss-400c-whole-pattern.md)

## Experiment 114 development replay closed

Experiment 114 completed 84 measured development trajectories on the 352-recipe GPSS archive. Each policy counted 12 shared initial observations within a 40-observation budget. Intact joint PIMA had mean final regret 0.11765 log10(S/cm), versus 0.12480 for recipe-only and 0.07892 for simple phase. Its final regret tied both mapped-spectrum controls on every start. The public TEXplorer SnSe record count was below the registered start size. Independent measured validation and the repeat-based condition remain open.

[Numbered report](experiments/0114-p5-phase-informed-pima-campaign.md)

## Experiment 113 closed

Experiment 113 tested a fixed acquired-XRD optimizer in two previously unused measured hydrogen evolution archives and four historical optical-gap pools. Neither new archive showed a clear benefit over inputs-only Bayesian optimization and matched spectrum controls. The early cross-deposition rank diagnostic was zero on all 12 Au–Ir–Rh starts and unavailable on the single-deposition Ir–Pd–Pt–Rh–Ru archive. The study did not validate a dataset-selection rule.

[Numbered report](experiments/0113-p5-measured-uncertain-coupling.md)

## Experiment 112 closed

Experiment 112 compared PCA1 and PCA1+PC2 on the two fixed Cr–Mn–O pools and 16 matched synthetic worlds. Across measurements 7–20, intact PC2 gained -0.0010 [-0.0091, +0.0079] eV on measured data. The measured pairing-specific criterion was unmet. In the synthetic second-direction regime, learned PC2 gained -0.006 [-0.020, +0.006] target SD, and the known-score model gained +0.006 [-0.012, +0.025] target SD. The synthetic result did not meet the full registered criterion.

[Numbered report](experiments/0112-p5-pca-component-dimension-corrected-replay.md) · [Independent review](studies/p5-pca-component-dimension-corrected-replay/POST_RUN_REVIEW.md)

## Experiment 111 stopped

Experiment 111 was stopped on Locust before it returned a verified result. The submitted worker still recorded both planted XRD coefficients for the synthetic one-score control. The exact implementation review required one coefficient at that boundary and a fabricated invariance check before submission.

[Numbered record](experiments/0111-p5-pca-component-dimension-replay.md)

## Experiment 110 closed

Experiment 110 tested whether acquired XRD speeds discovery across two held-out HTEM pools using 24 matched starts per pool and 40 observations per path. For the exact archive optimum, intact XRD saved an equal-pool mean of -1.88 [-4.00, +0.02] observations over composition and -0.47 [-1.62, +0.70] over the local maps, with paired pointwise 95% intervals in brackets. The registered recurrence criterion was unmet for the exact optimum and unmet for the target within 0.05 eV.

[Numbered report](experiments/0110-p5-htem-xrd-timing-replication.md) · [Independent review](studies/p5-htem-xrd-timing-replication/POST_RUN_REVIEW.md)

## Experiment 109 closed

Experiment 109 compared acquired XRD with composition-only EI and local mapped controls across two 175-site Cr–Mn–O pools, using 24 matched starts per pool and 40 measurements per path. The equal-pool direct gain averaged -0.0100 [-0.0208, +0.0007] eV across measurements 7–20 and was -0.0003 [-0.0031, +0.0025] eV at 40. The practical early result was excluded at the registered margin and the terminal result was excluded at the registered margin.

[Numbered report](experiments/0109-p5-crmno-early-xrd-replay.md) · [Independent review](studies/p5-crmno-early-xrd-replay/POST_RUN_REVIEW.md)

## Standing campaign budget and reporting

Design and review each policy trajectory for at most 40 matched
synthesis/property observations, including starts and confirmations. Register
the terminal endpoint and choose earlier checkpoints or targets suited to the
study. Analyze full best-confirmed-property or simple-regret curves. If
terminal results tie, report any earlier lead, how large it was and whether
structure reached a meaningful target or known optimum sooner. Follow the
[evaluation policy](docs/p5-evaluation-policy.md#campaign-budget-and-earlier-performance-2026-12-13)
for confirmatory and exploratory reporting.

## Experiment 108 closed

Experiment 108 compared XRD-assisted and synthesis-only Bayesian optimization in the fixed 352-recipe GPSS archive. At 20, 40 and 60 matched property observations, mean synthesis-only regret was 0.28608, 0.01300, 0.00102 log10 S/cm, respectively. The number of XRD policies clearing the joint practical criterion was 0, 0, 0 out of two at those endpoints. The paired intervals excluded 6 of the six tested practical gains.

[Numbered report](experiments/0108-p5-gpss-long-horizon-xrd-replay.md) · [Independent review](studies/p5-gpss-long-horizon-xrd-replay/POST_RUN_REVIEW.md)

## Experiment 107 closed

Experiment 107 compared 6, 10 and 15 paired starts within the same 20-property horizon across 96 synthetic worlds. Relative to six starts, larger starts supported lower absolute XRD-assisted final regret in 0 of 16 comparisons. The XRD advantage increased against both controls in 0 comparisons, and both conditions held in 0. XRD met the 0.05 target-SD practical margin against both controls in 0 of 24 geometry, start-size and descriptor combinations.

[Numbered report](experiments/0107-p5-six-ten-fifteen-paired-starts.md) · [Independent review](studies/p5-six-ten-fifteen-paired-starts/POST_RUN_REVIEW.md)

## Experiment 106 closed

Experiment 106 found identical gate decisions for the informative and independent sources in all 512 pairs of panel-only worlds. With dispersed starts, the informative gate used structure in 280/512 worlds and its independent-source control did so in 156/512. The dispersed-minus-panel changes in the gate's mean terminal gains were +0.00150 target SD over composition and -0.00812 over the matched independent source. These results did not meet the joint coverage criterion. For dispersed starts, practical gain at 20 measurements was supported for the exact-covariance benchmark, excluded for the pooled learner and excluded for the gate.

[Numbered report](experiments/0106-p5-six-pair-xrd-coverage-blind-spot.md) · [Independent review](studies/p5-six-pair-xrd-coverage-blind-spot/POST_RUN_REVIEW.md)

## Experiment 105 closed

Experiment 105 calibrated the E99 six-pair cutoff on two materials and tested it on the third in each of three folds. The frozen choices were composition only for Zn–Sn–N, composition only for Co–Sn–Ta, composition only for Co–Ni–Zn–O. Calibration improved mean final regret over zero cutoff on 6 of 12 tasks. It met its practical criterion in 0 tasks and met that criterion together with a gain over zero in 0 tasks. Across whole-material means, 0 of 3 met the joint transfer criterion. In 0 tasks the latter conclusion survived every single-start and single-map omission. Across material means weighted equally, calibration gained +0.00571 eV over zero and +0.00000 eV over composition.

[Numbered report](experiments/0105-p5-cross-material-xrd-gate-calibration.md) · [Independent review](studies/p5-cross-material-xrd-gate-calibration/POST_RUN_REVIEW.md)

## Experiment 104 closed

Experiment 104 tested the frozen six-scan choice between raw and composition-residual XRD on ten archived tasks. The rule met the practical criterion on 2 of 10 tasks and beat both fixed fits on 0. Its incremental criterion over raw was met on 2 tasks. Composition left more than 0.05 eV of mean regret on 7 tasks, and 7 tasks showed both intact score signs across their five starting sets. Equal-task gains were -0.03606 eV over composition, +0.00070 eV over fixed raw, -0.00320 eV over fixed residual, and +0.00254 eV over independently scored matched controls. The practical tasks were Zn–Sn–N A and Zn–Sn–N C. In 1 of them the result survived all single-start and single-map omissions. The rule tied fixed raw and fixed residual in Zn–Sn–N A. The rule tied fixed residual in Zn–Sn–N C. Across the 7 mixed-sign tasks, the mean within-task difference in fixed residual-over-raw gain between positive and nonpositive scores was -0.01699 eV.

[Numbered report](experiments/0104-p5-six-scan-residual-xrd-choice.md) · [Independent review](studies/p5-six-scan-residual-xrd-choice/POST_RUN_REVIEW.md)

## Experiment 103 closed

Experiment 103 completed 528 measured replays comparing composition-residual XRD with raw XRD on four measured holdouts disjoint from the E102 inputs. In pool Zn–Sn–N A, composition EI regret was 0.01100 eV. Raw XRD gained +0.00933 eV over composition and +0.00946 eV over its maps. Residuals gained +0.00933 eV over composition and +0.01210 eV over their maps. Intact residuals gained +0.00000 eV over intact raw XRD, with a +0.00265 eV pairing shift and a +0.00265 eV change in mapped regret. In pool Cr–Mn–O A, composition EI regret was 0.07533 eV. Raw XRD gained -0.00267 eV over composition and -0.00033 eV over its maps. Residuals gained +0.00892 eV over composition and +0.00394 eV over their maps. Intact residuals gained +0.01158 eV over intact raw XRD, with a +0.00427 eV pairing shift and a -0.00731 eV change in mapped regret. In pool Cr–Mn–O B, composition EI regret was 0.01358 eV. Raw XRD gained +0.00367 eV over composition and +0.01202 eV over its maps. Residuals gained -0.00017 eV over composition and +0.00517 eV over their maps. Intact residuals gained -0.00383 eV over intact raw XRD, with a -0.00685 eV pairing shift and a -0.00302 eV change in mapped regret. In pool Co–Sn–Ta A, composition EI regret was 0.00017 eV. Raw XRD gained -0.00033 eV over composition and +0.00033 eV over its maps. Residuals gained -0.00042 eV over composition and +0.00021 eV over their maps. Intact residuals gained -0.00008 eV over intact raw XRD, with a -0.00012 eV pairing shift and a -0.00004 eV change in mapped regret. The joint practical criterion was met in 0 of 8 task and representation combinations. Residual XRD met the practical and incremental criteria together in 0 of four tasks. Composition regret exceeded 0.05 eV in 1 of four tasks. The preregistered source-only reconstruction score was positive in 15 of 48 starts. Within-task residual-over-raw gains were higher in the positive stratum in 3 of the 3 tasks with both strata represented. Equal-task gains for residual XRD were +0.00442 eV over composition, +0.00192 eV over raw, and +0.00535 eV over matched maps.

[Numbered report](experiments/0103-p5-residual-xrd-heldout-transfer.md) · [Independent review](studies/p5-residual-xrd-heldout-transfer/POST_RUN_REVIEW.md)

## Experiment 102 closed

Experiment 102 completed 528 measured replays comparing composition-residual XRD with raw XRD on six archived Zn–Sn–N and Co–Sn–Ta pools. In pool Zn–Sn–N A, composition EI regret was 0.17425 eV. Raw XRD gained -0.08712 eV over composition and -0.01625 eV over its maps. Residuals gained -0.06825 eV over composition and +0.02250 eV over their maps. Intact residuals gained +0.01887 eV over intact raw XRD, with a +0.03875 eV pairing shift and a +0.01987 eV change in mapped regret. In pool Zn–Sn–N B, composition EI regret was 0.44337 eV. Raw XRD gained +0.08788 eV over composition and -0.04937 eV over its maps. Residuals gained +0.03300 eV over composition and -0.03309 eV over their maps. Intact residuals gained -0.05488 eV over intact raw XRD, with a +0.01628 eV pairing shift and a +0.07116 eV change in mapped regret. In pool Zn–Sn–N C, composition EI regret was 0.34987 eV. Raw XRD gained -0.06663 eV over composition and -0.06094 eV over its maps. Residuals gained -0.05200 eV over composition and -0.02397 eV over their maps. Intact residuals gained +0.01463 eV over intact raw XRD, with a +0.03697 eV pairing shift and a +0.02234 eV change in mapped regret. In pool Zn–Sn–N D, composition EI regret was 0.33650 eV. Raw XRD gained +0.00325 eV over composition and -0.00206 eV over its maps. Residuals gained +0.06225 eV over composition and +0.05137 eV over their maps. Intact residuals gained +0.05900 eV over intact raw XRD, with a +0.05344 eV pairing shift and a -0.00556 eV change in mapped regret. In pool Co–Sn–Ta A, composition EI regret was 0.47700 eV. Raw XRD gained -0.32412 eV over composition and +0.10516 eV over its maps. Residuals gained -0.32412 eV over composition and -0.12381 eV over their maps. Intact residuals gained +0.00000 eV over intact raw XRD, with a -0.22897 eV pairing shift and a -0.22897 eV change in mapped regret. In pool Co–Sn–Ta B, composition EI regret was 0.01625 eV. Raw XRD gained +0.01450 eV over composition and -0.00038 eV over its maps. Residuals gained +0.01475 eV over composition and -0.00019 eV over their maps. Intact residuals gained +0.00025 eV over intact raw XRD, with a +0.00019 eV pairing shift and a -0.00006 eV change in mapped regret. The joint practical criterion was met in 1 of 12 task and representation combinations. Residual XRD met the practical and incremental criteria together in 1 of six tasks. In Zn–Sn–N D, the residual advantage over raw survived single-start omissions. Its direct gain over composition fell as low as +0.01086 eV. The preregistered source-only reconstruction score was positive in 26 of 48 starts.

[Numbered report](experiments/0102-p5-composition-residual-xrd.md) · [Independent review](studies/p5-composition-residual-xrd/POST_RUN_REVIEW.md)

## Experiment 101 closed

Experiment 101 compared six- and ten-pair XRD choices with the same two 10-property continuation options on 12 fixed tasks. The ten-pair rule had lower mean final regret than the six-pair rule in 2 of 12 tasks, with 1 retaining the advantage after every single-start omission. The best-of-two continuation bound exceeded 0.05 eV in 1 of 12 tasks. The six-pair and ten-pair rules met the practical criterion in 0 and 0 tasks respectively. The equal-pool ten-minus-six final gain was -0.00812 eV in Zn–Sn–N. The equal-pool ten-minus-six final gain was +0.14250 eV in Co–Sn–Ta. The equal-pool ten-minus-six final gain was -0.00060 eV in Co–Ni–Zn–O. The largest ten-over-six gain was +0.28500 eV in Co–Sn–Ta A, where the ten-pair gain over composition was +0.00600 eV.

[Numbered report](experiments/0101-p5-six-vs-ten-pair-xrd-use.md) · [Independent review](studies/p5-six-vs-ten-pair-xrd-use/POST_RUN_REVIEW.md)

## Experiment 100 closed

Experiment 100 tested the frozen six-pair XRD decision rule on two 175-site Cr–Mn–O tasks with unused depositions. Composition EI left more than 0.05 eV of regret in 1 of two tasks. The gate met all three practical margins in 0 of two tasks, retaining the result through every single-start omission in 0 and every single-map omission in 0. Always-use raw XRD met its own direct and pairing margins in 0 of two tasks. The intact gate used raw XRD in 23 of 32 starts. In Cr–Mn–O, equal-pool gains were -0.00722 eV over composition, +0.00094 eV over always-use raw and -0.00584 eV over matched gates.

[Numbered report](experiments/0100-p5-crmno-six-pair-xrd-use.md) · [Independent review](studies/p5-crmno-six-pair-xrd-use/POST_RUN_REVIEW.md)

## Experiment 99 closed

Experiment 99 compared the six-pair XRD decision rule with fixed policies on 12 previously studied measured tasks in three material cohorts. Composition EI left more than 0.05 eV of regret in 9 tasks. The gate met all three practical margins in 0 tasks, retaining the result through every single-start omission in 0 and every single-map omission in 0. Always-use raw XRD met its own direct and pairing margins in 2 tasks. The intact gate used raw XRD in 38 of 96 starts. In Zn–Sn–N, equal-pool gains were -0.00956 eV over composition, -0.04147 eV over always-use raw and -0.01494 eV over matched gates. In Co–Sn–Ta, equal-pool gains were -0.02369 eV over composition, -0.01106 eV over always-use raw and -0.02641 eV over matched gates. In Co–Ni–Zn–O, equal-pool gains were +0.00356 eV over composition, +0.00142 eV over always-use raw and -0.00208 eV over matched gates.

[Numbered report](experiments/0099-p5-measured-six-pair-xrd-use.md) · [Independent review](studies/p5-measured-six-pair-xrd-use/POST_RUN_REVIEW.md)

## Experiment 98 closed

Experiment 98 completed 176 measured replays comparing fixed peaks with raw XRD on one 156-site Zn–Sn–N task on four unused depositions. In pool A, composition EI regret was 0.04113 eV. Raw XRD gained +0.00319 eV over composition and -0.01506 eV over its maps. Peaks gained +0.01031 eV over composition and +0.00870 eV over their maps. Intact peaks gained +0.00713 eV over intact raw XRD, with a +0.02377 eV pairing shift and a +0.01664 eV change in mapped regret. The joint practical criterion was met in 0 of 2 task and representation combinations.

[Numbered report](experiments/0098-p5-znsnn-unused-peak-representation.md) · [Independent review](studies/p5-znsnn-unused-peak-representation/POST_RUN_REVIEW.md)

## Experiment 97 closed

Experiment 97 completed 352 measured replays comparing fixed peaks with raw XRD on both earlier Co–Sn–Ta pools. In pool A, composition EI regret was 0.25631 eV. Raw XRD gained -0.02525 eV over composition and +0.15636 eV over its maps. Peaks gained -0.04131 eV over composition and -0.03542 eV over their maps. Intact peaks gained -0.01606 eV over intact raw XRD, with a -0.19178 eV pairing shift and a -0.17572 eV change in mapped regret. In pool B, composition EI regret was 0.00238 eV. Raw XRD gained -0.00025 eV over composition and +0.00153 eV over its maps. Peaks gained +0.00025 eV over composition and +0.01459 eV over their maps. Intact peaks gained +0.00050 eV over intact raw XRD, with a +0.01306 eV pairing shift and a +0.01256 eV change in mapped regret. The joint practical criterion was met in 0 of four pool and representation combinations.

[Numbered report](experiments/0097-p5-cosnta-acquired-peak-representation.md) · [Independent review](studies/p5-cosnta-acquired-peak-representation/POST_RUN_REVIEW.md)

## Experiment 96 closed

Experiment 96 compared uniform reliability with two fixed concentration masks in 1,024 paired synthetic worlds. Averaged across masks, concentration changed direct gain by -0.00922 target SD with known loadings, -0.00300 under full pooling, and +0.01997 under separate fits. The corresponding known-to-learned gap changes were -0.00622 and -0.02919 target SD. The joint practical criterion was supported in 0 of six profile and fitting-scope combinations, and excluded in 6.

[Numbered report](experiments/0096-p5-structural-signal-coverage.md) · [Independent review](studies/p5-structural-signal-coverage/POST_RUN_REVIEW.md)

## Experiment 95 closed

Experiment 95 completed 176 measured replays on one Co–Sn–Ta holdout with 124 eligible sites. Composition EI had 0.000375 eV of mean final regret. Pooling gained -0.00037 eV over composition and +0.00009 eV over its matched shuffles. Wafer-specific fitting gained +0.00013 eV over composition, +0.00056 eV over its shuffles and +0.00050 eV over pooling. Pooling fell short of its joint practical criterion. Wafer-specific fitting fell short of its joint practical criterion. Composition-only regret capped the possible direct gain below the strict practical margin.

[Numbered report](experiments/0095-p5-cosnta-unused-deposition-holdout.md) · [Independent review](studies/p5-cosnta-unused-deposition-holdout/POST_RUN_REVIEW.md)

## Experiment 94 closed

Experiment 94 tested the six-pair scope rule in 1,024 paired synthetic worlds. With both sign regimes weighted equally, its mean gains over full pooling and separate fits were +0.01389 and +0.00885 target SD. The registered advantage over both fixed fits was supported. The joint practical criterion was supported under uniform signs and unresolved under mixed signs.

[Numbered report](experiments/0094-p5-six-pair-prospective-scope.md) · [Independent review](studies/p5-six-pair-prospective-scope/POST_RUN_REVIEW.md)

## Experiment 93 closed

Experiment 93 compared three groupings with exactly two fitted loadings in 1,024 paired synthetic worlds. Aligned grouping gained +0.06744 and +0.07406 target SD over the two mixed groupings. Both gains had positive lower confidence bounds. Its mean gains over composition and its independent source were +0.05936 and +0.08865 target SD. The two aligned gains over composition and its independent source left the 0.05 target-SD joint criterion unresolved.

[Numbered report](experiments/0093-p5-fixed-capacity-context-grouping.md) · [Independent review](studies/p5-fixed-capacity-context-grouping/POST_RUN_REVIEW.md)

## Experiment 92 closed

Experiment 92 completed 264 measured replays on 6 disjoint Co–Ni–Zn–O tasks. Composition regret left room above 0.05 eV in 4 of 6 pools. Contextual fitting cleared all three registered margins in 0 of 6 pools, with 0 retaining all three under every single-start omission. The equal-pool mean contextual gains were -0.00050 eV over composition, +0.00559 eV over matched shuffles and +0.01212 eV over intact pooling. Pooling gained -0.01262 eV over composition on the same equal-pool scale. Pooling cleared the practical direct and pairing margins in 0 of 6 pools, with 0 retaining both after every single-start and single-map omission. Contextual fitting had lower intact regret in 4, pooling in 1, and 1 tied.

[Numbered report](experiments/0092-p5-conizno-grouped-transfer.md) · [Independent review](studies/p5-conizno-grouped-transfer/POST_RUN_REVIEW.md)

## Experiment 91 closed

Experiment 91 completed 384 measured replays on the two reused Co–Sn–Ta pools. In primary pool A, partial pooling gained +0.18825 eV over composition, -0.07654 eV over its shuffles, +0.00000 eV over pooled XRD, and +0.22025 eV over separate fits. At least one registered primary margin fell short on the full means. The full pooled fit gained +0.18825 eV over composition on those starts.

[Numbered report](experiments/0091-p5-cosnta-measured-partial-pooling.md) · [Independent review](studies/p5-cosnta-measured-partial-pooling/POST_RUN_REVIEW.md)

## Experiment 90 closed

Experiment 90 compared fixed partial pooling on 1,024 paired synthetic worlds. Partial pooling gained +0.03418 target SD over separate fits with uniform signs and +0.02235 over full pooling with mixed signs. The registered compromise was supported. Its practical direct-and-pairing gain was unresolved under uniform signs and excluded under mixed signs.

[Numbered report](experiments/0090-p5-partial-pooling-sign-variation.md) · [Independent review](studies/p5-partial-pooling-sign-variation/POST_RUN_REVIEW.md)

## Experiment 89 closed

Experiment 89 completed 352 measured replays on 2 disjoint Co–Sn–Ta tasks. Composition regret left room above 0.05 eV in 1 of 2 pools. Contextual fitting cleared all three registered margins in 0 of 2 pools, with 0 retaining all three under every single-start omission. The equal-pool mean contextual gains were -0.03803 eV over composition, +0.00127 eV over matched shuffles and -0.33547 eV over intact pooling. Pooling gained +0.29744 eV over composition on the same equal-pool scale.

[Numbered report](experiments/0089-p5-cosnta-context-transfer.md) · [Independent review](studies/p5-cosnta-context-transfer/POST_RUN_REVIEW.md)

## Experiment 88 closed

Experiment 88 completed 264 measured replays on 4 disjoint Zn–Sn–N tasks. Composition regret left room above 0.05 eV in 4 of 4 pools. Contextual fitting cleared all three registered margins in 1 of 4 pools, with 0 retaining all three under every single-start omission. The equal-pool mean contextual gains were +0.01133 eV over composition, +0.02872 eV over matched shuffles and -0.02083 eV over intact pooling.

[Numbered report](experiments/0088-p5-znsnn-grouped-context-transfer.md) · [Independent review](studies/p5-znsnn-grouped-context-transfer/POST_RUN_REVIEW.md)

## Experiment 87 closed

Experiment 87 completed 608 measured replays on one 88-site Cu–Zn–O search. Contextual XRD gained +0.00000 eV versus composition, +0.00174 eV versus its shuffle mean and -0.00278 eV versus pooled intact XRD. Composition EI left 0.01391 eV of mean final regret. Composition EI left insufficient final regret to clear the practical direct-gain margin.

[Numbered report](experiments/0087-p5-cuzno-context-coupling.md) · [Independent review](studies/p5-cuzno-context-coupling/POST_RUN_REVIEW.md)

## Experiment 86 closed

Experiment 86 compared uniform and opposite-sign couplings on 2,048 matched synthetic worlds. The estimated pooled direct loss from reversal was +0.0515 target SD. Block-specific fitting changed direct gain by +0.0320 over pooling under reversal. The registered cancellation mechanism was supported. The block-specific direct gain at the 0.05 practical margin was excluded.

[Numbered report](experiments/0086-p5-cross-context-stationarity.md) · [Independent review](studies/p5-cross-context-stationarity/POST_RUN_REVIEW.md)

## Experiment 85 closed

Experiment 85 completed 608 matched replays comparing fixed peak descriptors and raw PCA1. In primary pool A, peak minus raw pairing gain was -0.01828 eV. The intact-search contribution was -0.00725 eV and the shuffle-control contribution was -0.01103 eV. Raw PCA1 had the larger pairing gain and lower intact final regret in pool A. In descriptive pool B, peak minus raw pairing gain was +0.00141 eV.

[Numbered report](experiments/0085-p5-bacus-peak-visibility.md) · [Independent review](studies/p5-bacus-peak-visibility/POST_RUN_REVIEW.md)

## Experiment 84 closed

Experiment 84 completed 320 replays on one 308-site Ba–Cu–S search task. Intact-minus-composition mean final regret was -0.00094 eV, and intact-minus-shuffled mean final regret was -0.00051 eV. Composition EI mean final regret was 0.00437 eV. Composition EI left too little mean final regret to reach the registered direct margin.

[Numbered report](experiments/0084-p5-bacus-seven-context-search.md) · [Independent review](studies/p5-bacus-seven-context-search/POST_RUN_REVIEW.md)

## Experiment 83 closed

Experiment 83 completed 640 replays on two disjoint measured Ba–Cu–S pools. At measurement 20, intact-minus-composition mean regret was -0.07728 eV in pool A and +0.00031 eV in pool B. Intact-minus-shuffled mean regret was -0.00849 and +0.00025 eV. Pool A cleared both registered margins after every single-start omission. Composition EI left insufficient room to clear the direct margin in pool B.

[Numbered report](experiments/0083-p5-bacus-cross-process-search.md) · [Independent review](studies/p5-bacus-cross-process-search/POST_RUN_REVIEW.md)

## Experiment 82 closed

Experiment 82 compared 0.80 and 0.96 coupling on 2,048 matched synthetic worlds. The increase in coupling added +0.0231 in mean final-regret gain with known coupling and +0.0300 with learned coupling. Both paired 95% intervals excluded zero. At 0.96, gains over composition EI were +0.0586 for known coupling and +0.0531 for learned coupling. The registered joint strength and practical-gain criterion was unresolved for known coupling and unresolved for learned coupling at the 0.05 margin.

[Numbered report](experiments/0082-p5-conditional-coupling-strength.md) · [Independent review](studies/p5-conditional-coupling-strength/POST_RUN_REVIEW.md)

## Experiment 81 closed

Experiment 81 completed 4,096 independent synthetic worlds and 20,480 full-budget replays. With known coupling, the coupled source changed mean final regret by -0.0360 versus composition EI. Fitting coupling from acquired observations lowered mean regret by 0.0213. Known capability was excluded at the registered 0.05 threshold, and learned benefit was excluded at the registered 0.05 threshold.

[Numbered report](experiments/0081-p5-batch-transfer-opportunity.md) · [Independent review](studies/p5-batch-transfer-opportunity/POST_RUN_REVIEW.md)

## Experiment 80 closed

Experiment 80 completed 4,096 independent synthetic worlds and 20,480 full-budget replays. With known coupling, the coupled source changed mean final regret by -0.0009 versus composition EI. Fitting coupling from acquired observations raised mean regret by 0.0026. Known capability was excluded at the registered 0.05 threshold, and learned benefit was excluded at the registered 0.05 threshold.

[Numbered report](experiments/0080-p5-coupling-learnability.md) · [Independent review](studies/p5-coupling-learnability/POST_RUN_REVIEW.md)

## Experiment 79 closed

Experiment 79 completed 880 replays on 22 Zn–Sn–N HTEM libraries. At 20 measurements, mean intact-minus-composition regret was +0.00203 eV and intact-minus-mean-local-shuffle regret was +0.00472 eV. The frozen information-plus-headroom model did not beat both comparators.

[Numbered report](experiments/0079-p5-znsnn-cohort-replication.md) · [Independent review](studies/p5-znsnn-cohort-replication/POST_RUN_REVIEW.md)

## Experiment 78 closed

Experiment 78 completed 320 replays on the 177-site HTEM 10793 library. After 20 measurements, mean intact-minus-composition regret was -0.00106 eV and intact-minus-mean-local-shuffle regret was -0.00066 eV. The joint descriptive criterion was met. Both differences were small, and each mean changed sign in at least one leave-one-start-out check.

[Numbered report](experiments/0078-p5-htem-10793-pairing.md) · [Independent review](studies/p5-htem-10793-pairing/POST_RUN_REVIEW.md)

## Experiment 77 closed

Experiment 77 completed 320 replays on one Sm–Fe–V wafer. After 20 measurements, mean intact-minus-composition regret was -36.894 kA/m and intact-minus-mean-local-shuffle regret was +0.679 kA/m. The joint descriptive criterion was not met.

[Numbered report](experiments/0077-p5-pairing-replication.md) · [Independent review](studies/p5-pairing-replication/POST_RUN_REVIEW.md)

## Experiment 76 closed — 2026-12-11

Experiment 76 ran 160 full-budget replays on 221 matched sites of one Sm–Fe–V wafer. At 20 measurements, raw and peak XRD changed mean regret relative to composition EI by -36.894 and -36.132 kA/m. Their differences from their own locally shuffled controls were +0.633 and +0.484 kA/m.

[Numbered report](experiments/0076-p5-smfev-xrd.md) · [Independent review](studies/p5-smfev-xrd/POST_RUN_REVIEW.md)

## Experiment 75 closed — 2026-12-11

Experiment 75 completed 3,072 synthetic optimization episodes across 512 paired libraries. At twenty measurements, the informative source changed mean regret by -0.0498 with a flat public mean and +0.0006 with a concentrated public mean. The difference between effects was -0.0504 in synthetic property units. The registered joint claim was not established.

[Numbered report](experiments/0075-p5-structure-opportunity.md) · [Independent review](studies/p5-structure-opportunity/POST_RUN_REVIEW.md)

## Experiment 74 closed — 2026-12-11

Experiment 74 tested two early XRD diagnostics on archived results from 31 HTEM wafers. Training on 18 wafers from 2010 and evaluating on 13 from 2012, adding the XRD information score lowered mean absolute error versus headroom alone for 0 of the two terminal comparisons and versus the training mean for 0 of two. Composition-only EI had zero terminal regret on 14 of the 31 designated starts.

[Numbered report](experiments/0074-p5-xrd-dataset-conditions.md) · [Independent review](studies/p5-xrd-dataset-conditions/POST_RUN_REVIEW.md)

## Experiment 73 closed — 2026-12-11

Experiment 73 replayed five policies across 32 matched starts on 106 KIT oxide samples. At 20 measurements, peak XRD changed mean regret by 0.0000 eV versus composition EI, -0.0319 eV versus raw XRD, and 0.0000 eV versus locally shuffled peak XRD. The three registered criteria did not jointly pass.

[Numbered report](experiments/0073-p5-kit-xrd-representation.md) · [Independent review](studies/p5-kit-xrd-representation/POST_RUN_REVIEW.md)

## Experiment 72 closed — 2026-12-11

Experiment 72 completed 744 matched optimization episodes across 31 fresh HTEM Co–Ni–Zn–O depositions. On the designated starts, 2 wafers met the initial XRD information and headroom condition and 29 did not. Intact-minus-composition regret averaged -0.1075 eV and intact-minus-shuffle regret averaged -0.1075 eV in the condition-positive category. One condition-positive wafer accounts for the mean difference against composition. The difference in intact-minus-composition regret between condition categories was -0.0680 eV (positive category minus negative category). The category counts limited the analysis to descriptive comparisons. The study covers one HTEM chemistry and provider lineage.

[Numbered report](experiments/0072-p5-fresh-wafer.md) · [Independent review](studies/p5-fresh-wafer/POST_RUN_REVIEW.md)

## Experiment 71 closed — 2026-12-11

Experiment 71 completed measured HTEM and controlled spectral-readout replays with twenty matched measurements. Wafer 6701 intact-minus-composition regret -0.079813 eV and intact-minus-local-shuffle -0.159625 eV (combined descriptive criterion met). All of its mean gain over composition comes from one of sixteen starts, with 15 terminal ties. Wafer 7269 intact-minus-composition regret +0.011000 eV and intact-minus-local-shuffle +0.011000 eV (combined descriptive criterion unmet). The adverse mean difference comes from one start, with 15 terminal ties. Composition reaches the recorded optimum in 15/16 starts. In the synthetic benchmark, the worthwhile visible-source gain was excluded, its independent-readout contrast was unresolved, and its visibility contrast was unresolved. Measured conclusions describe fixed starts on two related wafers. Synthetic conclusions concern the registered generator and fitted model.

Follow the [numbered report](experiments/0071-p5-htem-xrd-bridge.md) and [closure record](studies/p5-htem-xrd-bridge/CLOSURE.json). All grants for this cycle are closed.

## Experiment 70 closed — 2026-12-10

Experiment 70 completed 96 full twenty-measurement replays on the 921-material FeCoNi archive. Across the 32 fixed starts, intact-XRD minus composition mean regret was +0.184613 mT (strict −0.05 mT engineering criterion unmet). Intact minus local-shuffled XRD was +0.074312 mT (strict zero criterion unmet). These are descriptive outcomes for one reused archive. The study tests history-only spectral covariance evidence with repeated empirical model fitting. Independent-material transfer and a physical structural mechanism remain open.

Follow the [numbered report](experiments/0070-p5-feconi-acquired-xrd.md) and [closure record](studies/p5-feconi-acquired-xrd/CLOSURE.json). All grants for this cycle are closed.

## Experiment 69 closed — 2026-12-09

Experiment 69 compared global and regional pattern sharing across 256 paired libraries. The regional source effect after 20 measurements was -0.037419 (simultaneous interval [-0.077335, -0.000668]); the predefined 0.05-unit worthwhile gain was unresolved. The regional interval lies entirely below zero, supporting a favorable effect direction. The regional-minus-global source-effect interaction was -0.018649 ([-0.065528, +0.025939]), classified unresolved. All four policies learned continuously. This study tests regional transfer under fixed known kernels and acquired-only structure; physical relevance and broader dataset conditions remain open.

Follow the [numbered report](experiments/0069-p5-regional-pattern-transfer.md) and [closure record](studies/p5-regional-pattern-transfer/CLOSURE.json). All grants for this cycle are closed.

## Experiment 68 closed — 2026-12-09

Experiment 68 compared 0, 1 and 8 acquired structural fields across 512 fresh paired libraries. The eight-minus-zero terminal regret effect was +0.005278 (simultaneous interval [-0.015242, +0.026593]); the predefined 0.05-unit worthwhile gain was excluded. The eight-minus-one increment was +0.006151 ([-0.010916, +0.024031]), classified unresolved. All three policies completed twenty matched synthesis/property experiments. This synthetic study isolates a shared covariance mechanism under known kernels. Physical validation and applicability to other datasets remain open.

Follow the [numbered report](experiments/0068-p5-information-strength.md) and [closure record](studies/p5-information-strength/CLOSURE.json). All grants for this cycle are closed.

## Experiment 67 closed — 2026-12-08

Experiment 67 did not support both registered claims: the high-score structural effect was -0.010925 (simultaneous interval [-0.035007, +0.011705]) and the high-minus-low effect interaction was -0.019864 ([-0.049773, +0.007898]). The predefined 0.05-unit high-group gain was excluded; the interaction remained unresolved. Both optimizers updated continuously through twenty matched property experiments. The result concerns this fixed six-pair diagnostic, calibrated threshold and synthetic model; it does not establish a physical mechanism or a real-dataset selection rule.

Follow the [numbered report](experiments/0067-p5-six-pair-diagnostic.md) and [closure record](studies/p5-six-pair-diagnostic/CLOSURE.json). All grants for this cycle are closed.

## Required GitHub synchronization — 2026-12-07

After every experiment, follow [PUBLICATION_POLICY.md](PUBLICATION_POLICY.md).
Complete audited results, numbered reporting and overview updates, declare all
additional output files explicitly, then call the factory `experiment sync`
completion step. Do not claim GitHub is current until its branch verifies the
publication commit. A pending publication blocks further measurements and must
be reported to the researcher; retry publication without rerunning science.
This workflow change supplies no new experiment starts or budget.

## Current interpretation and model scope — 2026-12-07

Use [the current state report](reports/current-state-2026-12-07.md) alongside the numbered Experiment 66 report. E66 used exact Bayesian averaging over two preset length scales; it did not fit continuous GP hyperparameters by MAP. Every property receipt updated both component predictions and pattern probabilities; acquired source also updated pattern probabilities. No learning was frozen in the completed study. Early information and changed decisions did not establish the registered worthwhile terminal gain. Catch-up is a candidate explanation, not an isolated causal result. The discussed frozen-learning ablation deliberately disables part of inference and remains unexecuted; it cannot establish a naturally useful dataset condition or practical superiority against a competent baseline. Continuous MAP comparisons and real-material transfer remain open. A GitHub/documentation update supplies no new experiment starts or budget.

## Experiment 66 closed — 2026-12-07

Experiment66 is complete. Jobs184776,184809 and184817 each ran once and completed successfully. The original archive-planning nonpass remains unchanged; the separately reviewed delivery-only continuation preserved all scientific code and rules within the same180-minute/9600-worker-second ceiling. DEV64 selected256 fresh scientific libraries; all1024 full20 episodes and independent audits passed. Shared-structure EI minus property-only EI mean terminal regret was−0.005367, approximate95% interval[−0.029920,+0.018591]. The registered0.05-unit worthwhile gain is excluded at this approximate precision; smaller benefit versus no benefit remains unresolved. Early parameter learning improved, while property-only learning largely caught up bycount20; this is descriptive mechanism evidence, not a unique causal explanation or universal dataset rule. All authorizations in this cycle are exhausted: do not reopen stages, add cohorts, change scientific thresholds or reset historical programs without a new researcher instruction. See studies/p5-shared-pattern-learning/CLOSURE.json and the numbered report.

## Experiment 66 delivery-only continuation — 2026-12-07

The existing researcher instruction to carry out the shared-pattern study covers the separately reviewed operational continuation in [OPERATIONAL_AMENDMENT.md](studies/p5-shared-pattern-learning/OPERATIONAL_AMENDMENT.md). Preserve job184776 and its audited resource_nonpass: prior and maximum256-library rehearsal passed, only the combined archive projection failed; DEV and science were unopened. Replace the unused90-minute scientific allocation with DEV45 and conditionalSCI45 at8CPU16GiB each,2400worker seconds each. Together with the original90-minute/4800-second preflight, the amended maximum remains180Slurmminutes and9600worker seconds; at most3allocations total. This is a prospective operational exception to the original two-job routing, not a relabeling of its nonpass or an increase in the computing ceiling. Use the new separately bound continuation driver/admission and384MiB archive/HOME512 profile, keeping every original scientific source/SPEC/seed/variance-sizing/endpoint rule unchanged. No prior or resource field rerun, no replacement starts, no mean-based sizing, no sample extension or scientific retuning. DEV64 must be independently audited before conditionalSCI128/256; a power or execution nonpass ends continuation. Each new stage needs exact technical review, at most3passes, and fresh quota verification. Older remote result containers listed in historical_container_delete_receipt.json and the retired preflight copies listed in reclaim_e66_delete_receipt.json were reclaimed only after full GitHub member/hash verification; all original local containers remain available. Restore future historical inputs from local originals or verified GitHub evidence rather than assume those remote paths still exist.

## Experiment 66 current authorization — 2026-12-07

The latest "do this please" authorizes the single reviewed shared-pattern-learning study, following the current dataset-conditions goal. Follow studies/p5-shared-pattern-learning/AUTHORIZATION.md and DESIGN.md, exact stage approvals and guarded one-start states. At most one preflight and one conditional scientific allocation,8CPU16GiB90min4800s each, max3reviews perstage. Freeze the prior-only gate, DEV64 variance-only128/256-orSTOP rule and full256 resource proof before outcomes; no new pattern pair, mean-based sizing, retuning or automatic retry. Keep fixed EI,20 synthesis/property counts, after-selection structure, exact factorized null and diagnostic oracle. Preserve no-economics/no-isolated-step-metric rules and all E1–65 closures. Publish numbered source/results and verify complete archives.

## Current priority — dataset conditions and mechanisms — 2026-12-07

The researcher's latest instruction is: "I would like to shift my goal to
identifying when a dataset can be improved with using structure, and ideally
why." Use [RESEARCH_DIRECTION.md](RESEARCH_DIRECTION.md) as the current research
priority. Assess which dataset and observation conditions predict a full-budget
optimization benefit and explain the mechanism. Do not make adoption of PIMA,
KG, rollout or any other acquisition the goal.

Distinguish conditional information, learnability/representation, decision
relevance and policy/budget dependence. Separate prospectively available
diagnostics from evaluator/oracle diagnostics and validate proposed criteria
on held-out libraries or datasets. Preserve adverse and redundant controls.
Existing fixed synthesis/property-count evaluation and characterization after
selection remain in force; economics and isolated-step efficacy are excluded.

This is a direction and planning update. All prior execution grants remain
closed or exhausted; this instruction supplies no additional experiment starts.
Historical authorizations below do not override their recorded closures.

## Scientific stance

Treat PIMA benefit as an open question. P4's reported results include weak calibration/log-score performance, inconclusive integrated-EI gains, and shuffled/random XRD arms outperforming intact XRD in some comparisons. Do not rewrite those as evidence that PIMA helps. Reproduce the source results and preserve the controls.

## P4 results to inspect

- [#38 calibration](https://github.com/jonmui28/P4/issues/38): development rescaling yielded 88.3% and 91.8% nominal 90% coverage at 10/20 observations, while 50% coverage was 68.5% and 75.4%; PIMA log score lost to linear ridge in all 8 validation libraries at both checkpoints; the preregistered gate was missed.
- [#39 synthetic integrated EI](https://github.com/jonmui28/P4/issues/39): at 20 observations, mean-only regret was 13.85 percentage points versus 9.83 for integrated EI; estimated gain 4.01 points with descriptive 95% interval [-0.22, 8.25], therefore inconclusive.
- [#40 NbVMnO integrated EI](https://github.com/jonmui28/P4/issues/40): pairing-by-integration interaction -0.41 points [-7.48, 6.79]; integration gain -0.36 [-5.47, 4.22] intact and +0.05 [-5.36, 4.61] shuffled; no clear evidence that integrated EI helps.
- [#32 paired/shuffled XRD](https://github.com/jonmui28/P4/issues/32): intact XRD hit the optimum on 26/48 starts and shuffled XRD on 39/48; attribution criterion failed.
- [#33 placebo](https://github.com/jonmui28/P4/issues/33): shuffled XRD beat intact across four fresh seeds and saved 8.79 evaluations on average; variance-matched random features saved 11.39 versus intact, while direct random-versus-shuffled difference was inconclusive.
- [#16](https://github.com/jonmui28/P4/issues/16) and [#17](https://github.com/jonmui28/P4/issues/17) report PIMA reconstruction errors of 0.661 and 0.341 versus PCA+ridge errors of 0.257 and 0.274 in the corresponding evaluations. [#21](https://github.com/jonmui28/P4/issues/21) reports that lowering XRD NRMSE did not improve top-decile recall.

Use these as issue-reported context and verify against the actual artifacts before using them as an analysis baseline. They do not establish why a method won or lost.

## Method review checks

- Inspect whether the proposed acquisition sees only query-time available information and models paired XRD/property uncertainty appropriately.
- Separate per-sample latent uncertainty from uncertainty in the learned encoder/decoder or cross-modal mapping; assess calibration.
- Treat held-out predictive accuracy, neighborhood stability, and downstream regret as distinct outcomes. Exact latent coordinates are not an invariant success criterion.
- Maintain matched budgets, starts, candidate sets, preprocessing, and objective direction across arms.
- Preserve intact, shuffled, and random-feature controls. Report null or adverse results and deviations.
- Check archive provenance, split leakage, duplicated samples, and P4 revision alignment before fitting or evaluating.

## Execution boundary

The charter in campaigns/charter.json is deliberately non-executable until its pending policy is implemented. Do not change it to a supported policy, approve it, run a campaign, acquire external data, or perform physical measurements as part of this planning request. The factory's ordinary charter approval process must be used after implementation and review. Do not publish or send messages externally without explicit authorization.

## Active Locust program authorized 2026-12-03

The researcher superseded the earlier planning-only execution boundary for the registered structure replay program. The active manifest is programs/p5-structure-locust-v1.json. Run Experiments 03 through 10 (eight replay jobs) on Locust, with program-level standing approval, three designer/reviewer passes per experiment, and results analysis before each next design. Stop at the budget or after three failed review passes; preserve runtime failures and job receipts for recovery. No physical measurements or external publication were authorized.

The older programs/p5-structure-eight-v1.json and its local Experiment 03 are archived in place. The Locust restart reproduces the registered seeds, so it is not independent fresh evidence. Older MCP server configurations may still target the archived local program: check the returned program_id. Use the research-factory CLI with the active manifest for status and execution. Detailed coordinator commands are in the factory checkout at docs/p5-locust-program.md. Never start a second controller while the program lock exists. If stopping while a remote job is active, cancel its exact Slurm job as well as stopping the coordinator.
The configured MCP entry-point manifest programs/p5-structure-eight-v1.json now forwards to the active Locust program with identical manifest contents. The original local manifest is preserved at programs/archive/p5-structure-eight-v1.json. The completed local run artifacts remain in their original directories.


## Five-experiment extension approved 2026-12-03

The researcher requested in the Codex chat on 2026-12-03: 'continue with the next 5 experiments, I give approval'. This extends the approved total from Experiment 10 to Experiment 15. Use Locust, analyze results before the next design, and allow at most three designer/reviewer passes per experiment. Five replay jobs maximum. No physical measurements or publication.
Active manifest: programs/p5-followup-five-locust-v1.json. The prior Locust program is complete and preserved. The configured MCP entry point now targets this extension. Monitor in this chat through completion or a stop.


## Direct BO program approved 2026-12-03

The researcher asked in this Codex chat on 2026-12-03: 'tell the agent to do this please, with an authorized budget of 10 experiments'. The referent is direct BO outcome testing: matched property optimization against composition EI, maximin and spectrum controls, with terminal simple regret and total measurement cost primary. Authorize at most ten new Locust replay-block starts, numbered Experiments 16–25. Preserve the designer/reviewer loop with at most three passes, analyze before each next design, and monitor through completion or a stop. No physical measurements or external publication.
Active manifest: programs/p5-bo-regret-ten-v1.json; prior15 experiments are preserved. Primary outcome is property regret, not spectral error. It tests the fixed alternating PCA-EI/ALC heuristic, not paired KG or PIMA. The existing MCP entry point forwards here. Monitor to completion or a stop.

## Active cost-aware KG sequence approved 2026-12-03

The researcher selected cost-aware knowledge gradient and explicitly stated: "I approve 10 sequential experiments". This authorizes up to ten new Locust replay-block starts, Experiments 26-35, with no repeated researcher confirmations within that budget. Prior Experiments16-25 exhausted their separate grant and remain preserved. Use programs/p5-cost-kg-ten-v1-authorization.json as the aggregate grant and execution ledger and the factory checkout's tmp/p5-cost-aware-kg/sequence.py to apply the standing grant to each reviewed one-slot manifest. First is programs/p5-cost-kg-pilot-v1.json, scientifically reviewed and submitted as Slurm job180957.

Run sequentially: designer, reviewer (at most three passes), Locust execution, results analysis, then stage/design the next experiment from those results. Do not preselect a winner or claim PIMA from a conditional fixed-Gaussian prototype. Track recommendation and confirmed best-observed regret, actual assay costs and numerical acquisition diagnostics. Stop at ten starts, three failed reviewer passes, or execution failure/blocker; record and notify the researcher. No automatic replacement of failed calls, physical measurements, or external publication. The MCP transport is closed; use CLI and explicit current manifests. Do not run the historical MCP entry-point manifest or a second controller. The pilot's frozen protocol reflects its earlier unapproved status; this new explicit grant authorizes its execution without changing the reviewed scientific design.

## Cost-aware KG sequence completed 2026-12-03

Experiments26-35 completed all10 authorized sequential starts, including factory results analyses. programs/p5-cost-kg-ten-v1-authorization.json is complete with0remaining. All10 recorded Locust jobs are COMPLETED0:0; no controller locks remain. Reports: reports/p5-cost-kg-ten-v1-findings.md (concise findings), reports/p5-cost-kg-ten-v1.md/.json (full provenance), reports/p5-cost-kg-ten-v1-verification.json.39unit checks passed;14784fullBO trajectories and1536one-action audit branches, allsimulated. Scientificsource/result/proposal fingerprints verified; archived orchestration versions26-33 and34-35 matched their dispatch pins. KnownGaussian cheap-XRD benefit did not establish fitted nonlinearSyntheticD superiority over composition-only EI. Preserve the scope qualifications, actual costs and null results. This grant is exhausted: do not start another experiment or restart a historical/superseded manifest without a new explicit researcher budget.

## Nonlinear auxiliary-information follow-up approved 2026-12-03

The researcher explicitly authorized: "with a budget of 10 experiments, have the factory do this", referring to nonlinear XRD information diagnostics, an uncertainty-aware nonlinear joint model, assay-update validation, and a gated matched-total-cost optional-assay BO comparison. This NEW grant covers at most ten numerical replay-block starts, Experiments36-45, independent of the exhausted26-35 grant. Aggregate authority and execution ledger: programs/p5-nonlinear-kg-ten-v1-authorization.json. Research plan: programs/p5-nonlinear-kg-ten-v1-plan.md. Running report: reports/p5-nonlinear-kg-ten-v1.md/.json.

Standing approval applies throughout: designer -> plan reviewer(max3passes) -> Locust -> results analyst -> next design. Do not ask for another per-experiment confirmation. Use tmp/p5-nonlinear-kg/stage.py and plan_and_run.py in the factory checkout; MCP remains disconnected. Stage only the next evidence-based comparison; do not freeze all ten in advance. One CPU,2048MB,45minuteSlurm,2400secondworker limits remain. Stop at ten starts, three unsuccessful review passes, scientific futility, or execution failure; failed scientific calls consume a start and have no automatic replacement. Notify the researcher on any stop.

Preserve oracle-diagnostic versus operational-policy distinctions and all historical controls/results. E36 passed its native nonlinear information gate with oracle spectra. E37 did not establish incremental native one-scan recommendation value, so full-budget BO remains gated. E38 investigates scan opportunities and numerical estimation before any efficacy escalation. Finite Gaussian-mixture/Jacobian approximations are not exact function-network inference, PIMA, or full hyperparameter/encoder uncertainty. New checks do not retroactively resolve24 historical E37 reconstruction mismatches. No physical measurements or external publication.

## Nonlinear auxiliary-information follow-up completed 2026-12-03

Experiments 36–45 completed all ten authorized sequential starts, including
factory analyses. The aggregate ledger is complete with zero starts remaining.
All ten Locust jobs completed 0:0; no program jobs or controller locks remain.
There were 12,256 simulated evaluations across 296 fresh library registrations,
50 passing implementation checks, and no physical measurements. Scientific
source, proposal, response, result and decision/history fingerprints verified.

E36 established useful nonlinear spectral information with an oracle diagnostic.
E45's same-library, same-budget comparison found native benefit over composition
EI at normalized XRD price 0.01: regret difference −0.0664 [−0.1272, −0.0148].
KG did not establish an advantage over paired EI, and the null-harm upper bound
0.0429 exceeded the registered 0.02 margin. At price 0.25, native benefit was
not established and null harm was clear. The full repeated-KG rollout remains
stopped. Conditional function-network tests used one optimized information
action plus confirmation/remainder EI, not a repeated-KG episode. The 24 older
E37 cross-platform reconstruction cases remain explicitly unresolved.

Reports: reports/p5-nonlinear-kg-ten-v1-findings.md (concise findings),
reports/p5-nonlinear-kg-ten-v1.md/.json (full analyses/provenance), and
reports/p5-nonlinear-kg-ten-v1-verification.json (artifact/runtime checks).
Preserve all historical and pinned artifacts. No Experiment 46 or historical
restart is authorized by this exhausted grant; any extension needs a new grant.


## Spectral-model and measurement-policy replication approved 2026-12-03

The researcher explicitly authorized: "tell the agents to do this please, with a budget of 10 experiments". This NEW grant covers at most ten sequential fresh Locust replay starts, Experiments 46–55. The older grants remain exhausted. Aggregate ledger: programs/p5-spectral-replication-ten-v1-authorization.json. Plan: programs/p5-spectral-replication-ten-v1-plan.md. Authoring/controller: factory tmp/p5-spectral-replication. Standing approval applies; do not request per-experiment confirmation. Sequential designer -> reviewer(maximum3passes) -> Locust -> analyst -> next design. Stop at cap, three failed review passes, scientific futility or execution failure; failed calls consume a start and have no automatic replacement. OneCPU/2048MB/45minuteSlurm/2400secondworker limits. No physical measurements or publication.

Prioritize independent cheap-XRD nonlinear paired-EI benefit versus composition EI, null-harm assurance, and meaningful incremental KG value. Keep native/null controls, actual total costs, matched starting data and fresh independent libraries. E46 is a128-library replication/resourcepilot at price0.01, totalbudget10.5 and6initialpairs, three arms. Primaryfamily3 pairedEI-composition native/null+interaction; secondaryfamily2 KG-pairedEI native/null with meaningful benefit margin0.01. E46 cannot promise null assurance; use analyzed variance/timing to size the next trial. All plans after E46 remain contingent. Do not launch a second controller or restart historical manifests. The connector is unavailable; use the working explicit CLI manifests. Preserve24older E37 reconstruction uncertainties and all policy/physical efficacy limits. Monitor in this chat until completion or stop.

Measured-domain clarification for the E46–55 scope: independent-library interval families apply to the registered synthetic cohorts. Archived measurements use dependent starting cases on one reused physical pool, native property units, exact source-row identities and descriptive comparisons; do not transfer synthetic effect margins or call anchors independent libraries. FeCoNi coercivity and Kerr share the same physical candidate/XRD pool. The complete E48 quota-failure working directory is preserved and its start stays consumed. Separately reviewed E49 reused the exact failed cohort after a verified manual infrastructure clearance; no partial trajectories were pooled, and no blanket automatic-retry authority was added. See the aggregate ledger and current findings for actual remaining starts before acting.

## Spectral replication grant completed — Experiments 46–55

The ten-start grant is complete and exhausted: ten starts consumed, nine completed with valid factory analyses, one preserved failed start (E48 quota exhaustion), and zero starts remaining. E49 was a separately reviewed restart of the unchanged E48 cohort after verified manual infrastructure clearance; failed partial data were not pooled. All nine completed observation audits, source/proposal/result pins, exact E55-versus-E52 EI control-path checks, Slurm outcomes and resource-cap checks passed. No active program Slurm jobs or controller locks remain. The terminal certificate is reports/p5-spectral-replication-ten-v1-closeout.json; final findings are reports/p5-spectral-replication-ten-v1-findings.md.

The registered synthetic paired-EI benefit replicated, but mean outcomes did not improve over composition EI on any of the three reused measured pools. E47 ruled out the registered 0.01 net increment for its restricted one-information-action KG controller; this is not a verdict on KG generally. More initialization worsened absolute measured outcomes, unpaid oracle parent scores improved average forecasts while worsening choices, and E55 favored EI over posterior-mean greedy in both model families. Keep composition EI as the measured reference. No fresh physical efficacy, population significance from dependent anchors, calibrated laboratory costs, UCB result or fully repeated-KG efficacy is established. The 24 older E37 reconstruction issues remain unresolved.

No Experiment 56, replacement, historical restart or additional numerical campaign is authorized by this exhausted grant. A new explicit researcher grant is required before further scientific starts. Preserve all frozen artifacts, failure backups and audits.

## Evaluation policy corrected by researcher — 2026-12-04

The researcher asked: "does any other optimization paper use one-step measurements? If not, stop using it as a metric". Stop using a single additional measurement, frozen-posterior one-step gain, or unclipped next-candidate gap as an optimizer-performance metric or advancement gate. One-step acquisition lookahead is distinct from full-horizon optimizer evaluation. The earlier recommendation for another one-step utility audit is superseded.

Future performance comparisons must run complete closed-loop select-observe-update-repeat episodes to a predeclared total measurement-cost budget. Primary: terminal confirmed best-observed property/simple regret at matched total cost. Also show best-so-far/regret versus cumulative cost. Charge initialization, XRD/property observations and final confirmation; distinguish unmeasured recommendation quality from confirmed performance. Match allowed information and starting data. Report dependent starts honestly. Do not substitute another one-step comparison for complete optimization evaluation.

Preserve all historical registered diagnostic protocols, gates, outcomes, audits and frozen code unchanged. Their one-step failures are historical diagnostic outcomes, not proof that a full sequential optimizer cannot work; exploratory one-step gains are not proof that it can. Necessary implementation debugging may inspect individual steps without using their outcomes as optimization-performance evidence.

Detailed policy and checked primary sources: C:/Users/jonmu/Documents/Agentic-Research-Factory-v2/docs/p5-evaluation-policy.md. This correction grants no experiment budget, reopens no exhausted ledger and starts no campaign.

## Full-budget repeated cost-aware KG study approved — 2026-12-04

The researcher explicitly requested "have hte agents do this please", referring to the five-arm full-budget study recommended immediately beforehand. This is a new scoped implementation and one-block Locust study authorization, not a restart of an exhausted grant. Authoring, exact authorization, design, resource evidence, independent review, guarded dispatch and results are in C:/Users/jonmu/Documents/Agentic-Research-Factory-v2/tmp/p5-repeated-kg.

Compare composition EI, paid paired EI intact/shuffled, and genuinely repeated approximate cost-aware KG intact/shuffled. Use complete select-pay-observe-update-repeat episodes to total measurement-cost cap20.5 at XRD/property ratios0.01 and0.25. Primary terminal confirmed best-observed finite-pool simple regret and complete cost-indexed curves; no one-step performance gate. Charge initialization and closing assays, reveal only purchased outputs, preserve all outcomes. The copied paired model's property-only actions require an observed spectral parent; disclose that algorithmic restriction. Historical one-action KG plus EI remainder is not this repeated controller.

Allow at most three formal review passes and one reviewed scientific study block on Locust, bounded by1CPU/2048MB/45minutes/2400worker seconds. Resolve the target-free finite candidate pool/cohort only from fabricated complete-episode resource checks before true scientific fitting. Reuse existing checksum-bound Locust inputs; upload code/configuration only. Preserve failures and do not blindly retry or replace a consumed start. No physical measurements, new external data, publication, automatic follow-on campaign or reset of old budget ledgers is authorized. Monitor in the current chat through completion or a recorded stop.

## Full-budget repeated KG study completed — 2026-12-04

The single newly authorized study block completed as Slurm job182110, COMPLETED0:0 in2:52. It contains140 complete paid-budget episodes (49 target-free candidates, two starts, seven datasets, two prices, five arms; totalcost20.5). Formal review passed on iteration2;23 fabricated tests,579 final source/input/output/resource checks and the independent140-trajectory audit passed. The auditor checked3781 paid receipts and2941 adaptive decisions without GP/PCA refitting. Source, configuration, histories and audits are preserved in the factory checkout at tmp/p5-repeated-kg; FINDINGS.md, POST_RUN_REVIEW.md, cost_trajectories.png and trajectory_audit.json explain the results. Delivery: output/p5-repeated-kg-full-budget-v1.zip.

The terminal endpoint is ceiling-limited: composition EI, intact paired EI, shuffled paired EI and intact repeated KG each reach the declared49-row optimum in all28 episodes. Shuffled KG reaches it in24/28. None of14 distinct initial contexts began at the optimum. Do not claim KG superiority, policy equivalence, full921-pool optimum attainment or physical efficacy from these results. Measured full-source ceiling remains0.878mT above the selected-pool optimum. Preserve full cost curves; do not retrospectively shorten the budget or change the primary endpoint.

Cheap KG scans all49 rows and still obtains20 properties; total scan cost0.49 fits the otherwise unspendable0.50 property-budget remainder. Higher cost changes allocation, but affordability and numerical tie rules also influence counts. The finite-fantasy approximation has1245 all-zero action-gain rankings across1821 KG decisions (1028 after the retrospectively confirmed pool optimum,217 before); first larger-fantasy rankings agree53/56. These are numerical diagnostics, not one-step performance metrics or proof of zero exact information value. The tested controller is approximate and property-only structured updates require observed spectral parents.

The one-study authorization is consumed. No active study job or additional scientific start remains authorized. Do not reset its guard, automatically rerun, reopen exhausted historical ledgers, change the candidate pool after outcomes or launch a follow-on campaign without a new researcher request. The recommendation for a larger prospectively registered pool at the same full budget is advice only.

## Research priority: optimization benefit, not economics — 2026-12-05

The researcher explicitly said: "I don't want to continue any investigation into the economic advantage, since the measurement / synthesis of a propsective material is significantly more expensive than the characterization". Treat characterization as comparatively cheap supporting information. Do not propose further characterization-price sweeps, economic break-even studies, or scan-versus-property spending allocation investigations. This supersedes earlier future-work recommendations centered on those questions; preserve all completed protocols, endpoints, results and frozen artifacts unchanged.

Focus on whether structural information improves full sequential property optimization and which dataset/model conditions enable that benefit. Future primary evaluation: terminal confirmed best-observed property/simple regret at matched predeclared numbers of expensive synthesis/property experiments, with full trajectories against experiment count. Count initialization and final property confirmations; explicitly define the synthesis/property experiment unit. Continue complete select-observe-update-repeat episodes; no one-step performance gate. Characterization availability must respect synthesis history: do not give a deployable optimizer spectra of unsynthesized candidates. Specify whether spectra are from existing materials, newly synthesized materials, or an explicit archive/oracle diagnostic. Do not equate cheap characterization with candidate-wide advance knowledge.

Detailed prospective policy: C:/Users/jonmu/Documents/Agentic-Research-Factory-v2/docs/p5-evaluation-policy.md. This changes research priorities only; it grants no scientific starts, resets no ledger and launches no campaign.

## Fixed synthesis/property experiment-count comparison authorized — 2026-12-05

The researcher requested "Continue experiments please" after stopping economic-advantage investigations. Proceed with the next bounded numerical study under the corrected Dec5 policy. New study folder: C:/Users/jonmu/Documents/Agentic-Research-Factory-v2/tmp/p5-experiment-count. Exact authority: AUTHORIZATION.md. Scope is ONE newly designed/reviewed Locust study block, not a new ten-start grant and not an old program restart. Designer -> independent reviewer(max3 formal passes) -> Locust -> independent trajectory audit -> findings. One CPU,2048MiB,45Slurm minutes,2400worker seconds. Use existing checksum-bound inputs; upload code/configuration only. No local scientific fitting, physical assays or external publication.

Compare full sequential optimization at matched fixed numbers of expensive synthesis/property experiments including initialization and confirmation. Primary terminal confirmed best-observed property/simple regret; complete experiment-count curves. No price sweep, economics gate, standalone unsynthesized-candidate scans, free advance spectra, or one-step performance metric. Larger common candidate pool and cohort must be fixed from target-free geometry and fabricated full-episode resource checks before science. Preserve historical artifacts/endpoints. A submitted or uncertain scientific start consumes this single block; no automatic retry, replacement or follow-on. Use fresh guarded dispatch in this folder, not the old connector's exhausted p5-bo-regret-ten-v1 manifest. Record/notify meaningful blockers and monitor this chat through the job's outcome.

## Count-matched study submitted — 2026-12-05

The new single scientific block in tmp/p5-experiment-count is submitted as Locust Slurm job182649 and was observed RUNNING. Frozen buildSHA29582dfdfd23542b8fb6072206eab7ce823acecbb7748034240166d77439c70e; remote directory research-factory-workers/studies/p5-experiment-count-29582dfdfd23542b. One start consumed; never submit a second job or reset its guard. Formal review passed on iteration1 and binds37files. Thirty fabricated tests and a70episode177candidate/two-start complete rehearsal passed;896.608586sec,132263936Bpeak,31583103Boutput. Fresh per-user home headroom364.96484375MiB passed the independently reviewed256MiB bounded-study storage profile, preserving the inherited384MiB verdict separately. No historical deletion or relocation occurred.

The actual study compares five policies across seven datasets and two starts, exactly20synthesis/property experiments including6initial per episode. The KG policy is13actual-state paired KG decisions followed by one terminal integratedEI at count20. No economics sweep, standalone scans, unsynthesized-candidate spectra, extra closing assay or one-step performance gate. Continue read-only polling, collect the exact hash-bound outputs, finalize Slurm/source/resource checks, run the frozen independent count-trajectory audit without local GP/PCA refits, analyze all outcomes, and report completion or blocker. Follow build_state.json for actual status; this submission receipt does not itself claim completion.

## Count-matched optimization study completed — 2026-12-05

Locust job182649 COMPLETED0:0 in6:20. All70complete episodes ran on the177candidate/two-start/seven-dataset/five-arm registered cohort, with exactly20synthesis/property experiments including6initial per episode. KG was13successive actual-receipt-updated pairedKG decisions plus one terminal integratedEI boundary within count20. No economic comparison or standalone scan. Formal independent review passed on iteration1;30fabricated tests,299source/artifact/resource/Slurm checks and the frozen independent70trajectory/1400observation/980adaptive-decision audit passed. No local GP/PCA scientific refits. Worker elapsed375.8448465sec, peak140164KiB. No active study job remains.

The larger domain partly removes the ceiling:0/14distinct initial contexts start optimal,57/70terminal outcomes find the declared pool optimum. Intact pairedEI and KG find12/12synthetic optima versus10/12composition; both gains occur on seed61002/start1(clean and leading), and shuffled pairedEI also finds12/12. Do not attribute the EI advantage to intact spectral association from this control. KG and intact pairedEI tie terminally in all14cases despite different synthesis orders; no KG increment or policy equivalence established. Measured mean regret0.021mT composition versus0.042mT allstructured arms(one composition win,one tie), no measured benefit. The measured177pool maximum remains0.878mT below full921source maximum. No universal dataset conditions or independent physical efficacy established. Numerical estimates:29allzero/tied KG rankings among364decisions, first64/128fantasy agreement24/28; no late-stage precision claim or new one-step performance metric.

Reports in C:/Users/jonmu/Documents/Agentic-Research-Factory-v2/tmp/p5-experiment-count: FINDINGS.md, POST_RUN_REVIEW.md, DESIGN_INTERPRETATION.md, experiment_count_trajectories.png, final_audit.json, trajectory_audit.json. Verified deliverable C:/Users/jonmu/Documents/Agentic-Research-Factory-v2/output/p5-experiment-count-v1.zip,6590896bytes,383files,SHA256763a054508c83981e37b76b96ccc11bbe1a598c71b177019a90f364122760cd5. All37reviewed-file bindings and ZIP CRC passed; source input archives excluded and their paths/hashes recorded. Scientific sources, configuration, frozen approval and results remain unchanged.

The one new scientific block is consumed and complete. No second block, old-grant reset, automatic repeat/replacement, economic study or new scientific start is authorized. Structure-specific versus generic spectral-kernel benefit is the agents' next-question advice only, to be tested through full fixed-count episodes if later authorized; no one-step gate or economic prerequisite.

## Controlled structural-information conditions study authorized — 2026-12-05

The researcher instructed: "do the majority - I would like to figure out what conditions a dataset must have in order for structure to be useful". Proceed with the majority-recommended controlled-information bridge, authored in C:/Users/jonmu/Documents/Agentic-Research-Factory-v2/tmp/p5-structure-conditions. Exact scope AUTHORIZATION.md: ONE new bounded scientific Locust block including registered synthetic-library generation and full optimizer comparisons, not a new ten-start grant or old-program restart. Designer -> independent reviewer(max3formalpasses) -> Locust -> independent source/trajectory audit -> interpretation.1CPU/2048MiB/45Slurm minutes/2400worker seconds; code/config uploads only. All scientific-library GP draws and episodes on Locust; local checks/rehearsals use separate fabricated namespaces and never the scientific seed schedule.

Core target: fixed Y=z+u per library/covariance regime across rho; structural readout S_rho=rho*z+sqrt(1-rho²)*v with independent v having z's covariance. Compare composition EI and joint-GP EI sharing the same correct property prior, hyperparameters and twenty synthesis/property observations including six initialization. Structure arrives only after choosing the material. Include rho0 conditional-null and proportional-kernel/co-located-noiseless redundancy controls, plus genuinely nonproportional components. Additional predictive information is not a guarantee of twenty-step optimizer benefit. No economics, standalone scans, one-step performance gates or physical-realism claims. Primary terminal confirmed finite-pool simple regret and all count curves. Use independent-library clustered comparisons and distinguish distributional invariants from identical realized arrays. No full-pool empirical normalization may change the declared GP law.

Resolve cohort from target-free geometry and fabricated full-cohort runtime/memory/output evidence; bind all source/configuration/approval before one guarded submission. Preserve all old/new null, adverse, saturated and failed results. Submitted or uncertain start consumes this block; no automatic second start, replacement, old-ledger reset, physical assay, new external dataset or external publication. Continue in this chat through completion or recorded blocker. The historical connector targets an exhausted unrelated manifest; use fresh explicit guarded dispatch for this study.

## Structural-information conditions study submitted — 2026-12-05

The single new block in tmp/p5-structure-conditions is submitted as Locust job182736 and observedRUNNING. FreezeSHAe0ed487529e38211e12cdf45b0d9e92070edbc9fdf444e150587dd79560e6605; remote research-factory-workers/studies/p5-structure-conditions-e0ed487529e38211. Formal independent review passed1/3 and binds25exactfiles. Preferred351candidates/32independent GP libraries/two globallyfixed starts/two covariance regimes/three rho levels/two EI arms=768complete20-experiment episodes is nowfixed. Full fabricated rehearsal16.61131sec,93216768Bpeak,53628233Boutput;33tests passed. Fresh323.66015625MiBhomequota headroom passedreviewed256MiBprofile; nohistoricaldeletion/move.

Allscientificfields are generated and globallysealed onLocust beforeanyepisodes. Localchecks usedseparatefake namespaces only. Knownpriors match acrossmethods; propertyYfixed acrossrho withinregime; scalarstructureavailableonlyafterselectedexperiment. Null/proportionalGaussian redundancycontrols and two informative-regime terminalcontrasts are preregistered, with20kwholelibrarybootstrapresamples/Bonferroniapproximate95%intervals. Noeconomic orisolated-stepperformance gate. This is a mechanismbenchmark, not calibratedXRD oruniversaldatasetconditions. Followguardedbuild_state.json; neverreset/resubmittheconsumedstart. Poll/collect/finalize exactresults, runfrozen independent source/trajectory/statisticalaudit withoutscientificRNGredraws orfits, analyzealloutcomes and reportcompletion/blocker. This receipt itself doesnotclaimcompletion.

## Structural-information conditions study completed — 2026-12-05

Locust job182736 COMPLETED0:0 in20seconds. Resolved351candidate fullternarygrid/32independent GP libraries/two fixed starts/two covariance regimes/three rho values/two EI arms yielded768complete20-synthesis/property-experiment episodes. All scientificGPfields/innovations generatedandgloballysealed onLocust beforeepisodes; no externalnumericinputdata. Formalreviewpassed1/3binding25files. Thirty-three tests,2617source/artifact/resource/Slurm checks and frozenindependent auditof768episodes/15360propertyreceipts/7680structuralreceipts/10752adaptivedecisions passed. Verifier reconstructed fullblockGPposteriors/EI, exact argmax/receipt/control/curve identities, Lxi algebra andtwo-contrastwholelibrarybootstrap withoutscientificRNGredraws orfits. Zero EImax tables/ties/near-ties. Worker14.4469335sec,peak100984KiB. Noactivestudyjob remains.

The cleanmechanismfindings: samepointstructure-propertycorrelation canbe rho/sqrt2≈0.707 atstrongestcoupling yetconditionalinformationiszero withknownproportional kernels,noiselesspairedco-location. All256redundantcontrolpaths exactlymatchcompositionEI. Nonproportional kernels givegenuineadditional predictiveinformation: initialmeanvariance reductionaverages2.323%atrho.5 and14.768%atrho1. Both informativejointpolicieschangeall64fulltrajectories, so thisisnotignoredstructure oranothernullgenerator. Nevertheless, meanterminal20 regretbenefit isNOTestablished: jointminuscomposition rho.5 +0.0152472421 withapproxsimultaneous95%interval[-0.0582284169,+0.0921272159];rho1 -0.0108693936 [-0.1036425007,+0.0705870567]. Bothcross0. Librarybetter/tied/worse6/20/6and7/17/8. Fullcurves showdescriptiveearlierprogress,notanewendpointorrescue. Initialoptimum4/128distinctlibrary-regime-startcontexts(repeated24/768episodes);400/768terminalmaxima includecontrolduplicates, notuniversal saturation. Independentunits32, not768; knownkernels,noobservationnoise,scalarS andtwofixedstartsboundclaims. No universalnecessary/sufficientreal-dataset conditions orcalibratedXRD/physicalefficacy established.

Reports: C:/Users/jonmu/Documents/Agentic-Research-Factory-v2/tmp/p5-structure-conditions/FINDINGS.md, POST_RUN_REVIEW.md, DESIGN_INTERPRETATION.md, structure_conditions.png, final_audit.json, trajectory_audit.json. Verifiedbundle C:/Users/jonmu/Documents/Agentic-Research-Factory-v2/output/p5-structure-conditions-v1.zip:36698352bytes,2677files,SHA2563835d45b0e3e5e55f61c268fd958ca8e6aefdac8b78f1967506409a544bbce7e. ZIPCRC andall25reviewed-filehashbindingsverified. Source/configuration/frozenreview/histories/endpoints remainunchanged.

Thisone-blockauthorization isconsumedandcomplete. Do notreset/restart oldgrants orautomaticallylaunchanotherblock,repeat,replacement,economicstudy,one-step performancegate orphysicalassay. A usefulinformationmechanism hasbeenverified; turningthatinformationintoreliablefinite-budgetoptimizerbenefit remainsunresolved. Furtherstudies requireanewresearcherrequest.

## Structural information-location study authorized — 2026-12-05

The researcher requested "do this please", referring to the majority recommendation to test whether structure is useful when it concerns prior-promising materials. One new bounded scientific Locust study block is authorized in C:/Users/jonmu/Documents/Agentic-Research-Factory-v2/tmp/p5-information-location. Exact authority AUTHORIZATION.md. No old grant is reopened and this is not a new ten-start grant. Designer -> independent reviewer(max3passes) -> Locust -> source/trajectory/statistical audit -> interpretation;1CPU/2048MiB/45Slurm minutes/2400worker seconds. A submitted/uncertain start consumes the block; no automatic repeat/replacement/follow-on.

Use two symmetric independent regional GP worlds (A/B) with samekernels and known prior meansA+1/B0 fixed BEFOREfields. Same realizedY in allpolicies. Swapwherecharacterization relates toY, preservingfullS marginallaw and INITIALglobalconditionalvariancegain underbalanced mirrored3+3 initialobservations. Do notclaimequalinformationamountafterdivergingadaptivepaths. ComparecompEI/jointNear/jointFar andoptionalNullcontrol, identicalknownYpriors/mean and20synthesis/property experiments including6init. Structureonlyafterselectedsynth; retaineveryfield includingBtrueoptima. PrimaryfamilyNear-minus-compANDNear-minus-Far, libraryclusters, completecount20regret+allcurves. No economics/one-stepmetric/favorablehorizonsearch/calibratedXRDclaim.

Fresh scientific GP seeds/fields andall episodes exclusivelyLocust; localchecks/fullresources use disjointfake namespaces. Code/configuploads only; noexternalnumericinputs. Resolvecohort702candidates and64libs×2starts→64×1→32×1 solelyfromfullfake runtime/memory/output+returnedZIP evidence, freezeexactsource. A newprospectivelyreviewed192MiBhomeheadroom profile mayadmitthisboundedsource-free study onlyifcompletefakeoutputs<=64MiB andstage+returnedarchive<=128MiB,16code/8logs/40reserve; nohistoricaldeletions/moves orchanges tooldguards. Follownewguardedbuild_state.json, nothistoricalconnector. Monitorinthischat throughcompletionorrecordedblocker. No physicalassays, externalpublication orautomaticadditionalstudy.

## Information-location study submitted — 2026-12-05

Newone-blockstudy tmp/p5-information-location is submitted as Locust job182768, observedRUNNING. FreezeSHA6514e356dca669364432787e06f2d0b757761481516ba86832115f9878df6fcb;remote research-factory-workers/studies/p5-information-location-6514e356dca66936. Scientificstartconsumed; do notreset/submitagain. Formalreviewpassed1/3binding25files;39tests passed. Resolved702candidates/64independentlibraries/oneglobalmirroredstart/fourarms=256full20experimentepisodes. Preferred64×2failedonlyoutputcap andremainsrecorded; selectedfullfakerehearsal9.2863sec/129716224Bpeak/38163395Boutput/31757985BwrapperZIP/69921380Bcombined passedwithfourSCI+driverbefore/afterproof. Fresh229.72265625MiBhomefree passednewreviewed192MiBboundedprofile;oldguards/resultsunchanged.

EverypolicysharesexactY=m+z+u,knownAmean+1/B0beforefields,and20countbudget6initial. Near/Far/Nullscalarreadouts havesamefullmarginallaw; Near/FarmatchINITIALglobalvariancegain, notlateradaptivehistories. PreserveB-optimumcases andallnegative/ceilingoutcomes. Primarytwo-contrastfamilyNear−composition andNear−Far; bothmustsupportbenefitforlocation-specificclaim. Noeconomic orone-stepperformancegate. Followbuild_state.json tocompletion: read-onlypoll, collectquietlywhilepreservingfullreceipt, finalartifact/Slurmaudit, frozenindependentsource/forecast/trajectory/statisticalaudit outsideoutput withoutRNGredraws/fits, thenall-outcomeinterpretation/package. Noautomaticreplacement/retry/followon orphysicalassays/publication.


## Information-location study completed — 2026-12-05

Locust job 182768 COMPLETED 0:0. The resolved 702-candidate domain, 64 independent generated Gaussian libraries, one globally fixed mirrored initialization and four EI arms produced 256 full twenty-synthesis/property-experiment episodes, including six initialization experiments per episode. All scientific fields were generated and globally sealed on Locust before episodes. Formal independent review passed on iteration one and bound 25 files. All 39 tests, 1049 artifact/source/resource/scheduler checks and the frozen independent source/trajectory/statistical audit passed. The audit verified 5120 property receipts, 3840 structural receipts and 3584 adaptive choices, reconstructed complete Gaussian forecasts and exact argmaxes, checked source Lxi algebra, null path identities and both paired-library bootstrap contrasts. Worker elapsed 6.1754434 seconds, peak RSS 133656 KiB. No active study job remains.

Mean terminal confirmed regret: composition EI 0.400132865, Near information in prior-promising A 0.316901351, Far information in B 0.353921125, independent Null 0.400132865. Both primary approximate simultaneous 95% intervals cross zero: Near minus composition -0.083231514 [-0.251727727,+0.065144623]; Near minus Far -0.037019774 [-0.228243635,+0.156236295]. Better/tied/worse independent libraries are 17/33/14 and 18/33/13. Means favor Near but the registered location-specific optimization benefit is NOT established. This does not prove equivalence, harm, absence of information or location irrelevance, and does not establish sufficient real-dataset conditions.

Same realized Y, property priors, structural marginal GP law and twenty-experiment budget across arms. Near and Far match initial global conditional variance reduction at 3.6173%, swapping a 7.2345% regional reduction A/B. Adaptive paths can collect different later information; do not claim constant cumulative information. All ten B-optimum libraries remain included (54 optima in A). One of 64 unique initial contexts is optimal; 119/256 terminal optimum records include duplicated Null/composition behavior. Null exactly matches every composition path. Known correct priors, noiseless scalar structure, independent symmetric regional geometry, fixed mean gap and one initialization limit transfer claims. No measured-XRD, learned-encoder or physical-material validation was performed. Full count curves are descriptive; no earlier horizon or outcome-defined subgroup rescues the primary result.

Reports: C:/Users/jonmu/Documents/Agentic-Research-Factory-v2/tmp/p5-information-location/FINDINGS.md, POST_RUN_REVIEW.md, DESIGN_INTERPRETATION.md, information_location.png, final_audit.json and trajectory_audit.json. Verified bundle C:/Users/jonmu/Documents/Agentic-Research-Factory-v2/output/p5-information-location-v1.zip: 32116864 bytes, 1110 files, SHA256 afac928b6b117f9df8809864ce7fd78c0af01ff110d0268094f0c446f9cd32c4. ZIP CRC, unique paths and all 25 reviewed-file hash bindings passed. Frozen sources, configuration, histories, original approval and endpoints remain unchanged.

The one authorized scientific block is consumed and complete. Do not reset this guard, restart old exhausted grants or automatically launch a repeat, replacement, larger cohort or follow-on experiment. No economic study, isolated-step performance gate, physical assay or external publication follows. Further scientific work requires a new researcher request.


## Bounded policy-planning comparison authorized — 2026-12-05

The researcher requested "do this then", accepting one final bounded comparison of EI versus full-remaining-horizon EI-base rollout, each with and without Near structural information, on the unchanged information-location generator. New study C:/Users/jonmu/Documents/Agentic-Research-Factory-v2/tmp/p5-policy-planning. Exact authority AUTHORIZATION.md. Implementation -> independent review(maximum3formalpasses) -> one Locust scientific start only if accuracy/resource gates pass -> independent audit -> interpretation. This does not reopen old programs or authorize ten starts. Submitted or uncertain start consumes the block; no automatic repeat/replacement/cohort extension.

Preserve702candidates, known A+1/B0, Matérn5/2 lengths.12/.45, scalar/noiseless law, exact6mirrored initial experiments and20total synthesis/property experiments. Near structure arrives only after synthesis selection. Change only scientific generator seed constants to master2026120511/library202612050300..363; fake9026120511/base902612050300..363; start2026120509unchanged, planner2026120512/bootstrap2026120513. All scientific fields/full episodes onLocust; local checks/rehearsals use fabricated namespaces, and audits may deterministically replay committed ALGORITHMIC fantasy RNG without drawing new scientific worlds.

Predeclare practical delta=.05native dimensionless GP-property regret units, not a physical-material calibration. Require structured rollout to beat matched composition rollout and structured EI by the prespecified worthwhile amount. Complete terminal20confirmed regret primary, full curves secondary. Fixed64then32independent-library resource-only ladder, one initialization; no smaller cohort, easier worlds, shortened horizon or outcome-driven planner changes. Validate Gaussian fantasy law, full702EI continuation, MC score/choice loss and candidate-omission accuracy independently. A negative approximate rollout is not an information-theoretic ceiling. If credible planning cannot fit1CPU/2048MiB/45Slurmminutes/2400workerseconds, stopbefore science and report feasibility rather than silently change the question.

SSH readiness passed; HOMEfree160.105MiB. Prospective separate storage profile under review:128MiBhome floor for64MiBreturnedZIP+16code+8logs+40reserve; rawoutputs in fresh private0700compute-node/scratch with>=1GiBfree check before fields, rawoutput<=64MiB. No historical deletion/relocation or change tooldquota guards. Rootowns scratchdispatch/profile; do notsubmituntil independentapproval binds sources/configuration/fullfakeevidence and freshquota. Monitorcurrentchatthroughcompletion orrecordedblocker. No economic investigations, one-step performance metrics, physical assays or publication.


## Bounded policy-planning comparison stopped at preflight — 2026-12-05

The newly authorized conditional study in C:/Users/jonmu/Documents/Agentic-Research-Factory-v2/tmp/p5-policy-planning STOPPED before scientific execution, following the registered numerical-fidelity gate. The first fabricated state was composition at six initial observations, leaving14 hypothetical experiments through total20. Production K24/F64 selected candidate374; independent full696-eligible-action F512 nomination selected105. Separate F4096 validation, analyzed as2048 independent antithetic pairs, gave reference-minus-production mean0.007199665428936424, SE0.0087136865194427, and simultaneous one-sided upper0.028077217151113665, exceeding the prospectively fixed0.01 tolerance. Point estimate itself was below0.01: this is insufficient certified numerical precision, not established approximation harm, optimizer inefficacy or absence of structural value. Other five states remain unrun. No post-result tolerance, fantasy count, shortlist or state change followed.

NUMERICAL_SCREEN.json SHA2568627a666f6fc9dcbb40d7cc5aa6a7b7c7b238dcf994c81d319a48d9f2a6f1e93. accuracy_result.json SHA256573f61409f7c02d414e0c50e9e7e60f2d89ca5925f9b97ddea2d6d1f281bd391. All six recorded source files match before/after/current hashes; generator differs from historical only in four seed constants and joint_gp prior source remains identical. Screen runtime340.6536952seconds,peakRSS319225856bytes,one-thread BLAS. Five NPZ numerical-evidence files total6173873bytes. Independent closure audit verified all5125120 saved hypothetical experiment-path entries and terminal returns by committed algorithmic-fantasy replay, candidate means/argmaxes, fixed history, source/plan/artifact pins and exact antithetic uncertainty. Independent full-block Gaussian reconstruction covered208 prescribed EI choices, not all5million steps. No scientific world redraws or fits. Final46correctness/guardtests and21additional evidence checks passed; the separate numerical precision screen FAILED.

No scientific field, scientific optimizer episode, full-cohort resource rehearsal, final worker or Locust submission was made; scientific_jobs_submitted=0, formal_review_passes=0, scientific_execution_permitted=false. Authoritative preflight_state.json status=preflight_stopped_accuracy. A full32/64library feasibility claim was never established. This stop does not distinguish an information ceiling from a policy limitation, does not bound an optimal planner and does not change prior scientific conclusions. Preserve all prior studies and this failed screen; do not call it a completed scientific experiment or a failed three-pass review.

Reports: FINDINGS.md, PREFLIGHT_REVIEW.md, DESIGN_INTERPRETATION.md, REVIEW.md, accuracy_audit.json, final_test_result.json and complete saved accuracy_output under C:/Users/jonmu/Documents/Agentic-Research-Factory-v2/tmp/p5-policy-planning. Verified deliverable C:/Users/jonmu/Documents/Agentic-Research-Factory-v2/output/p5-policy-planning-preflight-v1.zip, 6002497bytes, 49files, SHA256736e630d9643d6673a2772b2962d6b9fd676731cffe225aba6c088c6c8bae87b. ZIP CRC, unique paths and all delivery inventory hashes verified. Bundle is preflight evidence only, not scientific outcomes. Prepared dispatch/scratch infrastructure is not approved for execution.

The authorized procedure is closed at its fixed numerical stop. No automatic rescreen, higher fantasy count, relaxed tolerance, easier generator, altered horizon, smaller cohort, scientific submission or old-grant reset follows. There is no running job from this study. A future change requires a new researcher instruction. Continue respecting no economics, no isolated-step performance endpoint, no physical assays and no external publication.


## Verified Locust duplicate-output cleanup completed — 2026-12-05

The researcher asked whether backed-up files could be deleted to free cluster space. This supersedes earlier blanket preservation of redundant unpacked remote copies for this exact cleanup only; all unique evidence remains archived. After local result.zip CRC/member hash validation, exact matching remote ZIP SHA256, exact unpacked-file size/hash checks and terminal COMPLETED0:0 Slurm receipts, removed5443 regular stage/output files across p5-experiment-count(job182649), p5-information-location(182768), p5-realistic-synthetic(181861), p5-repeated-kg(182110), p5-representation-diagnostic(181920), p5-structure-conditions(182736). No active user jobs. Unknown/unlisted files were never recursively removed; only empty child directories were then removed. All six remote result.zip files were retained and rehashed; all local result.zip, extracted results and delivery bundles remain. No environment, code, frozen protocol, outcome or grant was reset. No scientific job started.

Removed allocated files253.7109375MiB plus directory overhead. Fresh per-user HOME headroom420.69921875MiB, previously measured160.10546875MiB. Original384MiB headroom check now passes; historical storage profiles remain unchanged. Full file/ZIP hashes, deleted path inventory, remote receipt and fresh quota proof: C:/Users/jonmu/Documents/Agentic-Research-Factory-v2/tmp/p5-storage-cleanup-20261205. Remote applied receipt /home/jonmui28/research-factory-workers/p5-cleanup-20261205.json. This is completed maintenance, not an experiment restart.

IMPORTANT source availability: those six remote stage/output trees are deliberately empty. Existing realistic-synthetic/diagnostic numeric input paths under them must be restored from the retained, hash-verified result.zip before future input preflight, or staged into approved compute scratch. Every original relative member path/size/SHA is in local_backup_verification.json; retained archive paths are in cleanup_receipt.json. Restore only needed members and verify hashes; do not scientifically rerun to recreate them, alter old frozen manifests or treat cleanup as lost evidence. Local copies remain directly readable without restoration.

GitHub P5 main was checked(treeSHAfe8df0b5f2432c85a5c4bc8167bdcc7020e2464c): earlier code/reports are present, latest raw result archives are not in that main tree; recent local tmp/output files are untracked. No assumption of complete GitHub raw-data backup was made and no data was newly published. Retention uses exact local and remote ZIPs. User's prior policy-planning study remains closed at its numerical preflight; cleanup authorizes no new scientific start or relaxed numerical gate.


## Revised validation and P5 synchronization authorized — 2026-12-05

The researcher instructed "run the experiments, but make sure that the P5 repo is up to date". The new reviewed workflow is C:/Users/jonmu/Documents/Agentic-Research-Factory-v2/tmp/p5-planning-validation-v2; exact authority AUTHORIZATION.md. At most one bounded numerical-validation Locust job then one fresh scientific comparison job if validation/resource/review gates pass, each8CPU/16GiB/45Slurmminutes/2400worker seconds, max3formalreviewpasses perstage. No old grant reset or automatic replacement. Revised streaming,32independent-antithetic-pair blocks, independent DEV vs untouched heldout and full20-experiment EI-base planning retain the original702generator/knownmeans/kernels/mirroredinitialization. Scientific master2026120520/base202612051000..1063, fake9026120520/base902612051000..1063, planner2026120521/bootstrap2026120522; start2026120509unchanged. Numerical0.01tol and scientific0.05meaningfulregretthreshold retained. All scientificfields/full optimizer episodes Locustonly. DEV highestresource-feasible passingF64/256/1024 is fixed before heldout. Any heldout failure remains failure, not retuning authority. Prospective analytic integration of the final simulated measurement keeps full20utility; actual20th assay remains counted.

User explicitly authorizes P5 GitHub publication/update of current plans, findings, sources, receipts and verified raw result bundles. Preserve remote/local history, exclude credentials/caches and verify exact archive Git objects after push. Repository artifacts/manifest.json records SHA256 and byte counts. Keep README/current-state synchronized with actual stage status, and commit final audited outcomes or blockers. Duplicate-output cleanup does not erase original results, authorize scientific reruns or relax numerical gates. No physical assays or separate external publication.


## Final v2 allocation before validation outcomes — 2026-12-05

Final measured-resource allocation before registered DEV/heldout outcomes or formalapproval: validation8CPU/16GiB/135Slurmminutes/7200workerseconds, including fullprofile+worstcaseallprefix estimate<=6600; scientificcomparison8CPU/16GiB/45Slurmminutes/2400seconds withprojection/fullfake<=2000. Earlier45/90minute validation drafting allowances are superseded. Countsremainonevalidationplusonescientificjob,max3formalreviewpasses/stage; thresholds.01/.05 and untouchedheldout remain fixed.


## Revised planning validation closed — 2026-12-05

Job183012 completed and its frozen independent audit verified a legitimate nonpass. No resource-feasible production fidelity passed both development contexts: composition64/256/1024 passed; Near only1024 passed, but1024 was locally resource-excluded before DEV. Near64/256 final mean reference losses0.0313563/0.0289848 and adjusted uppers0.0341936/0.0318419 exceed0.01. No held-out data were opened, no scientific comparison job or scientific field generation occurred. Do not interpret this as evidence structure or planning cannot improve optimization. Preserve all evidence and exact-source approval. The revised stage is consumed and closed; no automatic retry, relaxed threshold, new fidelity, local eligibility removal, extra budget or old-grant restart follows. Future changes require a new researcher request. Current reports and complete verified delivery: studies/p5-planning-validation-v2 and artifacts/manifest.json. P5 main has current sources/results and seven older raw archives; remote Git object verification receipts document actual backup coverage. Historical statements that GitHub lacked those archives describe the earlier cleanup-time state.


## Experiment report numbering — 2026-12-06

Use the factory shared report-numbering workflow for every GitHub experiment report. Existing identities 1–63 are in experiments/index.json; preserve them. Include the experiment number in the filename, heading and metadata. Program numbers are separate from issue/Slurm IDs. Custom saved reports use research-factory experiment report with the existing study key; project summaries state exact coverage. Numbers 56–63 are retrospective labels, not new starts. Preserve frozen evidence and all stopped/failed statuses.


## Experiment 64 active authorization — 2026-12-06

The latest researcher instruction authorizes tmp/p5-planning-locust-1024 as a new bounded target-only F1024 study. Do not reopen Experiment63 or the stale factory connector. Follow its reviewed AUTHORIZATION/DESIGN and guarded perstage state; at most one combinedprofile/DEV2/heldout8/fullfake Locust job and one conditional science job. Phase1 8CPU16GiB135min7200seconds; science90min4800seconds; max3reviews/stage. Source-bound target-only cohortselection beforeDEV, fixed1024, unchanged.01accuracy/.05worthwhile criteria, no postoutcomecohortchange. Preserve recorded failures and all old archives; no economics, one-step efficacy metric or physical assays. Publish numbered Experiment64 reports and verify GitHub evidence. Further dataset-condition experiments are recommendations until separately scoped. See studies/p5-planning-locust-1024/AUTHORIZATION.md.


## Experiment 65 active authorization — 2026-12-07

The latest instruction authorizes tmp/p5-candidate-selection-repair as one bounded diagnostic/repair/fresh-validation cycle and conditional matched four-arm full20 science. Follow its reviewed AUTHORIZATION/DESIGN, guarded perstage state and exact-source resource evidence. At most one diagnostic, one combined targetprofile/DEV2/heldout8/fullfake and one conditional science allocation; maximum3formalreviews/stage. Do not reopen Experiment64, retune after a fresh nonpass, use economics or isolated-measurement efficacy endpoints, or resume the exhausted historical connector. Keep Experiment65 sources, audits, outcomes and verified archives numbered and current.


## Experiment 65 closed — 2026-12-07

Experiment65 is complete and its bounded authorization is exhausted. Jobs184246,184287 and184374 each ran once and completed; all final integrity and independent audits passed. The fresh32-library four-arm full20 comparison left all three registered efficacy claims unresolved. Do not restart any E65 stage, retune it, append cohorts or resume the exhausted historical connector without a new researcher instruction. See studies/p5-candidate-selection-repair/CLOSURE.json and the numbered report.
