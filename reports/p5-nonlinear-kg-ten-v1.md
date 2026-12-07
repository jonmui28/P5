# Experiments 36–45: P5 nonlinear auxiliary-information program

<!-- research-factory:report-numbering -->
**Report coverage:** Experiments 36–45. Research experiment identifiers are separate from GitHub issue and Slurm job numbers.
<!-- /research-factory:report-numbering -->

Status: **complete**. Numerical starts: 10/10. Remaining: 0.

Designer → plan reviewer (maximum three passes) → Locust → results analyst → next design.
Each next comparison follows the preceding result. The ten-start grant covers Experiments36–45.

Research direction: diagnose nonlinear XRD information; validate joint predictions and assay updates; undertake matched-cost BO only after decision-value evidence.

## Experiment 36: Can native XRD improve held-out material recommendations under a flexible nonlinear model, and how much is lost when missing spectra are predicted from composition?

State: complete.

[Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-nonlinear-kg-e36-v1/reviews/0001-0000.md)

- Yes. At the prespecified 12-label comparison, the nonlinear model with access to every held-out native XRD spectrum reduced mean recommendation regret from 0.6166 with composition alone to 0.4148. The difference was −0.2019, with a simultaneous interval of [−0.2851, −0.1222]. The native condition passed the gate. The nonlinear model also reduced regret at 6 and 24 labels, by 0.1021 and 0.1256 respectively, with both simultaneous intervals excluding zero.
- Predicting missing spectral scores from composition retained about 45% of the observed 12-label gain. Mean regret rose from 0.4148 with observed spectra to 0.5267 with predicted scores, a loss of 0.1119, or 55% of the gain. The predicted-score model still improved on composition alone by 0.0899, with a simultaneous interval for the regret difference of [−0.1724, −0.0070]. At 6 and 24 labels, prediction gave up 0.0736 and 0.0587 regret units respectively. At those label counts, the predicted-score intervals against composition included zero.
- Access to spectra alone did not reproduce the gain. At 12 labels, the linear model given native spectra had 0.0568 higher mean regret than composition alone [−0.0108, 0.1280]. With null spectra, the nonlinear model had 0.0602 higher mean regret [−0.0273, 0.1543] and failed the 12-label gate. At 24 labels, null spectra increased its regret by 0.1014 [0.0003, 0.2036].
- The diagnostic compared models at common label counts on the full 177-candidate pool. It used 32 independent simulated libraries, with three starts per library and nested label counts. Predictions were committed before scoring, and the 18 simultaneous intervals used paired whole-library resampling. The oracle received held-out spectra as an extra input. This design measures their predictive value under that access assumption. It recorded zero physical measurements.

## Experiment 37: Does a finite nonlinear joint approximation translate E36's spectral information into better recommendations after actual XRD observations while correctly integrating property-only observations?

State: complete.

[Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-nonlinear-kg-e37-v1/reviews/0001-0000.md)

- E37 did not establish that one selected native XRD scan improved the recommendation. The finite nonlinear mixture’s mean realized gain was −0.00747, where positive means improvement. The simultaneous interval [−0.03884, 0.00898] allows both harm and a small benefit. After the scan, mixture-minus-composition regret was +0.00260 [−0.02432, 0.04631], where lower regret is better.
- E37 matched the 12 starting property observations by library and start, registered the simulation seeds, and committed branch choices before revealing outcomes. The 16 independent libraries each had three nested starts. Joint models also received paid initial scans. The XRD and property observations were separate one-action branches, and composition received no spectrum. These comparisons measure update quality under different assay access. They do not establish equal-budget policy performance.
- The property-only update conditioned on the observed property while integrating over the missing spectral score within the frozen finite mixture. On native data, the full and collapsed models had the same mean post-update recommendation regret, 0.2544, versus 0.2631 for composition. The full-mixture contrast was −0.00866 [−0.04329, 0]. Retaining the mixture improved mean negative log predictive density relative to collapsing it (−0.321 versus −0.127), while their recommendation regret remained tied on average.
- E36 established that native spectra can help when available across the held-out pool. At 12 labels, nonlinear oracle-minus-composition regret was −0.202 [−0.285, −0.122]. Predicting missing scores from composition yielded a smaller gain, −0.090 [−0.172, −0.007]. E37 tested the incremental value of one selected scan after initialization, a different question from E36’s held-out comparison.
- Independent XRD rankings agreed in 49.0% of E37 cases. The model predicted a mean native gain of +0.00043. Its predicted-minus-realized gain was +0.00789 [−0.00792, 0.03907], leaving native overprediction uncertain. For null spectra the residual was +0.01505 [0.000006, 0.04498], supporting overprediction in that control. These intervals belong to a separate four-contrast update family from the 24 primary regret contrasts.

