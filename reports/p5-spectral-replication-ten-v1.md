# Experiments 46–55: P5 spectral-model and measurement-policy replication

<!-- research-factory:report-numbering -->
**Report coverage:** Experiments 46–55. Research experiment identifiers are separate from GitHub issue and Slurm job numbers.
<!-- /research-factory:report-numbering -->

Status: **complete**. Numerical starts: 10/10. Remaining: 0.

Designer → plan reviewer (maximum three passes) → Locust → results analyst → next design.
Each next comparison follows the preceding result. The ten-start grant covers Experiments46–55.

Research direction: independently replicate paired-EI benefit, bound null-spectrum harm, measure incremental KG value and evaluate justified cost/model-policy follow-ups.

## Experiment 46: Does nonlinear paired EI reproducibly improve confirmed native outcomes over composition EI at equal total budget, and can null-spectrum harm be bounded while testing KG's meaningful incremental value separately?

State: complete.

[Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-spectral-replication-e46-v2/reviews/0001-0000.md)

- E46 compared the policies on 128 fresh, independently seeded synthetic libraries. Each library had one shared start, six matched initial property measurements, and the same underlying property values in the native and null conditions. At an XRD price of 0.01 and a total budget of 10.5, every arm measured 10 properties. Paired EI also acquired 10 scans and spent 10.1 units. Composition EI spent 10.0. All costs reconciled, and the analysis resampled whole libraries.
- The native benefit reproduced at the tested price. In E45, paired EI had 0.0650 lower mean confirmed regret than composition EI on 64 libraries. In the independent E46 primary comparison, mean regret was 0.2266 for paired EI and 0.2777 for composition EI. The difference of −0.0511 had a simultaneous interval of [−0.0962, −0.0084], meeting the registered criteria of a mean at or below −0.01 and an upper bound below zero.
- Null-spectrum harm remains unresolved, so paired EI missed the overall readiness criterion. Under null spectra, paired EI minus composition EI had a mean regret difference of +0.0225, with a simultaneous interval of [−0.0110, +0.0596]. This includes zero and exceeds the permitted upper bound of +0.02. The native-minus-null difference was −0.0736 [−0.1217, −0.0288], establishing that paired EI performed better relative to composition EI with native spectra.
- The separate KG comparison on the same 128 libraries left a meaningful native increment unresolved. For one optimized KG action followed by confirmation and remaining-budget EI, KG minus paired EI was +0.0015 [−0.0119, +0.0178] in native spectra. The interval crosses both the registered −0.01 benefit margin and zero. The null difference was +0.0032 [0.0000, +0.0120]. Independent first-action agreement exceeded the 80% requirement in both conditions, at 94.5% native and 96.1% null.

## Experiment 47: Does a large independent paired-EI cohort resolve the null-spectrum harm margin while retaining native benefit, and does a matched KG subset rule in or out a meaningful incremental gain?

State: complete.

[Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-spectral-replication-e47-v1/reviews/0001-0000.md)

- Yes. At the registered XRD price of 0.01, E47 retained the native benefit of paired expected improvement (EI) and bounded mean null-spectrum harm below +0.02. Lower confirmed regret is better. Paired EI minus composition EI was −0.06209 on native spectra (simultaneous interval [−0.07055, −0.05368]) and +0.00336 on null spectra ([−0.00179, +0.00846]). The native-minus-null difference was −0.06545 ([−0.07404, −0.05682]). All three primary criteria passed. The null interval still allows a small mean harm.
- The primary comparison used 3,328 libraries with one matched start per library, six common initial property coordinates, and the same property landscape under native and null spectra. Both EI methods completed 10 property assays under the 10.5 total budget. Paired EI also acquired 10 XRD scans and spent 10.1, while composition EI spent 10.0. The native benefit therefore arose with equal property-assay counts. The intervals used 20,000 paired whole-library bootstrap resamples with adjustment for the three primary contrasts.
- The matched 384-library subset ruled out the registered 0.01 incremental native gain for the tested one-action knowledge-gradient (KG) policy. KG minus paired EI was −0.00122 on native spectra (secondary simultaneous interval [−0.00563, +0.00228]) and −0.00100 on null spectra ([−0.00425, +0.00189]). The native lower bound exceeded −0.01, and action agreement exceeded 0.80 in both conditions. These contrasts use paired EI on the same prespecified subset. Both intervals allow smaller gains or losses.
- E46 had already observed a native benefit on 128 libraries. Its null estimate of +0.02250 had an interval spanning the +0.02 margin ([−0.01096, +0.05961]), leaving excess harm unresolved. E47 resolved that decision using its own cohort and interval, without pooling the experiments.

