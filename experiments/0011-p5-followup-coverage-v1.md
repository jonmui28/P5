# Experiment 11: Which of marginal-variance sampling and maximin saves simulated XRD observations from clustered versus spread starts?

- Experiment number: **11**
- Experiment key: `campaign:p5-followup-coverage-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original local execution record: `runs/_program_pool/p5-followup-five-locust-v1/p5-followup-coverage-v1/runs/_campaigns/p5-followup-coverage-v1/p5-followup-coverage-v1.md`.

Original record SHA-256: `25d5367ff95ddb3c759c46188bba81f3f07fa61c3ec292440c3e2a6a38a25a58`.


- Problem `p5-pima-voi-bo`
- Status `complete`
- Campaign charter (local execution artifact)

## Problem and hypothesis

Which of marginal-variance sampling and maximin saves simulated XRD observations from clustered versus spread starts?

## Experiment design

- Objective `maximize` the observed `completed_trajectories`
- Policy `fixed_schedule` with seed `661001`
- Budget **1** archived-history replay blocks with **0** new acquisitions
- Observations `completed_trajectories`, `validation_fits`, `regression_fits`, `evaluator_fits`, `virtual_training_events`, `unique_training_spectra_by_condition`, `heldout_rows_per_condition`, `physical_measurements`
- Input `block` bounded by `[0, 1]`

### Protocol

> # Which of marginal-variance sampling and maximin saves simulated XRD observations from clustered versus spread starts?
>
> Active conditions: clustered, spread.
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
- [Latest MLflow replay block](http://127.0.0.1:5002/#/experiments/6/runs/315aefa7c3444a9c85d5572fa88ba14a)

## Results analysis

Analysis will be added when a proposal is reviewed for these results.

## Next steps

Use a proposal checkpoint to review the results and recommend a follow-up.


## Saved primary decision

```json
{
  "maps": 24,
  "primary": {
    "clustered": {
      "mean_capped_count_difference_marginal_minus_maximin": 0.08333333333333333,
      "simultaneous_interval": [
        -0.06944444444444446,
        0.2638888888888889
      ],
      "attainment_by_40_marginal_maximin": [
        1.0,
        1.0
      ],
      "marginal_saving": false,
      "maximin_saving": false
    },
    "spread": {
      "mean_capped_count_difference_marginal_minus_maximin": 0.388888888888889,
      "simultaneous_interval": [
        -0.11111111111111109,
        1.2222222222222223
      ],
      "attainment_by_40_marginal_maximin": [
        1.0,
        1.0
      ],
      "marginal_saving": false,
      "maximin_saving": false
    },
    "condition_interaction": {
      "definition": "(spread marginal-minus-maximin) minus (clustered marginal-minus-maximin)",
      "difference": 0.30555555555555564,
      "simultaneous_interval": [
        -0.20833333333333337,
        1.0416666666666667
      ]
    }
  },
  "primary_family_size": 3,
  "secondary_family_size": 12,
  "threshold": {
    "clustered/marginal_vs_maximin": {
      "mean_capped_count_difference": 0.08333333333333333,
      "simultaneous_interval": [
        -0.09722222222222217,
        0.30555555555555564
      ],
      "attainment_by_40": [
        1.0,
        1.0
      ],
      "proposed_saving": false,
      "comparator_saving": false
    },
    "clustered/marginal_vs_alc": {
      "mean_capped_count_difference": -1.638888888888889,
      "simultaneous_interval": [
        -2.513888888888889,
        -0.8611111111111113
      ],
      "attainment_by_40": [
        1.0,
        1.0
      ],
      "proposed_saving": true,
      "comparator_saving": false
    },
    "clustered/marginal_vs_random": {
      "mean_capped_count_difference": -6.902777777777779,
      "simultaneous_interval": [
        -9.777777777777777,
        -4.407349537036984
      ],
      "attainment_by_40": [
        1.0,
        0.9722222222222222
      ],
      "proposed_saving": true,
      "comparator_saving": false
    },
    "clustered/maximin_vs_alc": {
      "mean_capped_count_difference": -1.722222222222222,
      "simultaneous_interval": [
        -2.587991898148148,
        -0.9444444444444443
      ],
      "attainment_by_40": [
        1.0,
        1.0
      ],
      "proposed_saving": true,
      "comparator_saving": false
    },
    "clustered/maximin_vs_random": {
      "mean_capped_count_difference": -6.986111111111112,
      "simultaneous_interval": [
        -9.833333333333334,
        -4.5
      ],
      "attainment_by_40": [
        1.0,
        0.9722222222222222
      ],
      "proposed_saving": true,
      "comparator_saving": false
    },
    "clustered/alc_vs_random": {
      "mean_capped_count_difference": -5.263888888888888,
      "simultaneous_interval": [
        -7.657436342592593,
        -3.319444444444444
      ],
      "attainment_by_40": [
        1.0,
        0.9722222222222222
      ],
      "proposed_saving": true,
      "comparator_saving": false
    },
    "spread/marginal_vs_maximin": {
      "mean_capped_count_difference": 0.388888888888889,
      "simultaneous_interval": [
        -0.15277777777777768,
        1.3888888888888893
      ],
      "attainment_by_40": [
        1.0,
        1.0
      ],
      "proposed_saving": false,
      "comparator_saving": false
    },
    "spread/marginal_vs_alc": {
      "mean_capped_count_difference": 1.1102230246251565e-16,
      "simultaneous_interval": [
        -0.47222222222222204,
        0.6388888888888893
      ],
      "attainment_by_40": [
        1.0,
        1.0
      ],
      "proposed_saving": false,
      "comparator_saving": false
    },
    "spread/marginal_vs_random": {
      "mean_capped_count_difference": -0.9444444444444445,
      "simultaneous_interval": [
        -1.879658564814815,
        -0.19444444444444453
      ],
      "attainment_by_40": [
        1.0,
        0.9722222222222222
      ],
      "proposed_saving": true,
      "comparator_saving": false
    },
    "spread/maximin_vs_alc": {
      "mean_capped_count_difference": -0.38888888888888884,
      "simultaneous_interval": [
        -1.3194444444444444,
        0.08333333333333334
      ],
      "attainment_by_40": [
        1.0,
        1.0
      ],
      "proposed_saving": false,
      "comparator_saving": false
    },
    "spread/maximin_vs_random": {
      "mean_capped_count_difference": -1.3333333333333333,
      "simultaneous_interval": [
        -2.986111111111112,
        -0.2222222222222222
      ],
      "attainment_by_40": [
        1.0,
        0.9722222222222222
      ],
      "proposed_saving": true,
      "comparator_saving": false
    },
    "spread/alc_vs_random": {
      "mean_capped_count_difference": -0.9444444444444445,
      "simultaneous_interval": [
        -2.291666666666667,
        -0.08333333333333337
      ],
      "attainment_by_40": [
        1.0,
        0.9722222222222222
      ],
      "proposed_saving": true,
      "comparator_saving": false
    }
  },
  "curves": {
    "clustered/marginal_vs_maximin": {
      "ratio": 0.9754637273444177,
      "simultaneous_interval": [
        0.9510668896230693,
        0.9980261366558004
      ],
      "result": "practical_equivalence"
    },
    "clustered/marginal_vs_alc": {
      "ratio": 0.8548894746619752,
      "simultaneous_interval": [
        0.8067029231567001,
        0.9052641976278272
      ],
      "result": "numerator_advantage"
    },
    "clustered/marginal_vs_random": {
      "ratio": 0.49167052834094566,
      "simultaneous_interval": [
        0.45551559540888287,
        0.5435716416555701
      ],
      "result": "numerator_advantage"
    },
    "clustered/maximin_vs_alc": {
      "ratio": 0.8763928895534728,
      "simultaneous_interval": [
        0.8307902544799131,
        0.9223378207902101
      ],
      "result": "numerator_advantage"
    },
    "clustered/maximin_vs_random": {
      "ratio": 0.5040377356515955,
      "simultaneous_interval": [
        0.46671243121717276,
        0.5529020859010283
      ],
      "result": "numerator_advantage"
    },
    "clustered/alc_vs_random": {
      "ratio": 0.5751275959215114,
      "simultaneous_interval": [
        0.5384999923942988,
        0.6170569079905657
      ],
      "result": "numerator_advantage"
    },
    "spread/marginal_vs_maximin": {
      "ratio": 1.0136580897169325,
      "simultaneous_interval": [
        0.9828836723302145,
        1.045290380820723
      ],
      "result": "practical_equivalence"
    },
    "spread/marginal_vs_alc": {
      "ratio": 0.9892189514050083,
      "simultaneous_interval": [
        0.9643091077366638,
        1.0104775939230939
      ],
      "result": "practical_equivalence"
    },
    "spread/marginal_vs_random": {
      "ratio": 0.7288088859500202,
      "simultaneous_interval": [
        0.6664085372932811,
        0.7887560342475869
      ],
      "result": "numerator_advantage"
    },
    "spread/maximin_vs_alc": {
      "ratio": 0.975890156099135,
      "simultaneous_interval": [
        0.9542351126777955,
        0.9967450460480657
      ],
      "result": "practical_equivalence"
    },
    "spread/maximin_vs_random": {
      "ratio": 0.718988871438438,
      "simultaneous_interval": [
        0.6587079479412213,
        0.7725224010789
      ],
      "result": "numerator_advantage"
    },
    "spread/alc_vs_random": {
      "ratio": 0.7367518433759057,
      "simultaneous_interval": [
        0.6773208399884348,
        0.795497627972047
      ],
      "result": "numerator_advantage"
    }
  },
  "attainment_by_40": {
    "clustered/marginal": 1.0,
    "clustered/maximin": 1.0,
    "clustered/alc": 1.0,
    "clustered/random": 0.9722222222222222,
    "spread/marginal": 1.0,
    "spread/maximin": 1.0,
    "spread/alc": 1.0,
    "spread/random": 0.9722222222222222
  },
  "attainment_by_24": {
    "clustered/marginal": 1.0,
    "clustered/maximin": 1.0,
    "clustered/alc": 1.0,
    "clustered/random": 0.8888888888888888,
    "spread/marginal": 0.9722222222222222,
    "spread/maximin": 0.9722222222222222,
    "spread/alc": 0.9722222222222222,
    "spread/random": 0.9722222222222222
  },
  "mean_error": {
    "clustered/marginal": 0.04622826494098298,
    "clustered/maximin": 0.04739106503409804,
    "clustered/alc": 0.05407513639030556,
    "clustered/random": 0.09402285123123405,
    "spread/marginal": 0.04914881189541808,
    "spread/maximin": 0.048486577864872614,
    "spread/alc": 0.049684462500047134,
    "spread/random": 0.067437174330485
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
      "clustered": 1.0010822790458378,
      "spread": 0.5473237166249842
    },
    "eligible_pool_sizes": {
      "clustered": [
        142
      ],
      "spread": [
        142
      ]
    },
    "noise_standard_deviation_relative_to_scale": 0,
    "retuning_counts": []
  },
  "normalization_scale": 0.011811093149015659,
  "pairing_audit": {
    "verified": true,
    "phase_seeds": [
      661001,
      661002,
      661003,
      661004,
      661005,
      661006,
      661007,
      661008,
      661009,
      661010,
      661011,
      661012,
      661013,
      661014,
      661015,
      661016,
      661017,
      661018,
      661019,
      661020,
      661021,
      661022,
      661023,
      661024
    ],
    "starts_per_map": 3,
    "arms": [
      "marginal",
      "maximin",
      "alc",
      "random"
    ],
    "conditions": [
      "clustered",
      "spread"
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
    "commit_sha256": "b5f3e0ca04f45048fa73625740c947d38077313440ece150813381527bddecc2",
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
- From clustered starts, marginal variance took 0.08 more observations than maximin on average to first reach the target (primary simultaneous interval −0.07 to 0.26). From spread starts, it took 0.39 more (−0.11 to 1.22). Both policies reached the target by 40 on every trajectory. Their learning curves met the practical-equivalence criterion for both starts, while the interval for the change in count difference across starts included zero (−0.21 to 1.04).
- Stopping at Experiment 15 follows the approved five-replay limit. All five replays completed, using simulated observations only. The budget was exhausted while the restricted-pool policy choice remained open.
