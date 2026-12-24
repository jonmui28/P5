# P5 — Structural information for Bayesian optimization

P5 aims to find higher values of one target property in fewer evaluations than composition-only optimization, using structural or other high-dimensional readouts acquired while choosing compositions. Every future P5 experiment uses publicly available, previously calculated data. The project uses offline replays to test methods and conditions on independent eligible groups under matched observation budgets. The prospective 12-lot physical pilot is closed without execution. [Current research direction](RESEARCH_DIRECTION.md) · [Agent data requirements](agent_instructions.md#required-data-for-every-future-experiment)

## Current status

**Experiment 218 isolated a loss during CAMEO’s regional property search.** After identical phase mapping, switching to global composition GP-EI reduced mean regret at measurement 40 from 2.145 to 0.149 µA for photocurrent and from 1.106 to 0.537 mT for coercivity. Starting EI immediately gave 0.549 µA and 0.919 mT. The two EI variants remained statistically unresolved. For Kerr rotation, immediate EI reached the exact optimum by 20 from 23 of 24 starts, versus 4 for CAMEO. Correct XRD assignments changed decisions without a supported regret advantage over local swaps. Keep composition EI as the reference on these two libraries. This comparison finds no reliable net gain from CAMEO within 40 measurements.

- [Numbered report](experiments/0218-p5-cameo-stage-attribution.md)

Experiment 217 removed the extra local-variance penalty and retained the option of zero weight. While improvement remained possible, the local term activated on 599/1,238 decisions (48.4%) versus 281/1,257 (22.4%) in E216. Correct XRD pairing changed the choice relative to both local controls on 38/1,238 decisions. No registered comparison established a benefit. At 40, coercivity regret averaged 0.858 mT for paired XRD, 0.835 for uniform geometry and 0.950 for composition EI. Paired XRD incurred 1.45 µA more mean photocurrent regret than composition EI over counts 10–20 [0.13, 3.42]. Close this local covariance design and retain composition EI as the reference for these archives.

- [Numbered report](experiments/0217-p5-local-xrd-penalty-ablation.md)

Experiment 216 compared local GP-EI using paired XRD against composition EI, uniform local geometry, and locally reassigned diffraction. All 288 paths completed 40 counted recipes. Kerr rotation and photocurrent reached the measured maximum for every policy in all 24 starts by 40. On coercivity, paired XRD reduced terminal regret by 0.0323 mT versus composition [−0.215, 0.419] and 0.0051 mT versus uniform geometry [−0.058, 0.065]. None of the 27 adjusted contrasts established a gain. Of 2,448 adaptive decisions on intact histories, 610 used positive local variance and 32 chose a different recipe from both local controls. These results leave composition GP-EI as the working default for these archives.

- [Numbered report](experiments/0216-p5-local-xrd-contrasts.md)

Experiment 215 used the released CAMEO controller on measured spectra and properties from 921 Fe–Co–Ni recipes and 288 recipes on Bi–Cu–V wafer 3928. All 288 policy paths completed through 40 recipes, with 24 matched six-recipe starts per objective and four policy arms. CAMEO had more mean regret than composition GP-EI over measurements 10–20 for Kerr rotation by 0.149 mrad [0.113, 0.181], then tied at 40. The coercivity contrasts were unresolved. On Bi–Cu–V photocurrent, CAMEO had 1.595 µA more mean regret at 40 [0.868, 2.368] and found the measured maximum from 9 of 24 starts versus 21 of 24 for GP-EI. The offline matched-neighbor analysis found no robust increase in the composition-GP's held-out property-difference error across diffraction or phase regimes for any of the three measured properties. The archived measurements were used for this authorized benchmark.

- [Numbered report](experiments/0215-p5-cameo-experimental-boundaries.md)

Experiment 214 checked the public Fe–Ga–Pd benchmark on 100 matched one-measurement starts. The comparison showed recovery of the early lag, with the later lead unresolved. In the paired CAMEO-minus-GP-UCB contrast, mean percent deviation differed by +8.04 [+2.09, +13.98] percentage points at measurement 5 and by -0.55 [-1.37, +0.26] over measurements 15–20. The original-code fixture matched with and without the AFLOW graph prior.

- [Numbered report](experiments/0214-p5-cameo-fegapd-benchmark.md)

Experiment 213 ran the verified public CAMEO controller on 64 matched panels from Synthetic D and the Fe–Co–Ni semisynthetic archive, with one or twelve shared starting recipes. All 288 paired and archived trajectories were audited through 40 observations. CAMEO had lower mean regret on Synthetic D over evaluations 13–20, with simultaneous intervals that included zero against both fitted-GP controls. GP-EI and reconstructed paper GP-UCB had lower mean early and terminal regret in the Fe–Co–Ni family under both starting protocols. CAMEO had lower mean terminal regret than uniform random in all four groups. Neither family established a CAMEO advantage over both fitted-GP controls at evaluation 40.

- [Numbered report](experiments/0213-p5-direct-cameo-comparison.md)

P5's current priority is to reuse and verify the published CAMEO controller before evaluating it as the structure-aware comparator. The Fe–Ga–Pd package is the implementation reference. P5 campaign comparisons use identical counted starting recipes and the same evaluation cap. [Agent instructions](agent_instructions.md#current-priority--reproduce-published-cameo) · [Reproduction plan](studies/p5-cameo-archive-replay/CAMEO-REPRODUCTION-PLAN.md)

Experiment 212 audited 104 matched starts across three measured archives and eight Synthetic D libraries. The no-prior CAMEO adaptation lowered regret against both composition-only controls on Cr–Mn–O at 700 °C (evaluation 40). At least one composition-only comparator had lower regret with simultaneous interval support on Ba–Cu–S at 300 °C (mean evaluations 13–20), Ba–Cu–S at 300 °C (evaluation 40), GPSS at 400 °C (evaluation 40).

The Fe–Ga–Pd implementation audit verified that the E212 adapter reproduces CAMEO phase mapping and the phase-to-property switch on identical measured histories. The property-stage choices diverged. E212 evaluates the P5 adaptation of CAMEO. [Implementation audit](studies/p5-cameo-archive-replay/CAMEO-IMPLEMENTATION-AUDIT.md)

The authors’ MATLAB controller is now packaged as an offline CAMEO entry point. It matched the corrected author reference on 336 of 336 next-recipe choices and all 12 uninterrupted Fe–Ga–Pd paths. The paired P5 transfer remains a separate validation stage. [Runnable reference and verification](studies/p5-cameo-archive-replay/DIRECT-CAMEO.md)

- [Numbered report](experiments/0212-p5-cameo-archive-replay.md)

Experiment 211 completed 144 audited Locust campaigns on the public calculated E136 selenium-oxide archive. Using an observed topology change to accelerate a local shrink or restart did not achieve the registered regret benefit. Early regret was 144.67 meV/atom with intact topology versus 145.18 for the matched property-only regional policy and 144.65 for the rate-matched policy. The adjusted intervals excluded a 20 meV/atom gain against all composition-only controls at both endpoints. Same-history topology reassignment changed 13 choices through evaluation 20 and 71 through evaluation 40. At evaluation 40 the global composition forest averaged 70.30 meV/atom regret, versus 111.40 for intact topology. These results describe the tested policy and reused, fixed calculated archive.

- [Numbered report](experiments/0211-p5-structure-triggered-restart.md)

Experiment 210 did not improve composition optimization with acquired XRD. On the 98-formula public calculated JARVIS archive, XRD-guided recombination had 151.93 meV/atom of mean regret over evaluations 13–20 versus 100.38 for composition EI and 117.44 for the same recombination rule driven by nominal chemistry. The adjusted interval versus composition EI confirmed higher regret, and all four composition-only comparisons excluded a 20 meV/atom early gain. Reassigning paid diffraction changed at least one early choice on 39/48 starts, so the structural input could affect selection. Its early regret contrast with live reassignment was unresolved. The two calculated archives support an inference about this mechanism and search policy, with no physical measurements.

- [Numbered report](experiments/0210-p5-xrd-parent-recombination.md)

The sealed Locust rerun reproduced the primary early-regret comparison exactly. The same recipe sequence was selected in 574 of 576 campaigns and the registered decision was unchanged. [Locust reproduction](studies/p5-xrd-parent-recombination/LOCUST_REPLAY.md)

Experiment 209 completed 240 independently checked campaigns on the two previously used measured XRD archives. Paired entropy search passed the registered joint criterion in none of four archive–endpoint comparisons. The adjusted intervals against matching composition entropy excluded a 0.05 eV gain in all four. On Cr–Mn–O, paired entropy had 0.08613 eV more regret than either EI policy at count 40. Ba–Cu–S paired entropy and composition entropy tied at count 40. The reassignment control did not meet the activity criterion on either archive, and doubling the posterior draws changed the selected recipe on 114 of 192 checked histories. The finding is conditional on the tested predictor, numerical approximation and archived pools.

- [Numbered report](experiments/0209-p5-paired-entropy.md)

Experiment 208 reran the E206 oracle noise calibration across 32 matched Synthetic D panels. The calibrated oracle met the registered joint practical criterion in zero of eight coupled setting–endpoint comparisons. An adjusted interval excluded a practical combined gain in one comparison. At the strongest coupling and highest noise, the terminal gain over the original composition baseline was +0.03144 with an adjusted 95% interval of −0.15049 to +0.19102 of the target range. Applying the same reduced GP noise to raw observations captured most of that point gain. The incremental benefit attributable to XRD remained unresolved.

- [Numbered report](experiments/0208-p5-e206-oracle-noise-calibration.md)

Experiment 207 ran the E205 hyperparameter sensitivity supplement on 104 matched archived starting panels. Neither refitted XRD policy met the practical gain criterion over refitted composition on any measured archive or endpoint. Adjusted intervals excluded a practical gain in 7/12 measured XRD-versus-composition comparisons. Synthetic D was sensitive to the refit. PCA had lower early regret than both composition and NMF under MAP.

- [Numbered report](experiments/0207-p5-e205-hyperparameter-sensitivity.md)
- [Rationale for the original GP settings](studies/p5-e205-hyperparameter-sensitivity/METHODS_RATIONALE.md)

Experiment 206 tested a paid-only XRD control variate on eight reused Synthetic D landscapes. All 768 paired campaigns completed and passed their independent audits. The learned adjustment met the registered joint regret criterion at none of the eight coupled noise-by-endpoint comparisons, and the reassignment control was active in every coupled window. At the strongest planted coupling and higher noise, the correction reduced the common-start property error RMS from 0.18094 to 0.16634 but produced 0.02292 more terminal latent regret than noise-aware composition EI, in fractions of the target range. The adjusted gain interval was −0.08433 to +0.02243. The oracle reduced observation error further and had inconsistent regret across settings. The controlled result concerns this learner, fixed acquisition rule, and the simulated within-specimen noise. The sealed replay ran on local CPU after Locust reset both SSH connections before login.

- [Numbered report](experiments/0206-p5-xrd-control-variate.md)

Experiment 205 compared rank-two NMF and PCA inside the same concatenated composition and XRD score GP. The independently audited replay covered 104 matched starts and 416 campaigns across three measured archives and eight Synthetic D libraries. No archive showed a clear NMF advantage over matched PCA at either endpoint. Synthetic D showed a 0.07481 reduction in early regret relative to composition EI on the target-range scale, with an adjusted interval of 0.01807 to 0.13327. The synthetic terminal interval favored correct pairing against live reassignment, while the PCA arm found all 32 optima by count 40. The registered joint criterion was unmet throughout. The NMF solver reached its iteration cap in 53 of 8,736 live and shadow NMF fits. All runs used the finite-iteration procedure registered before launch.

- [Numbered report](experiments/0205-p5-nmf-vs-pca-xrd.md)

Experiment 204 carried out the adaptive PIMA comparison on the two previously used measured HTEM archives. Both audits verified 192 matched campaign replays through count 40. Retraining reduced early mean regret versus frozen PIMA on Ba–Cu–S by 0.0307 eV, with an adjusted 95% interval of 0.0052 to 0.0783 eV. On that archive, retrained PIMA had 0.0663 eV more early regret than composition-only expected improvement, and its adjusted terminal interval excluded a 0.05 eV gain over that baseline. The retraining effect versus frozen PIMA remained unresolved on Cr–Mn–O at both endpoints and on Ba–Cu–S at 40. Neither archive met the joint criterion for a structural optimization gain. The comparisons describe site selection within the two fixed measured archives.

- [Numbered report](experiments/0204-p5-adaptive-pima-measured-xrd.md)

Experiment 203 tested whether refitting both stages of PIMA after each paid measurement improves optimization. Across 32 matched starts on eight previously used Synthetic D libraries, retrained PIMA had higher mean regret than frozen PIMA at measurements 13–20 and at 40. The adjusted early interval excludes an improvement of two percentage points of the target range from retraining versus freezing. The terminal interval leaves that size of improvement possible. Correctly paired XRD did improve early regret over the retrained shuffled-XRD control. The registered improvement over composition-only expected improvement was unresolved at both endpoints. The results apply to these simulated libraries.

- [Numbered report](experiments/0203-p5-adaptive-pima-retraining.md)

E202 ran 240 confirmed-replay trajectories on the previously used AFLOW cohort. At evaluation 40, intact paid-volume interaction selection averaged 926.62 meV/atom regret, versus 872.43 for matched reward-only selection, 672.09 for ordinary composition EI, and 420.08 for the property-only forest. Paired structure added no demonstrated optimization benefit on this archive. The full report includes the paired intervals and reassignment activity.

- [Numbered report](experiments/0202-p5-aflow-paid-volume-interaction-selection.md)

E201 audited 192 logical Li64 paths with 190 unique executions and 144 archived references. At count 40, far minus near regret was +37.97 [+11.35, +71.45] meV/atom on 40 matched panels and three minus two swaps gave +6.12 [-20.63, +32.66] on 42 matched panels. Distance attribution did not pass and strength attribution did not pass. The six-panel interaction is descriptive. Inference covers initialization variation on the fixed calculated archive.

- [Numbered report](experiments/0201-p5-li64-matched-readability-exchanges.md)

E200 audited 192 new and 96 archived Li64 trajectories across 48 panels. At count 40, EI minus intact regret was +45.90 [+18.65, +75.11] meV/atom and fixed-quota medoids minus intact was +125.66 [+103.67, +143.07]. Practical incremental benefit passed. Strict exchange sensitivity did not pass and augmented exchange sensitivity passed. Fixed-quota retention was material loss and measured-quota retention was material loss. Early incremental benefit did not pass. Inference covers starting-panel variation on this fixed archive.

- [Numbered report](experiments/0200-p5-li64-readability-coverage.md)

E199 audited 144 new and 192 archived Li64 trajectories across 48 matched panels. At count 40, fully nominal minus intact regret was +78.16 [+46.02, +107.91] meV/atom and measured quota minus intact was +64.78 [+37.83, +92.50]. Incremental readability support was supported. Chemistry-constrained placement was insufficient activity with 32 adequate panels. Early incremental support was joint margin excluded. Inference covers variation in starting panels on this fixed archive.

- [Numbered report](experiments/0199-p5-li64-chemistry-controlled-readability.md)

E198 audited 288 new and 144 archived trajectories on 48 matched Li64 panels. At count 40, fixed-quota volume minus readability regret was +123.59 [+96.00, +146.66] meV/atom. Fixed-quota retention was material loss and placement was unresolved. Conditional volume retention was material loss. Early fixed-quota retention was within margin without practical support. Inference covers starting-panel variation on this fixed calculated archive.

- [Numbered report](experiments/0198-p5-li64-initial-volume-placement.md)

E197 audited 192 trajectories on 48 matched AFLOW panels. At count 40, mean intact regret was 720.69 meV/atom. Comparator-minus-intact gains with adjusted intervals were -48.60 [-168.39, +77.54] for ordinary EI, +50.10 [-68.24, +175.91] for residual placement and +8.16 [-126.93, +145.50] for exchanged placement. The terminal practical assessment was unresolved and placement attribution was unresolved. The early practical assessment was joint margin excluded and placement attribution was unresolved. Inference covers starting-panel variation on this fixed calculated archive.

- [Numbered report](experiments/0197-p5-aflow-initial-paired-volume-placement.md)

E196 audited 288 trajectories on 48 fresh matched Li64 panels. Initial-only minus continuous regret at count 40 was +1.14 [-4.12, +10.62] meV/atom with an adjusted 99.5% interval. The retention assessment was retained. The timing assessment was unresolved. Inference covers starting-panel variation on this fixed calculated archive.

- [Numbered report](experiments/0196-p5-li64-initial-readability-retention.md)

E195 audited 120 new paths and 120 E194 references on 24 matched Li64 panels. Initial-only minus continuous regret at count 40 was -2.88 [-45.00, +39.24] meV/atom with a simultaneous 95% interval. The initial-only retention assessment was unresolved. Severe misses occurred on 0 initial-only and 0 continuous panels. These results concern starting-panel variation on one fixed calculated archive.

- [Numbered report](experiments/0195-p5-li64-readability-timing.md)

E194 audited 120 fresh Li64 paths on 24 matched panels. Exchanged minus intact regret was +61.40 [+26.70, +96.10] meV/atom at count 40 and +1.05 [-33.65, +35.75] over counts 13–20, with simultaneous 95% intervals. The terminal benefit replicated. The early comparison had insufficient exchange activity for attribution. These findings concern initialization on the fixed calculated archive.

- [Numbered report](experiments/0194-p5-li64-fresh-availability-placement.md)

E193 audited all 168 Li64 paths across 24 matched starts. Exchanged-mask minus intact-mask regret was +47.77 [+12.58, +82.95] meV/atom at count 40 and +3.52 [-31.66, +38.71] early, with simultaneous 95% intervals. The placement benefit is supported at count 40 and unresolved under the registered positive-lower-bound rule early. Inference is limited to the calculated paired-relaxation archive.

- [Numbered report](experiments/0193-p5-li64-availability-placement.md)

E192 completed 192 audited Castelli paths. Gains over the matched property-only interaction were -1.43 [-12.76, +9.91] early and +2.75 [-8.58, +14.08] at 40 in meV/atom.

- [Numbered report](experiments/0192-p5-castelli-signed-lattice-interactions.md)

Experiment 191 consumed one authorized slot when Locust accepted job 193468. The scheduler reported a terminal execution failure. This experiment yielded no auditable performance comparison.

- [Numbered report](experiments/0191-p5-portable-displacement-omission-ei.md)

E190 ran on Locust. A separate reconstruction recovered 8 of eight disputed proposals and 4 of their weight vectors. The independent audit remained incomplete, so this submission consumed one slot with efficacy estimates withheld.

- [Numbered report](experiments/0190-p5-composition-matched-displacement-omission-ei.md)

On 48 starting sets, intact grouping gained -2.038 meV/atom over ordinary EI at count 40 (simultaneous interval -6.115 to 0.000). E189 did not meet the registered terminal support criterion and did not meet the early criterion. Reassignment was active on 7 early panels and 46 full-window panels. Inference covers starting-set variation on this calculated alloy archive. [Results](studies/p5-triplet-omission-ei/summary.json)

- [Numbered report](experiments/0189-p5-triplet-omission-ei.md)

E188 completed 192 trajectories in one submission. At count 40 the intact arm averaged 2.718 meV/atom regret and ordinary EI averaged 0.443. Window 13-20 did not meet the structural-support criteria, with reassignment active on 6/48 panels. Weak reassignment leaves pairing attribution unresolved. Window 40 did not meet the structural-support criteria, with reassignment active on 45/48 panels.

- [Numbered report](experiments/0188-p5-displacement-residual-transfer.md)

E187 completed 336 trajectories and 13,440 counted evaluations. At count 40, the paired gain over widened nominal ranking was 1.947 meV/atom (adjusted interval -10.137 to 11.760). At count 40, widened reassignment qualified on 48/48 panels. The practical structural attribution criteria did not pass. At counts 13–20, widened reassignment qualified on 43/48 panels. The practical structural attribution criteria did not pass.

- [Numbered report](experiments/0187-p5-displacement-ranking-shortlist-width.md)

At the primary endpoint of 40 evaluations, the intact ranker did not meet the structural attribution criteria. Mean gain against archived EI was -2.45 meV/atom. Reassignment qualified at least five times in 47/48 panels (36 required). Over evaluations 13–20, the intact ranker did not meet the structural attribution criteria. Mean gain against archived EI was 0.80 meV/atom. Reassignment qualified at least five times in 23/48 panels (36 required). Inference covers starting-set variation on this fixed calculated alloy archive.

- [Numbered report](experiments/0186-p5-displacement-selected-pairwise-ranking.md)

The early matched-minus-intact gain was -0.94 meV/atom with an adjusted interval of -3.60 to 0.03. At the early endpoint the adjusted interval against matched was -3.60 to 0.03 meV/atom, below the 20 meV/atom margin. The registered joint endpoint support criterion remained unmet. The terminal matched-minus-intact gain was -0.65 meV/atom with an adjusted interval of -2.59 to 0.00. At the terminal endpoint the adjusted interval against matched was -2.59 to 0.00 meV/atom, below the 20 meV/atom margin. The registered joint endpoint support criterion remained unmet. 18 of 48 panels met the reassignment criterion, against the required 36. Reassignment activity was insufficient to resolve attribution to the correct pairing. Inference covers starting sets on this fixed calculated alloy archive.

- [Numbered report](experiments/0185-p5-displacement-local-expert-selection-replay.md)

**Experiment 184 recorded a launch failure.** Locust job 193435 stopped before opening the evaluator. The batch supplied a `.part` filename and the worker required a `.json` suffix. The job consumed one authorized slot and produced no observations or performance comparison.

- [Numbered report](experiments/0184-p5-displacement-local-expert-selection.md)

**Experiment 183 completed.** On 24 fresh starts, site-resolved displacement gained **-11.99 [-33.56, 8.02] meV/atom** over the repaired property-only policy at evaluations 13–20 and **3.55 [0.00, 14.21]** at evaluation 40. The intervals adjust for all six registered contrasts.

- [Numbered report](experiments/0183-p5-solver-repair-fresh-panels.md)

**Experiment 182 completed.** Site-resolved relaxation gained 8.36 [-12.64, 28.38] meV/atom over its matched property control at evaluations 13–20 and -2.34 [-15.77, 10.62] at 40. The nominal optimizer used ordinary-EI fallback on 31 of 672 adaptive decisions.

- [Numbered report](experiments/0182-p5-site-relaxation.md)

**Experiment 181 completed.** Acquired element-pair relaxation gained 3.54 [−10.40, 17.19] meV/atom over a same-capacity composition-only policy at evaluations 13–20 and 2.04 [0.00, 8.15] at 40. Active within-recipe rotation changed many choices, and the gains fell short of the 20 meV/atom practical target on the 975-composition archive.

- [Numbered report](experiments/0181-p5-element-pair-relaxation.md)

**Experiment 180 completed.** Knowing every candidate’s exact achieved composition improved early regret by 0.004 of the target range over exact paid composition alone. The adjusted upper bound of 0.044 was below the 0.05 practical margin on this optimizer and Synthetic D map. [Experiment 180](experiments/0180-p5-full-map-composition-diagnostic.md)

**Experiment 179 completed.** Under controlled Synthetic D composition swaps, XRD correction reduced early regret by 0.014 of the target range versus the matched property-only optimizer. The adjusted interval included zero, and the experiment did not meet the 0.05 practical-gain criterion. [Experiment 179](experiments/0179-p5-synthetic-xrd-composition-correction.md)

**Experiment 178 completed the ten-report program. The reproducible manuscript evidence package separates gains from changing the optimizer, hindsight structural opportunity, and the held-out paid-pilot results.**

- [Numbered report](experiments/0178-p5-benchmark-manuscript-evidence.md)

**Experiment 177 completed. Twelve comparisons passed structural reassignment activity, and none established a practical gain versus either matched property-only or reassigned structure.**

- [Numbered report](experiments/0177-p5-archived-pairing-control-activity.md)

**Experiment 176 completed. Excluding AFLOW reduced the descriptive assay-40 gain over ordinary EI from 33.92 to 0.71 meV/atom across the remaining archived cases.**

- [Numbered report](experiments/0176-p5-archived-source-lineage-sensitivity.md)

**Experiment 175 completed. All early cases had enough baseline headroom for a practical gain, and archived continuations still fell below the threshold in 38 of 42.**

- [Numbered report](experiments/0175-p5-archived-headroom-and-continuation.md)

**Experiment 174 completed. Late AFLOW gains over ordinary EI often grew without a corresponding gain over the matched property-only policy.**

- [Numbered report](experiments/0174-p5-archived-regret-timing.md)

**Experiment 173 completed. A frozen structural pilot did not establish lower campaign regret than its matched property-input pilot on disjoint AFLOW starting memberships.**

- [Numbered report](experiments/0173-p5-paid-pilot-held-out-starts.md)

**Experiment 172 completed. A rounded-up 10% cap retained all four early and eleven terminal practical hindsight opportunities on AFLOW.**

- [Numbered report](experiments/0172-p5-switch-opportunity-activation-quota.md)

**Experiment 171 completed. Relaxing companion-window protection added no 20 meV/atom hindsight opportunities. Every terminal case at a 10 meV/atom target still came from AFLOW.**

- [Numbered report](experiments/0171-p5-switch-opportunity-margin-sensitivity.md)

**Experiment 170 completed. Single-control removal restored three threshold-reaching hindsight opportunities, all on AFLOW.**

- [Numbered report](experiments/0170-p5-switch-opportunity-control-constraints.md)

**Experiment 169 completed. Eight of eleven terminal AFLOW hindsight opportunities survived every single-start deletion after reoptimization.**

- [Numbered report](experiments/0169-p5-switch-opportunity-influence.md)

**Experiment 168 completed. Hindsight switching against four controls had practical early and terminal opportunities only in the AFLOW archive family. The archived benchmark program is complete.**

- [Numbered report](experiments/0168-p5-archived-pilot-switch-ceiling.md)

**Experiment 167 completed. The archive audit found three practical terminal gains against standard EI and zero against the matched property-only optimizer. All three gains against standard EI reused the full AFLOW recipe archive.**

- [Numbered report](experiments/0167-p5-archived-structure-attribution.md)

**Experiment 166 completed the ten-experiment run. Adaptation from completed assay blocks did not establish a practical structural regret gain.**

- [Numbered report](experiments/0166-p5-paid-block-exploration-allocation.md)

**Experiment 165 completed. Repeat avoidance left the fresh-start AFLOW gain unresolved and increased regret in the d-block and main-group chemistry stratum.**

- [Numbered report](experiments/0165-p5-repeat-avoidance-fresh-transfer.md)

**Experiment 164 completed. A fresh-start AFLOW forest comparison left the incremental structural gain unresolved.**

- [Numbered report](experiments/0164-p5-forest-fresh-start-transfer.md)

**Experiment 163 completed. The structure-compatibility bonus did not establish a practical benefit for composition interpolation.**

- [Numbered report](experiments/0163-p5-structure-compatible-interpolation.md)

**Experiment 162 completed. The forest lowered AFLOW terminal regret against standard EI, with incremental structural value unresolved. It performed worse than recipe EI on FCC alloys.**

- [Numbered report](experiments/0162-p5-structure-supervised-forest.md)

**Experiment 161 completed. Structural weighting of paid property contrasts changed selections without establishing practical regret gains.**

- [Numbered report](experiments/0161-p5-structure-weighted-property-contrasts.md)

**Experiment 160 completed. Paid structural calibration of exploration uncertainty did not establish a practical regret gain.**

- [Numbered report](experiments/0160-p5-structural-confidence-calibration.md)

**Experiment 159 completed. Structural repeat avoidance improved AFLOW regret against standard EI, with incremental structural benefit unresolved.**

- [Numbered report](experiments/0159-p5-structural-repeat-avoidance.md)

**Experiment 158 completed. Using lattice gradients to favor geometrically stable composition directions did not improve regret.**

- [Numbered report](experiments/0158-p5-structure-tangent-steps.md)

**Experiment 157 completed. Using paid structure to alternate local search anchors did not establish a practical regret gain.**

- [Numbered report](experiments/0157-p5-paid-anchor-portfolio.md)

**Experiment 156 completed the ten-experiment run. Known synthetic topology–reward coupling did not produce consistent regret gains for the joint GP.**

- [Numbered report](experiments/0156-p5-synthetic-topology-coupling.md)

**Experiment 155 completed. The joint topology GP did not meet the improvement criterion on any of three calculated archives.**

- [Numbered report](experiments/0155-p5-joint-topology-gp.md)

**Experiment 154 completed. The geometry supplement did not improve campaign regret in either AFLOW chemistry group.**

- [Numbered report](experiments/0154-p5-aflow-chemistry-strata.md)

**Experiment 153 completed the geometry supplement to the property chemistry metric.** AFLOW terminal gain versus composition EI was 160.30 [36.40, 334.80] meV/atom. The geometry supplement showed no AFLOW gain over the same metric learned from property alone.

- [Numbered report](experiments/0153-p5-geometry-supplemented-metric.md)

**Experiment 152 completed the joint phase-and-reward Thompson sampling comparison.** AFLOW and Li64 had positive terminal estimates against composition EI, but matched recipe-only sampling explained the AFLOW point gain and nearly matched Li64. No registered practical gain was established.

- [Numbered report](experiments/0152-p5-joint-phase-thompson.md)

**Experiment 151 completed the geometry-informed chemistry metric test.** On AFLOW the terminal point gain over composition EI was 82.70 meV/atom, with an interval spanning zero and a larger point gain for the property-only metric. Li64 had a smaller favorable early comparison against property-only. No roster passed the registered criterion.

- [Numbered report](experiments/0151-p5-geometry-chemistry-metric.md)

**Experiment 150 completed the online phase-trust test.** Feedback produced no registered practical gain. Terminal regret was exactly equal to the fixed-weight control on every AFLOW and Li27 start.

- [Numbered report](experiments/0150-p5-online-phase-trust.md)

**Experiment 149 completed the paid volume-gradient kernel test.** AFLOW had a +25.88 meV/atom terminal point gain over recipe EI, with an adjusted interval from −34.12 to 101.51. Reassigned contrasts and the activity check left structure-specific attribution unresolved, and no roster met the registered criterion.

- [Numbered report](experiments/0149-p5-volume-gradient-kernel.md)

**Experiment 148 completed the bounded structural-information acquisition test.** Terminal estimates versus composition EI were +10.72 meV/atom on Li64, −3.24 on Li27, and +13.12 on AFLOW. The prespecified practical criterion was unmet on all rosters, and mean early regret was higher on every roster.

- [Numbered report](experiments/0148-p5-structural-information.md)

**Experiment 147 completed the shared phase GP test on three archived rosters.** The measured-label approach missed the practical gain threshold on every roster. On AFLOW, an active phase-label reassignment achieved lower terminal regret than the measured labels.

- [Numbered report](experiments/0147-p5-shared-phase-mixture.md)

**Experiment 146 completed the external pilot-selector test on AFLOW and the frozen rule failed its registered criteria.** Every pilot had 12 readable observations. Both cutoffs therefore selected phase on all 48 starts. The resulting policy increased early regret by 24.19 [3.65, 53.07] meV/atom over composition EI. At assay 40, phase averaged 731.86 meV/atom regret and composition EI averaged 690.97. A hindsight selector could have gained 69.59 meV/atom over composition EI on those same terminal paths.

- [Numbered report](experiments/0146-p5-aflow-pilot-selector.md)

**Experiment 145 completed the two-cohort upper-bound ablation and closed the ten-experiment budget.** On the favorable E142 cohort, retaining the bound improved terminal regret by 11.58 [0.99, 25.74] meV/atom with availability-matched nominal labels. The original gain mostly survived without the bound when phase labels were measured. The larger E144 cohort gave smaller early effects for both label sources, with adjusted intervals spanning zero and upper limits below the 20 meV/atom practical scale.

- [Numbered report](experiments/0145-p5-phase-censor-mechanism.md)

**Experiment 144 completed the early-window transfer test on 968 paired alloy compositions.** Intact phase and geometry-availability coding gained 0.18 and 0.31 meV/atom over composition EI, respectively. Their adjusted upper bounds were 8.28 and 8.43, below the registered practical gain of 20. The terminal endpoint lacked headroom in the development runs. No paid history had enough recognized labels to make the exact-phase reassignment adequate.

- [Numbered report](experiments/0144-p5-alloy-phase-replication.md)

**Experiment 143 completed its independently reviewed qualification on 126 dichalcogenide recipes.** Both composition baselines averaged 5.06 meV/atom confirmed regret across assays 13–20 and reached the exact optimum by assay 40 in all 24 starting panels. The predeclared 20 meV/atom minimum headroom condition did not pass, so this archive did not test the reserved structural policies.

- [Numbered report](experiments/0143-p5-tmd-phase-replication.md)

**Experiment 142 completed its reviewed Locust replay, exactly reproducing all 96 Experiment 141 paths.** Mean confirmed regret at assay 40 was 47.04 meV/atom for composition EI, 1.43 for measured phase labels, 4.00 for availability-matched nominal labels and 6.86 for stronger reassignment. All availability-aware variants removed the large terminal misses seen with composition EI. The measured-label advantage against either new control remains unresolved, and stronger reassignment was adequately active in 11 of 24 starts.

- [Numbered report](experiments/0142-p5-phase-attribution.md)

**Experiment 141 completed both reviewed Locust stages on 281 paired archived alloy compositions.** The intact two-surface policy averaged 1.43 meV/atom final regret, versus 47.04 for composition EI, 60.69 for nominal two-surface EI and 4.16 for reassigned phase labels. Its adjusted terminal gain over composition EI was 45.61 [10.64, 87.27]. The gain over the reassigned-label control was 2.72 [−0.03, 8.19], and pairing passed on only six of 24 starts. The terminal performance motivates a matched test of geometry eligibility and phase identity.

- [Numbered report](experiments/0141-p5-censored-phase-ei.md)

**Experiment 140 completed on Locust with 975 calculated ternary alloy recipes.** Measured-displacement leverage averaged 70.57 meV/atom regret over assays 13–20 versus 71.91 for global composition EI, a gain of 1.35 [−6.13, 7.16]. Both policies and the matched nominal-disorder policy reached the archive optimum on every reserved start by assay 40. The displacement reassignment passed on 15 of 24 starts. The analysis excludes a practical early gain for the tested leverage rule and leaves pairing-specific attribution limited.

- [Numbered report](experiments/0140-p5-sqs-observation-leverage.md)

**Experiment 139 completed both reviewed Locust stages on 1,378 calculated cubic oxynitride recipes.** The measured-lattice correction changed 423 of 672 choices relative to nominal mismatch, and the pairing control passed on 22 of 24 starts. Mean verified regret at assay 40 was 38.50 meV/atom with measured lattice, 32.17 with nominal mismatch and 26.50 with global composition EI. The adjusted measured-vs-composition gain was −12.00 meV/atom [−23.50, −1.83]. The direct cubic mismatch correction did not establish practical benefit despite headroom and an active structural control.

- [Numbered report](experiments/0139-p5-oxynitride-strain-observation.md)

**Experiment 138 completed both reviewed Locust stages on 1,298 calculated layered carbides.** The donor weighting applied to every top-eight composition-EI candidate, and the pairing control passed on 22 of 24 starts. Intact bond weighting averaged 71.97 meV/atom regret across assays 13–20, versus 68.25 for property-only transfer and 67.16 for reassigned bond weights. The adjusted intact gain versus property transfer was −3.71 meV/atom [−13.97, 0.00]. At assay 40 the same three policies averaged 14.42, 15.16 and 13.68 meV/atom. Broader reach and an active control did not establish a practical gain from the acquired bond weights.

- [Numbered report](experiments/0138-p5-max-donor-transfer.md)

**Experiment 137 completed both reviewed Locust stages on 1,298 calculated layered carbide recipes.** Intact structure averaged 90.84 meV/atom regret over assays 13–20 and 18.11 at assay 40, compared with 90.53 and 17.37 for the matched property-only direction. Only five of 24 starts met the structural pairing criterion. The directional intervention reached 0.67 of the eight highest composition-EI candidates per decision on average, and intact structure changed just 19 of 672 same-history decisions versus the matched property policy. The measured Al bond did not establish a practical gain. Broader transfer without a paid target-family Al reference is an open test.

- [Numbered report](experiments/0137-p5-max-a-direction.md)

**Experiment 136 completed two reviewed Locust stages on 3,526 mixed-cation Se(IV) oxides.** The baselines qualified both regret windows, and topology changed 198 of 336 same-history decisions versus matched composition-only selection. The pairing control passed on all 24 starts. At assay 40 the intact topology policy averaged 104.10 meV/atom confirmed regret versus 84.90 for the matched composition-only local policy. The adjusted paired gain was −19.19 meV/atom [−41.36, −1.35]. The larger cohort and active control resolve the prior test limitations for this allocator, with no practical benefit on the registered endpoints. The next design can change the mechanism and use an independent calculated archive.

- [Numbered report](experiments/0136-p5-mixed-se-topology-local.md)

**Experiment 135 completed Se⁴⁺ topology qualification and a separately reviewed descriptive replay.** The composition baselines left 2.15 and 2.63 meV/atom of early regret, below the registered 20 meV/atom practical margin. The original confirmatory gate stayed closed. On the unchanged 24 reserved starts the topology allocator activated in 229 of 336 local decisions and changed 142 versus matched recipe-only selection on identical histories. Early regret was 3.615 meV/atom with topology, 3.374 with global composition, 4.799 with local composition, and 3.637 with rotated topology. Paid-state coverage enabled the policy to act. The weak attribution control and small regret differences leave a practical topology-specific benefit unresolved.

- [Numbered report](experiments/0135-p5-se-topology-local.md)

**Experiment 134 completed the structure-guided local-search replay on 255 Sr-based oxides.** There were 254 retained networks and one lost network. The policy required two paid nonincumbent examples per class, so it fell back to composition on all 336 local slots. Intact, rotated and recipe-local trajectories were identical, with 25.57 meV/atom of early regret and 6.91 at assay 40. Both nonstructural baselines had qualified on early adaptive regret. This establishes a state-coverage limit for this policy on this cohort. The value of the allocator when it can use both states remains open.

- [Numbered report](experiments/0134-p5-phase-local-allocation.md)

**Experiment 133 completed the reserved adaptive Yang replay.** With 24 matched starts and 40 assays, acquired cell-shape regions improved mean confirmed regret over assays 13–20 by 0.00779 SLME points versus radius-aware composition and 0.04518 versus the matched property-region policy. Both adjusted upper bounds were below the 2-point practical gain despite more than 4.5 points of baseline early regret. All 96 trajectories reached the archive optimum by assay 40. The active rotation changed 130 of 672 same-history choices. This closes the tested Yang scalar cell-shape branch and leaves the case for identifiable phase regions open.

- [Numbered report](experiments/0133-p5-yang-adaptive-regions.md)

**Experiment 132 completed a CAMEO-inspired held-out region screen on Yang.** After 12 counted observations, predicted cell-shape regions improved average precision by 0.00313 over radius-aware composition and 0.00287 over an equally flexible property-region model. The adjusted upper bounds were below the registered 0.05 gain. All four policies had 70.31% precision in their eight-recipe shortlists. The shape pairing control was active on 23 of 24 starts, but the learned deformation map had higher Brier error than a constant probability forecast on hidden labels. The 40-assay campaign did not advance. The result applies to predicted cell-shape regions in the reused calculated bank and leaves the benefit of identifiable phase regions open.

- [Numbered report](experiments/0132-p5-predicted-structure-regions.md)

**Experiment 131 completed the Yang lattice-prior replay and a separate public precomputed Homm mechanism check.** Over assays 13–20, the combination gained 0.076 SLME percentage points over composition alone (simultaneous 95% interval −0.043 to +0.323), below the 2-point target despite 3.747 points of composition-only regret. Every policy found the archive optimum by assay 40. The pairing rotation changed 505 of 672 same-history choices. In 325 matched Homm recipe pairs, the radius prior improved cell-length forecasts, while lattice deviations showed near-zero association with same-recipe energy differences. P5 has evidence that the prior improves lattice prediction and that acquired lattice shifts selections in this replay. A practical campaign gain and a transferable condition for experimental XRD remain open.

- [Numbered report](experiments/0131-p5-yang-lattice-prior.md)

**Experiment 130 completed the Homm archive qualification screen.** Composition-only expected improvement reached the best archived recipe by assay 14 on all 24 starts. Confirmed simple regret averaged 0.0058 meV per atom over assays 13–20 and zero at assay 40. Both values fell below the registered 1 meV per atom threshold for running the paired physics-prior and acquired-lattice comparison. Homm had exact composition, lattice and property linkage. The result leaves the method’s efficacy unmeasured.

- [Numbered report](experiments/0130-p5-homm-physics-prior.md)

Experiment 129 qualified published PBE cell summaries and a recipe-derived ionic-size prior on 76 pure-Cs halide perovskites. With 12 counted lattice observations, the prior-residual GP achieved 0.0669 Å held-out lattice MAE versus 0.1211 Å for the recipe GP. The composition-EI baseline left 3.6603 percentage points of mean SLME regret over measurements 13–20 and zero at 40, when it reached the archive optimum in all 24 replays. The full four-policy XRD benefit remains unevaluated. The Yang geometry source lacks a verified per-recipe native diffraction or raw-coordinate join. An alternate Homm fixed-Pnma archive supplies coordinate–energy joins for 71 ternary ratios and awaits a headroom check. The qualification ran locally after Locust reset both SSH connections.

- [Numbered report](experiments/0129-p5-physics-prior-qualification.md)

Experiment 128 tested whether actual XRD improves identification of high-property neighbors beyond matched composition distance and direction. Across covered wafers, the hit rate moved from 42.5% to 40.9% in Cr–Mn–O and from 42.7% to 49.7% in Ba–Cu–S. Ba gained 6.9 percentage points versus recipe distance and 6.5 points versus spatially reassigned spectra. Its recipe gain fell below the registered 10-point threshold. The evaluator had access to both neighbors' archived spectra. No optimizer replay ran. CAMEO provides related prior work on phase-map-guided search.

- [Numbered report](experiments/0128-p5-xrd-local-search-screen.md)

Experiment 127 compared paid-XRD covariance attenuation with matched recipe, zero-mean and rotated-spectrum models under both expected improvement and correlated Thompson sampling. Across 640 replays, no measured archive passed the registered improvement criterion and no adjusted contrast established an acquisition interaction. At measurement 40, XRD with EI reduced Cr–Mn–O mean regret from 0.0722 to 0.0549 eV. XRD with Thompson sampling reduced Ba–Cu–S regret from 0.0950 to 0.0677 eV versus its matched Thompson baseline, while recipe EI averaged 0.0483 eV. All measured rotation controls passed. Synthetic D reached its optimum on all 32 intact-XRD Thompson trajectories, with uncertainty versus the rotated and zero-mean controls.

- [Numbered report](experiments/0127-p5-soft-xrd-covariance.md)

Experiment 126 completed 480 offline campaigns testing whether a paid-only XRD classifier for high-property recipes improves acquisition while retaining the contextual composition GP. No measured endpoint met the registered criterion. At 40, gated XRD and contextual composition had 0.064 and 0.072 eV mean regret on Cr–Mn–O and identical 0.048 eV regret on Ba–Cu–S. The matched recipe-only tilt reached 0.057 eV on Cr–Mn–O. Both measured pairing controls passed, and rotation changed under 4% of same-history selections. Synthetic D's structural gate activated at 8/896 decisions. This experiment tests the bounded upper-tail tilt on reused archives.

- [Numbered report](experiments/0126-p5-xrd-upper-tail-ei.md)

Experiment 125 completed 480 matched-policy campaign trajectories on two measured composition libraries and eight archived Synthetic D libraries. It froze a two-dimensional, property-free PIMA-style encoder after 12 starting composition–XRD pairs, then ran a property GP on only the latent coordinates through 40 counted assays. Neither measured library met the registered improvement criterion. Cr–Mn–O averaged 0.105 eV terminal regret with PIMA, 0.144 eV with plain composition, and 0.072 eV with wafer-context composition. Ba–Cu–S averaged 0.121, 0.092, and 0.048 eV, respectively. Synthetic D benefited from correctly paired spectra compared with rotated pairing, and PCA had the lowest mean regret there. The evidence covers finite-bank search with the frozen encoder and the registered acquisition policy.

- [Numbered report](experiments/0125-p5-frozen-property-free-pima.md)

Experiment 124 completed 488 held-out fits comparing an overlapping shared/private XRD latent with an equally sized both-shared model and matched recipe-only and paired-spectrum controls. At 24 counted samples, Cr–Mn–O held-out property contrast MAE was 0.299620 eV with recipe alone and 0.299621 eV with the shared/private latent. The paid-spectrum perturbation changed predicted contrasts by only 0.000015 eV on average. None of the registered primary transfer checks passed, so the conditional full campaign was not run. On the high-nuisance archived synthetic slice the split improved reconstruction without improving hidden-scan property contrast error.

- [Numbered report](experiments/0124-p5-shared-private-xrd-latent.md)

Experiment 123 tested acquired XRD as a near-tied expected-improvement reranker while keeping the property GP composition-only. It completed 448 trajectories across two fixed-temperature measured archives and two marker conditions from the same 32 synthetic worlds. Geometry-only reranking gave lower observed mean regret than intact XRD in both measured pools over counts 13–20 and at 40. The simultaneous upper bounds against geometry were below the registered 0.05 eV margin at both measured endpoints, and both measured pairing controls passed. No case met the registered practical benefit criterion.

- [Numbered report](experiments/0123-p5-xrd-acquisition-reranking.md)

Experiment 122 tested the HCP to HCP+BCT boundary on 404 measured W–Re–Os compositions. Reducing cross-phase covariance lowered held-out hardness-contrast MAE from 319.27 to 177.52 HV with shared fitted means and residual scales. The full-map replay completed 48 trajectories. The true phase map increased mean early regret by 16.46 HV versus the flexible property-only GP, with a simultaneous 95% interval of [6.06, 28.69] HV for that increase. Every policy reached the archive maximum by measurement 20 on all 12 starts. The rotated control passed its perturbation checks. The registered result closes this boundary-weighting branch on W–Re–Os.

- [Numbered report](experiments/0122-p5-wreos-known-phase-boundary.md)

Experiment 121 ran 544 trajectories on three reused measured pools and two structural conditions from the same 32 archived synthetic worlds. It compared XRD-guided composition boundaries with the identical boundary GP using property alone. Across the measured pools, the upper bounds on direct gains fell below the practical margins both early and at 40. Property-only boundaries improved mean regret over a stationary GP in Ba–Cu–S A and Nb–Mo–Ta–W. Local swaps passed on 1, 0 and 1 of 24 measured starts, leaving pairing attribution unresolved. The archived synthetic stress test remained inconclusive, and its generator had no true break of the modeled form.

- [Numbered report](experiments/0121-p5-xrd-guided-boundary-replay.md)

Experiment 120 completed 96 trajectories across 24 matched starts on the independent 342-site Nb–Mo–Ta–W hardness archive. Acquired (110) line width improved early regret by 0.0015 GPa and final regret by 0.0083 GPa versus composition alone. The simultaneous terminal interval [0.0000, 0.0250] GPa excluded the registered practical gain of 0.05 GPa for this wafer and policy. Eight starts met the local-swap adequacy rule, leaving pairing attribution unresolved. In six composition holdouts, the model could forecast line width, while including the site's own measured width left pooled hardness prediction error essentially unchanged.

- [Numbered report](experiments/0120-p5-nbmotaw-width-replay.md)

Experiment 119 tested the named Li₃YCl₆ secondary phase on 28 measured GPSS lots at 400 °C across 10 archived batch groups. The held-batch mean conductivity error was 0.21372 log₁₀(S/cm) for composition alone, 0.23079 with the specimen's own phase fraction and 0.21446 with a phase forecast. In matched synthetic series and parallel mixing cases, the parallel case produced a mean gain of 0.31062 log₁₀(S/cm) with the own phase fraction, and the gain disappeared when it was forecast from chemistry. The measured archive failed the predictive check for this descriptor. The study closed at the mechanism diagnostic.

- [Numbered report](experiments/0119-p5-gpss-li3ycl6-mechanism.md)

Experiment 118 replayed archived diffraction in two JARVIS nominal ABO₃ chemistry strata, with 173 distinct formulas and 96 matched search trajectories. Correctly paired peaks changed mean regret over observations 13–20 by −0.000528 eV/atom versus composition only [−0.004957, +0.003901]. Every policy reached the archive minimum by observation 40 on all 24 starts. Formation-energy contrast error increased with the tested structural representation both when held-out peaks were supplied and when they were hidden. The replay yielded no evidence of an archive-search advantage or a transferable early dataset rule.

- [Numbered report](experiments/0118-p5-jarvis-formation-energy-xrd.md)

Experiment 117 used 64 matched synthetic families on the W–Re–Os composition grid with GPSS-calibrated diffraction scales. Strong property relevance and cross-recipe structural transfer produced an early gain of +0.02788 target SD with a simultaneous interval spanning zero, and a terminal gain of −0.03221 [−0.09575, +0.02019] versus composition alone. The registered practical terminal gain of 0.05 target SD was excluded for this design. The frozen 12-sample rule also failed to improve held-out synthetic campaigns. A usable condition for measured campaigns remains unestablished.

- [Experiment 117 report and evidence](experiments/0117-p5-synthetic-structure-conditions.md)

Experiment 116 replayed 496 fixed-process W–Re–Os compositions with published XRD phase labels and Vickers hardness. Intact phase-assisted BO lowered mean terminal regret from 14.83 to 11.67 HV with a simultaneous interval on improvement of [−0.50, +9.67] HV. It had higher mean regret over observations 13–20 (142.04 versus 82.49 HV). Local swaps passed the phase-change convention on 2 of 12 starts. A phase-specific benefit and a dataset selection rule remain unestablished.

- [Experiment 116 report and evidence](experiments/0116-p5-wreos-phase-label.md)

Experiment 115 compared composition-only Bayesian optimization with whole-pattern XRD at a fixed 400 °C firing setpoint on 167 GPSS compositions. Intact XRD reduced mean regret over observations 13–20 from 0.16504 to 0.12922 log₁₀(S/cm). The simultaneous interval on direct improvement was [−0.01139, +0.08924], below the registered 0.10 practical benchmark at its upper end. Every arm found the archive optimum on all 12 starts by observation 40. The reused archive and sparse validated phase annotations leave the dataset condition open.

- [Experiment 115 report and evidence](experiments/0115-p5-gpss-400c-whole-pattern.md)

Experiment 114 completed 84 measured development trajectories on the 352-recipe GPSS archive. Each policy counted 12 shared initial observations within a 40-observation budget. Intact joint PIMA had mean final regret 0.11765 log10(S/cm), versus 0.12480 for recipe-only and 0.07892 for simple phase. Its final regret tied both mapped-spectrum controls on every start. The public TEXplorer SnSe record count was below the registered start size. Independent measured validation and the repeat-based condition remain open.

- [Experiment 114 report and evidence](experiments/0114-p5-phase-informed-pima-campaign.md)

Experiment 113 tested a fixed acquired-XRD optimizer in two previously unused measured hydrogen evolution archives and four historical optical-gap pools. Neither new archive showed a clear benefit over inputs-only Bayesian optimization and matched spectrum controls. The early cross-deposition rank diagnostic was zero on all 12 Au–Ir–Rh starts and unavailable on the single-deposition Ir–Pd–Pt–Rh–Ru archive. The study did not validate a dataset-selection rule.

- [Experiment 113 report and evidence](experiments/0113-p5-measured-uncertain-coupling.md)

## Earlier results

Experiment 112 compared PCA1 and PCA1+PC2 on the two fixed Cr–Mn–O pools and 16 matched synthetic worlds. Across measurements 7–20, intact PC2 gained -0.0010 [-0.0091, +0.0079] eV on measured data. The measured pairing-specific criterion was unmet. In the synthetic second-direction regime, learned PC2 gained -0.006 [-0.020, +0.006] target SD, and the known-score model gained +0.006 [-0.012, +0.025] target SD. The synthetic result did not meet the full registered criterion.

- [Experiment 112 report and evidence](experiments/0112-p5-pca-component-dimension-corrected-replay.md)
- [Current conclusions and scope](reports/current-state-e112.md)
- [Experiment 111 cancellation record](experiments/0111-p5-pca-component-dimension-replay.md)
- [Experiment 110 report and evidence](experiments/0110-p5-htem-xrd-timing-replication.md)
- [Experiment 109 report and evidence](experiments/0109-p5-crmno-early-xrd-replay.md)
- [Experiment 108 report and evidence](experiments/0108-p5-gpss-long-horizon-xrd-replay.md)
- [Experiment 107 report and evidence](experiments/0107-p5-six-ten-fifteen-paired-starts.md)
- [Experiment 106 report and evidence](experiments/0106-p5-six-pair-xrd-coverage-blind-spot.md)
- [Experiment 105 report and evidence](experiments/0105-p5-cross-material-xrd-gate-calibration.md)
- [Experiment 104 report and evidence](experiments/0104-p5-six-scan-residual-xrd-choice.md)
- [Experiment 103 report and evidence](experiments/0103-p5-residual-xrd-heldout-transfer.md)
- [Experiment 102 report and evidence](experiments/0102-p5-composition-residual-xrd.md)
- [Experiment 101 report and evidence](experiments/0101-p5-six-vs-ten-pair-xrd-use.md)
- [Experiment 100 report and evidence](experiments/0100-p5-crmno-six-pair-xrd-use.md)
- [Experiment 99 report and evidence](experiments/0099-p5-measured-six-pair-xrd-use.md)
- [Experiment 98 report and evidence](experiments/0098-p5-znsnn-unused-peak-representation.md)
- [Experiment 97 report and evidence](experiments/0097-p5-cosnta-acquired-peak-representation.md)
- [Experiment 96 report and evidence](experiments/0096-p5-structural-signal-coverage.md)
- [Experiment 95 report and evidence](experiments/0095-p5-cosnta-unused-deposition-holdout.md)
- [Experiment 94 report and evidence](experiments/0094-p5-six-pair-prospective-scope.md)
- [Experiment 93 report and evidence](experiments/0093-p5-fixed-capacity-context-grouping.md)
- [Experiment 92 report and evidence](experiments/0092-p5-conizno-grouped-transfer.md)
- [Experiment 91 report and evidence](experiments/0091-p5-cosnta-measured-partial-pooling.md)
- [Experiment 90 report and evidence](experiments/0090-p5-partial-pooling-sign-variation.md)
- [Experiment 89 report and evidence](experiments/0089-p5-cosnta-context-transfer.md)
- [Experiment 88 report and evidence](experiments/0088-p5-znsnn-grouped-context-transfer.md)
- [Experiment 87 report and evidence](experiments/0087-p5-cuzno-context-coupling.md)
- [Experiment 86 report and evidence](experiments/0086-p5-cross-context-stationarity.md)
- [Experiment 85 report and evidence](experiments/0085-p5-bacus-peak-visibility.md)
- [Experiment 84 report and evidence](experiments/0084-p5-bacus-seven-context-search.md)
- [Experiment 83 report and evidence](experiments/0083-p5-bacus-cross-process-search.md)
- [Experiment 82 report and evidence](experiments/0082-p5-conditional-coupling-strength.md)
- [Experiment 81 report and evidence](experiments/0081-p5-batch-transfer-opportunity.md)
- [Experiment 80 report and evidence](experiments/0080-p5-coupling-learnability.md)
- [Experiment 79 report and figure](experiments/0079-p5-znsnn-cohort-replication.md)
- [Experiment 78 report and figure](experiments/0078-p5-htem-10793-pairing.md)
- [Experiment 77 report and figure](experiments/0077-p5-pairing-replication.md)
- [Experiment 76 report and figure](experiments/0076-p5-smfev-xrd.md)
- [Experiment 75 report and figure](experiments/0075-p5-structure-opportunity.md)
- [Experiment 74 report and figure](experiments/0074-p5-xrd-dataset-conditions.md)
- [Experiment 73 report and figure](experiments/0073-p5-kit-xrd-representation.md)
- [Experiment 72 report and figure](experiments/0072-p5-fresh-wafer.md)
- [Experiment 71: Acquired XRD on two HTEM wafers](experiments/0071-p5-htem-xrd-bridge.md)
- [Experiment 70: Acquired XRD and FeCoNi coercivity](experiments/0070-p5-feconi-acquired-xrd.md)
- [Experiment 69: Regional covariance patterns](experiments/0069-p5-regional-pattern-transfer.md)
- [Experiment 68: Structural information strength](experiments/0068-p5-information-strength.md)
- [Experiment 67: Six paired measurements as a diagnostic](experiments/0067-p5-six-pair-diagnostic.md)
- [Experiment 66: Shared-pattern learning](experiments/0066-p5-shared-pattern-learning.md)
- [Experiment 65: Candidate-selection repair study](experiments/0065-p5-candidate-selection-repair.md)
- [Experiment 64: Locust-only F1024 planning study](experiments/0064-p5-planning-locust-1024.md)
- [Numbered experiment reports 1–112](experiments/INDEX.md)
- [Illustrated project results summary — 6 December 2026](reports/0001-0063-P5-results-summary-2026-12-06.md)
- [Revised validation and experiment design](studies/p5-planning-validation-v2/DESIGN.md)
- [Verified result archives and checksums](artifacts/manifest.json)
- [Information-location findings](studies/p5-information-location/FINDINGS.md)
- [Controlled information-condition findings](studies/p5-structure-conditions/FINDINGS.md)
- [Preserved planning preflight stop](studies/p5-policy-planning/FINDINGS.md)
- [Evaluation policy](docs/p5-evaluation-policy.md)
- [Program history and provenance](docs/p5-locust-program.md)

## Project records

- [Publication after every experiment](PUBLICATION_POLICY.md).
- [Problem definition](problem.md) and [original protocol](protocol.md).
- [Experiment history](experiment_history.md) and [agent guidance](agent_instructions.md).
- [Historical experiment reports](reports/) and [study snapshots](studies/).
- [Original P5 proposal](https://github.com/jonmui28/P5/issues/1).

Historical protocols remain intact. Current evaluation uses full optimization
episodes, terminal confirmed regret and matched synthesis/property counts;
economics and one-additional-measurement gates are no longer research objectives.
Structural observations become available after choosing the synthesized material.

Archives under artifacts/ are standalone byte-preserved evidence bundles.
Their SHA256 values are verified locally before commit and against GitHub Git
objects after push. Local-only runs/ and caches are not required to read the
published bundles.

## Experiment 63 outcome (preserved)

No planning fidelity met both registered numerical accuracy and resource requirements; no scientific comparison was launched.

[Final findings and validation outcome](studies/p5-planning-validation-v2/FINDINGS.md).
