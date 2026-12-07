# Experiment 21: Does spectral observation noise change the hybrid's property optimization performance?

- Experiment number: **21**
- Experiment key: `campaign:p5-bo-noise-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original local execution record: `runs/_program_pool/p5-bo-regret-ten-v1/p5-bo-noise-v1/runs/_campaigns/p5-bo-noise-v1/p5-bo-noise-v1.md`.

Original record SHA-256: `6cfacb464aefa435a04914163695cf248d9f65e9a9d7c5b2c30e214e997b3641`.


- Problem `p5-pima-voi-bo`
- Status `complete`
- Campaign charter (local execution artifact)

## Problem and hypothesis

Does spectral observation noise change the hybrid's property optimization performance?

## Experiment design

- Objective `maximize` the observed `completed_trajectories`
- Policy `fixed_schedule` with seed `21`
- Budget **1** archived-history replay blocks with **0** new acquisitions
- Observations `completed_trajectories`, `independent_libraries`, `virtual_queries`, `charged_virtual_cost`, `physical_measurements`
- Input `block` bounded by `[0, 1]`

### Protocol

> # Does spectral observation noise change the hybrid's property optimization performance?
>
> Registered block: noise.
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
- [Latest MLflow replay block](http://127.0.0.1:5002/#/experiments/6/runs/f404e23b40df4290b24ae392d261aac2)

## Results analysis

Analysis will be added when a proposal is reviewed for these results.

## Next steps

Use a proposal checkpoint to review the results and recommend a follow-up.


## Saved primary decision

```json
{
  "case": "noise",
  "independent_libraries": 16,
  "starts_per_library": 3,
  "total_cost_budget": 40,
  "primary_metric": "Terminal best-observed simple regret in raw synthetic property-score units, lower better",
  "primary_contrasts": {
    "pca_ei": {
      "mean_raw_regret_hybrid_minus_control": 0.007986295893104636,
      "simultaneous_interval": [
        0.0,
        0.02434311762634619
      ],
      "mean_normalized_difference_pp": 0.7180220937687904,
      "normalized_simultaneous_interval_pp": [
        0.0,
        2.1973964105058794
      ]
    },
    "composition_ei": {
      "mean_raw_regret_hybrid_minus_control": -0.0017208965276454724,
      "simultaneous_interval": [
        -0.021966069484692246,
        0.017917411671584997
      ],
      "mean_normalized_difference_pp": -0.13251850375106586,
      "normalized_simultaneous_interval_pp": [
        -1.9066692362627193,
        1.6210816192291624
      ]
    },
    "composition_ucb": {
      "mean_raw_regret_hybrid_minus_control": -0.0016917000264420699,
      "simultaneous_interval": [
        -0.02851714938722811,
        0.022004176782135686
      ],
      "mean_normalized_difference_pp": -0.144178089277324,
      "normalized_simultaneous_interval_pp": [
        -2.67105274042977,
        1.9844637850329085
      ]
    },
    "maximin": {
      "mean_raw_regret_hybrid_minus_control": -0.3167061325413188,
      "simultaneous_interval": [
        -0.4571884267680583,
        -0.18870141180986394
      ],
      "mean_normalized_difference_pp": -26.798337279837938,
      "normalized_simultaneous_interval_pp": [
        -38.17470661170389,
        -15.74378349330733
      ]
    },
    "shuffled_hybrid": {
      "mean_raw_regret_hybrid_minus_control": -0.18204819213407736,
      "simultaneous_interval": [
        -0.26968618984851855,
        -0.09711423582459557
      ],
      "mean_normalized_difference_pp": -14.919144882253526,
      "normalized_simultaneous_interval_pp": [
        -21.108810139983984,
        -8.276507069891327
      ]
    },
    "random_feature_hybrid": {
      "mean_raw_regret_hybrid_minus_control": -0.20205634924600985,
      "simultaneous_interval": [
        -0.33007187297815077,
        -0.09008447016711138
      ],
      "mean_normalized_difference_pp": -17.09658964096486,
      "normalized_simultaneous_interval_pp": [
        -26.363710509279255,
        -7.89800657633424
      ]
    }
  },
  "primary_interval_family_size": 6,
  "raw_practical_margin": 0.02,
  "meaningful_gain_over_ei_baselines": false,
  "no_material_harm_against_ucb_and_maximin": false,
  "intact_attribution_gate": true,
  "within_block_adoption_gate": false,
  "native_validation_role": "exploratory stress/negative-control",
  "decision_scope": "Reproducible native benefit requires both frozen native blocks to pass. Stress-case intervals are per-block exploratory; no program-wide FWER claim. This tests an alternating PCA-EI/ALC heuristic, not paired KG or PIMA.",
  "secondary_arm_means": {
    "composition_ei": {
      "mean_terminal_regret": 0.009707192420750108,
      "mean_normalized_terminal_regret_pp": 0.8505405975198564,
      "mean_cost_auc_regret_pp": 13.111921806793044
    },
    "composition_ucb": {
      "mean_terminal_regret": 0.009677995919546706,
      "mean_normalized_terminal_regret_pp": 0.8622001830461146,
      "mean_cost_auc_regret_pp": 13.669044040516063
    },
    "maximin": {
      "mean_terminal_regret": 0.3246924284344234,
      "mean_normalized_terminal_regret_pp": 27.51635937360673,
      "mean_cost_auc_regret_pp": 35.005117703599424
    },
    "random": {
      "mean_terminal_regret": 0.40196612846863133,
      "mean_normalized_terminal_regret_pp": 33.96978694367903,
      "mean_cost_auc_regret_pp": 42.123464595821126
    },
    "pca_ei": {
      "mean_terminal_regret": 0.0,
      "mean_normalized_terminal_regret_pp": 0.0,
      "mean_cost_auc_regret_pp": 10.052185112577122
    },
    "pca_ucb": {
      "mean_terminal_regret": 0.0,
      "mean_normalized_terminal_regret_pp": 0.0,
      "mean_cost_auc_regret_pp": 9.275584605088628
    },
    "xrd_alc": {
      "mean_terminal_regret": 0.3175233937177447,
      "mean_normalized_terminal_regret_pp": 26.10270116144148,
      "mean_cost_auc_regret_pp": 36.91415918310913
    },
    "xrd_marginal": {
      "mean_terminal_regret": 0.4156867741064388,
      "mean_normalized_terminal_regret_pp": 34.674612263335,
      "mean_cost_auc_regret_pp": 42.8614364021563
    },
    "hybrid": {
      "mean_terminal_regret": 0.007986295893104636,
      "mean_normalized_terminal_regret_pp": 0.7180220937687904,
      "mean_cost_auc_regret_pp": 14.206820373573882
    },
    "shuffled_hybrid": {
      "mean_terminal_regret": 0.19003448802718198,
      "mean_normalized_terminal_regret_pp": 15.637166976022318,
      "mean_cost_auc_regret_pp": 29.96373906578223
    },
    "random_feature_hybrid": {
      "mean_terminal_regret": 0.21004264513911447,
      "mean_normalized_terminal_regret_pp": 17.814611734733653,
      "mean_cost_auc_regret_pp": 31.021077290474853
    }
  },
  "cost_auc_definition": "Discrete mean over inclusive common integer cost points with carried-forward best values; not trapezoidal integration.",
  "cost_semantics": "Bundled paired query cost1 for all arms; composition arms ignore XRD",
  "calibration_scope": "Post-commitment unobserved-property diagnostics; GP intervals condition on predicted PCA features and exclude spectral-mapping uncertainty.",
  "pairing_audit": {
    "verified": true,
    "libraries": [
      "noise-library-01",
      "noise-library-02",
      "noise-library-03",
      "noise-library-04",
      "noise-library-05",
      "noise-library-06",
      "noise-library-07",
      "noise-library-08",
      "noise-library-09",
      "noise-library-10",
      "noise-library-11",
      "noise-library-12",
      "noise-library-13",
      "noise-library-14",
      "noise-library-15",
      "noise-library-16"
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
    "commit_sha256": "035596cdcd5d102ea8a66c3851f612022365eaa0791fb00cb6bad22ecef87523",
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
    "noise-library-01": {
      "structural_sd": 0.25237608540519857,
      "direct_sd": 0.037213468145088184,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.000590554657450783,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "noise-library-02": {
      "structural_sd": 0.17524724763520527,
      "direct_sd": 0.010004078884812008,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.000590554657450783,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "noise-library-03": {
      "structural_sd": 0.2575579644122507,
      "direct_sd": 0.01741371429810694,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.000590554657450783,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "noise-library-04": {
      "structural_sd": 0.15733107693902149,
      "direct_sd": 0.026551953681961938,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.000590554657450783,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "noise-library-05": {
      "structural_sd": 0.20423144564512596,
      "direct_sd": 0.025895612381243573,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.000590554657450783,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "noise-library-06": {
      "structural_sd": 0.25308664259874464,
      "direct_sd": 0.026813510076912163,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.000590554657450783,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "noise-library-07": {
      "structural_sd": 0.1563805228530061,
      "direct_sd": 0.028147232116743696,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.000590554657450783,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "noise-library-08": {
      "structural_sd": 0.23981355333602186,
      "direct_sd": 0.03819229931477635,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.000590554657450783,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "noise-library-09": {
      "structural_sd": 0.12778927450821342,
      "direct_sd": 0.017741158951997342,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.000590554657450783,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "noise-library-10": {
      "structural_sd": 0.21487536927575196,
      "direct_sd": 0.02554753880895041,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.000590554657450783,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "noise-library-11": {
      "structural_sd": 0.19974144208949582,
      "direct_sd": 0.018695567535525,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.000590554657450783,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "noise-library-12": {
      "structural_sd": 0.11714548238307482,
      "direct_sd": 0.01769355412979081,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.000590554657450783,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "noise-library-13": {
      "structural_sd": 0.1454012979657134,
      "direct_sd": 0.03509468899332466,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.000590554657450783,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "noise-library-14": {
      "structural_sd": 0.3590313289543337,
      "direct_sd": 0.02849179159105248,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.000590554657450783,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "noise-library-15": {
      "structural_sd": 0.1865697827554038,
      "direct_sd": 0.022630445832171404,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.000590554657450783,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "noise-library-16": {
      "structural_sd": 0.22858004758350645,
      "direct_sd": 0.019674815087675025,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.000590554657450783,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    }
  },
  "calibration_diagnostics": {
    "hybrid": {
      "mean_conditional_90pct_coverage": 0.8813991542462519,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "pca_ei": {
      "mean_conditional_90pct_coverage": 0.8934885703046462,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "composition_ei": {
      "mean_conditional_90pct_coverage": 0.9080028810991156,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "shuffled_hybrid": {
      "mean_conditional_90pct_coverage": 0.9083111149962848,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "random_feature_hybrid": {
      "mean_conditional_90pct_coverage": 0.8992234509084023,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    }
  }
}
```


## Saved factory interpretation

- All ten authorized replay blocks completed, and none met the adoption criterion. The short-budget block also found material harm versus PCA-EI at 20 bundled queries, with excess regret of 0.1516 (0.0549 to 0.2848). The restricted-pool block showed a different outcome: the hybrid, PCA-EI and composition-only EI all reached zero terminal regret. The budget is exhausted, and the two native results independently support the decision against adopting the fixed schedule.
