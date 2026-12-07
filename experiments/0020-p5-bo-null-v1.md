# Experiment 20: Does any hybrid BO gain persist with IID noninformative spectra independent of the property map?

- Experiment number: **20**
- Experiment key: `campaign:p5-bo-null-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original local execution record: `runs/_program_pool/p5-bo-regret-ten-v1/p5-bo-null-v1/runs/_campaigns/p5-bo-null-v1/p5-bo-null-v1.md`.

Original record SHA-256: `57580bd4de8c1b4c4b0fc44615dcddd2f17c0f2fd41a7ba076abda82794efa3d`.


- Problem `p5-pima-voi-bo`
- Status `complete`
- Campaign charter (local execution artifact)

## Problem and hypothesis

Does any hybrid BO gain persist with IID noninformative spectra independent of the property map?

## Experiment design

- Objective `maximize` the observed `completed_trajectories`
- Policy `fixed_schedule` with seed `20`
- Budget **1** archived-history replay blocks with **0** new acquisitions
- Observations `completed_trajectories`, `independent_libraries`, `virtual_queries`, `charged_virtual_cost`, `physical_measurements`
- Input `block` bounded by `[0, 1]`

### Protocol

> # Does any hybrid BO gain persist with IID noninformative spectra independent of the property map?
>
> Registered block: null.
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
- [Latest MLflow replay block](http://127.0.0.1:5002/#/experiments/6/runs/d9453f6029804257ae7ff0d45b1e15a1)

## Results analysis

Analysis will be added when a proposal is reviewed for these results.

## Next steps

Use a proposal checkpoint to review the results and recommend a follow-up.


## Saved primary decision

```json
{
  "case": "null",
  "independent_libraries": 16,
  "starts_per_library": 3,
  "total_cost_budget": 40,
  "primary_metric": "Terminal best-observed simple regret in raw synthetic property-score units, lower better",
  "primary_contrasts": {
    "pca_ei": {
      "mean_raw_regret_hybrid_minus_control": 0.08953431387347083,
      "simultaneous_interval": [
        0.027296106469410292,
        0.16665086445698463
      ],
      "mean_normalized_difference_pp": 8.288948124179665,
      "normalized_simultaneous_interval_pp": [
        2.326152755253319,
        16.159943591258155
      ]
    },
    "composition_ei": {
      "mean_raw_regret_hybrid_minus_control": 0.1571798960078965,
      "simultaneous_interval": [
        0.0760584634658774,
        0.2524358275989572
      ],
      "mean_normalized_difference_pp": 13.956658687305335,
      "normalized_simultaneous_interval_pp": [
        6.784467247042066,
        22.431877933457837
      ]
    },
    "composition_ucb": {
      "mean_raw_regret_hybrid_minus_control": 0.18787368773193455,
      "simultaneous_interval": [
        0.09179458113586117,
        0.29568426194589154
      ],
      "mean_normalized_difference_pp": 16.703985643946,
      "normalized_simultaneous_interval_pp": [
        8.230029479430033,
        26.07264007657801
      ]
    },
    "maximin": {
      "mean_raw_regret_hybrid_minus_control": -0.01680708684651494,
      "simultaneous_interval": [
        -0.09119227730741031,
        0.060377415706361154
      ],
      "mean_normalized_difference_pp": -1.3503209036762007,
      "normalized_simultaneous_interval_pp": [
        -7.501604255464245,
        5.153045114591479
      ]
    },
    "shuffled_hybrid": {
      "mean_raw_regret_hybrid_minus_control": 0.06290843772537091,
      "simultaneous_interval": [
        -0.018947485122821992,
        0.1422715906983886
      ],
      "mean_normalized_difference_pp": 5.576932041721675,
      "normalized_simultaneous_interval_pp": [
        -1.1031640146443331,
        12.275154300405525
      ]
    },
    "random_feature_hybrid": {
      "mean_raw_regret_hybrid_minus_control": 0.055072022991331085,
      "simultaneous_interval": [
        -0.047102069478006124,
        0.15064742214569163
      ],
      "mean_normalized_difference_pp": 4.701082644121617,
      "normalized_simultaneous_interval_pp": [
        -4.56645809981791,
        13.431964884193055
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
      "mean_terminal_regret": 0.050982299970526265,
      "mean_normalized_terminal_regret_pp": 4.2997548365225535,
      "mean_cost_auc_regret_pp": 15.091605455225283
    },
    "composition_ucb": {
      "mean_terminal_regret": 0.020288508246488222,
      "mean_normalized_terminal_regret_pp": 1.5524278798818856,
      "mean_cost_auc_regret_pp": 14.27696359967368
    },
    "maximin": {
      "mean_terminal_regret": 0.22496928282493772,
      "mean_normalized_terminal_regret_pp": 19.606734427504087,
      "mean_cost_auc_regret_pp": 29.02122790658393
    },
    "random": {
      "mean_terminal_regret": 0.27372160545272695,
      "mean_normalized_terminal_regret_pp": 24.154641661108677,
      "mean_cost_auc_regret_pp": 31.71664633949651
    },
    "pca_ei": {
      "mean_terminal_regret": 0.11862788210495193,
      "mean_normalized_terminal_regret_pp": 9.967465399648221,
      "mean_cost_auc_regret_pp": 24.124054519720033
    },
    "pca_ucb": {
      "mean_terminal_regret": 0.14650381662267056,
      "mean_normalized_terminal_regret_pp": 12.479053443943673,
      "mean_cost_auc_regret_pp": 25.17732909828777
    },
    "xrd_alc": {
      "mean_terminal_regret": 0.2728857387331995,
      "mean_normalized_terminal_regret_pp": 24.445325923618988,
      "mean_cost_auc_regret_pp": 32.9510458746116
    },
    "xrd_marginal": {
      "mean_terminal_regret": 0.3444616909034849,
      "mean_normalized_terminal_regret_pp": 30.61049397729149,
      "mean_cost_auc_regret_pp": 37.08640875468323
    },
    "hybrid": {
      "mean_terminal_regret": 0.20816219597842275,
      "mean_normalized_terminal_regret_pp": 18.256413523827888,
      "mean_cost_auc_regret_pp": 29.489210801178086
    },
    "shuffled_hybrid": {
      "mean_terminal_regret": 0.14525375825305187,
      "mean_normalized_terminal_regret_pp": 12.679481482106212,
      "mean_cost_auc_regret_pp": 26.318545889361037
    },
    "random_feature_hybrid": {
      "mean_terminal_regret": 0.1530901729870917,
      "mean_normalized_terminal_regret_pp": 13.555330879706272,
      "mean_cost_auc_regret_pp": 26.344517263511012
    }
  },
  "cost_auc_definition": "Discrete mean over inclusive common integer cost points with carried-forward best values; not trapezoidal integration.",
  "cost_semantics": "Bundled paired query cost1 for all arms; composition arms ignore XRD",
  "calibration_scope": "Post-commitment unobserved-property diagnostics; GP intervals condition on predicted PCA features and exclude spectral-mapping uncertainty.",
  "pairing_audit": {
    "verified": true,
    "libraries": [
      "null-library-01",
      "null-library-02",
      "null-library-03",
      "null-library-04",
      "null-library-05",
      "null-library-06",
      "null-library-07",
      "null-library-08",
      "null-library-09",
      "null-library-10",
      "null-library-11",
      "null-library-12",
      "null-library-13",
      "null-library-14",
      "null-library-15",
      "null-library-16"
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
    "commit_sha256": "7819cb2f4383fcbe01488b36b1bb8a7cd59675ed63200a158b5674637025bbfe",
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
    "null-library-01": {
      "structural_sd": 0.24604660283863203,
      "direct_sd": 0.02047678751070153,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": true,
      "feasible_pool_size": 177
    },
    "null-library-02": {
      "structural_sd": 0.17808087477753765,
      "direct_sd": 0.026640731322201773,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": true,
      "feasible_pool_size": 177
    },
    "null-library-03": {
      "structural_sd": 0.29058314152949954,
      "direct_sd": 0.018197174641509824,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": true,
      "feasible_pool_size": 177
    },
    "null-library-04": {
      "structural_sd": 0.18267806728888863,
      "direct_sd": 0.022374387274941246,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": true,
      "feasible_pool_size": 177
    },
    "null-library-05": {
      "structural_sd": 0.31755653476706197,
      "direct_sd": 0.01167089971143935,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": true,
      "feasible_pool_size": 177
    },
    "null-library-06": {
      "structural_sd": 0.2446212293448296,
      "direct_sd": 0.04603282961998897,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": true,
      "feasible_pool_size": 177
    },
    "null-library-07": {
      "structural_sd": 0.24728015878642015,
      "direct_sd": 0.008295976876588477,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": true,
      "feasible_pool_size": 177
    },
    "null-library-08": {
      "structural_sd": 0.16626966700976054,
      "direct_sd": 0.026066114270921262,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": true,
      "feasible_pool_size": 177
    },
    "null-library-09": {
      "structural_sd": 0.17447509620429644,
      "direct_sd": 0.018351155757430945,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": true,
      "feasible_pool_size": 177
    },
    "null-library-10": {
      "structural_sd": 0.1309568466843567,
      "direct_sd": 0.02978241786976816,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": true,
      "feasible_pool_size": 177
    },
    "null-library-11": {
      "structural_sd": 0.20608901230078117,
      "direct_sd": 0.015668097790440712,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": true,
      "feasible_pool_size": 177
    },
    "null-library-12": {
      "structural_sd": 0.17235421465136017,
      "direct_sd": 0.016110180024668578,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": true,
      "feasible_pool_size": 177
    },
    "null-library-13": {
      "structural_sd": 0.20322829242367138,
      "direct_sd": 0.016450579233517754,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": true,
      "feasible_pool_size": 177
    },
    "null-library-14": {
      "structural_sd": 0.17493465173197906,
      "direct_sd": 0.01182691425034679,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": true,
      "feasible_pool_size": 177
    },
    "null-library-15": {
      "structural_sd": 0.2080044317050195,
      "direct_sd": 0.021317303580081468,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": true,
      "feasible_pool_size": 177
    },
    "null-library-16": {
      "structural_sd": 0.1349040472038732,
      "direct_sd": 0.0125269622410633,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": true,
      "feasible_pool_size": 177
    }
  },
  "calibration_diagnostics": {
    "hybrid": {
      "mean_conditional_90pct_coverage": 0.8892088086600521,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "pca_ei": {
      "mean_conditional_90pct_coverage": 0.9027428719203927,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "composition_ei": {
      "mean_conditional_90pct_coverage": 0.9026504472806213,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "shuffled_hybrid": {
      "mean_conditional_90pct_coverage": 0.8929221848274255,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "random_feature_hybrid": {
      "mean_conditional_90pct_coverage": 0.8920698748488425,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    }
  }
}
```


## Saved factory interpretation

- Intact spectra helped the hybrid in both native blocks. Relative to shuffling spectra, they reduced mean terminal regret by 0.0822 initially and 0.1052 in replication. Relative to random features, the reductions were 0.1487 and 0.1260. All four simultaneous intervals excluded zero. The hybrid also beat maximin in both blocks. When spectra were generated independently of the property map, the spectrum-control intervals spanned zero and the hybrid had 0.1572 more regret than composition-only EI (0.0761 to 0.2524).
- All ten authorized replay blocks completed, and none met the adoption criterion. The short-budget block also found material harm versus PCA-EI at 20 bundled queries, with excess regret of 0.1516 (0.0549 to 0.2848). The restricted-pool block showed a different outcome: the hybrid, PCA-EI and composition-only EI all reached zero terminal regret. The budget is exhausted, and the two native results independently support the decision against adopting the fixed schedule.
