# Experiment 18: Does clustered initial coverage change the hybrid's BO performance against matched baselines?

- Experiment number: **18**
- Experiment key: `campaign:p5-bo-clustered-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original local execution record: `runs/_program_pool/p5-bo-regret-ten-v1/p5-bo-clustered-v1/runs/_campaigns/p5-bo-clustered-v1/p5-bo-clustered-v1.md`.

Original record SHA-256: `62918aeaf1ca5968334e57081f13700ff8fbd1698691810a59d62e453668a922`.


- Problem `p5-pima-voi-bo`
- Status `complete`
- Campaign charter (local execution artifact)

## Problem and hypothesis

Does clustered initial coverage change the hybrid's BO performance against matched baselines?

## Experiment design

- Objective `maximize` the observed `completed_trajectories`
- Policy `fixed_schedule` with seed `18`
- Budget **1** archived-history replay blocks with **0** new acquisitions
- Observations `completed_trajectories`, `independent_libraries`, `virtual_queries`, `charged_virtual_cost`, `physical_measurements`
- Input `block` bounded by `[0, 1]`

### Protocol

> # Does clustered initial coverage change the hybrid's BO performance against matched baselines?
>
> Registered block: clustered.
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
- [Latest MLflow replay block](http://127.0.0.1:5002/#/experiments/6/runs/d49e58e18cff42b19c2d44b8032ebb3c)

## Results analysis

Analysis will be added when a proposal is reviewed for these results.

## Next steps

Use a proposal checkpoint to review the results and recommend a follow-up.


## Saved primary decision

```json
{
  "case": "clustered",
  "independent_libraries": 16,
  "starts_per_library": 3,
  "total_cost_budget": 40,
  "primary_metric": "Terminal best-observed simple regret in raw synthetic property-score units, lower better",
  "primary_contrasts": {
    "pca_ei": {
      "mean_raw_regret_hybrid_minus_control": 0.005914015604744226,
      "simultaneous_interval": [
        -0.004449895040346101,
        0.02340242220700838
      ],
      "mean_normalized_difference_pp": 0.5704893092639446,
      "normalized_simultaneous_interval_pp": [
        -0.3572606837151323,
        2.240322357454816
      ]
    },
    "composition_ei": {
      "mean_raw_regret_hybrid_minus_control": -0.001970681389369162,
      "simultaneous_interval": [
        -0.04425517625205119,
        0.026146197740116454
      ],
      "mean_normalized_difference_pp": -0.07386438518278327,
      "normalized_simultaneous_interval_pp": [
        -3.5105567086045375,
        2.4254419312126676
      ]
    },
    "composition_ucb": {
      "mean_raw_regret_hybrid_minus_control": 0.007207774628747554,
      "simultaneous_interval": [
        -0.003909351080939108,
        0.030027610370796723
      ],
      "mean_normalized_difference_pp": 0.5859482364289909,
      "normalized_simultaneous_interval_pp": [
        -0.42109856865064577,
        2.526675387122282
      ]
    },
    "maximin": {
      "mean_raw_regret_hybrid_minus_control": -0.2373955739795158,
      "simultaneous_interval": [
        -0.3403028828896298,
        -0.13910106609890396
      ],
      "mean_normalized_difference_pp": -20.11239419862718,
      "normalized_simultaneous_interval_pp": [
        -28.748889905447054,
        -11.871028396205078
      ]
    },
    "shuffled_hybrid": {
      "mean_raw_regret_hybrid_minus_control": -0.16785317492286916,
      "simultaneous_interval": [
        -0.2702661517155595,
        -0.07898301628085246
      ],
      "mean_normalized_difference_pp": -13.891633660654879,
      "normalized_simultaneous_interval_pp": [
        -21.41645045470761,
        -6.983136223155307
      ]
    },
    "random_feature_hybrid": {
      "mean_raw_regret_hybrid_minus_control": -0.20702361134727004,
      "simultaneous_interval": [
        -0.34386373496697487,
        -0.11129888411458322
      ],
      "mean_normalized_difference_pp": -16.97935032817366,
      "normalized_simultaneous_interval_pp": [
        -26.7467016041187,
        -9.613511970775917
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
      "mean_terminal_regret": 0.02092373612283783,
      "mean_normalized_terminal_regret_pp": 1.7255160139950274,
      "mean_cost_auc_regret_pp": 18.749931217911186
    },
    "composition_ucb": {
      "mean_terminal_regret": 0.011745280104721112,
      "mean_normalized_terminal_regret_pp": 1.0657033923832533,
      "mean_cost_auc_regret_pp": 17.79211968305488
    },
    "maximin": {
      "mean_terminal_regret": 0.25634862871298447,
      "mean_normalized_terminal_regret_pp": 21.76404582743942,
      "mean_cost_auc_regret_pp": 36.07542567443161
    },
    "random": {
      "mean_terminal_regret": 0.2646555525111015,
      "mean_normalized_terminal_regret_pp": 22.50645634284127,
      "mean_cost_auc_regret_pp": 34.173560699495916
    },
    "pca_ei": {
      "mean_terminal_regret": 0.01303903912872444,
      "mean_normalized_terminal_regret_pp": 1.0811623195482996,
      "mean_cost_auc_regret_pp": 13.64693761311574
    },
    "pca_ucb": {
      "mean_terminal_regret": 0.005583637214690869,
      "mean_normalized_terminal_regret_pp": 0.4556176381667184,
      "mean_cost_auc_regret_pp": 14.017093868018463
    },
    "xrd_alc": {
      "mean_terminal_regret": 0.2987044327629716,
      "mean_normalized_terminal_regret_pp": 25.339238231356873,
      "mean_cost_auc_regret_pp": 37.343371963672034
    },
    "xrd_marginal": {
      "mean_terminal_regret": 0.32829877911664074,
      "mean_normalized_terminal_regret_pp": 27.299719705036736,
      "mean_cost_auc_regret_pp": 40.47054530223584
    },
    "hybrid": {
      "mean_terminal_regret": 0.018953054733468665,
      "mean_normalized_terminal_regret_pp": 1.6516516288122438,
      "mean_cost_auc_regret_pp": 19.286731050874504
    },
    "shuffled_hybrid": {
      "mean_terminal_regret": 0.1868062296563378,
      "mean_normalized_terminal_regret_pp": 15.543285289467123,
      "mean_cost_auc_regret_pp": 29.529222248616747
    },
    "random_feature_hybrid": {
      "mean_terminal_regret": 0.2259766660807387,
      "mean_normalized_terminal_regret_pp": 18.631001956985905,
      "mean_cost_auc_regret_pp": 31.85850851167422
    }
  },
  "cost_auc_definition": "Discrete mean over inclusive common integer cost points with carried-forward best values; not trapezoidal integration.",
  "cost_semantics": "Bundled paired query cost1 for all arms; composition arms ignore XRD",
  "calibration_scope": "Post-commitment unobserved-property diagnostics; GP intervals condition on predicted PCA features and exclude spectral-mapping uncertainty.",
  "pairing_audit": {
    "verified": true,
    "libraries": [
      "clustered-library-01",
      "clustered-library-02",
      "clustered-library-03",
      "clustered-library-04",
      "clustered-library-05",
      "clustered-library-06",
      "clustered-library-07",
      "clustered-library-08",
      "clustered-library-09",
      "clustered-library-10",
      "clustered-library-11",
      "clustered-library-12",
      "clustered-library-13",
      "clustered-library-14",
      "clustered-library-15",
      "clustered-library-16"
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
    "commit_sha256": "594d36138cdc8e50ed2e4cb54c2c351ca55b0cdfd73f71731e785666cc000553",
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
    "clustered-library-01": {
      "structural_sd": 0.23347501669807272,
      "direct_sd": 0.03956552914555291,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "clustered-library-02": {
      "structural_sd": 0.24549087653127172,
      "direct_sd": 0.018511434161709382,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "clustered-library-03": {
      "structural_sd": 0.26235335806469123,
      "direct_sd": 0.04139954648593823,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "clustered-library-04": {
      "structural_sd": 0.22495836361137944,
      "direct_sd": 0.015400705001760098,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "clustered-library-05": {
      "structural_sd": 0.1614348317315629,
      "direct_sd": 0.013124456580678272,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "clustered-library-06": {
      "structural_sd": 0.13574822230857775,
      "direct_sd": 0.022877452298921023,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "clustered-library-07": {
      "structural_sd": 0.21872485274917006,
      "direct_sd": 0.02529111245096265,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "clustered-library-08": {
      "structural_sd": 0.2682909703205197,
      "direct_sd": 0.024390829469029773,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "clustered-library-09": {
      "structural_sd": 0.24293716285310873,
      "direct_sd": 0.04223082253649399,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "clustered-library-10": {
      "structural_sd": 0.2171227697801793,
      "direct_sd": 0.024791411940964368,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "clustered-library-11": {
      "structural_sd": 0.20484957157245676,
      "direct_sd": 0.02419151363469038,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "clustered-library-12": {
      "structural_sd": 0.2005490657893033,
      "direct_sd": 0.027621533170866668,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "clustered-library-13": {
      "structural_sd": 0.24061582263353212,
      "direct_sd": 0.02319165756820529,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "clustered-library-14": {
      "structural_sd": 0.1819566887479075,
      "direct_sd": 0.021783615124161687,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "clustered-library-15": {
      "structural_sd": 0.22264638896375216,
      "direct_sd": 0.007503833648645174,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "clustered-library-16": {
      "structural_sd": 0.24607977141909568,
      "direct_sd": 0.012667176051942744,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    }
  },
  "calibration_diagnostics": {
    "hybrid": {
      "mean_conditional_90pct_coverage": 0.6825577858880778,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "pca_ei": {
      "mean_conditional_90pct_coverage": 0.6925182481751825,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "composition_ei": {
      "mean_conditional_90pct_coverage": 0.7468461799029678,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "shuffled_hybrid": {
      "mean_conditional_90pct_coverage": 0.7323901467138715,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "random_feature_hybrid": {
      "mean_conditional_90pct_coverage": 0.7096832794265483,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    }
  }
}
```


## Saved factory interpretation

- All ten authorized replay blocks completed, and none met the adoption criterion. The short-budget block also found material harm versus PCA-EI at 20 bundled queries, with excess regret of 0.1516 (0.0549 to 0.2848). The restricted-pool block showed a different outcome: the hybrid, PCA-EI and composition-only EI all reached zero terminal regret. The budget is exhausted, and the two native results independently support the decision against adopting the fixed schedule.
