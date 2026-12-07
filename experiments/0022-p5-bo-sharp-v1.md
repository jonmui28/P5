# Experiment 22: How does a sharper phase/property landscape affect the hybrid's BO performance?

- Experiment number: **22**
- Experiment key: `campaign:p5-bo-sharp-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original local execution record: `runs/_program_pool/p5-bo-regret-ten-v1/p5-bo-sharp-v1/runs/_campaigns/p5-bo-sharp-v1/p5-bo-sharp-v1.md`.

Original record SHA-256: `d78cd4d91b088f38fa53db5712a2e6c6fcf33172feb8cd47051af8f6fe417045`.


- Problem `p5-pima-voi-bo`
- Status `complete`
- Campaign charter (local execution artifact)

## Problem and hypothesis

How does a sharper phase/property landscape affect the hybrid's BO performance?

## Experiment design

- Objective `maximize` the observed `completed_trajectories`
- Policy `fixed_schedule` with seed `22`
- Budget **1** archived-history replay blocks with **0** new acquisitions
- Observations `completed_trajectories`, `independent_libraries`, `virtual_queries`, `charged_virtual_cost`, `physical_measurements`
- Input `block` bounded by `[0, 1]`

### Protocol

> # How does a sharper phase/property landscape affect the hybrid's BO performance?
>
> Registered block: sharp.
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
- [Latest MLflow replay block](http://127.0.0.1:5002/#/experiments/6/runs/e621ff218c214ea8b3175518a2889b18)

## Results analysis

Analysis will be added when a proposal is reviewed for these results.

## Next steps

Use a proposal checkpoint to review the results and recommend a follow-up.


## Saved primary decision

```json
{
  "case": "sharp",
  "independent_libraries": 16,
  "starts_per_library": 3,
  "total_cost_budget": 40,
  "primary_metric": "Terminal best-observed simple regret in raw synthetic property-score units, lower better",
  "primary_contrasts": {
    "pca_ei": {
      "mean_raw_regret_hybrid_minus_control": 0.013160028920977616,
      "simultaneous_interval": [
        0.0,
        0.033713216911281596
      ],
      "mean_normalized_difference_pp": 1.366771621113853,
      "normalized_simultaneous_interval_pp": [
        0.0,
        3.4946740422789238
      ]
    },
    "composition_ei": {
      "mean_raw_regret_hybrid_minus_control": -0.015786978989287968,
      "simultaneous_interval": [
        -0.06344155433960942,
        0.01880613710111547
      ],
      "mean_normalized_difference_pp": -1.1686600778926954,
      "normalized_simultaneous_interval_pp": [
        -5.3569039474576226,
        2.120016168940417
      ]
    },
    "composition_ucb": {
      "mean_raw_regret_hybrid_minus_control": -0.019254336067799117,
      "simultaneous_interval": [
        -0.10362260435133515,
        0.02263918396293432
      ],
      "mean_normalized_difference_pp": -1.4101407031700484,
      "normalized_simultaneous_interval_pp": [
        -8.775125006877435,
        2.51501702202607
      ]
    },
    "maximin": {
      "mean_raw_regret_hybrid_minus_control": -0.2405440925996546,
      "simultaneous_interval": [
        -0.32415663044327137,
        -0.1703971795339097
      ],
      "mean_normalized_difference_pp": -23.41201585615474,
      "normalized_simultaneous_interval_pp": [
        -31.330385962722232,
        -16.677940307574566
      ]
    },
    "shuffled_hybrid": {
      "mean_raw_regret_hybrid_minus_control": -0.15341004160820293,
      "simultaneous_interval": [
        -0.2748442936138552,
        -0.06022863421246857
      ],
      "mean_normalized_difference_pp": -13.750914257216973,
      "normalized_simultaneous_interval_pp": [
        -23.02349818271034,
        -6.0369131000856235
      ]
    },
    "random_feature_hybrid": {
      "mean_raw_regret_hybrid_minus_control": -0.15227158836683297,
      "simultaneous_interval": [
        -0.24642401829746274,
        -0.07248670267539462
      ],
      "mean_normalized_difference_pp": -14.767145431853802,
      "normalized_simultaneous_interval_pp": [
        -23.174895383080603,
        -7.155025571292161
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
      "mean_terminal_regret": 0.028947007910265585,
      "mean_normalized_terminal_regret_pp": 2.535431699006548,
      "mean_cost_auc_regret_pp": 15.159327535589938
    },
    "composition_ucb": {
      "mean_terminal_regret": 0.03241436498877673,
      "mean_normalized_terminal_regret_pp": 2.7769123242839013,
      "mean_cost_auc_regret_pp": 15.353819824100135
    },
    "maximin": {
      "mean_terminal_regret": 0.2537041215206322,
      "mean_normalized_terminal_regret_pp": 24.77878747726859,
      "mean_cost_auc_regret_pp": 38.25281613044394
    },
    "random": {
      "mean_terminal_regret": 0.24441615115311313,
      "mean_normalized_terminal_regret_pp": 23.95096130219259,
      "mean_cost_auc_regret_pp": 39.84456130334556
    },
    "pca_ei": {
      "mean_terminal_regret": 0.0,
      "mean_normalized_terminal_regret_pp": 0.0,
      "mean_cost_auc_regret_pp": 11.722492512316641
    },
    "pca_ucb": {
      "mean_terminal_regret": 0.0,
      "mean_normalized_terminal_regret_pp": 0.0,
      "mean_cost_auc_regret_pp": 11.075140082615997
    },
    "xrd_alc": {
      "mean_terminal_regret": 0.2111088221293575,
      "mean_normalized_terminal_regret_pp": 19.695692239475182,
      "mean_cost_auc_regret_pp": 31.820493431959303
    },
    "xrd_marginal": {
      "mean_terminal_regret": 0.3532632126474372,
      "mean_normalized_terminal_regret_pp": 33.35237579912052,
      "mean_cost_auc_regret_pp": 45.42515821789368
    },
    "hybrid": {
      "mean_terminal_regret": 0.013160028920977616,
      "mean_normalized_terminal_regret_pp": 1.366771621113853,
      "mean_cost_auc_regret_pp": 20.113075099102073
    },
    "shuffled_hybrid": {
      "mean_terminal_regret": 0.16657007052918055,
      "mean_normalized_terminal_regret_pp": 15.117685878330828,
      "mean_cost_auc_regret_pp": 28.371264372874283
    },
    "random_feature_hybrid": {
      "mean_terminal_regret": 0.16543161728781058,
      "mean_normalized_terminal_regret_pp": 16.133917052967654,
      "mean_cost_auc_regret_pp": 30.295141330572875
    }
  },
  "cost_auc_definition": "Discrete mean over inclusive common integer cost points with carried-forward best values; not trapezoidal integration.",
  "cost_semantics": "Bundled paired query cost1 for all arms; composition arms ignore XRD",
  "calibration_scope": "Post-commitment unobserved-property diagnostics; GP intervals condition on predicted PCA features and exclude spectral-mapping uncertainty.",
  "pairing_audit": {
    "verified": true,
    "libraries": [
      "sharp-library-01",
      "sharp-library-02",
      "sharp-library-03",
      "sharp-library-04",
      "sharp-library-05",
      "sharp-library-06",
      "sharp-library-07",
      "sharp-library-08",
      "sharp-library-09",
      "sharp-library-10",
      "sharp-library-11",
      "sharp-library-12",
      "sharp-library-13",
      "sharp-library-14",
      "sharp-library-15",
      "sharp-library-16"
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
    "commit_sha256": "a9854dec27494399ab980065f3ec483d5aac375eb7f8fb362b80eefaef39fc3f",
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
    "sharp-library-01": {
      "structural_sd": 0.1716176497777079,
      "direct_sd": 0.021413393528866346,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177,
      "sharpness_slope_ratio": 1.3549552193691223
    },
    "sharp-library-02": {
      "structural_sd": 0.2115390598178202,
      "direct_sd": 0.027142433507524686,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177,
      "sharpness_slope_ratio": 1.51306677557452
    },
    "sharp-library-03": {
      "structural_sd": 0.14427091984669455,
      "direct_sd": 0.028099531320332632,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177,
      "sharpness_slope_ratio": 1.0826044976223703
    },
    "sharp-library-04": {
      "structural_sd": 0.10184943394545674,
      "direct_sd": 0.03662609748003724,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177,
      "sharpness_slope_ratio": 1.2359250354918099
    },
    "sharp-library-05": {
      "structural_sd": 0.17520330994485295,
      "direct_sd": 0.017638969954009234,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177,
      "sharpness_slope_ratio": 1.3062253063754128
    },
    "sharp-library-06": {
      "structural_sd": 0.1091675203877538,
      "direct_sd": 0.03173694574063109,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177,
      "sharpness_slope_ratio": 1.1662321917238865
    },
    "sharp-library-07": {
      "structural_sd": 0.11689886674407932,
      "direct_sd": 0.029006065571765566,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177,
      "sharpness_slope_ratio": 1.1170929155524973
    },
    "sharp-library-08": {
      "structural_sd": 0.305641179950548,
      "direct_sd": 0.02335925129304919,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177,
      "sharpness_slope_ratio": 1.3865092488421513
    },
    "sharp-library-09": {
      "structural_sd": 0.10317014514732156,
      "direct_sd": 0.02144409535467283,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177,
      "sharpness_slope_ratio": 1.0326359881062763
    },
    "sharp-library-10": {
      "structural_sd": 0.16578335869126393,
      "direct_sd": 0.011182656114794019,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177,
      "sharpness_slope_ratio": 1.2028137163244572
    },
    "sharp-library-11": {
      "structural_sd": 0.20917594255783173,
      "direct_sd": 0.023020332983865792,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177,
      "sharpness_slope_ratio": 1.2762491687848485
    },
    "sharp-library-12": {
      "structural_sd": 0.15516234837320053,
      "direct_sd": 0.033572613737192204,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177,
      "sharpness_slope_ratio": 1.4508631120900022
    },
    "sharp-library-13": {
      "structural_sd": 0.10264980505798628,
      "direct_sd": 0.0334967108028985,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177,
      "sharpness_slope_ratio": 0.9427581625045208
    },
    "sharp-library-14": {
      "structural_sd": 0.16588124350791475,
      "direct_sd": 0.018489189614609772,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177,
      "sharpness_slope_ratio": 1.3772237624432766
    },
    "sharp-library-15": {
      "structural_sd": 0.16357830035135454,
      "direct_sd": 0.026471037836489797,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177,
      "sharpness_slope_ratio": 1.1664121118040771
    },
    "sharp-library-16": {
      "structural_sd": 0.1652769237597929,
      "direct_sd": 0.018610659689913735,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177,
      "sharpness_slope_ratio": 0.9315723180671147
    }
  },
  "calibration_diagnostics": {
    "hybrid": {
      "mean_conditional_90pct_coverage": 0.8601360235732912,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "pca_ei": {
      "mean_conditional_90pct_coverage": 0.8802850503372817,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "composition_ei": {
      "mean_conditional_90pct_coverage": 0.9104223123096871,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "shuffled_hybrid": {
      "mean_conditional_90pct_coverage": 0.9208908824686394,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "random_feature_hybrid": {
      "mean_conditional_90pct_coverage": 0.904320920203389,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    }
  },
  "sharpness_manipulation": {
    "median_slope_ratio": 1.2193693759081334,
    "passed": true,
    "limit": "Attribute outcomes to increased sharpness only if this diagnostic passes; the property landscape changes with the phase map."
  }
}
```


## Saved factory interpretation

- All ten authorized replay blocks completed, and none met the adoption criterion. The short-budget block also found material harm versus PCA-EI at 20 bundled queries, with excess regret of 0.1516 (0.0549 to 0.2848). The restricted-pool block showed a different outcome: the hybrid, PCA-EI and composition-only EI all reached zero terminal regret. The budget is exhausted, and the two native results independently support the decision against adopting the fixed schedule.