## Experiment 38: Does the nonlinear model miss useful single-scan opportunities because of KG estimation, or do spectra mainly help select a subsequent property assay rather than change the current recommendation?

State: complete.

[Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-nonlinear-kg-e38-v1/reviews/0001-0000.md)

- KG estimation noise affected which scan the model selected, but the evidence points to few opportunities to improve the current recommendation. E38 compared scans from matched starts with registered library and control seeds. Each condition had 24 starts nested in eight independent synthetic libraries. Every incumbent had already been measured, and only 2 of 24 native starts at each initialization size had any scan that improved the recommendation, even when every candidate scan was examined.
- The control-variate estimator increased independent agreement on the selected native scan from 45.8% to 100% with six initial labels and from 50.0% to 70.8% with twelve. Yet all four feasible selectors, including both high-precision versions, had the same mean immediate recommendation gain at each size: 0 with six labels and 0.0051 with twelve (simultaneous interval 0 to 0.0253). Better agreement did not translate into a demonstrated gain.
- The larger opportunity was in choosing the next property assay. Selecting a scan with hindsight gave mean native gains over baseline expected improvement (EI) of 0.0729 with six labels (0.0091 to 0.1512) and 0.1164 with twelve (0.0069 to 0.2382). The corresponding best immediate gains were 0.0058 and 0.0090. Different scans could be best for the two outcomes. No feasible selector had a next-assay interval strictly above zero, and the scan-then-assay branch bought an extra XRD scan relative to EI.
- Hindsight selection also produced a next-assay gain of 0.1584 with six labels under null spectra (0.0173 to 0.3366). That limits attribution of the native hindsight gains to spectral information. Separate evidence shows that native spectra can inform recommendations when available across candidates: at twelve labels, the nonlinear model with all held-out spectra reduced regret versus composition by 0.2019 (difference −0.2851 to −0.1222). In the subsequent single-scan audit, the mean realized native recommendation gain was −0.0075 (−0.0388 to 0.0090).
- All 96 instrumented property-update reference checks in E38 passed at tolerance 10⁻⁸, with maximum error 8.9 × 10⁻¹⁶. The separate verification of the original E37 records reported 360 passes and 24 unresolved checks. E38 verifies its own updates; the snapshot gives no record-level resolution of those 24 earlier cases.

## Experiment 39: Can a two-step scan-then-property selector prospectively improve the next confirmed property outcome, and can initial-only relationship weighting suppress null-spectrum harm?

State: complete.

[Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-nonlinear-kg-e39-v1/reviews/0001-0000.md)

- E39 did not establish that scanning before the final property assay improves the confirmed outcome. With initial-data weighting, the native-spectrum ratio selector reduced mean confirmed regret by 0.0087 relative to its own direct expected-improvement (EI) control. The simultaneous interval for selector minus control was [−0.0611, 0.0571], and only 4 of 16 libraries had lower regret. The terminal selector scanned on 97.9% of starts and also had an inconclusive difference of −0.0121 [−0.0654, 0.0539]. The readiness gate failed.
- E39 compared selectors on the same prepaid paired data across 16 registered synthetic library seeds, with three starts per library. The models shared fitted components and differed only in their initial weight on spectral independence. Each arm had a 1.5-unit incremental cap and one remaining property assay. Native empirical ratio selection spent 1.125 units on average versus 1.000 for direct EI. The unused balance could not fund a second property assay, so the comparison measures the incremental value of a scan after spectral startup costs have already been paid.
- Initial-only weighting reduced exposure to null spectra. Mean weight on independence was 0.640 under null spectra and 0.164 under native spectra. Relative to fixed weighting, empirical weighting reduced the null ratio selector’s scan rate from 22.9% to 14.6% and increased its native scan rate from 41.7% to 50.0%.
- Fewer null scans did not reduce the ratio selector’s observed regret penalty relative to direct EI. Under both weighting schemes, mean null regret exceeded the corresponding EI control by 0.0120 [0.0000, 0.0338], with no library showing lower regret. Empirical weighting lowered absolute null selector regret by 0.0022, but it lowered direct-EI regret by the same amount. The empirical selector’s native-minus-null difference in its effect relative to EI was −0.0207 [−0.0672, 0.0291], leaving a native-specific benefit unresolved.
- Earlier diagnostics explain why testing a prospective selector was warranted. With 12 labels and access to every held-out spectrum, the nonlinear model reduced native recommendation regret relative to composition alone by 0.2019 [0.1222, 0.2851]. In the eight-library single-scan audit, hindsight selection improved the next property assay even under null spectra at six initial labels. Neither diagnostic shows that a policy can identify a useful scan before seeing its outcome and recover its cost.

