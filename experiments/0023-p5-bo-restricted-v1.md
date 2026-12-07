# Experiment 23: Does the hybrid improve BO within a restricted, common feasible candidate pool?

- Experiment number: **23**
- Experiment key: `campaign:p5-bo-restricted-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original local execution record: `runs/_program_pool/p5-bo-regret-ten-v1/p5-bo-restricted-v1/runs/_campaigns/p5-bo-restricted-v1/p5-bo-restricted-v1.md`.

Original record SHA-256: `60730576503bb7dcfd3c4b084bc6c2ac67b6cb795bf5def79f4d4ff470cfcc22`.


- Problem `p5-pima-voi-bo`
- Status `complete`
- Campaign charter (local execution artifact)

## Problem and hypothesis

Does the hybrid improve BO within a restricted, common feasible candidate pool?

## Experiment design

- Objective `maximize` the observed `completed_trajectories`
- Policy `fixed_schedule` with seed `23`
- Budget **1** archived-history replay blocks with **0** new acquisitions
- Observations `completed_trajectories`, `independent_libraries`, `virtual_queries`, `charged_virtual_cost`, `physical_measurements`
- Input `block` bounded by `[0, 1]`

### Protocol

> # Does the hybrid improve BO within a restricted, common feasible candidate pool?
>
> Registered block: restricted.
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
- [Latest MLflow replay block](http://127.0.0.1:5002/#/experiments/6/runs/0f837d1b135147209172ec37668b821a)

## Results analysis

Analysis will be added when a proposal is reviewed for these results.

## Next steps

Use a proposal checkpoint to review the results and recommend a follow-up.


## Saved primary decision

```json
{
  "case": "restricted",
  "independent_libraries": 16,
  "starts_per_library": 3,
  "total_cost_budget": 40,
  "primary_metric": "Terminal best-observed simple regret in raw synthetic property-score units, lower better",
  "primary_contrasts": {
    "pca_ei": {
      "mean_raw_regret_hybrid_minus_control": 0.0,
      "simultaneous_interval": [
        0.0,
        0.0
      ],
      "mean_normalized_difference_pp": 0.0,
      "normalized_simultaneous_interval_pp": [
        0.0,
        0.0
      ]
    },
    "composition_ei": {
      "mean_raw_regret_hybrid_minus_control": 0.0,
      "simultaneous_interval": [
        0.0,
        0.0
      ],
      "mean_normalized_difference_pp": 0.0,
      "normalized_simultaneous_interval_pp": [
        0.0,
        0.0
      ]
    },
    "composition_ucb": {
      "mean_raw_regret_hybrid_minus_control": 0.0,
      "simultaneous_interval": [
        0.0,
        0.0
      ],
      "mean_normalized_difference_pp": 0.0,
      "normalized_simultaneous_interval_pp": [
        0.0,
        0.0
      ]
    },
    "maximin": {
      "mean_raw_regret_hybrid_minus_control": -0.07973181028930633,
      "simultaneous_interval": [
        -0.14191275468632517,
        -0.027403448318046034
      ],
      "mean_normalized_difference_pp": -7.652336656142584,
      "normalized_simultaneous_interval_pp": [
        -13.347527780435577,
        -2.798411027069383
      ]
    },
    "shuffled_hybrid": {
      "mean_raw_regret_hybrid_minus_control": -0.05250090587897219,
      "simultaneous_interval": [
        -0.1233774116189659,
        -0.00990589694259238
      ],
      "mean_normalized_difference_pp": -4.609795840549194,
      "normalized_simultaneous_interval_pp": [
        -9.98963372410511,
        -0.9834025180252612
      ]
    },
    "random_feature_hybrid": {
      "mean_raw_regret_hybrid_minus_control": -0.06799017826640012,
      "simultaneous_interval": [
        -0.11537657680499759,
        -0.027794200874455516
      ],
      "mean_normalized_difference_pp": -6.258506567767271,
      "normalized_simultaneous_interval_pp": [
        -10.133212905236517,
        -2.7064716965611773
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
      "mean_terminal_regret": 0.0,
      "mean_normalized_terminal_regret_pp": 0.0,
      "mean_cost_auc_regret_pp": 7.812906557852411
    },
    "composition_ucb": {
      "mean_terminal_regret": 0.0,
      "mean_normalized_terminal_regret_pp": 0.0,
      "mean_cost_auc_regret_pp": 7.305016800164416
    },
    "maximin": {
      "mean_terminal_regret": 0.07973181028930633,
      "mean_normalized_terminal_regret_pp": 7.652336656142584,
      "mean_cost_auc_regret_pp": 17.689491794629816
    },
    "random": {
      "mean_terminal_regret": 0.08156330613007372,
      "mean_normalized_terminal_regret_pp": 7.738759098024358,
      "mean_cost_auc_regret_pp": 18.21232212557428
    },
    "pca_ei": {
      "mean_terminal_regret": 0.0,
      "mean_normalized_terminal_regret_pp": 0.0,
      "mean_cost_auc_regret_pp": 5.109281645406804
    },
    "pca_ucb": {
      "mean_terminal_regret": 0.0,
      "mean_normalized_terminal_regret_pp": 0.0,
      "mean_cost_auc_regret_pp": 5.174901620139972
    },
    "xrd_alc": {
      "mean_terminal_regret": 0.12435950827314296,
      "mean_normalized_terminal_regret_pp": 11.182578462262377,
      "mean_cost_auc_regret_pp": 22.364558522774033
    },
    "xrd_marginal": {
      "mean_terminal_regret": 0.12191004410103995,
      "mean_normalized_terminal_regret_pp": 11.775952533951841,
      "mean_cost_auc_regret_pp": 24.501966144234945
    },
    "hybrid": {
      "mean_terminal_regret": 0.0,
      "mean_normalized_terminal_regret_pp": 0.0,
      "mean_cost_auc_regret_pp": 8.692045670720411
    },
    "shuffled_hybrid": {
      "mean_terminal_regret": 0.05250090587897219,
      "mean_normalized_terminal_regret_pp": 4.609795840549194,
      "mean_cost_auc_regret_pp": 15.1559067293394
    },
    "random_feature_hybrid": {
      "mean_terminal_regret": 0.06799017826640012,
      "mean_normalized_terminal_regret_pp": 6.258506567767271,
      "mean_cost_auc_regret_pp": 16.6768658506693
    }
  },
  "cost_auc_definition": "Discrete mean over inclusive common integer cost points with carried-forward best values; not trapezoidal integration.",
  "cost_semantics": "Bundled paired query cost1 for all arms; composition arms ignore XRD",
  "calibration_scope": "Post-commitment unobserved-property diagnostics; GP intervals condition on predicted PCA features and exclude spectral-mapping uncertainty.",
  "pairing_audit": {
    "verified": true,
    "libraries": [
      "restricted-library-01",
      "restricted-library-02",
      "restricted-library-03",
      "restricted-library-04",
      "restricted-library-05",
      "restricted-library-06",
      "restricted-library-07",
      "restricted-library-08",
      "restricted-library-09",
      "restricted-library-10",
      "restricted-library-11",
      "restricted-library-12",
      "restricted-library-13",
      "restricted-library-14",
      "restricted-library-15",
      "restricted-library-16"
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
    "commit_sha256": "c0191027c5ad93661940006988f54c0c5adf6789cae7c7febb47a22a88ea48f6",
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
    "restricted-library-01": {
      "structural_sd": 0.20623974412710064,
      "direct_sd": 0.023376391240682085,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 89
    },
    "restricted-library-02": {
      "structural_sd": 0.18663304678312084,
      "direct_sd": 0.018172477195582938,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 89
    },
    "restricted-library-03": {
      "structural_sd": 0.21258375545085864,
      "direct_sd": 0.009951313258036892,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 89
    },
    "restricted-library-04": {
      "structural_sd": 0.198930053172052,
      "direct_sd": 0.035205322070278676,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 89
    },
    "restricted-library-05": {
      "structural_sd": 0.19875297628666644,
      "direct_sd": 0.012958003995174683,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 89
    },
    "restricted-library-06": {
      "structural_sd": 0.20565708288670556,
      "direct_sd": 0.039900218421604176,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 89
    },
    "restricted-library-07": {
      "structural_sd": 0.16792976387073122,
      "direct_sd": 0.024012571307252126,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 89
    },
    "restricted-library-08": {
      "structural_sd": 0.19892097226887984,
      "direct_sd": 0.02171129034253659,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 89
    },
    "restricted-library-09": {
      "structural_sd": 0.2285447000783905,
      "direct_sd": 0.03577739721253779,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 89
    },
    "restricted-library-10": {
      "structural_sd": 0.1714407296601214,
      "direct_sd": 0.02459353003698212,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 89
    },
    "restricted-library-11": {
      "structural_sd": 0.21610591579923474,
      "direct_sd": 0.02530329699013504,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 89
    },
    "restricted-library-12": {
      "structural_sd": 0.20725994590454536,
      "direct_sd": 0.027581027475116465,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 89
    },
    "restricted-library-13": {
      "structural_sd": 0.17337094487727775,
      "direct_sd": 0.016697264337191424,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 89
    },
    "restricted-library-14": {
      "structural_sd": 0.16378595031352464,
      "direct_sd": 0.016883209255738392,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 89
    },
    "restricted-library-15": {
      "structural_sd": 0.2635443217430547,
      "direct_sd": 0.0186127670477539,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 89
    },
    "restricted-library-16": {
      "structural_sd": 0.21555710333453176,
      "direct_sd": 0.01954821339625443,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 89
    }
  },
  "calibration_diagnostics": {
    "hybrid": {
      "mean_conditional_90pct_coverage": 0.8766038060793937,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "pca_ei": {
      "mean_conditional_90pct_coverage": 0.8980748945147679,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "composition_ei": {
      "mean_conditional_90pct_coverage": 0.9361464522517867,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "shuffled_hybrid": {
      "mean_conditional_90pct_coverage": 0.9212924093688107,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "random_feature_hybrid": {
      "mean_conditional_90pct_coverage": 0.9032361362266424,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    }
  }
}
```


## Saved factory interpretation

- All ten authorized replay blocks completed, and none met the adoption criterion. The short-budget block also found material harm versus PCA-EI at 20 bundled queries, with excess regret of 0.1516 (0.0549 to 0.2848). The restricted-pool block showed a different outcome: the hybrid, PCA-EI and composition-only EI all reached zero terminal regret. The budget is exhausted, and the two native results independently support the decision against adopting the fixed schedule.
