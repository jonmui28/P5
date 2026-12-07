# Experiment 19: Does the hybrid improve BO when structural contribution to property is reduced to one quarter?

- Experiment number: **19**
- Experiment key: `campaign:p5-bo-weak-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original local execution record: `runs/_program_pool/p5-bo-regret-ten-v1/p5-bo-weak-v1/runs/_campaigns/p5-bo-weak-v1/p5-bo-weak-v1.md`.

Original record SHA-256: `8752dbc10ce0ca624abfa8e8d2a1c668b160e92ce9bd3b6339e95f09bc5ad1cd`.


- Problem `p5-pima-voi-bo`
- Status `complete`
- Campaign charter (local execution artifact)

## Problem and hypothesis

Does the hybrid improve BO when structural contribution to property is reduced to one quarter?

## Experiment design

- Objective `maximize` the observed `completed_trajectories`
- Policy `fixed_schedule` with seed `19`
- Budget **1** archived-history replay blocks with **0** new acquisitions
- Observations `completed_trajectories`, `independent_libraries`, `virtual_queries`, `charged_virtual_cost`, `physical_measurements`
- Input `block` bounded by `[0, 1]`

### Protocol

> # Does the hybrid improve BO when structural contribution to property is reduced to one quarter?
>
> Registered block: weak.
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
- [Latest MLflow replay block](http://127.0.0.1:5002/#/experiments/6/runs/ff1cda6baa834356b86646a7d02deef1)

## Results analysis

Analysis will be added when a proposal is reviewed for these results.

## Next steps

Use a proposal checkpoint to review the results and recommend a follow-up.


## Saved primary decision

```json
{
  "case": "weak",
  "independent_libraries": 16,
  "starts_per_library": 3,
  "total_cost_budget": 40,
  "primary_metric": "Terminal best-observed simple regret in raw synthetic property-score units, lower better",
  "primary_contrasts": {
    "pca_ei": {
      "mean_raw_regret_hybrid_minus_control": 0.0019659581565431073,
      "simultaneous_interval": [
        5.262183578407601e-05,
        0.00515788367084551
      ],
      "mean_normalized_difference_pp": 0.6775539489168761,
      "normalized_simultaneous_interval_pp": [
        0.018061574687140123,
        1.7619666830904448
      ]
    },
    "composition_ei": {
      "mean_raw_regret_hybrid_minus_control": -0.003507586422684412,
      "simultaneous_interval": [
        -0.009386242911554711,
        0.0011640797388421807
      ],
      "mean_normalized_difference_pp": -1.221489204444986,
      "normalized_simultaneous_interval_pp": [
        -3.2913362061769567,
        0.3897005272621114
      ]
    },
    "composition_ucb": {
      "mean_raw_regret_hybrid_minus_control": -0.010885649692342306,
      "simultaneous_interval": [
        -0.03406583777621315,
        0.0002437715149879004
      ],
      "mean_normalized_difference_pp": -3.365811668158855,
      "normalized_simultaneous_interval_pp": [
        -10.617741623196197,
        0.08942628806464782
      ]
    },
    "maximin": {
      "mean_raw_regret_hybrid_minus_control": -0.06398566007671026,
      "simultaneous_interval": [
        -0.0912799606630845,
        -0.041309054691730455
      ],
      "mean_normalized_difference_pp": -21.176263644045626,
      "normalized_simultaneous_interval_pp": [
        -29.57338987873981,
        -13.906256000294048
      ]
    },
    "shuffled_hybrid": {
      "mean_raw_regret_hybrid_minus_control": -0.04172132458818472,
      "simultaneous_interval": [
        -0.07280689543098953,
        -0.022523242299464313
      ],
      "mean_normalized_difference_pp": -13.943052407139206,
      "normalized_simultaneous_interval_pp": [
        -24.053142921010085,
        -7.435171719055929
      ]
    },
    "random_feature_hybrid": {
      "mean_raw_regret_hybrid_minus_control": -0.04477388168392221,
      "simultaneous_interval": [
        -0.061117956434835294,
        -0.029405138861484034
      ],
      "mean_normalized_difference_pp": -14.9692764150921,
      "normalized_simultaneous_interval_pp": [
        -20.330718893863136,
        -9.823649217266528
      ]
    }
  },
  "primary_interval_family_size": 6,
  "raw_practical_margin": 0.02,
  "meaningful_gain_over_ei_baselines": false,
  "no_material_harm_against_ucb_and_maximin": true,
  "intact_attribution_gate": true,
  "within_block_adoption_gate": false,
  "native_validation_role": "exploratory stress/negative-control",
  "decision_scope": "Reproducible native benefit requires both frozen native blocks to pass. Stress-case intervals are per-block exploratory; no program-wide FWER claim. This tests an alternating PCA-EI/ALC heuristic, not paired KG or PIMA.",
  "secondary_arm_means": {
    "composition_ei": {
      "mean_terminal_regret": 0.00547354457922752,
      "mean_normalized_terminal_regret_pp": 1.8990431533618621,
      "mean_cost_auc_regret_pp": 14.528492450378502
    },
    "composition_ucb": {
      "mean_terminal_regret": 0.012851607848885413,
      "mean_normalized_terminal_regret_pp": 4.043365617075731,
      "mean_cost_auc_regret_pp": 14.27656628245169
    },
    "maximin": {
      "mean_terminal_regret": 0.06595161823325338,
      "mean_normalized_terminal_regret_pp": 21.853817592962507,
      "mean_cost_auc_regret_pp": 29.879992565484585
    },
    "random": {
      "mean_terminal_regret": 0.06273930696589816,
      "mean_normalized_terminal_regret_pp": 20.158067182568047,
      "mean_cost_auc_regret_pp": 28.612815566215318
    },
    "pca_ei": {
      "mean_terminal_regret": 0.0,
      "mean_normalized_terminal_regret_pp": 0.0,
      "mean_cost_auc_regret_pp": 9.069241465654152
    },
    "pca_ucb": {
      "mean_terminal_regret": 5.262183578407601e-05,
      "mean_normalized_terminal_regret_pp": 0.018061574687140123,
      "mean_cost_auc_regret_pp": 9.82045251151436
    },
    "xrd_alc": {
      "mean_terminal_regret": 0.06461061333764759,
      "mean_normalized_terminal_regret_pp": 20.756569856210184,
      "mean_cost_auc_regret_pp": 28.219397480396413
    },
    "xrd_marginal": {
      "mean_terminal_regret": 0.06423440974916081,
      "mean_normalized_terminal_regret_pp": 20.563914928671352,
      "mean_cost_auc_regret_pp": 30.078479835703053
    },
    "hybrid": {
      "mean_terminal_regret": 0.0019659581565431073,
      "mean_normalized_terminal_regret_pp": 0.6775539489168761,
      "mean_cost_auc_regret_pp": 15.274516872364918
    },
    "shuffled_hybrid": {
      "mean_terminal_regret": 0.04368728274472783,
      "mean_normalized_terminal_regret_pp": 14.620606356056083,
      "mean_cost_auc_regret_pp": 26.162343041095635
    },
    "random_feature_hybrid": {
      "mean_terminal_regret": 0.046739839840465314,
      "mean_normalized_terminal_regret_pp": 15.646830364008977,
      "mean_cost_auc_regret_pp": 23.860587132883282
    }
  },
  "cost_auc_definition": "Discrete mean over inclusive common integer cost points with carried-forward best values; not trapezoidal integration.",
  "cost_semantics": "Bundled paired query cost1 for all arms; composition arms ignore XRD",
  "calibration_scope": "Post-commitment unobserved-property diagnostics; GP intervals condition on predicted PCA features and exclude spectral-mapping uncertainty.",
  "pairing_audit": {
    "verified": true,
    "libraries": [
      "weak-library-01",
      "weak-library-02",
      "weak-library-03",
      "weak-library-04",
      "weak-library-05",
      "weak-library-06",
      "weak-library-07",
      "weak-library-08",
      "weak-library-09",
      "weak-library-10",
      "weak-library-11",
      "weak-library-12",
      "weak-library-13",
      "weak-library-14",
      "weak-library-15",
      "weak-library-16"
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
    "commit_sha256": "90977f08171c1fed4b1fcff98779fb7e4d6194217335a3ec29e8897f4584820b",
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
    "weak-library-01": {
      "structural_sd": 0.18505306784960449,
      "direct_sd": 0.03087233970020003,
      "structural_weight": 0.25,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "weak-library-02": {
      "structural_sd": 0.1925797571961801,
      "direct_sd": 0.03580503400993951,
      "structural_weight": 0.25,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "weak-library-03": {
      "structural_sd": 0.21418199101798477,
      "direct_sd": 0.03438204372004816,
      "structural_weight": 0.25,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "weak-library-04": {
      "structural_sd": 0.1810656706317351,
      "direct_sd": 0.028883060367575764,
      "structural_weight": 0.25,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "weak-library-05": {
      "structural_sd": 0.16453363406342872,
      "direct_sd": 0.022216248142849112,
      "structural_weight": 0.25,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "weak-library-06": {
      "structural_sd": 0.2836542818747251,
      "direct_sd": 0.019485819528860533,
      "structural_weight": 0.25,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "weak-library-07": {
      "structural_sd": 0.18659795620926975,
      "direct_sd": 0.02411752966211257,
      "structural_weight": 0.25,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "weak-library-08": {
      "structural_sd": 0.1938933939508381,
      "direct_sd": 0.028582237546350097,
      "structural_weight": 0.25,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "weak-library-09": {
      "structural_sd": 0.20190620431579298,
      "direct_sd": 0.02655982211170174,
      "structural_weight": 0.25,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "weak-library-10": {
      "structural_sd": 0.15350576460971277,
      "direct_sd": 0.03913841940028124,
      "structural_weight": 0.25,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "weak-library-11": {
      "structural_sd": 0.15730150440040577,
      "direct_sd": 0.024683992582087092,
      "structural_weight": 0.25,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "weak-library-12": {
      "structural_sd": 0.23160280044325013,
      "direct_sd": 0.02333497292570344,
      "structural_weight": 0.25,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "weak-library-13": {
      "structural_sd": 0.15848928757974448,
      "direct_sd": 0.017270292391207566,
      "structural_weight": 0.25,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "weak-library-14": {
      "structural_sd": 0.14967672467090382,
      "direct_sd": 0.014806771197885513,
      "structural_weight": 0.25,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "weak-library-15": {
      "structural_sd": 0.1802692657636808,
      "direct_sd": 0.012093615970545032,
      "structural_weight": 0.25,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "weak-library-16": {
      "structural_sd": 0.21627084712288722,
      "direct_sd": 0.02109845070281056,
      "structural_weight": 0.25,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    }
  },
  "calibration_diagnostics": {
    "hybrid": {
      "mean_conditional_90pct_coverage": 0.8748260777714644,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "pca_ei": {
      "mean_conditional_90pct_coverage": 0.8915535716887394,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "composition_ei": {
      "mean_conditional_90pct_coverage": 0.8798962294389323,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "shuffled_hybrid": {
      "mean_conditional_90pct_coverage": 0.9075380261375061,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "random_feature_hybrid": {
      "mean_conditional_90pct_coverage": 0.8911383437504554,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    }
  }
}
```


## Saved factory interpretation

- All ten authorized replay blocks completed, and none met the adoption criterion. The short-budget block also found material harm versus PCA-EI at 20 bundled queries, with excess regret of 0.1516 (0.0549 to 0.2848). The restricted-pool block showed a different outcome: the hybrid, PCA-EI and composition-only EI all reached zero terminal regret. The budget is exhausted, and the two native results independently support the decision against adopting the fixed schedule.