## Experiment 40: Do fixed or initial-evidence-weighted continuation-ratio selectors reliably improve the next confirmed property outcome on fresh native libraries without material null-spectrum harm?

State: complete.

[Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-nonlinear-kg-e40-v1/reviews/0001-0000.md)

- Neither continuation-ratio selector demonstrated a reliable improvement over direct expected improvement (EI) on fresh native libraries. Lower confirmed regret is better. The mean selector-minus-EI difference was −0.00379 for initial-evidence weighting (simultaneous interval −0.02565 to +0.01806) and +0.00095 for fixed weighting (−0.02220 to +0.02419). Both readiness gates failed, supporting the decision to hold off on a full adaptive campaign.
- The comparison used 64 independent synthetic libraries with registered seeds and three matched starts per library. Within each comparison, both arms paid for the same initial property and spectral data and had one property assay remaining under a 1.5-unit incremental cap. Actual spending differed. On native libraries, the weighted and fixed selectors spent 1.172 and 1.155 units on average, respectively, versus 1.000 for direct EI.
- Mean effects with null spectra were close to zero. The regret difference was +0.00002 for initial-evidence weighting (−0.01173 to +0.00895) and −0.00179 for fixed weighting (−0.01299 to +0.00569). Those upper bounds quantify the worsening compatible with the data. Both native-minus-null intervals also crossed zero, leaving a native-specific advantage unresolved.
- Scans often changed the next assay without reliably improving its outcome. On native starts, the weighted selector scanned 68.8% of the time and changed the property choice on 37.5% of starts. It forecast a mean gain of 0.0110 and realized 0.0038. The fixed selector scanned on 62.0%, changed the choice on 35.4%, forecast 0.0053 and realized −0.0010. Both forecast-error intervals included zero. Independent action choices agreed on about 72% of native starts for each selector.

## Experiment 41: Does stable, higher-precision integration or a larger latent-function mixture recover prospective native scan value that the E40 approximation missed?

State: complete.

[Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-nonlinear-kg-e41-v1/reviews/0001-0000.md)

- E41 did not establish that higher integration precision or a larger latent-function mixture recovered prospective native XRD scan value. Both high-precision methods met the action-agreement threshold and failed the readiness gate. The 64-particle result leaves a meaningful benefit plausible.
- E41 compared methods on the same 16 fresh synthetic libraries, with one registered start per library, prepaid initial spectra, and a common spending cap of 16.5. Native direct expected improvement (EI) spent 16.0 on average. The high-precision 16- and 64-particle scan policies spent 16.25 and 16.234, respectively. Each scan policy was compared with its own model’s direct EI. E40 used 64 different libraries and three starts per library, so differences between E40 and E41 cannot isolate the effect of precision.
- At 16 particles, native action agreement rose from 68.75% with Monte Carlo to 93.75% with low-precision Sobol integration and 100% with high-precision Sobol integration. High and low Sobol produced identical native confirmed regret, with a paired difference of 0 and simultaneous interval [0, 0]. High Sobol scanned in all 16 native starts and changed the property choice in 13, yet its mean regret was 0.0053 higher than its own direct EI, with interval [−0.0595, 0.0870].
- At 64 particles, high-precision Sobol reduced mean native regret by 0.0242 relative to its own direct EI. That exceeded the required 0.01 improvement in the point estimate, but the scan-minus-EI interval [−0.2426, 0.1002] included both benefit and harm. Native and null action agreement reached 81.25% and 93.75%. The native-minus-null interval [−0.2513, 0.0993] crossed zero, and the null-harm upper bound of 0.0446 exceeded the 0.02 margin. The raw native regret difference between the 64- and 16-particle policies was −0.0426 [−0.2608, 0.0382]. Increasing the particle count also changed the direct-EI baseline.
- Earlier results distinguish information in native spectra from the value of buying one scan. With 12 labels and access to every held-out native spectrum, the nonlinear model reduced recommendation regret by 0.202 relative to composition alone [−0.285, −0.122]. In E40’s prospective one-scan comparison, the native regret differences versus direct EI were −0.0038 [−0.0256, 0.0181] with empirical weighting and +0.0010 [−0.0222, 0.0242] with fixed weighting.