## Experiment 48: Does nonlinear paired EI retain native benefit and bounded null-spectrum harm across the full177-candidate pool at matched total cost?

State: failed.

[Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-spectral-replication-e48-v1/reviews/0001-0000.md)

- The 177-candidate question remains unanswered. E48 ended without a result archive. The traceback records a disk-quota error while the worker was writing stderr. No verified full-pool regret contrasts are available to assess native benefit or null-spectrum harm. The registered protocol specified that an execution failure consumes the start and stops the run without automatic replacement.
- E48 registered a matched comparison on 768 fresh synthetic libraries. Both methods would start at the same six property coordinates, face the same total budget of 10.5, and receive ten property assays. At an XRD price of 0.01, paired EI would also receive ten spectra and spend 10.1 in total. Composition EI would spend 10.0. Native and null conditions would share each library’s property landscape. The failed run supplies no receipts to verify realized starts, seeds, or spending.
- On the 49-candidate pool, E47 met both criteria across 3,328 independent libraries with verified seed records, matched native and null property landscapes, ten property assays per method, and reconciled costs. Lower confirmed regret is better. Paired EI minus composition EI averaged −0.06209 under native spectra (simultaneous interval −0.07055 to −0.05368) and +0.00336 under null spectra (−0.00179 to +0.00846). The null upper bound was below the +0.02 harm margin. The native-minus-null difference was −0.06545 (−0.07404 to −0.05682).
- The earlier 128-library replication also favored paired EI under native spectra. Its null interval of −0.01096 to +0.05961 spanned the +0.02 harm margin, leaving excess harm unresolved in that cohort. E47 subsequently bounded mean null harm in a separate 49-candidate cohort.

## Experiment 49: After verified quota repair, does a complete restart of the original E48 cohort establish full177-candidate paired-EI robustness without dropping or redrawing failed cases?

State: complete.

[Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-spectral-replication-e49-v1/reviews/0001-0000.md)

- Yes, within the registered 177-candidate synthetic comparison. E48 ended on a disk-quota error without a verified aggregate. After quota repair, E49 reused the original 768 library IDs, scientific seeds, starting-point seeds and bootstrap seed. It completed all 3,072 planned trajectories across both policies and both spectral conditions. No failed case was dropped or redrawn. Only the complete E49 run contributed to the estimate.
- Both policies started at the same six property coordinates and received a total budget of 10.5. Native and null spectra shared each library’s true property landscape. At an XRD price of 0.01, both policies obtained ten property assays. Paired EI also bought ten spectra and spent 10.1, while composition EI spent 10.0. All costs and assay receipts reconciled.
- Paired EI passed all three registered criteria. With native spectra, its mean confirmed regret was 0.0584 lower than composition EI’s, exceeding the required mean improvement of 0.01. The paired-minus-composition difference was −0.0584 (simultaneous interval −0.0757 to −0.0413). With null spectra, the difference was +0.0054 (−0.0060 to +0.0168), with the upper bound below the +0.020 harm margin. The native-minus-null difference was −0.0638 (−0.0813 to −0.0466).
- E49 reproduced the earlier 49-candidate paired-EI result on the full 177-candidate pool. The cohorts differed, so the comparison cannot isolate the effect of enlarging the pool. E49 ran zero KG trajectories and made zero physical measurements.

