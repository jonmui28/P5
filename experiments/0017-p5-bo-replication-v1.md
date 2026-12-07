# Experiment 17: Does the frozen native BO comparison reproduce on independent fresh libraries?

- Experiment number: **17**
- Experiment key: `campaign:p5-bo-replication-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original local execution record: `runs/_program_pool/p5-bo-regret-ten-v1/p5-bo-replication-v1/runs/_campaigns/p5-bo-replication-v1/p5-bo-replication-v1.md`.

Original record SHA-256: `d9b1fc60e0a40e94912859d20b5e8b8f82ad5c0a9d75ba771456f86f110deee6`.


- Problem `p5-pima-voi-bo`
- Status `complete`
- Campaign charter (local execution artifact)

## Problem and hypothesis

Does the frozen native BO comparison reproduce on independent fresh libraries?

## Experiment design

- Objective `maximize` the observed `completed_trajectories`
- Policy `fixed_schedule` with seed `17`
- Budget **1** archived-history replay blocks with **0** new acquisitions
- Observations `completed_trajectories`, `independent_libraries`, `virtual_queries`, `charged_virtual_cost`, `physical_measurements`
- Input `block` bounded by `[0, 1]`

### Protocol

> # Does the frozen native BO comparison reproduce on independent fresh libraries?
>
> Registered block: replication.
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
- [Latest MLflow replay block](http://127.0.0.1:5002/#/experiments/6/runs/8ce228c1bd184a558f97744b030fb725)

## Results analysis

Analysis will be added when a proposal is reviewed for these results.

## Next steps

Use a proposal checkpoint to review the results and recommend a follow-up.


## Saved primary decision

```json
{
  "case": "replication",
  "independent_libraries": 16,
  "starts_per_library": 3,
  "total_cost_budget": 40,
  "primary_metric": "Terminal best-observed simple regret in raw synthetic property-score units, lower better",
  "primary_contrasts": {
    "pca_ei": {
      "mean_raw_regret_hybrid_minus_control": 0.004615204365558112,
      "simultaneous_interval": [
        0.0,
        0.012017829738057616
      ],
      "mean_normalized_difference_pp": 0.43773308867114474,
      "normalized_simultaneous_interval_pp": [
        0.0,
        1.138264557986734
      ]
    },
    "composition_ei": {
      "mean_raw_regret_hybrid_minus_control": -0.011049825355458363,
      "simultaneous_interval": [
        -0.0404945497015072,
        0.007345073635132103
      ],
      "mean_normalized_difference_pp": -0.861049386824347,
      "normalized_simultaneous_interval_pp": [
        -3.2508935836782302,
        0.6677454232051894
      ]
    },
    "composition_ucb": {
      "mean_raw_regret_hybrid_minus_control": -0.0038856133123808907,
      "simultaneous_interval": [
        -0.028710756362734385,
        0.009371572563546801
      ],
      "mean_normalized_difference_pp": -0.33440219149554834,
      "normalized_simultaneous_interval_pp": [
        -2.607305862332854,
        0.9193759472331365
      ]
    },
    "maximin": {
      "mean_raw_regret_hybrid_minus_control": -0.22045964960055975,
      "simultaneous_interval": [
        -0.31410503052741134,
        -0.14799446215502696
      ],
      "mean_normalized_difference_pp": -18.67101355603637,
      "normalized_simultaneous_interval_pp": [
        -24.377625764306014,
        -13.257868488193159
      ]
    },
    "shuffled_hybrid": {
      "mean_raw_regret_hybrid_minus_control": -0.10521328425148857,
      "simultaneous_interval": [
        -0.17422473304498262,
        -0.04514676278642433
      ],
      "mean_normalized_difference_pp": -9.283833011677789,
      "normalized_simultaneous_interval_pp": [
        -15.773980233716037,
        -4.123594405966699
      ]
    },
    "random_feature_hybrid": {
      "mean_raw_regret_hybrid_minus_control": -0.12603525946090374,
      "simultaneous_interval": [
        -0.19720467554759008,
        -0.06777803452573285
      ],
      "mean_normalized_difference_pp": -10.37442626856589,
      "normalized_simultaneous_interval_pp": [
        -15.080609798577928,
        -5.835886231330735
      ]
    }
  },
  "primary_interval_family_size": 6,
  "raw_practical_margin": 0.02,
  "meaningful_gain_over_ei_baselines": false,
  "no_material_harm_against_ucb_and_maximin": true,
  "intact_attribution_gate": true,
  "within_block_adoption_gate": false,
  "native_validation_role": "independent replication",
  "decision_scope": "Reproducible native benefit requires both frozen native blocks to pass. Stress-case intervals are per-block exploratory; no program-wide FWER claim. This tests an alternating PCA-EI/ALC heuristic, not paired KG or PIMA.",
  "secondary_arm_means": {
    "composition_ei": {
      "mean_terminal_regret": 0.023863278004265735,
      "mean_normalized_terminal_regret_pp": 1.9056669339431989,
      "mean_cost_auc_regret_pp": 12.47158334697105
    },
    "composition_ucb": {
      "mean_terminal_regret": 0.016699065961188263,
      "mean_normalized_terminal_regret_pp": 1.3790197386144003,
      "mean_cost_auc_regret_pp": 12.42094305104756
    },
    "maximin": {
      "mean_terminal_regret": 0.23327310224936715,
      "mean_normalized_terminal_regret_pp": 19.715631103155225,
      "mean_cost_auc_regret_pp": 29.512047391449926
    },
    "random": {
      "mean_terminal_regret": 0.2326931490512846,
      "mean_normalized_terminal_regret_pp": 19.899192660649277,
      "mean_cost_auc_regret_pp": 31.11414512602272
    },
    "pca_ei": {
      "mean_terminal_regret": 0.00819824828324926,
      "mean_normalized_terminal_regret_pp": 0.6068844584477073,
      "mean_cost_auc_regret_pp": 10.19076337579239
    },
    "pca_ucb": {
      "mean_terminal_regret": 0.0001060682381084412,
      "mean_normalized_terminal_regret_pp": 0.009632359925787662,
      "mean_cost_auc_regret_pp": 9.019095015828187
    },
    "xrd_alc": {
      "mean_terminal_regret": 0.2760929158109973,
      "mean_normalized_terminal_regret_pp": 23.65262011025411,
      "mean_cost_auc_regret_pp": 33.11941455538889
    },
    "xrd_marginal": {
      "mean_terminal_regret": 0.30009325138552057,
      "mean_normalized_terminal_regret_pp": 25.18130517423144,
      "mean_cost_auc_regret_pp": 36.19186215272151
    },
    "hybrid": {
      "mean_terminal_regret": 0.012813452648807372,
      "mean_normalized_terminal_regret_pp": 1.0446175471188521,
      "mean_cost_auc_regret_pp": 15.620498747917926
    },
    "shuffled_hybrid": {
      "mean_terminal_regret": 0.11802673690029594,
      "mean_normalized_terminal_regret_pp": 10.32845055879664,
      "mean_cost_auc_regret_pp": 24.275626324017235
    },
    "random_feature_hybrid": {
      "mean_terminal_regret": 0.13884871210971111,
      "mean_normalized_terminal_regret_pp": 11.419043815684741,
      "mean_cost_auc_regret_pp": 25.30349042340927
    }
  },
  "cost_auc_definition": "Discrete mean over inclusive common integer cost points with carried-forward best values; not trapezoidal integration.",
  "cost_semantics": "Bundled paired query cost1 for all arms; composition arms ignore XRD",
  "calibration_scope": "Post-commitment unobserved-property diagnostics; GP intervals condition on predicted PCA features and exclude spectral-mapping uncertainty.",
  "pairing_audit": {
    "verified": true,
    "libraries": [
      "replication-library-01",
      "replication-library-02",
      "replication-library-03",
      "replication-library-04",
      "replication-library-05",
      "replication-library-06",
      "replication-library-07",
      "replication-library-08",
      "replication-library-09",
      "replication-library-10",
      "replication-library-11",
      "replication-library-12",
      "replication-library-13",
      "replication-library-14",
      "replication-library-15",
      "replication-library-16"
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
    "commit_sha256": "b85d8eea140941c3d8a2b065dc9922ab9e177841fd76a73d3a13f746d2d3b619",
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
    "replication-library-01": {
      "structural_sd": 0.21902503126902492,
      "direct_sd": 0.024623266488725423,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "replication-library-02": {
      "structural_sd": 0.2544524492293505,
      "direct_sd": 0.03662830341349843,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "replication-library-03": {
      "structural_sd": 0.2067425146011013,
      "direct_sd": 0.01842384853310208,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "replication-library-04": {
      "structural_sd": 0.24171964225875367,
      "direct_sd": 0.01547753075911025,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "replication-library-05": {
      "structural_sd": 0.2135045620173527,
      "direct_sd": 0.015450138094754096,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "replication-library-06": {
      "structural_sd": 0.2412324872912731,
      "direct_sd": 0.012216672198455457,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "replication-library-07": {
      "structural_sd": 0.1669693546444096,
      "direct_sd": 0.033323963164752064,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "replication-library-08": {
      "structural_sd": 0.15355563525133406,
      "direct_sd": 0.013397274333638024,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "replication-library-09": {
      "structural_sd": 0.25861124591118245,
      "direct_sd": 0.024060326579540825,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "replication-library-10": {
      "structural_sd": 0.23146982769187704,
      "direct_sd": 0.039443904573353075,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "replication-library-11": {
      "structural_sd": 0.20451764139411885,
      "direct_sd": 0.037708114972028174,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "replication-library-12": {
      "structural_sd": 0.15578637811030785,
      "direct_sd": 0.024349245937427044,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "replication-library-13": {
      "structural_sd": 0.23538117007513082,
      "direct_sd": 0.010017309544239416,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "replication-library-14": {
      "structural_sd": 0.16788079631702582,
      "direct_sd": 0.022132602217941506,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "replication-library-15": {
      "structural_sd": 0.22225631709566385,
      "direct_sd": 0.02355946397207935,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    },
    "replication-library-16": {
      "structural_sd": 0.151996672698983,
      "direct_sd": 0.021573326398006985,
      "structural_weight": 1.0,
      "spectral_noise_sd": 0.0,
      "spectra_iid_negative_control": false,
      "feasible_pool_size": 177
    }
  },
  "calibration_diagnostics": {
    "hybrid": {
      "mean_conditional_90pct_coverage": 0.8753642350335825,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "pca_ei": {
      "mean_conditional_90pct_coverage": 0.8914834564447748,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "composition_ei": {
      "mean_conditional_90pct_coverage": 0.9185015006483384,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "shuffled_hybrid": {
      "mean_conditional_90pct_coverage": 0.9109208590119033,
      "diagnostic_pca_fallbacks": 0,
      "scope": "Fallback count covers the two post-commit diagnostic fits per trajectory; acquisition-time flags are in query prediction records."
    },
    "random_feature_hybrid": {
      "mean_conditional_90pct_coverage": 0.8922269512070748,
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