## Experiment 42: Does the frozen local-mixture approximation distort spectral information relative to direct nonlinear conditional-GP integration under the same paid initial data and common scans?

State: complete.

[Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-nonlinear-kg-e42-v1/reviews/0001-0000.md)

- Yes, for expected improvement (EI) scores after a native XRD scan. Increasing the frozen local mixture from 16 to 64 particles reduced EI root-mean-square error against quadrature for all three common scan rules. The 64-minus-16 differences were −0.00356 for composition EI times variance, −0.00303 for maximum source variance, and −0.00085 for random scans. All three simultaneous intervals lay below zero. Before scanning, the native interval crossed zero. Under null spectra, only maximum source variance showed a clear post-scan reduction.
- The approximation comparison used 32 independent synthetic libraries, one registered seeded start per library, the same paid initial paired observations, and the same scan within each scan rule. Initial model-class weights matched across methods. Quadrature orders 32 and 48 selected the same terminal property assay in every comparison. Their maximum absolute EI gaps were 0.00032 for native spectra and 0.00017 for null spectra.
- Better EI scores did not establish better assay choices. For every post-scan rule in both spectral conditions, the simultaneous interval for the 64-minus-16 difference in quadrature EI lost at the selected assay crossed zero. In the separate utility analysis, the largest observed native regret reduction for quadrature was 0.0537 after the composition-EI-times-variance scan, relative to its own direct EI control. The signed interval was [−0.1497, 0], and the scan branch used an additional XRD measurement.

## Experiment 43: Can analytic conditional-network KG choose useful information at matched total cost when every network property assay has an observed spectral parent?

State: complete.

[Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-nonlinear-kg-e43-v1/reviews/0001-0000.md)

- E43 failed the registered readiness test for repeated use of analytic conditional-network KG. On native spectra, network KG had higher mean confirmed regret than composition-only EI, 0.1303 versus 0.0749. The paired difference was +0.0554, with a simultaneous interval of [−0.0215, +0.1792]. The interval permits a native benefit, but the observed mean missed the required improvement of 0.01. On null spectra, network KG had higher regret by +0.0724 [+0.0023, +0.1967], and the upper bound exceeded the allowed harm margin of 0.02.
- The comparison matched the 12 initial property coordinates and the 17.5-unit budget cap across arms, using one registered start per library on 16 fresh synthetic libraries. The 128 trajectories represent paired comparisons within those libraries. Network arms paid 15 units for initial properties and spectra, spent 17.5 in total, and measured two additional properties. Composition EI paid 12 units initially, spent 17, and measured five additional properties. All costs and receipts reconciled. The economic comparison therefore includes the property assays forgone to obtain spectra.
- Against paired KG and paired EI, which paid the same spectral startup cost and measured the same number of properties, network KG reduced native mean regret by 0.0102 in each comparison. Both simultaneous intervals reached zero [−0.0363, 0]. Both null differences were exactly zero in this replay. The native-minus-null contrast against composition EI also favored native spectra, −0.0171 [−0.0449, 0]. Neither the paired-EI contrast nor the interaction met its required upper bound strictly below zero.
- Independent numerical evaluations agreed on the network action in 15 of 16 native libraries and 13 of 16 null libraries. Both cleared the 80% agreement threshold. The readiness failure came from the regret comparisons despite adequate numerical agreement.
- Native spectra did contain predictive information in an earlier held-out task. With 12 property labels and access to every held-out spectrum, the nonlinear model reduced recommendation regret versus composition by 0.2019 [0.1222, 0.2851]. A separate prospective test on 64 fresh libraries, where all arms had prepaid initial spectra, found a much smaller and uncertain native regret difference for the empirically weighted scan selector versus direct EI, −0.0038 [−0.0256, +0.0181]. These experiments address different decisions and costs.

