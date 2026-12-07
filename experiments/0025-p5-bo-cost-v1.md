# Experiment 25: Does the hybrid remain useful when XRD costs an additional unit, including initialization?

- Experiment number: **25**
- Experiment key: `campaign:p5-bo-cost-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original local execution record: `runs/_program_pool/p5-bo-regret-ten-v1/p5-bo-cost-v1/runs/_campaigns/p5-bo-cost-v1/p5-bo-cost-v1.md`.

Original record SHA-256: `0ebbe1abcf06cb18ff7bba5e4342ba05565472674613ac4118fe8b34a51624b1`.


- Problem `p5-pima-voi-bo`
- Status `complete`
- Campaign charter (local execution artifact)

## Problem and hypothesis

Does the hybrid remain useful when XRD costs an additional unit, including initialization?

## Experiment design

- Objective `maximize` the observed `completed_trajectories`
- Policy `fixed_schedule` with seed `25`
- Budget **1** archived-history replay blocks with **0** new acquisitions
- Observations `completed_trajectories`, `independent_libraries`, `virtual_queries`, `charged_virtual_cost`, `physical_measurements`
- Input `block` bounded by `[0, 1]`

### Protocol

> # Does the hybrid remain useful when XRD costs an additional unit, including initialization?
>
> Registered block: cost.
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
- [Latest MLflow replay block](http://127.0.0.1:5002/#/experiments/6/runs/bea73c6a445b44ccb0337235f0a94e74)

## Results analysis

Analysis will be added when a proposal is reviewed for these results.

## Next steps

Use a proposal checkpoint to review the results and recommend a follow-up.


## Saved primary decision

```json
{
  "case": "cost",
  "independent_libraries": 16,
  "starts_per_library": 3,
  "total_cost_budget": 40,
  "primary_metric": "Terminal best-observed simple regret in raw synthetic property-score units, lower better",
  "primary_contrasts": {
    "pca_ei": {
      "mean_raw_regret_hybrid_minus_control": 0.20056439953472294,
      "simultaneous_interval": [
        0.10011013050224032,
        0.3087734606526172
      ],
      "mean_normalized_difference_pp": 17.29756738055827,
      "normalized_simultaneous_interval_pp": [
        8.562864714187885,
        26.324145520490838
      ]
    },
    "composition_ei": {
      "mean_raw_regret_hybrid_minus_control": 0.25751054496195397,
      "simultaneous_interval": [
        0.13993722318501484,
        0.3852875034931393
      ],
      "mean_normalized_difference_pp": 22.6030585065398,
      "normalized_simultaneous_interval_pp": [
        12.446225749415929,
        33.01967846435742
      ]
    },
    "composition_ucb": {
      "mean_raw_regret_hybrid_minus_control": 0.2537258326807603,
      "simultaneous_interval": [
        0.1391345026345885,
        0.37654965876473867
      ],
      "mean_normalized_difference_pp": 22.27506023838823,
      "normalized_simultaneous_interval_pp": [
        12.371113860227995,
        32.42546285193858
      ]
    },
    "maximin": {
      "mean_raw_regret_hybrid_minus_control": 0.026355177821178882,
      "simultaneous_interval": [
        -0.13377328395013321,
        0.19115795559962193
      ],
      "mean_normalized_difference_pp": 2.4701215916740495,
      "normalized_simultaneous_interval_pp": [
        -11.738896435849824,
        16.976053572973672
      ]
    },
    "shuffled_hybrid": {
      "mean_raw_regret_hybrid_minus_control": -0.05795802739197868,
      "simultaneous_interval": [
        -0.14649401232432188,
        0.027044036630161087
      ],
      "mean_normalized_difference_pp": -5.1356217907977575,
      "normalized_simultaneous_interval_pp": [
        -12.94989650246321,
        2.163368257315303
      ]
    },
    "random_feature_hybrid": {
      "mean_raw_regret_hybrid_minus_control": -0.11004921669555165,
      "simultaneous_interval": [
        -0.24603253461949823,
        0.005797249149863748
      ],
      "mean_normalized_difference_pp": -9.130305032558343,
      "normalized_simultaneous_interval_pp": [
        -20.268757138409324,
        0.9398121538388088
      ]
    }
  },
  "primary_interval_family_size": 6,
  "raw_practical_margin": 0.02,
  "meaningful_gain_over_ei_baselines": false,
  "no_material_harm_against_ucb_and_maximin": false,
  "intact_attribution_gate": false,
  "within_block_adoption_gate": false,
  "native_validation_role": "exploratory stress/negative-control",
  "decision_scope": "Reproducible native benefit requires both frozen native blocks to pass. Stress-case intervals are per-block exploratory; no program-wide FWER claim. This tests an alternating PCA-EI/ALC heuristic, not paired KG or PIMA.",
  "secondary_arm_means": {
    "composition_ei": {
      "mean_terminal_regret": 0.014700955740721161,
      "mean_normalized_terminal_regret_pp": 1.2232098202877064,
      "mean_cost_auc_regret_pp": 5.615176651476559
    },
    "composition_ucb": {
      "mean_terminal_regret": 0.018485668021914793,
      "mean_normalized_terminal_regret_pp": 1.5512080884392745,
      "mean_cost_auc_regret_pp": 6.519775544606953
    },
    "maximin": {
      "mean_terminal_regret": 0.24585632288149625,
      "mean_normalized_terminal_regret_pp": 21.35614673515346,
      "mean_cost_auc_regret_pp": 30.271062388548046
    },
    "random": {
      "mean_terminal_regret": 0.29021463420945304,
      "mean_normalized_terminal_regret_pp": 24.924706615157127,
      "mean_cost_auc_regret_pp": 32.282986583533535
    },
    "pca_ei": {
      "mean_terminal_regret": 0.0716471011679522,
      "mean_normalized_terminal_regret_pp": 6.528700946269238,
      "mean_cost_auc_regret_pp": 29.42942601124675
    },
    "pca_ucb": {
      "mean_terminal_regret": 0.06880222520623924,
      "mean_normalized_terminal_regret_pp": 6.1375804845486295,
      "mean_cost_auc_regret_pp": 29.377465379026958
    },
    "xrd_alc": {
      "mean_terminal_regret": 0.5368434192872232,
      "mean_normalized_terminal_regret_pp": 46.97712427023943,
      "mean_cost_auc_regret_pp": 50.37201288730089
    },
    "xrd_marginal": {
      "mean_terminal_regret": 0.545800737791593,
      "mean_normalized_terminal_regret_pp": 47.29397209741401,
      "mean_cost_auc_regret_pp": 51.40667218117698
    },
    "hybrid": {
      "mean_terminal_regret": 0.27221150070267514,
      "mean_normalized_terminal_regret_pp": 23.826268326827506,
      "mean_cost_auc_regret_pp": 41.012556871125106
    },
    "shuffled_hybrid": {
      "mean_terminal_regret": 0.33016952809465383,
      "mean_normalized_terminal_regret_pp": 28.961890117625263,
      "mean_cost_auc_regret_pp": 41.62638422895079
    },
    "random_feature_hybrid": {
      "mean_terminal_regret": 0.3822607173982268,
      "mean_normalized_terminal_regret_pp": 32.95657335938585,
      "mean_cost_auc_regret_pp": 42.727206429346516
    }
  },
  "cost_auc_definition": "Discrete mean over inclusive common integer cost points with carried-forward best values; not trapezoidal integration.",
  "cost_semantics": "Property-only cost1; paired cost2 including initialization",
  "calibration_scope": "Post-commitment unobserved-property diagnostics; GP intervals condition on predicted PCA features and exclude spectral-mapping uncertainty.",
  "pairing_audit": {
    "verified": true,
    "libraries": [
      "cost-library-01",
      "cost-library-02",
      "cost-library-03",
      "cost-library-04",
      "cost-library-05",
      "cost-library-06",
      "cost-library-07",
      "cost-library-08",
      "cost-library-09",
      "cost-library-10",
      "cost-library-11",
      "cost-library-12",
      "cost-library-13",
      "cost-library-14",
      "cost-library-15",
      "cost-library-16"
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
    "commit_sha256": "adac6670fe3bc9249d40eb54e5bd839dfd321a687f6d59b3abcddb3aa47e860d",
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
    "cost-library-01": {
      "structural_sd": 0.20537073635818764,
      "direct_sd": 0.013511653929071298,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "cost-library-02": {
      "structural_sd": 0.18058629008089683,
      "direct_sd": 0.01521597487547027,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "cost-library-03": {
      "structural_sd": 0.27276269447862744,
      "direct_sd": 0.01828893061740393,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "cost-library-04": {
      "structural_sd": 0.12738641628752082,
      "direct_sd": 0.03243686293421629,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "cost-library-05": {
      "structural_sd": 0.27639206762937474,
      "direct_sd": 0.011653531842831856,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "cost-library-06": {
      "structural_sd": 0.21662455339557343,
      "direct_sd": 0.015483824770839384,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "cost-library-07": {
      "structural_sd": 0.24721831425989815,
      "direct_sd": 0.01747695111066355,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "cost-library-08": {
      "structural_sd": 0.17139129074255416,
      "direct_sd": 0.03509138007950831,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "cost-library-09": {
      "structural_sd": 0.219346599605229,
      "direct_sd": 0.014121292399360181,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "cost-library-10": {
      "structural_sd": 0.24368390379574456,
      "direct_sd": 0.02726941272244841,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "cost-library-11": {
      "structural_sd": 0.20925730110199617,
      "direct_sd": 0.02893019623687238,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "cost-library-12": {
      "structural_sd": 0.18457113274458592,
      "direct_sd": 0.022559496780016182,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "cost-library-13": {
      "structural_sd": 0.15428119977561583,
      "direct_sd": 0.022385734471826835,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "cost-library-14": {
      "structural_sd": 0.1458749825950036,
      "direct_sd": 0.03785665960468256,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "cost-library-15": {
      "structural_sd": 0.24194410605528607,
      "direct_sd": 0.023400781515090143,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "cost-library-16": {
      "structural_sd": 0.21458732779892087,
      "direct_sd": 0.0266072039298052,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    }
  },
  "calibration_diagnostics": {
    "hybrid": {
      "mean_conditional_90pct_coverage": 0.8483490820905959,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "pca_ei": {
      "mean_conditional_90pct_coverage": 0.8813241351691521,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "composition_ei": {
      "mean_conditional_90pct_coverage": 0.9710169773893099,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "shuffled_hybrid": {
      "mean_conditional_90pct_coverage": 0.8737270681566803,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "random_feature_hybrid": {
      "mean_conditional_90pct_coverage": 0.8658610327116468,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    }
  }
}
```


## Saved factory interpretation

- In the final replay, each policy had 40 cost units including initialization. That bought 40 property-only queries or 20 paired property and XRD queries. The hybrid's mean terminal regret was 0.2722. Its excess regret was 0.2575 versus composition-only EI (0.1399 to 0.3853) and 0.2006 versus PCA-EI (0.1001 to 0.3088). Both intervals exceed the 0.02 practical margin. PCA-EI paid the same XRD price and had the same query count as the hybrid. The comparisons with maximin, shuffled spectra and random features remained inconclusive in this block.
- All ten authorized replay blocks completed, and none met the adoption criterion. The short-budget block also found material harm versus PCA-EI at 20 bundled queries, with excess regret of 0.1516 (0.0549 to 0.2848). The restricted-pool block showed a different outcome: the hybrid, PCA-EI and composition-only EI all reached zero terminal regret. The budget is exhausted, and the two native results independently support the decision against adopting the fixed schedule.