## Experiment 50: How does the frozen paired-EI policy compare with composition EI on one reused 300-material measured Nb–V–Mn–O archive, under original versus shuffled spectral pairing and a declared near-free sensitivity cost?

State: complete.

[Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-spectral-replication-e50-v1/reviews/0001-0000.md)

- Composition EI had lower mean regret under both spectral pairings. With the original spectra, mean regret was 0.19928 eV for paired EI and 0.18956 eV for composition EI, a paired-minus-composition difference of +0.00971 eV. Paired EI won 4 of 64 starts, tied 51 and lost 9. Regret measures how far the best observed label fell below the archive maximum, so lower is better.
- With shuffled spectra, paired EI averaged 0.20195 eV regret, or +0.01239 eV relative to composition EI. It won 7 starts, tied 50 and lost 7. Original pairing reduced paired EI’s mean regret by 0.00268 eV relative to shuffling, although it did better on only 5 starts, tied on 47 and did worse on 12. All three contrasts had a median of zero.
- The methods shared the same six initial materials and property labels within each seeded start. All 64 starts used one fixed, seeded shuffle, and composition EI followed identical query paths in both conditions. At the assumed XRD price of 0.01 and common budget cap of 10.5, both methods obtained 10 property labels. Paired EI also obtained 10 spectra, spending 10.1 units versus 10.0 for composition EI. All costs reconciled, so displaced property assays cannot explain the observed regret gap.

## Experiment 51: At a common total budget of 16.5 on the same reused measured archive and E50 cases, how does allocating twelve rather than six initial observations change paired EI relative to composition EI?

State: complete.

[Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-spectral-replication-e51-v1/reviews/0001-0000.md)

- The comparison used the same 64 E50 anchors on one 300-material archive. The protocol specified reuse of the E50 seeds, and the completed replay verified the same anchors, fixed spectral shuffle, and first six coordinates and property values in both allocations. Under the common 16.5 budget, every arm measured 16 properties. Paired EI spent 16.16 including 16 XRD scans, and composition EI spent 16.00. Scheduling 12 initial observations left four adaptive choices, down from ten.
- With native spectra, allocating 12 initial observations improved paired EI’s mean standing relative to composition EI by 0.01220 eV. The paired-minus-composition difference in best-observed regret went from +0.01070 eV at six initial observations to −0.00150 eV at twelve, where lower regret is better. The relative difference improved on 11 starts, stayed unchanged on 42, and worsened on 11. At twelve, the two policies tied on 60 of 64 starts.
- Both policies found worse band gaps on average with twelve initial observations. Native paired EI’s mean regret rose from 0.11908 to 0.21822 eV (+0.09914 eV), and composition EI’s rose from 0.10838 to 0.21973 eV (+0.11134 eV). Paired EI gained ground because composition EI lost more.
- The relative gain was larger with shuffled spectra. The paired-minus-composition regret difference moved from +0.03741 to −0.01651 eV, a change of −0.05392 eV. The native change minus the shuffled change was +0.04172 eV, with a median of zero across starts. This fixed shuffle therefore provides no evidence that correct spectral pairing drove the relative gain.

## Experiment 52: On one reused 921-material FeCoNi coercivity archive, how does the frozen paired-EI policy compare with composition EI under original versus shuffled spectral pairing at the declared near-free sensitivity cost?

State: complete.

[Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-spectral-replication-e52-v1/reviews/0001-0000.md)