## Experiment 44: Does a six-pair initialization let conditional function-network KG repay its spectral costs against a property-only policy, despite having less training information?

State: complete.

[Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-nonlinear-kg-e44-v1/reviews/0001-0000.md)

- The six-pair policy failed economic readiness. With native spectra, network knowledge gradient (KG) had higher mean confirmed regret than composition-only expected improvement (EI), 0.4011 versus 0.3373. The KG-minus-EI difference was +0.0639, with a simultaneous interval of [−0.0566, +0.1846], so the native effect remains uncertain. With null spectra, the difference was +0.1016 [+0.0286, +0.1960]. Even the lower bound exceeded the registered harm margin of +0.02.
- E44 matched property truth and the six initial property locations across conditions, using one registered geometry-based start for each of 32 fresh independent libraries. All arms had a 10.5 budget and spent 10.0. At an XRD price of 0.25, network KG bought eight spectra and measured eight properties, while composition EI measured ten properties. The cost records reconciled. The comparison therefore measures the policy including the two property assays displaced by spectral spending.
- Network KG chose a paired assay first on all 32 libraries in each condition. Independent action checks agreed 100% in both conditions. Network KG tied paired KG on confirmed regret. Against paired EI, its native difference was −0.00079 [−0.00395, 0], and its null difference was zero. The native-minus-null economic contrast was −0.0377 [−0.1284, +0.0348]. These results support keeping the repeated-KG campaign stopped under the registered rule.
- The earlier 12-pair policy also failed readiness, with 14 properties measured by network KG and 17 by composition EI. E44 changed the library seeds, initial training set, and total budget from 17.5 to 10.5. The two experiments show failure at both tested settings, but their difference cannot isolate the effect of reducing startup to six pairs.

## Experiment 45: Does conditional function-network KG improve confirmed outcomes when XRD is cheap enough to preserve the property-assay count, on the same libraries and total budget as the price0.25 comparison?

State: complete.

[Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-nonlinear-kg-e45-v1/reviews/0001-0000.md)

- Yes, against composition-only expected improvement (EI) on native spectra at XRD price 0.01. Both policies measured 10 properties. Mean confirmed regret was 0.2355 for network KG and 0.3019 for composition-only EI. The paired difference was −0.0664, with a simultaneous interval of [−0.1272, −0.0148]. Lower regret is better.
- The price comparison used the same 64 independent synthetic libraries, one start per library, six matched initial property coordinates and a total budget of 10.5 per arm. The protocol specified common Sobol seeds. The replay verified identical starting data, model fits and raw KG gains across prices, identical composition-only EI paths, and reconciled costs. The intervals use the registered 11-contrast family with whole libraries as the units of replication.
- At price 0.25, network KG measured eight properties and composition-only EI measured ten. The native regret difference was +0.0563 [−0.0098, 0.1306], and the null-spectrum difference was +0.0897 [0.0293, 0.1639]. Lowering the price to 0.01 improved KG’s position against composition-only EI in both conditions. The paired low-minus-high differences were −0.1227 [−0.2027, −0.0548] for native spectra and −0.0878 [−0.1575, −0.0336] for null spectra.
- The near-free native benefit did not establish an advantage specific to KG. Against paired EI, which also measured ten properties and ten spectra, the native KG difference was −0.00139 [−0.00726, 0.00031]. The low-price native-minus-null contrast favored native spectra at −0.0683 [−0.1348, −0.0089]. The null KG-minus-composition estimate was +0.0019 [−0.0356, 0.0429], leaving plausible harm above the registered 0.02 margin.
- The low-price readiness gate failed on two criteria: the native KG-minus-paired-EI upper bound exceeded zero, and the null KG-minus-composition upper bound exceeded 0.02. Independent action agreement passed the 0.80 threshold in both conditions (93.75% native and 90.63% null). E45 completed the final authorized slot, supporting the registered stop after ten experiments.

## Scope and limits

All measurements are simulated; no physical experiments or external publication.
Oracle-spectrum diagnostics are not feasible BO policies or evidence of net measurement value.
Nonlinear mixture models approximate a conditional function network; finite particles, Jacobian propagation, empirical kernel selection and a frozen PCA leave model uncertainty unresolved.
