# Experiment 16: Does the alternating PCA-EI/ALC hybrid improve terminal property regret with informative native spectra?

- Experiment number: **16**
- Experiment key: `campaign:p5-bo-native-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original local execution record: `runs/_program_pool/p5-bo-regret-ten-v1/p5-bo-native-v1/runs/_campaigns/p5-bo-native-v1/p5-bo-native-v1.md`.

Original record SHA-256: `8a57ab1b09b09aeedc662cb6095ae2d32287d07f71d0a048aac3dcd038de788e`.


- Problem `p5-pima-voi-bo`
- Status `complete`
- Campaign charter (local execution artifact)

## Problem and hypothesis

Does the alternating PCA-EI/ALC hybrid improve terminal property regret with informative native spectra?

## Experiment design

- Objective `maximize` the observed `completed_trajectories`
- Policy `fixed_schedule` with seed `16`
- Budget **1** archived-history replay blocks with **0** new acquisitions
- Observations `completed_trajectories`, `independent_libraries`, `virtual_queries`, `charged_virtual_cost`, `physical_measurements`
- Input `block` bounded by `[0, 1]`

### Protocol

> # Does the alternating PCA-EI/ALC hybrid improve terminal property regret with informative native spectra?
>
> Registered block: native.
>
> ## Scientific objective and scope
>
> This is a direct, adaptive property-maximization comparison, not a spectral
> prediction study. Primary outcome: feasible optimum minus best observed property
> at the fixed total cost, in the P4 generator's raw dimensionless synthetic score
> units. Lower regret is better. The tested new rule is FIXED ALTERNATING PCA-EI/ALC:
> after the initial ten points choose ALC, then EI, alternating without tuning the
> mixture or using evaluator feedback. This is a heuristic. It is neither paired
> knowledge gradient nor PIMA, and provides no test or validation of those methods.
> The synthetic spectra remain low-rank mixtures; no claim about physical BO is
> authorized. Old spectral-learning results do not establish property BO efficacy.
>
> ## Frozen comparison
>
> One replay-block call per experiment, containing 16 independent map/property
> libraries, three matched starts per library, and 11 arms (528 trajectories):
> composition-only EI; composition-only UCB with mean+2*SD; maximin; seeded random;
> structure-informed PCA-EI; same-surrogate PCA-UCB; pure spectral ALC; pure
> spectral marginal variance; alternating PCA-EI/ALC; observed-only shuffled-XRD
> alternating hybrid; and random-feature alternating hybrid. Each arm has the same
> feasible compositions and initial ten rows within a library/start. Tie breaking
> uses lowest feasible candidate ID. Initial anchors are three distinct seeded
> rows, with geometry-only maximin filling the ten points except in the clustered
> case, which uses the nearest ten to each anchor. Never select initial rows or
> library draws based on property outcomes or policy performance.
>
> All knobs, seed streams, models, controls and criteria are frozen BEFORE the
> native block executes; native replication uses independent libraries and the
> unchanged algorithm. Analyze each result before selecting the next eligible
> registered comparison, but do not adapt worker algorithms to those results.
> Do not stop early for efficacy/futility based on interim native results: complete
> the registered blocks unless a runtime/provenance failure, three failed plan
> review passes, or the experiment cap stops the program.
>
> ## Simulated libraries and controls
>
> Reuse only the verified 177-row composition grid and three 281-channel fixed
> fingerprints, and vendor the exact P4 phase_map/property_values functions.
> Fresh domains separately seed phase maps, property landscapes, starts, pool
> restrictions, null spectra, noise, and controls. All 160 libraries are frozen in
> the manifests before execution and checked against prior manifest seed fields.
> Generate each library once on Locust; accept no performance-based redraws.
> Only nonfinite data or an undefined property range is invalid; surface and
> weak-structure criteria must not exclude unfavorable or null cases.
>
> Native and replication use P4's native phase map, spectra=fractions*fingerprints,
> and returned property score. Weak uses 0.25*structural+direct, without rescaling
> property truth to make the effect look comparable. Null keeps the complex native
> property map but replaces spectral fractions with IID Dirichlet(1,1,1) row weights
> independent of the property. This is an artificial, non-smooth no-information
> negative control, not distribution-matched real XRD. Noise adds Gaussian spectral
> noise with SD 0.05 times fixed fingerprint-pair RMS channel distance, clips at zero
> and renormalizes spectra. Property is noiseless in every block, consistent with
> the inherited property GP. Sharp squares and renormalizes phase fractions for
> both spectra and property; report the median ratio of 90th-percentile neighboring
> spectral slopes and only attribute outcomes to increased sharpness if >=1.2.
> The property surface also changes in that block. Restricted retains a seeded
> 89-of-177 composition pool, fixed across arms; score against THAT feasible pool's
> optimum. Other blocks use all 177 compositions.
>
> Observed-only shuffle uses a canonical-history, seeded derangement of currently
> measured spectra among current measured rows at each fit. Preserve actual
> queried (composition,spectrum,property) records and separately record shuffle
> source IDs. It may not access any unmeasured spectrum. The random-feature control
> uses independent row-keyed Gaussian two-score features, whitened and rescaled to
> the two retained observed PCA score variances and decoded in the observed PCA
> basis. It matches those two variances, not every aspect of the spectrum or noise
> distribution. It may use only current observed rows and never precompute features
> for unqueried candidates.
>
> ## Models, acquisition and no-leakage boundary
>
> Use P4's exact observed-only two-PC PCA, deterministic RBF ridge composition-to-
> score predictor (ridge0.001), and Matérn5/2 property GP with observed-only length
> optimization, standardization and nugget1e-6. Structure-informed arms share this
> property model, fit to composition plus measured PCA scores; query features use
> PREDICTED scores from known composition. Composition EI/UCB use the same property
> GP family fitted to composition alone. The same-history hybrid and PCA-EI use
> identical property surrogates; their differing later observations are policy
> effects. Record PCA rank fallbacks and preserve the frozen zero-score fallback.
>
> For spectral ALC/marginal and hybrid spectral moves, use a Gaussian composition
> kernel. Freeze bandwidth and ridge from initial ten observed PCA scores only,
> using initial-data LOO error over bandwidths 0.5,1,2 times known-pool median
> distance and ridges0.0001,0.01,0.1. Resolve loss ties by smaller bandwidth then
> larger ridge. At later steps update conditional covariance from observed row
> positions without retuning. ALC averages squared posterior cross-covariance over
> the fixed feasible grid and divides by candidate posterior variance+ridge;
> marginal selects greatest conditional variance. Initial intact spectral tuning
> must match across ALC, marginal and hybrid arms on identical starts. These are
> covariance-based exploration rules, not the original paired-KG rule.
>
> Selection functions receive only known compositions, eligible IDs and revealed
> property/spectra prefixes. No hidden property, spectrum, phase truth, regret,
> library optimum or full-data scaling may enter selection. Commit all trajectories
> before computing regret, normalization by true range, or heldout calibration.
> Preserve exact query order, actual properties, spectrum hashes, predictions,
> control source rows, spectral parameters, feasible pools, total cost and worker
> provenance. Save the evaluator-only truth archive for independent checking.
>
> The GP standard deviation conditions on deterministic predicted PCA features;
> it omits spectral-mapping and PCA-estimation uncertainty. Do not call it a fully
> Bayesian joint posterior. After commitment only, assess nominal90% conditional
> property coverage and RMSE on unobserved feasible rows at initialization/common
> cost and terminal cost for key EI/hybrid/control arms. These diagnostics do not
> alter query choices, tune models or replace the regret endpoint.
> Calibration fallback counts refer to the two post-commit diagnostic fits per
> trajectory; acquisition-time PCA flags remain in query prediction records and
> initial spectral-tuning metadata. Do not describe diagnostic counts as all fits.
>
> ## Cost accounting
>
> Default total cost40, initial10: every query is a bundled paired measurement of
> cost1 for all arms, including composition arms which ignore the spectrum.
> Short uses totalcost20 with the same initial10. Extra-cost block: property-only
> composition EI/UCB, maximin and random cost1 and DO NOT obtain XRD; all spectral
> arms cost2 per pair, INCLUDING initialization. Thus at total40 the property-only
> arms query40 points while spectral arms query20. This tests modality economics,
> not acquisition at equal query count. Count all virtual calls and charged costs.
> No physical measurements. In every block match total cost, not secretly the
> number of observations when modality costs differ.
>
> ## Primary inference and adoption
>
> Six primary contrasts: alternating intact hybrid raw terminal regret MINUS that
> of PCA-EI, composition EI, composition UCB, maximin, shuffled hybrid and random-
> feature hybrid. Average three starts within each independent library, weight
> 16 libraries equally, then bootstrap whole paired libraries20,000 times keeping
> all arms/starts together. Report Bonferroni simultaneous95% intervals across6
> using quantiles0.05/(2*6) and1-0.05/(2*6). Negative favors the hybrid. Preserve
> the direction and report null/adverse outcomes. The operational meaningful margin
> is0.02 RAW synthetic score units; it is not P4's normalized-regret margin.
>
> A block's adoption gate requires upper interval<-0.02 against BOTH composition
> EI and same-surrogate PCA-EI; upper<=0.02 (no material harm) against composition
> UCB and maximin; and upper<0 against BOTH shuffled and random-feature hybrids.
> Reproducible native advantage requires native AND its independent frozen
> replication to pass. Stress/negative-control blocks are exploratory and have
> per-block families, not program-wide familywise control. A null-control gain
> cannot establish XRD value. Failure to clear a gate is inconclusive or adverse,
> not evidence that the original unimplemented paired-KG/PIMA is impossible.
>
> Secondary: normalized terminal regret in percentage points of each feasible
> library's range, descriptive all-arm means, and cost-grid mean best-so-far regret.
> For cost-AUC use integer costs10..budget in bundled blocks and20..40 in the
> extra-cost block, after every arm's initialization is complete; carry forward
> the best observed value at each cost. This avoids charging nonexistent early
> paired observations. Raw terminal regret remains primary. Spectral reconstruction
> is not a success endpoint for this program.
> The cost-grid mean is a discrete mean over inclusive integer points with carried-
> forward best values; it is not a trapezoidal integral.
>
> ## Execution and stop rule
>
> One reviewed Locust replay call per block, ten starts maximum, overall Experiments
> 16 through25. Scientific design must pass plan review before each call; return
> reviewer revisions/questions to the designer for at most three passes. Stop and
> notify the researcher after three failed passes, at the cap, or on any technical
> or provenance failure. Preserve incomplete-job receipts and never submit a
> duplicate job to recover a broken connection. Analyze each verified result
> before the next design. Do not publish externally.

## Results

- **1** completed replay blocks using **0** new acquisitions
- Best observed `completed_trajectories` **528** at replay block 1 with `block=0`
- [Latest MLflow replay block](http://127.0.0.1:5002/#/experiments/6/runs/7c3b459f2e9b41608e1f080aaad24149)

## Results analysis

Analysis will be added when a proposal is reviewed for these results.

## Next steps

Use a proposal checkpoint to review the results and recommend a follow-up.


## Saved primary decision

```json
{
  "case": "native",
  "independent_libraries": 16,
  "starts_per_library": 3,
  "total_cost_budget": 40,
  "primary_metric": "Terminal best-observed simple regret in raw synthetic property-score units, lower better",
  "primary_contrasts": {
    "pca_ei": {
      "mean_raw_regret_hybrid_minus_control": 0.04620288106745464,
      "simultaneous_interval": [
        0.005522807498848252,
        0.10404310602989321
      ],
      "mean_normalized_difference_pp": 3.647545135759027,
      "normalized_simultaneous_interval_pp": [
        0.48255845679998577,
        8.120568755914693
      ]
    },
    "composition_ei": {
      "mean_raw_regret_hybrid_minus_control": 0.020288177815522737,
      "simultaneous_interval": [
        -0.019742864138385843,
        0.07465594499200354
      ],
      "mean_normalized_difference_pp": 1.5465763841321705,
      "normalized_simultaneous_interval_pp": [
        -1.80364077677186,
        5.772437268430681
      ]
    },
    "composition_ucb": {
      "mean_raw_regret_hybrid_minus_control": 0.02801350007040105,
      "simultaneous_interval": [
        -0.014558969555403402,
        0.08155688250053911
      ],
      "mean_normalized_difference_pp": 2.1010221335806802,
      "normalized_simultaneous_interval_pp": [
        -1.156766628260745,
        6.017709651706479
      ]
    },
    "maximin": {
      "mean_raw_regret_hybrid_minus_control": -0.18870425783887712,
      "simultaneous_interval": [
        -0.2738545569743935,
        -0.10171192658287428
      ],
      "mean_normalized_difference_pp": -16.362658324372795,
      "normalized_simultaneous_interval_pp": [
        -23.60886507408301,
        -8.82719065960924
      ]
    },
    "shuffled_hybrid": {
      "mean_raw_regret_hybrid_minus_control": -0.08216684778939035,
      "simultaneous_interval": [
        -0.15190566939054154,
        -0.023412823216697024
      ],
      "mean_normalized_difference_pp": -7.0771353129840335,
      "normalized_simultaneous_interval_pp": [
        -13.094382593200962,
        -2.0259063743895047
      ]
    },
    "random_feature_hybrid": {
      "mean_raw_regret_hybrid_minus_control": -0.14873653181112628,
      "simultaneous_interval": [
        -0.23765199576937135,
        -0.06785230519617554
      ],
      "mean_normalized_difference_pp": -12.432740010844359,
      "normalized_simultaneous_interval_pp": [
        -19.53370093022624,
        -5.88951896866646
      ]
    }
  },
  "primary_interval_family_size": 6,
  "raw_practical_margin": 0.02,
  "meaningful_gain_over_ei_baselines": false,
  "no_material_harm_against_ucb_and_maximin": false,
  "intact_attribution_gate": true,
  "within_block_adoption_gate": false,
  "native_validation_role": "initial efficacy",
  "decision_scope": "Reproducible native benefit requires both frozen native blocks to pass. Stress-case intervals are per-block exploratory; no program-wide FWER claim. This tests an alternating PCA-EI/ALC heuristic, not paired KG or PIMA.",
  "secondary_arm_means": {
    "composition_ei": {
      "mean_terminal_regret": 0.025914703251931907,
      "mean_normalized_terminal_regret_pp": 2.1009687516268567,
      "mean_cost_auc_regret_pp": 13.177119309027312
    },
    "composition_ucb": {
      "mean_terminal_regret": 0.018189380997053597,
      "mean_normalized_terminal_regret_pp": 1.546523002178347,
      "mean_cost_auc_regret_pp": 11.889954913717185
    },
    "maximin": {
      "mean_terminal_regret": 0.23490713890633177,
      "mean_normalized_terminal_regret_pp": 20.010203460131823,
      "mean_cost_auc_regret_pp": 32.47057281705572
    },
    "random": {
      "mean_terminal_regret": 0.2492384008798585,
      "mean_normalized_terminal_regret_pp": 20.981451348566267,
      "mean_cost_auc_regret_pp": 30.756896176474857
    },
    "pca_ei": {
      "mean_terminal_regret": 0.0,
      "mean_normalized_terminal_regret_pp": 0.0,
      "mean_cost_auc_regret_pp": 9.996784959282357
    },
    "pca_ucb": {
      "mean_terminal_regret": 0.0,
      "mean_normalized_terminal_regret_pp": 0.0,
      "mean_cost_auc_regret_pp": 9.491128062707764
    },
    "xrd_alc": {
      "mean_terminal_regret": 0.2548353913187764,
      "mean_normalized_terminal_regret_pp": 21.611814658540062,
      "mean_cost_auc_regret_pp": 29.591553227562486
    },
    "xrd_marginal": {
      "mean_terminal_regret": 0.2546605302255001,
      "mean_normalized_terminal_regret_pp": 21.460156155945647,
      "mean_cost_auc_regret_pp": 33.62524448699957
    },
    "hybrid": {
      "mean_terminal_regret": 0.04620288106745464,
      "mean_normalized_terminal_regret_pp": 3.647545135759027,
      "mean_cost_auc_regret_pp": 15.367809574123468
    },
    "shuffled_hybrid": {
      "mean_terminal_regret": 0.128369728856845,
      "mean_normalized_terminal_regret_pp": 10.724680448743058,
      "mean_cost_auc_regret_pp": 22.58082017559965
    },
    "random_feature_hybrid": {
      "mean_terminal_regret": 0.19493941287858094,
      "mean_normalized_terminal_regret_pp": 16.080285146603387,
      "mean_cost_auc_regret_pp": 27.154360439513656
    }
  },
  "cost_auc_definition": "Discrete mean over inclusive common integer cost points with carried-forward best values; not trapezoidal integration.",
  "cost_semantics": "Bundled paired query cost1 for all arms; composition arms ignore XRD",
  "calibration_scope": "Post-commitment unobserved-property diagnostics; GP intervals condition on predicted PCA features and exclude spectral-mapping uncertainty.",
  "pairing_audit": {
    "verified": true,
    "libraries": [
      "native-library-01",
      "native-library-02",
      "native-library-03",
      "native-library-04",
      "native-library-05",
      "native-library-06",
      "native-library-07",
      "native-library-08",
      "native-library-09",
      "native-library-10",
      "native-library-11",
      "native-library-12",
      "native-library-13",
      "native-library-14",
      "native-library-15",
      "native-library-16"
    ],
    "arms": [
      "composition_ei",
      "composition_ucb",
      "maximin",
      "random",
      "pca_ei",
      "pca_ucb",
      "xrd_alc",
      "xrd_marginal",
      "hybrid",
      "shuffled_hybrid",
      "random_feature_hybrid"
    ],
    "trajectories": 528,
    "commit_sha256": "7b3c50cdab9e5c0b21f100f9c9613e82cad86f489411bf3fe6e0629e414b23cb",
    "checks": [
      "matched starts and feasible pools",
      "no duplicate queries",
      "same initial intact spectral tuning",
      "equal total cost including initialization",
      "queried properties and spectrum hashes match truth",
      "regret evaluated only after histories were committed"
    ]
  },
  "library_diagnostics": {
    "native-library-01": {
      "structural_sd": 0.20189708867552877,
      "direct_sd": 0.024463881441113826,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "native-library-02": {
      "structural_sd": 0.21864845380011289,
      "direct_sd": 0.020712578627287037,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "native-library-03": {
      "structural_sd": 0.15564738399050473,
      "direct_sd": 0.01380326099982284,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "native-library-04": {
      "structural_sd": 0.17302299436144086,
      "direct_sd": 0.023047387637704666,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "native-library-05": {
      "structural_sd": 0.19917607723517958,
      "direct_sd": 0.023618104105977044,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "native-library-06": {
      "structural_sd": 0.28092362098274976,
      "direct_sd": 0.02480012092527021,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "native-library-07": {
      "structural_sd": 0.2584565739177567,
      "direct_sd": 0.021494328469618785,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "native-library-08": {
      "structural_sd": 0.20265445130676543,
      "direct_sd": 0.023989838184582873,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "native-library-09": {
      "structural_sd": 0.20947800608481632,
      "direct_sd": 0.014519031131764783,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "native-library-10": {
      "structural_sd": 0.20889122103760518,
      "direct_sd": 0.015705398830061397,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "native-library-11": {
      "structural_sd": 0.17058958782485556,
      "direct_sd": 0.034077220165249035,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "native-library-12": {
      "structural_sd": 0.21219807025829154,
      "direct_sd": 0.028531529315169515,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "native-library-13": {
      "structural_sd": 0.16027268304093842,
      "direct_sd": 0.01702468248422319,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "native-library-14": {
      "structural_sd": 0.22218231902403002,
      "direct_sd": 0.029850086597818848,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "native-library-15": {
      "structural_sd": 0.25671254339676686,
      "direct_sd": 0.046652230583710264,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "native-library-16": {
      "structural_sd": 0.27593205571902435,
      "direct_sd": 0.019719442845623963,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    }
  },
  "calibration_diagnostics": {
    "hybrid": {
      "mean_conditional_90pct_coverage": 0.8594002688054548,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "pca_ei": {
      "mean_conditional_90pct_coverage": 0.8817542834039949,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "composition_ei": {
      "mean_conditional_90pct_coverage": 0.9128408329326748,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "shuffled_hybrid": {
      "mean_conditional_90pct_coverage": 0.9070139829829392,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "random_feature_hybrid": {
      "mean_conditional_90pct_coverage": 0.8840630782231158,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    }
  }
}
```


## Saved factory interpretation

- No. The fixed policy alternating structure-informed expected improvement (EI) with integrated variance reduction (ALC) failed the adoption criterion in both required native blocks. At a total cost of 40, its mean terminal property regret exceeded that of EI using the same PCA surrogate by 0.0462 in the initial block (simultaneous interval 0.0055 to 0.1040) and 0.0046 in the independent replication (0.0000 to 0.0120). Both intervals exclude the required 0.02-unit hybrid improvement. Against composition-only EI, the differences were +0.0203 and −0.0110, with both intervals spanning zero.
- The native comparisons used matched starting rows and feasible pools across 11 policies, common initial tuning for intact spectra, and equal budgets including initialization. Each block used 16 independent synthetic libraries and three starts per library. A bundled property and XRD query cost one unit for every policy. The audit verified query values against simulation truth and evaluated regret after the acquisition histories were committed.
- Intact spectra helped the hybrid in both native blocks. Relative to shuffling spectra, they reduced mean terminal regret by 0.0822 initially and 0.1052 in replication. Relative to random features, the reductions were 0.1487 and 0.1260. All four simultaneous intervals excluded zero. The hybrid also beat maximin in both blocks. When spectra were generated independently of the property map, the spectrum-control intervals spanned zero and the hybrid had 0.1572 more regret than composition-only EI (0.0761 to 0.2524).
- All ten authorized replay blocks completed, and none met the adoption criterion. The short-budget block also found material harm versus PCA-EI at 20 bundled queries, with excess regret of 0.1516 (0.0549 to 0.2848). The restricted-pool block showed a different outcome: the hybrid, PCA-EI and composition-only EI all reached zero terminal regret. The budget is exhausted, and the two native results independently support the decision against adopting the fixed schedule.