- The comparison used 32 seeded starting cases on the same 921-row FeCoNi archive. Both policies began with the same six property observations per case and made four adaptive property queries. Native pairing used each row’s recorded XRD spectrum. The shuffled condition used one fixed seeded permutation with no row left in place. Composition EI followed identical paths in both conditions. At an assumed XRD price of 0.01 and a common budget cap of 10.5, paired EI spent 10.1 on ten properties and ten spectra. Composition EI spent 10.0 on ten properties.
- With original spectral pairing, paired EI had higher mean confirmed regret than composition EI. The shortfall from the best archived coercivity averaged 2.4365 mT for paired EI and 2.3900 mT for composition EI, a difference of +0.0466 mT. Paired EI did better in 4 starts, tied in 20 and did worse in 8. The median difference was zero.
- With shuffled spectra, paired EI averaged 2.4464 mT regret, or +0.0565 mT relative to composition EI. It did better in 4 starts, tied in 22 and did worse in 6. Original pairing reduced mean regret by 0.0099 mT relative to this shuffle, about 0.10% of the archived coercivity range. Original pairing did better than shuffled pairing in 5 starts, tied in 20 and did worse in 7. Both comparisons had a median difference of zero.

## Experiment 53: On the distinct reused 278-material FeGaPd pool, does unchanged paired EI improve best-observed raw archived SQUID response over composition EI, and does native pairing differ descriptively from one fixed shuffled pairing?

State: complete.

[Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-spectral-replication-e53-v1/reviews/0001-0000.md)

- Both policies started from the same six measured rows for each of 64 FeGaPd anchors and obtained ten property readings under a common 10.5-unit budget. Paired EI also obtained ten XRD scans, spending 10.1 units versus 10.0 for composition EI. All anchors used the same fixed, seeded spectral shuffle, and composition EI followed identical paths under native and shuffled pairing. The spectral measurements therefore displaced zero property readings.
- Native paired EI had worse average best-observed raw SQUID response than composition EI in this replay. Mean regret, the gap from the recorded maximum to the best paid observation, was 0.15609 for native paired EI and 0.07922 for composition EI. The paired difference was +0.076875 archived response units. Native paired EI did better on 5 starts, tied on 51 and did worse on 8. The median difference was zero.
- Native pairing also had higher mean regret than the fixed shuffle by 0.05125 archived response units. Native did better on 7 starts, tied on 49 and did worse on 8. The median difference was zero. Shuffled paired EI itself had 0.025625 units higher mean regret than composition EI.
- All 278 raw SQUID labels matched the first column of the original source table in row order. Nineteen rows tied at the recorded maximum of 10. Three starts already reached it at initialization. Composition EI finished at the ceiling on 54 of 64 starts, native paired EI on 52 and shuffled paired EI on 51. Native pairing thus reached the ceiling once more than shuffled pairing despite its larger average shortfall.
- At the same ten-property horizon, the earlier native paired-EI replays also had higher mean regret than composition EI on Nb–V–Mn–O (+0.00971 eV) and FeCoNi coercivity (+0.04656 mT). The three results describe distinct, previously used chemical pools. The benefit observed on independent synthetic libraries has yet to be demonstrated on an independent measured library.

## Experiment 54: At the exact six-observation FeCoNi coercivity starting states from E52, does granting actual candidate-parent scores improve the frozen mixed-model EI forecasts and one-step choices relative to forecasting those scores?

State: complete.

[Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-spectral-replication-e54-v1/reviews/0001-0000.md)

