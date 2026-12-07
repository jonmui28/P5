# Experiment 15: Does restricting the candidate pool change marginal-variance sampling's measurement cost relative to maximin?

- Experiment number: **15**
- Experiment key: `campaign:p5-followup-restricted-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original local execution record: `runs/_program_pool/p5-followup-five-locust-v1/p5-followup-restricted-v1/runs/_campaigns/p5-followup-restricted-v1/p5-followup-restricted-v1.md`.

Original record SHA-256: `07d686fecc78ff8c0d94cc43d135eaf0d704c6d038179cb7bc82813d51455ecc`.


- Problem `p5-pima-voi-bo`
- Status `complete`
- Campaign charter (local execution artifact)

## Problem and hypothesis

Does restricting the candidate pool change marginal-variance sampling's measurement cost relative to maximin?

## Experiment design

- Objective `maximize` the observed `completed_trajectories`
- Policy `fixed_schedule` with seed `665001`
- Budget **1** archived-history replay blocks with **0** new acquisitions
- Observations `completed_trajectories`, `validation_fits`, `regression_fits`, `evaluator_fits`, `virtual_training_events`, `unique_training_spectra_by_condition`, `heldout_rows_per_condition`, `physical_measurements`
- Input `block` bounded by `[0, 1]`

### Protocol

> # Does restricting the candidate pool change marginal-variance sampling's measurement cost relative to maximin?
>
> Active conditions: native, restricted.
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
- [Latest MLflow replay block](http://127.0.0.1:5002/#/experiments/6/runs/79a649f0be4243d5a80131bd68305d47)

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
      "mean_capped_count_difference_marginal_minus_maximin": -0.04166666666666663,
      "simultaneous_interval": [
        -0.19444444444444442,
        0.06944444444444457
      ],
      "attainment_by_40_marginal_maximin": [
        1.0,
        1.0
      ],
      "marginal_saving": false,
      "maximin_saving": false
    },
    "restricted": {
      "mean_capped_count_difference_marginal_minus_maximin": -0.5138888888888888,
      "simultaneous_interval": [
        -1.8055555555555554,
        0.09722222222222217
      ],
      "attainment_by_40_marginal_maximin": [
        1.0,
        0.9861111111111112
      ],
      "marginal_saving": false,
      "maximin_saving": false
    },
    "condition_interaction": {
      "definition": "(restricted marginal-minus-maximin) minus (native marginal-minus-maximin)",
      "difference": -0.47222222222222204,
      "simultaneous_interval": [
        -1.7638888888888886,
        0.12499999999999996
      ]
    }
  },
  "primary_family_size": 3,
  "secondary_family_size": 12,
  "threshold": {
    "native/marginal_vs_maximin": {
      "mean_capped_count_difference": -0.04166666666666663,
      "simultaneous_interval": [
        -0.22222222222222227,
        0.09722222222222228
      ],
      "attainment_by_40": [
        1.0,
        1.0
      ],
      "proposed_saving": false,
      "comparator_saving": false
    },
    "native/marginal_vs_alc": {
      "mean_capped_count_difference": -0.5,
      "simultaneous_interval": [
        -1.097222222222222,
        -0.05555555555555553
      ],
      "attainment_by_40": [
        1.0,
        1.0
      ],
      "proposed_saving": true,
      "comparator_saving": false
    },
    "native/marginal_vs_random": {
      "mean_capped_count_difference": -4.333333333333333,
      "simultaneous_interval": [
        -6.875,
        -2.2777777777777777
      ],
      "attainment_by_40": [
        1.0,
        0.9861111111111112
      ],
      "proposed_saving": true,
      "comparator_saving": false
    },
    "native/maximin_vs_alc": {
      "mean_capped_count_difference": -0.4583333333333333,
      "simultaneous_interval": [
        -1.115769675925926,
        1.4802973661668753e-16
      ],
      "attainment_by_40": [
        1.0,
        1.0
      ],
      "proposed_saving": false,
      "comparator_saving": false
    },
    "native/maximin_vs_random": {
      "mean_capped_count_difference": -4.291666666666667,
      "simultaneous_interval": [
        -6.861111111111111,
        -2.194444444444444
      ],
      "attainment_by_40": [
        1.0,
        0.9861111111111112
      ],
      "proposed_saving": true,
      "comparator_saving": false
    },
    "native/alc_vs_random": {
      "mean_capped_count_difference": -3.8333333333333335,
      "simultaneous_interval": [
        -5.856539351851851,
        -2.1527777777777777
      ],
      "attainment_by_40": [
        1.0,
        0.9861111111111112
      ],
      "proposed_saving": true,
      "comparator_saving": false
    },
    "restricted/marginal_vs_maximin": {
      "mean_capped_count_difference": -0.5138888888888888,
      "simultaneous_interval": [
        -2.1527777777777772,
        0.13888888888888895
      ],
      "attainment_by_40": [
        1.0,
        0.9861111111111112
      ],
      "proposed_saving": false,
      "comparator_saving": false
    },
    "restricted/marginal_vs_alc": {
      "mean_capped_count_difference": -0.875,
      "simultaneous_interval": [
        -2.6991030092592596,
        -0.027777777777777776
      ],
      "attainment_by_40": [
        1.0,
        0.9861111111111112
      ],
      "proposed_saving": true,
      "comparator_saving": false
    },
    "restricted/marginal_vs_random": {
      "mean_capped_count_difference": -3.9305555555555554,
      "simultaneous_interval": [
        -6.138888888888888,
        -2.125
      ],
      "attainment_by_40": [
        1.0,
        0.9861111111111112
      ],
      "proposed_saving": true,
      "comparator_saving": false
    },
    "restricted/maximin_vs_alc": {
      "mean_capped_count_difference": -0.3611111111111113,
      "simultaneous_interval": [
        -1.0694444444444446,
        0.11111111111111112
      ],
      "attainment_by_40": [
        0.9861111111111112,
        0.9861111111111112
      ],
      "proposed_saving": false,
      "comparator_saving": false
    },
    "restricted/maximin_vs_random": {
      "mean_capped_count_difference": -3.4166666666666665,
      "simultaneous_interval": [
        -5.601880787037037,
        -1.7777777777777777
      ],
      "attainment_by_40": [
        0.9861111111111112,
        0.9861111111111112
      ],
      "proposed_saving": true,
      "comparator_saving": false
    },
    "restricted/alc_vs_random": {
      "mean_capped_count_difference": -3.0555555555555554,
      "simultaneous_interval": [
        -4.972222222222222,
        -1.5555555555555554
      ],
      "attainment_by_40": [
        0.9861111111111112,
        0.9861111111111112
      ],
      "proposed_saving": true,
      "comparator_saving": false
    }
  },
  "curves": {
    "native/marginal_vs_maximin": {
      "ratio": 0.992621765156882,
      "simultaneous_interval": [
        0.9495607969199032,
        1.0241040691577885
      ],
      "result": "inconclusive"
    },
    "native/marginal_vs_alc": {
      "ratio": 0.9676304834803484,
      "simultaneous_interval": [
        0.9291175565760174,
        1.0013080140665302
      ],
      "result": "inconclusive"
    },
    "native/marginal_vs_random": {
      "ratio": 0.6073270658596182,
      "simultaneous_interval": [
        0.5497101221145219,
        0.6736470301821895
      ],
      "result": "numerator_advantage"
    },
    "native/maximin_vs_alc": {
      "ratio": 0.974822956181518,
      "simultaneous_interval": [
        0.9491080221187738,
        1.0029991841609902
      ],
      "result": "inconclusive"
    },
    "native/maximin_vs_random": {
      "ratio": 0.6118413752126736,
      "simultaneous_interval": [
        0.568590170314627,
        0.6634343455215396
      ],
      "result": "numerator_advantage"
    },
    "native/alc_vs_random": {
      "ratio": 0.6276435852611835,
      "simultaneous_interval": [
        0.5835496873943031,
        0.6806683209030345
      ],
      "result": "numerator_advantage"
    },
    "restricted/marginal_vs_maximin": {
      "ratio": 0.9600622469592913,
      "simultaneous_interval": [
        0.9121103424807617,
        1.000109024659677
      ],
      "result": "inconclusive"
    },
    "restricted/marginal_vs_alc": {
      "ratio": 0.9701858268343115,
      "simultaneous_interval": [
        0.9416407927363216,
        0.9972401092111197
      ],
      "result": "inconclusive"
    },
    "restricted/marginal_vs_random": {
      "ratio": 0.6576747389869649,
      "simultaneous_interval": [
        0.6072553132422361,
        0.7059333302294212
      ],
      "result": "numerator_advantage"
    },
    "restricted/maximin_vs_alc": {
      "ratio": 1.010544711977878,
      "simultaneous_interval": [
        0.9760823730853907,
        1.0523355965641492
      ],
      "result": "practical_equivalence"
    },
    "restricted/maximin_vs_random": {
      "ratio": 0.6850334351443899,
      "simultaneous_interval": [
        0.6245939260480675,
        0.751839902611983
      ],
      "result": "numerator_advantage"
    },
    "restricted/alc_vs_random": {
      "ratio": 0.677885329589836,
      "simultaneous_interval": [
        0.6247347997167269,
        0.7270726252830474
      ],
      "result": "numerator_advantage"
    }
  },
  "attainment_by_40": {
    "native/marginal": 1.0,
    "native/maximin": 1.0,
    "native/alc": 1.0,
    "native/random": 0.9861111111111112,
    "restricted/marginal": 1.0,
    "restricted/maximin": 0.9861111111111112,
    "restricted/alc": 0.9861111111111112,
    "restricted/random": 0.9861111111111112
  },
  "attainment_by_24": {
    "native/marginal": 1.0,
    "native/maximin": 1.0,
    "native/alc": 1.0,
    "native/random": 0.9722222222222222,
    "restricted/marginal": 1.0,
    "restricted/maximin": 0.9861111111111112,
    "restricted/alc": 0.9861111111111112,
    "restricted/random": 0.9583333333333334
  },
  "mean_error": {
    "native/marginal": 0.046762077832176625,
    "native/maximin": 0.04710966399652335,
    "native/alc": 0.048326379367446125,
    "native/random": 0.07699653195266212,
    "restricted/marginal": 0.04999449955786956,
    "restricted/maximin": 0.052074227182885395,
    "restricted/alc": 0.05153084921988623,
    "restricted/random": 0.0760170591847233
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
      "native": 0.6957350435802064,
      "restricted": 0.6957350435802064
    },
    "eligible_pool_sizes": {
      "native": [
        142
      ],
      "restricted": [
        73
      ]
    },
    "noise_standard_deviation_relative_to_scale": 0,
    "retuning_counts": []
  },
  "normalization_scale": 0.011811093149015659,
  "pairing_audit": {
    "verified": true,
    "phase_seeds": [
      665001,
      665002,
      665003,
      665004,
      665005,
      665006,
      665007,
      665008,
      665009,
      665010,
      665011,
      665012,
      665013,
      665014,
      665015,
      665016,
      665017,
      665018,
      665019,
      665020,
      665021,
      665022,
      665023,
      665024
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
      "restricted"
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
    "commit_sha256": "3d6ba7056ea0c4ca457f97b55b2abe67daa6ebf24a2a5e390e184217941a92d9",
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
- In the latest replay, restricting the candidate pool from 142 to 73 produced the largest estimated saving for marginal variance. Its mean capped count minus maximin’s was −0.51 observations (−1.81 to 0.10), compared with −0.04 (−0.19 to 0.07) in the full pool. The change attributable to restriction remained uncertain (−0.47, interval −1.76 to 0.13). In the restricted pool, marginal variance reached the target in 72 of 72 trajectories and maximin in 71 of 72.
- Stopping at Experiment 15 follows the approved five-replay limit. All five replays completed, using simulated observations only. The budget was exhausted while the restricted-pool policy choice remained open.
