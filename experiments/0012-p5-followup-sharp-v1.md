# Experiment 12: On native versus sharper phase maps, which policy reaches the forecast target sooner within 40 observations?

- Experiment number: **12**
- Experiment key: `campaign:p5-followup-sharp-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original local execution record: `runs/_program_pool/p5-followup-five-locust-v1/p5-followup-sharp-v1/runs/_campaigns/p5-followup-sharp-v1/p5-followup-sharp-v1.md`.

Original record SHA-256: `f8c6fab28513fe0634089a5be90292d3bfbb4d3c00db112655668a12e407daf0`.


- Problem `p5-pima-voi-bo`
- Status `complete`
- Campaign charter (local execution artifact)

## Problem and hypothesis

On native versus sharper phase maps, which policy reaches the forecast target sooner within 40 observations?

## Experiment design

- Objective `maximize` the observed `completed_trajectories`
- Policy `fixed_schedule` with seed `662001`
- Budget **1** archived-history replay blocks with **0** new acquisitions
- Observations `completed_trajectories`, `validation_fits`, `regression_fits`, `evaluator_fits`, `virtual_training_events`, `unique_training_spectra_by_condition`, `heldout_rows_per_condition`, `physical_measurements`
- Input `block` bounded by `[0, 1]`

### Protocol

> # On native versus sharper phase maps, which policy reaches the forecast target sooner within 40 observations?
>
> Active conditions: native, sharp.
>
> ## Registered shared protocol
>
> One replay-block call per experiment; zero physical measurements. Use 24 fresh,
> experiment-specific phase-map seeds, three starts per map and four acquisition
> policies: marginal variance, maximin, uniform integrated variance reduction
> (ALC), and seeded random sampling. Each two-condition experiment has 576
> trajectories. Every trajectory starts with four observations and ends at 40.
> The three fixed phase fingerprints, canonical 177-composition grid, 281-channel
> spectra and fixed 35-composition holdout are reused. No holdout spectrum or
> unmeasured candidate spectrum may enter acquisition or hyperparameter tuning.
> Do not use PIMA or peak shifts in this extension.
>
> Across policies within each map/start/condition, share the initial four rows,
> eligible pool, initial tuning, model family, heldout rows and observation budget.
> Use the inherited direct Gaussian KRR learner, observed-only LOO bandwidth/ridge
> selection, deterministic row tie breaks and fixed normalization: RMS channel
> difference across the three unordered fixed fingerprint pairs. Random seeds
> are frozen in the manifest and audited against previous manifest seed fields.
> New maps are independent of the completed Experiments 01–10. Reused grid and
> fingerprints are not new measurements. The prior eight-run Locust reproduction
> and its earlier local Experiment 03 are not independent replications.
>
> Commit all query histories and per-step kernel settings before evaluating heldout
> truth. Preserve map seeds, start IDs, initial and eligible rows, full query order,
> per-step kernel settings, acquired spectra, dense heldout error curves and an
> automated within-condition pairing audit. Dense evaluation refits each recorded
> prefix only; it cannot change acquisition. Count these extra evaluator fits as
> computation, not observations or acquisition-time validation fits.
>
> ## Primary endpoint and decisions
>
> At every integer count from 4 through 40, evaluate heldout normalized RMSE across
> all 35 compositions and 281 channels. The target remains <= 0.10. First crossing
> is the first tested count reaching the target, including 4; misses are capped
> at 40 and separately reported as nonattainment. This is restricted first-crossing
> cost within the tested horizon, not eventual uncensored time-to-target.
>
> Within each condition, calculate marginal-minus-maximin capped first-crossing
> differences. Average the three starts within each map, then weight maps equally.
> Use 20,000 bootstrap resamples of whole paired maps, keeping conditions, policies
> and starts together. The primary family has three contrasts: the two within-
> condition differences and (second-condition difference minus first-condition
> difference). For each use two-sided quantiles 0.05/(2*3) and 1-0.05/(2*3), giving
> Bonferroni simultaneous 95% intervals within this experiment. Negative differences
> favor marginal variance; positive differences favor maximin. Claim simulated
> measurement savings only if that within-condition interval excludes zero and
> the favored policy's attainment by 40 is at least the comparator's. Report
> nonattainment even when capped counts match. Report interaction sign and interval
> without treating it as a within-condition saving. Report attainment by 24 and 40.
>
> ## Secondary endpoints and limits
>
> Calculate each trajectory's heldout curve error by trapezoid integration at every
> integer count 4..40 divided by 36. Average starts within maps and weight maps
> equally. Report all six policy-pair ratios within both conditions, with a separate
> 12-contrast Bonferroni simultaneous 95% interval family; use the inherited band
> [0.95, 1/0.95] for practical equivalence and clear advantages. Report all twelve
> paired capped-count differences and attainment fractions with their own 12-
> contrast interval family, explicitly secondary. These three families are separate;
> no pooled confirmatory claim across the five experiments is authorized. Never
> rank policies using unpaired raw means from different experiments. Conclusions
> apply to this simulator/grid/learner and fixed target, not physical XRD savings.
>
> ## Condition definitions and stopping
>
> Coverage: clustered versus farthest-point spread starts, anchored on the same
> seeded initial point; report achieved covering radii. Sharp: native versus the
> inherited exponent-0.5 phase transform (native exponent 0.25); report the median
> ratio of 90th-percentile neighboring spectral slopes, and attribute an effect to
> increased sharpness only if it is >= 1.2. Noise: native versus independent seeded
> per-row/channel Gaussian observation noise with SD 0.02*normalization scale;
> heldout evaluation always uses clean truth. Retuning: fixed initial kernel versus
> retuning from already observed data at counts 8,12,16,24,32 before acquisition.
> Restricted: full visible pool versus four shared starts plus a seeded half of
> the remaining visible pool, fixed throughout each trajectory; report pool sizes.
> All policies use the same eligible candidates within a condition. Uniform ALC
> continues integrating over the full non-heldout visible grid, as in Experiment 10.
>
> Stop each trajectory at 40, each experiment at its one replay-block call, and
> this program after five starts (Experiment 15 overall). Require a passing plan
> review before every run; stop after three failed designer/reviewer passes.
> Stop and surface runtime or provenance failures. Analyze each verified result
> before selecting the next eligible registered comparison.

## Results

- **1** completed replay blocks using **0** new acquisitions
- Best observed `completed_trajectories` **576** at replay block 1 with `block=0`
- [Latest MLflow replay block](http://127.0.0.1:5002/#/experiments/6/runs/1b146230b55640d49d0bbae069e7d751)

## Results analysis

Analysis will be added when a proposal is reviewed for these results.

## Next steps

Use a proposal checkpoint to review the results and recommend a follow-up.


## Saved primary decision

```json
{
  "maps": 24,
  "primary": {
    "native": {
      "mean_capped_count_difference_marginal_minus_maximin": 0.5277777777777778,
      "simultaneous_interval": [
        7.401486830834377e-17,
        1.3888888888888888
      ],
      "attainment_by_40_marginal_maximin": [
        0.9722222222222222,
        1.0
      ],
      "marginal_saving": false,
      "maximin_saving": true
    },
    "sharp": {
      "mean_capped_count_difference_marginal_minus_maximin": 0.8194444444444446,
      "simultaneous_interval": [
        -0.6527777777777778,
        2.4027777777777777
      ],
      "attainment_by_40_marginal_maximin": [
        0.8333333333333334,
        0.8611111111111112
      ],
      "marginal_saving": false,
      "maximin_saving": false
    },
    "condition_interaction": {
      "definition": "(sharp marginal-minus-maximin) minus (native marginal-minus-maximin)",
      "difference": 0.2916666666666668,
      "simultaneous_interval": [
        -0.9166666666666665,
        1.513888888888889
      ]
    }
  },
  "primary_family_size": 3,
  "secondary_family_size": 12,
  "threshold": {
    "native/marginal_vs_maximin": {
      "mean_capped_count_difference": 0.5277777777777778,
      "simultaneous_interval": [
        -0.041666666666666595,
        1.587991898148175
      ],
      "attainment_by_40": [
        0.9722222222222222,
        1.0
      ],
      "proposed_saving": false,
      "comparator_saving": false
    },
    "native/marginal_vs_alc": {
      "mean_capped_count_difference": 0.20833333333333326,
      "simultaneous_interval": [
        -0.31021412037037055,
        0.8888888888888888
      ],
      "attainment_by_40": [
        0.9722222222222222,
        0.9861111111111112
      ],
      "proposed_saving": false,
      "comparator_saving": false
    },
    "native/marginal_vs_random": {
      "mean_capped_count_difference": -3.5416666666666665,
      "simultaneous_interval": [
        -5.990769675925925,
        -1.7638888888888886
      ],
      "attainment_by_40": [
        0.9722222222222222,
        0.9722222222222222
      ],
      "proposed_saving": true,
      "comparator_saving": false
    },
    "native/maximin_vs_alc": {
      "mean_capped_count_difference": -0.3194444444444445,
      "simultaneous_interval": [
        -0.9213252314814816,
        0.0833333333333331
      ],
      "attainment_by_40": [
        1.0,
        0.9861111111111112
      ],
      "proposed_saving": false,
      "comparator_saving": false
    },
    "native/maximin_vs_random": {
      "mean_capped_count_difference": -4.069444444444444,
      "simultaneous_interval": [
        -6.888888888888888,
        -2.097222222222222
      ],
      "attainment_by_40": [
        1.0,
        0.9722222222222222
      ],
      "proposed_saving": true,
      "comparator_saving": false
    },
    "native/alc_vs_random": {
      "mean_capped_count_difference": -3.75,
      "simultaneous_interval": [
        -6.574103009259258,
        -1.981452546296269
      ],
      "attainment_by_40": [
        0.9861111111111112,
        0.9722222222222222
      ],
      "proposed_saving": true,
      "comparator_saving": false
    },
    "sharp/marginal_vs_maximin": {
      "mean_capped_count_difference": 0.8194444444444446,
      "simultaneous_interval": [
        -0.9444444444444443,
        2.712991898148175
      ],
      "attainment_by_40": [
        0.8333333333333334,
        0.8611111111111112
      ],
      "proposed_saving": false,
      "comparator_saving": false
    },
    "sharp/marginal_vs_alc": {
      "mean_capped_count_difference": -0.5833333333333333,
      "simultaneous_interval": [
        -2.138888888888889,
        0.8611111111111112
      ],
      "attainment_by_40": [
        0.8333333333333334,
        0.8194444444444444
      ],
      "proposed_saving": false,
      "comparator_saving": false
    },
    "sharp/marginal_vs_random": {
      "mean_capped_count_difference": -8.972222222222223,
      "simultaneous_interval": [
        -13.0,
        -5.439785879629603
      ],
      "attainment_by_40": [
        0.8333333333333334,
        0.7361111111111112
      ],
      "proposed_saving": true,
      "comparator_saving": false
    },
    "sharp/maximin_vs_alc": {
      "mean_capped_count_difference": -1.402777777777778,
      "simultaneous_interval": [
        -3.3333333333333326,
        0.40743634259261924
      ],
      "attainment_by_40": [
        0.8611111111111112,
        0.8194444444444444
      ],
      "proposed_saving": false,
      "comparator_saving": false
    },
    "sharp/maximin_vs_random": {
      "mean_capped_count_difference": -9.791666666666666,
      "simultaneous_interval": [
        -13.157436342592593,
        -6.597222222222223
      ],
      "attainment_by_40": [
        0.8611111111111112,
        0.7361111111111112
      ],
      "proposed_saving": true,
      "comparator_saving": false
    },
    "sharp/alc_vs_random": {
      "mean_capped_count_difference": -8.388888888888888,
      "simultaneous_interval": [
        -12.736197916666665,
        -5.0231192129629365
      ],
      "attainment_by_40": [
        0.8194444444444444,
        0.7361111111111112
      ],
      "proposed_saving": true,
      "comparator_saving": false
    }
  },
  "curves": {
    "native/marginal_vs_maximin": {
      "ratio": 1.0221088062029478,
      "simultaneous_interval": [
        0.9894284039115016,
        1.0510316675813476
      ],
      "result": "practical_equivalence"
    },
    "native/marginal_vs_alc": {
      "ratio": 0.991571893825318,
      "simultaneous_interval": [
        0.9637316855332384,
        1.0162429640575936
      ],
      "result": "practical_equivalence"
    },
    "native/marginal_vs_random": {
      "ratio": 0.6380633457252393,
      "simultaneous_interval": [
        0.570636302493603,
        0.7044640116086228
      ],
      "result": "numerator_advantage"
    },
    "native/maximin_vs_alc": {
      "ratio": 0.97012361874557,
      "simultaneous_interval": [
        0.9483796051695572,
        0.9941016389742192
      ],
      "result": "inconclusive"
    },
    "native/maximin_vs_random": {
      "ratio": 0.6242616655418453,
      "simultaneous_interval": [
        0.566970489763866,
        0.6802983111114971
      ],
      "result": "numerator_advantage"
    },
    "native/alc_vs_random": {
      "ratio": 0.643486720124446,
      "simultaneous_interval": [
        0.5827074038333004,
        0.7004917279511884
      ],
      "result": "numerator_advantage"
    },
    "sharp/marginal_vs_maximin": {
      "ratio": 1.021773731465549,
      "simultaneous_interval": [
        0.9887329439050153,
        1.0580607389929337
      ],
      "result": "inconclusive"
    },
    "sharp/marginal_vs_alc": {
      "ratio": 0.9799225852472913,
      "simultaneous_interval": [
        0.940871642074231,
        1.0182879357177639
      ],
      "result": "inconclusive"
    },
    "sharp/marginal_vs_random": {
      "ratio": 0.6367540595830203,
      "simultaneous_interval": [
        0.5692122569573757,
        0.7120594274152064
      ],
      "result": "numerator_advantage"
    },
    "sharp/maximin_vs_alc": {
      "ratio": 0.9590406907816764,
      "simultaneous_interval": [
        0.9283746249430543,
        0.9894753956613371
      ],
      "result": "inconclusive"
    },
    "sharp/maximin_vs_random": {
      "ratio": 0.6231849968091392,
      "simultaneous_interval": [
        0.5702486137920059,
        0.6798785838076777
      ],
      "result": "numerator_advantage"
    },
    "sharp/alc_vs_random": {
      "ratio": 0.6498003711408799,
      "simultaneous_interval": [
        0.5907046483604352,
        0.707658920023162
      ],
      "result": "numerator_advantage"
    }
  },
  "attainment_by_40": {
    "native/marginal": 0.9722222222222222,
    "native/maximin": 1.0,
    "native/alc": 0.9861111111111112,
    "native/random": 0.9722222222222222,
    "sharp/marginal": 0.8333333333333334,
    "sharp/maximin": 0.8611111111111112,
    "sharp/alc": 0.8194444444444444,
    "sharp/random": 0.7361111111111112
  },
  "attainment_by_24": {
    "native/marginal": 0.9722222222222222,
    "native/maximin": 0.9861111111111112,
    "native/alc": 0.9722222222222222,
    "native/random": 0.9305555555555556,
    "sharp/marginal": 0.8055555555555556,
    "sharp/maximin": 0.8333333333333334,
    "sharp/alc": 0.7916666666666666,
    "sharp/random": 0.5138888888888888
  },
  "mean_error": {
    "native/marginal": 0.04910343021288762,
    "native/maximin": 0.048041294542117224,
    "native/alc": 0.049520796745715356,
    "native/random": 0.07695698325544056,
    "sharp/marginal": 0.09222686581348527,
    "sharp/maximin": 0.09026153538044335,
    "sharp/alc": 0.09411648144655334,
    "sharp/random": 0.14483907000746915
  },
  "count_cap": 40,
  "target": 0.1,
  "evaluation_counts": [
    4,
    5,
    6,
    7,
    8,
    9,
    10,
    11,
    12,
    13,
    14,
    15,
    16,
    17,
    18,
    19,
    20,
    21,
    22,
    23,
    24,
    25,
    26,
    27,
    28,
    29,
    30,
    31,
    32,
    33,
    34,
    35,
    36,
    37,
    38,
    39,
    40
  ],
  "interpretation": "Capped first-crossing cost and attainment within the simulated horizon only; misses beyond the cap remain censored. Separate simultaneous interval families apply within this experiment, not across five experiments.",
  "condition_audit": {
    "mean_initial_covering_radius": {
      "native": 0.7201693161769439,
      "sharp": 0.7201693161769439
    },
    "eligible_pool_sizes": {
      "native": [
        142
      ],
      "sharp": [
        142
      ]
    },
    "noise_standard_deviation_relative_to_scale": 0,
    "retuning_counts": [],
    "sharpness": {
      "slope_ratios": [
        1.7414635641355363,
        1.80013862646677,
        1.6917160060586,
        1.6799292124259662,
        1.5707330776266675,
        1.5690088690022823,
        1.7981049306220374,
        1.7602268964742531,
        1.706896558026317,
        1.777153252433997,
        1.7799766143369435,
        1.683455628060537,
        1.7505686368842464,
        1.8696334411689666,
        1.7822686508114354,
        1.6470166530291395,
        1.8643895209036054,
        1.5850780626661687,
        1.688969625412382,
        1.54878744677811,
        1.7445946766502634,
        1.662890524154251,
        1.7667379982114297,
        1.7815429504680718
      ],
      "median_ratio": 1.7430291203928998,
      "manipulation_passed": true,
      "interpretation": "Do not attribute a contrast to increased sharpness unless this manipulation check passes."
    }
  },
  "normalization_scale": 0.011811093149015659,
  "pairing_audit": {
    "verified": true,
    "phase_seeds": [
      662001,
      662002,
      662003,
      662004,
      662005,
      662006,
      662007,
      662008,
      662009,
      662010,
      662011,
      662012,
      662013,
      662014,
      662015,
      662016,
      662017,
      662018,
      662019,
      662020,
      662021,
      662022,
      662023,
      662024
    ],
    "starts_per_map": 3,
    "arms": [
      "marginal",
      "maximin",
      "alc",
      "random"
    ],
    "conditions": [
      "native",
      "sharp"
    ],
    "trajectories": 576,
    "heldout_ids": [
      102,
      63,
      115,
      61,
      168,
      17,
      129,
      22,
      128,
      71,
      36,
      127,
      160,
      126,
      140,
      66,
      2,
      137,
      155,
      35,
      18,
      23,
      96,
      11,
      55,
      145,
      4,
      16,
      162,
      117,
      174,
      49,
      98,
      88,
      142
    ],
    "candidate_pool_ids": [
      0,
      1,
      3,
      5,
      6,
      7,
      8,
      9,
      10,
      12,
      13,
      14,
      15,
      19,
      20,
      21,
      24,
      25,
      26,
      27,
      28,
      29,
      30,
      31,
      32,
      33,
      34,
      37,
      38,
      39,
      40,
      41,
      42,
      43,
      44,
      45,
      46,
      47,
      48,
      50,
      51,
      52,
      53,
      54,
      56,
      57,
      58,
      59,
      60,
      62,
      64,
      65,
      67,
      68,
      69,
      70,
      72,
      73,
      74,
      75,
      76,
      77,
      78,
      79,
      80,
      81,
      82,
      83,
      84,
      85,
      86,
      87,
      89,
      90,
      91,
      92,
      93,
      94,
      95,
      97,
      99,
      100,
      101,
      103,
      104,
      105,
      106,
      107,
      108,
      109,
      110,
      111,
      112,
      113,
      114,
      116,
      118,
      119,
      120,
      121,
      122,
      123,
      124,
      125,
      130,
      131,
      132,
      133,
      134,
      135,
      136,
      138,
      139,
      141,
      143,
      144,
      146,
      147,
      148,
      149,
      150,
      151,
      152,
      153,
      154,
      156,
      157,
      158,
      159,
      161,
      163,
      164,
      165,
      166,
      167,
      169,
      170,
      171,
      172,
      173,
      175,
      176
    ],
    "commit_sha256": "4c33fcf575a6dcabdd5b9b3877bb5f0f7708a8af6440910a988889c4eb81d7d6",
    "verified_invariants": [
      "same map seeds, initial rows, initial tuning and eligible pool across arms within each condition",
      "unique query rows; heldout rows never acquired; identical 40-observation budgets",
      "all acquisition histories committed before heldout evaluation",
      "dense evaluation refits use only recorded prefixes and query-time kernel settings"
    ]
  }
}
```


## Saved factory interpretation

- Neither policy consistently saved simulated XRD measurements to reach the 0.1 forecast-error target. Across ten conditions in five replays, the primary analysis recorded one saving for maximin and none for marginal variance. The other nine comparisons left the direction of the saving unresolved.
- The pairing audits verified that policies within each condition shared map seeds, initial rows, initial kernel tuning, eligible candidates, held-out rows and a 40-observation budget. Each replay used 24 maps with three starts per map. Histories were committed before held-out scoring, and forecast error was evaluated at every count from 4 through 40. The comparisons therefore capture differences after a matched start.
- The sole recorded maximin saving occurred on the native maps in the sharpness replay. Maximin saved 0.53 observations on average. The primary interval ran from approximately 7.4 × 10⁻¹⁷ to 1.39, and the broader secondary interval included zero. On verified sharper maps, the estimated saving was 0.82 (−0.65 to 2.40). By 40, 83.3% of marginal-variance trajectories and 86.1% of maximin trajectories had reached the target. The sharpness interaction remained unresolved (−0.92 to 1.51 observations).
- Stopping at Experiment 15 follows the approved five-replay limit. All five replays completed, using simulated observations only. The budget was exhausted while the restricted-pool policy choice remained open.