- Actual candidate-parent scores improved average coercivity prediction but worsened the frozen mixed model’s one-step choices. Across 32 matched starts, the oracle reduced held-out RMSE by 0.0627 mT on average, with lower RMSE in 24 cases. It changed the selected candidate in 27 cases and increased mean best-observed regret by 0.4261 mT, from 2.7639 to 3.1900 mT. The oracle produced 8 better outcomes, 11 ties and 13 worse outcomes. The median regret difference was zero.
- The comparison reused E52’s exact 32 anchors and six ordered initial observations per case without redrawing starts. Both mixed selectors used the same frozen encoder, fitted components, mixture weights and eligible rows. All 64 composition and mixed-forecast reference choices matched E52 exactly, and all commitment checks passed. Each mixed branch added one property assay and charged 7.07 normalized units in total under a 7.5 cap. The oracle also received 915 additional candidate spectra without charge, so the comparison isolates access to parent scores at a fixed assay horizon and cannot establish cost-effectiveness.
- Predictive uncertainty showed mixed results. The oracle improved Gaussian-moment negative log predictive density in 24 of 32 starts, yet larger losses in the other starts raised the mean by 0.1186. Mean coverage moved from 87.31% to 87.57% against a 90% target, while the mean absolute per-start deviation from target increased from 7.08 to 7.63 percentage points. The diagnostic variance floor of 1e-12 never bound. These scores approximate the mixture using its first two moments.
- Removing the composition component in the secondary diagnostic preserved the same pattern. Actual parent scores lowered nonlinear-only RMSE by 0.1502 mT on average and raised mean one-step regret by 0.2767 mT, with 11 better outcomes, 6 ties and 15 worse outcomes. This weakens the explanation that the mixture weight alone concealed a one-step advantage.

## Experiment 55: On the exact E52 native FeCoNi coercivity cases, how does EI compare with posterior-mean greedy selection for composition-only and paired models over ten charged property observations?

State: complete.

[Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-spectral-replication-e55-v1/reviews/0001-0000.md)

- Expected improvement (EI) produced lower average terminal regret than posterior-mean greedy selection in both models. For the paired composition-and-XRD model, the primary comparison was 2.4365 mT with EI versus 2.7601 mT with greedy selection. The mean paired difference was −0.3236 mT and the median was −0.0191 mT. EI did better on 16 starts, tied on 7, and did worse on 9. Regret measures the gap between the archive maximum and the best of all ten paid observations.
- For the composition-only model, mean regret was 2.3900 mT with EI versus 2.7428 mT with greedy selection. The mean paired difference was −0.3528 mT and the median was −0.0254 mT. EI did better on 16 starts, tied on 12, and did worse on 4.
- The average EI advantage was 0.0292 mT smaller in the paired model. At a fixed selection criterion, adding the paired spectral model gave slightly higher mean regret on these starts: +0.0466 mT under EI and +0.0173 mT under greedy selection. Both cross-model differences had a median of zero.
- The comparison used the exact 32 native E52 starts on the 921-row FeCoNi archive. The fixed schedule determined the six shared initial property observations for each case, so new seed metadata could not redraw them. All 64 EI first choices reproduced E52 exactly. Each controller then had four adaptive choices under the same 10.5-unit cap. Composition controllers spent 10.0 on ten properties. Paired controllers spent 10.1 on ten properties and ten XRD scans. All costs and receipts reconciled.
- EI and greedy selection chose different first adaptive candidates on all 32 starts in both models. Across all four adaptive steps, scoring both criteria on the same pre-query observations yielded agreement on 35 of 128 decisions along composition-EI paths, 25 along composition-greedy paths, 34 along paired-EI paths, and 22 along paired-greedy paths.

## Scope and limits

Synthetic cases use simulated measurements. Archived-domain cases replay existing measured labels and spectra; no new physical experiments or external publication.
Repeated starting cases on one archived library are dependent descriptive sensitivity cases, not independent physical validation or library replications. Synthetic readiness margins do not transfer to eV.
Oracle-spectrum diagnostics are not feasible BO policies or evidence of net measurement value.
The new replication uses conditional function-network predictions with Gaussian-input integration and parent-observed property updates; empirical kernel selection and a frozen PCA leave model uncertainty unresolved.
Confirmed regret is the gap between the best candidate property and the best actually measured property at the end of the budget. A KG mean-confirmation target can differ from that final best measured material.
KG comparisons retain the one-optimized-information-action controller followed by charged confirmation and remaining-budget EI; they do not measure a fully repeated-KG campaign.
Primary paired-EI benefit/null assurance and secondary meaningful KG comparisons use separately registered interval families. Adaptive sequential experiments do not have a program-wide coverage guarantee.
