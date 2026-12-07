# Experiment 4: How does clustered versus spread-out initial coverage change the ranking of ALC and coverage controls?

- Experiment number: **4**
- Experiment key: `campaign:p5-structure-03-start-locust-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original local execution record: `runs/_program_pool/p5-structure-locust-v1/p5-structure-03-start-locust-v1/runs/_campaigns/p5-structure-03-start-locust-v1/p5-structure-03-start-locust-v1.md`.

Original record SHA-256: `05964fcf2f119a958919aad3c462bb09acef0dfbd63c1e374d72c2e9e1501cfa`.


- Problem `p5-pima-voi-bo`
- Status `complete`
- Campaign charter (local execution artifact)

## Problem and hypothesis

How does clustered versus spread-out initial coverage change the ranking of ALC and coverage controls?

## Experiment design

- Objective `maximize` the observed `completed_trajectories`
- Policy `fixed_schedule` with seed `503001`
- Budget **1** archived-history replay blocks with **0** new acquisitions
- Observations `completed_trajectories`, `validation_fits`, `regression_fits`, `virtual_training_events`, `unique_training_spectra_by_condition`, `heldout_rows_per_condition`, `physical_measurements`
- Input `block` bounded by `[0, 1]`

### Protocol

> # How does clustered versus spread-out initial coverage change the ranking of ALC and coverage controls?
>
> 3. Start geometry and persistence of a control lead. Add two four-point starts sharing the first seeded ID as anchor. Complete the clustered start with the three closest other IDs and the spread start by three successive maximin additions. Run ALC, maximin and random at both levels, tuning once per start and sharing that initial fit across its arms. Record the maximum distance from Q to its nearest start point. Register exactly four decision contrasts together. For each control, estimate (ALC/control at spread)/(ALC/control at clustered) and the direct ALC/control ratio at spread. The interactions measure sensitivity to geometry. The two direct ratios identify whether either control leads at spread, including when the interaction is near one. For each slot 1 leading control, a spread-ratio lower bound above 1/0.95 establishes persistence, an upper bound below 0.95 establishes reversal, and an interval wholly within the equivalence band establishes practical equivalence at spread.
>
> ## Shared protocol
>
> Scope and authority. Propose eight distinct one-slot comparisons. With two campaign slots complete, the maximum is ten. Each numbered comparison consumes one slot, including all its methods, factor levels, arms, 24 map blocks, three starts per map, virtual observations, fits and resamples. The factory owns local setup. One actual interactive researcher approval must cover the prospective program before any start. Every start must fall within that approval. Pause for any route outside its scope and review at the cap. Preparation executes zero replays. The unapproved standalone ALC charter has zero observations and supplies design context only. Keep peak shift stopped and PIMA closed. Exclude property labels, property knowledge gradient, physical assays, SSH and neural retuning.
>
> Fixed data and blinding. Use the archived P4 grid of 177 compositions, three fixed fingerprints in their archived 281-channel order and the seeded phase_map generator. For slot s = 1,…,8 and block b = 1,…,24, assign prospective map ID and seed 500000 + 1000s + b. Each slot gets 24 fresh maps, with the same blocks across all its arms and factor levels. Before approval, the factory must verify seed support, freshness against prior runs, canonical IDs and asset hashes. For fractions p₁,p₂,p₃, form the usual clean spectrum by mixing fingerprints with weights pᵢ^0.25 / Σⱼpⱼ^0.25. Use this surface throughout except for the registered sharp level in slot 4. Acquisition receives only public composition geometry and its own selected compositions and observed spectra. Keep fractions, unselected spectra and evaluation truths in the simulator or scorer. Freeze the scoring rules and checkpoints before replay, then lock each slot's trajectories and checkpoint predictions before opening its evaluation truths.
>
> Partition and matching. Sort composition IDs by SHA-256 of the UTF-8 string 'P5-eval|ID'. Hold out the first 35 IDs for evaluation across the portfolio. The remaining 142 points form the acquisition grid and uniform integration grid Q. Use Euclidean distance in mole fractions. For start j = 1,2,3, order Q by SHA-256 of 'seed|j|ID', using decimal integers and the archived ID. Use the first four as the default start and this order for random draws, skipping selected or ineligible IDs. Break ties by archived ID. Within each block and start, match observations at initialization, candidate availability, tuning rules and observation counts across arms except for the registered factor. Acquire one new composition per step. Save predictions at 4, 8, 12, 16 and 24 total observations, including the four initial observations.
>
> Shared learner and acquisition. Fit direct Gaussian kernel ridge regression (KRR) to all channels, subtracting and restoring selected-data channel means. Use k(x,y) = exp(−d(x,y)²/(2ℓ²)) and K + λI. At the start, choose ℓ from {0.5,1,2} times the median nonzero pair distance on Q and λ from {0.0001,0.01,0.1} by leave-one-out spectral squared error, centering inside each training fold. Break ties by smaller ℓ, then larger λ. Refit coefficients after each observation and freeze ℓ and λ except in slot 6. For selected set S use matched plug-in latent covariance C(u,v) = k(u,v) − k(u,S)(K_SS + λI)⁻¹k(S,v). ALC maximizes the mean over q in Q of C(q,x)²/(C(x,x)+λ). Marginal variance maximizes C(x,x). Maximin maximizes distance to the nearest selected composition. Experiment 02 supports train-only tuned Gaussian KRR on its four fresh maps at both tested budgets. Three fractions summing to one place the clean spectra in a rank-two affine space, where fixed-kernel centered two-PC ridge and direct ridge give identical predictions.
>
> Equal-cost inference. Form each arm's mean curve error by averaging the three starts within each map and then weighting all 24 maps equally. Compute arm ratios from those means. Resample whole paired maps 20,000 times with seed 8100 + s, carrying all starts, levels and arms together and recomputing each contrast. Use two-sided Bonferroni-adjusted percentile intervals targeting 95% simultaneous coverage within each slot's declared ratio family. The family sizes for slots 1–8 are 2, 1, 4, 2, 2, 2, 1 and 2. In slot 1 call an ALC lead if both upper bounds are below 0.95 and a control lead for each control whose lower bound exceeds 1/0.95. Call practical equivalence if both intervals lie wholly in [0.95,1/0.95]. Otherwise the result is inconclusive. Use the same bounds for subsequent direct ratios and for meaningful changes in relative error across factor levels. Inference is conditional on the fixed simulator, grid and partition.
>
> Equal-accuracy inference across the portfolio. At each registered level compare each active arm with maximin and random, and also compare ALC with marginal in slot 2 and weighted with uniform ALC in slot 7. For every map, start and arm, take the first tested checkpoint at which normalized RMSE ≤ 0.10. Assign count 24 if the target remains unreached and retain a separate attainment indicator. For each pair subtract the comparator's capped count from the proposed arm's count, average paired differences over starts within map, then over maps. Use the same 20,000 paired map resamples for a two-sided 95% percentile interval for the mean difference. Report each arm's attainment fraction by 24 with equal map weights. Claim a checkpoint saving for the proposed arm only if the interval's upper bound is below zero and its attainment fraction is at least the comparator's. Apply the symmetric rule for a saving by the comparator. These are contrast-specific claims at the five tested checkpoints through 24 observations. A curve-error lead alone supports only an equal-cost accuracy claim.
>
> ## Decisions
>
> Mean normalized held-out spectral RMSE over 4–24 observations, lower being better. At each checkpoint, pool squared prediction errors over all 35 held-out compositions and 281 channels against their clean spectra, take the square root of their mean, and divide by D, the RMS channel difference across all three unordered fingerprint pairs. For each start, integrate the five checkpoint errors by the trapezoidal rule over observation count and divide by 20. Average starts within map and then average maps. Report the paired capped first-crossing difference in observations and attainment by 24 alongside this primary equal-cost metric.
>
> Begin with slot 1 under the prospective program approval. After an ALC lead, prioritize slot 2 to ask whether integrating variance across the surface earns the gain over marginal selection. After a control lead, prioritize slot 3 to ask whether that control retains its advantage from a spread start. Use the registered direct spread-start intervals to answer persistence. After an inconclusive lead comparison, use slot 3 if its intervals still allow a meaningful advantage and start geometry could change the choice. After practical equivalence, continue only if a registered operating condition matters to the intended use and its result could change a decision. Before each remaining slot, record one unresolved question, the evidence from completed slots that leaves it open, and the result that would change the acquisition or fitting choice. Select the unused comparison that directly answers it, using numerical order to break ties. Use all eight slots while such questions remain. Stay stopped when no unused comparison can change a decision, when the only informative comparison lacks a verified prerequisite, or at eight new slots. Keep peak shift stopped and PIMA closed under every outcome. The factory handles setup and the researcher reviews at the cap or before any route outside the approved program.
>
> ## Locust restart
>
> Researcher authorization in the Codex chat on 2026-12-03: restart at Experiment 03 and run up to Experiment 10 using designer -> plan reviewer -> Locust execution -> results analysis -> next design. Standing approval for all eight experiments within the budget; stop if the budget would be exceeded or the reviewer fails to approve after three design/review iterations. No physical measurements or publication. The earlier local Experiment 03 is archived and is not a run in this restart.
> The registered seeds are reused to reproduce the comparison on Locust.

## Results

- **1** completed replay blocks using **0** new acquisitions
- Best observed `completed_trajectories` **432** at replay block 1 with `block=0`
- [Latest MLflow replay block](http://127.0.0.1:5002/#/experiments/6/runs/0ef5b6a7da9f4f96aa612cae4c91d5e1)

## Results analysis

Analysis will be added when a proposal is reviewed for these results.

## Next steps

Use a proposal checkpoint to review the results and recommend a follow-up.


## Saved primary decision

```json
{
  "maps": 24,
  "curves": {
    "spread_vs_clustered_relative_to_maximin": {
      "ratio": 0.8980066428337331,
      "simultaneous_interval": [
        0.8585707375727353,
        0.9415028915105953
      ],
      "result": "numerator_advantage"
    },
    "spread_vs_clustered_relative_to_random": {
      "ratio": 1.0435857153423942,
      "simultaneous_interval": [
        0.9307322782289557,
        1.1691527593889128
      ],
      "result": "inconclusive"
    },
    "spread_alc_vs_maximin": {
      "ratio": 1.0204996920526175,
      "simultaneous_interval": [
        0.9892150495265986,
        1.0456601908477663
      ],
      "result": "practical_equivalence"
    },
    "spread_alc_vs_random": {
      "ratio": 0.7142756943962091,
      "simultaneous_interval": [
        0.6245608418815881,
        0.7934489159219882
      ],
      "result": "numerator_advantage"
    }
  },
  "threshold": {
    "clustered/alc_vs_maximin": {
      "mean_capped_count_difference": 1.1666666666666667,
      "interval": [
        0.6111111111111112,
        1.833333333333333
      ],
      "attainment_by_24": [
        1.0,
        1.0
      ],
      "proposed_saving": false,
      "comparator_saving": true
    },
    "clustered/alc_vs_random": {
      "mean_capped_count_difference": -5.0,
      "interval": [
        -6.333333333333333,
        -3.7222222222222228
      ],
      "attainment_by_24": [
        1.0,
        0.9583333333333334
      ],
      "proposed_saving": true,
      "comparator_saving": false
    },
    "spread/alc_vs_maximin": {
      "mean_capped_count_difference": 0.11111111111111109,
      "interval": [
        0.0,
        0.27777777777777773
      ],
      "attainment_by_24": [
        1.0,
        1.0
      ],
      "proposed_saving": false,
      "comparator_saving": false
    },
    "spread/alc_vs_random": {
      "mean_capped_count_difference": -1.4444444444444444,
      "interval": [
        -2.555555555555556,
        -0.5000000000000001
      ],
      "attainment_by_24": [
        1.0,
        0.9722222222222222
      ],
      "proposed_saving": true,
      "comparator_saving": false
    }
  },
  "mean_error": {
    "clustered/alc": 0.08071091949328761,
    "clustered/maximin": 0.07102299238171046,
    "clustered/random": 0.11792192190796179,
    "spread/alc": 0.0516861727481104,
    "spread/maximin": 0.05064790626653656,
    "spread/random": 0.07236165692548409
  },
  "attainment_by_24": {
    "clustered/alc": 1.0,
    "clustered/maximin": 1.0,
    "clustered/random": 0.9583333333333334,
    "spread/alc": 1.0,
    "spread/maximin": 1.0,
    "spread/random": 0.9722222222222222
  },
  "normalization_scale": 0.011811093149015659
}
```


## Saved factory interpretation

- Integrated variance reduction (ALC) consistently reached the forecast-error target with fewer virtual XRD measurements than random sampling. In the lead comparison, ALC used 3.06 fewer measurements on average with counts capped at 24 (simultaneous interval 1.94–4.28 fewer). By measurement 24, 100% of ALC trajectories and 94.4% of random trajectories had reached the target. Every other registered replay also reported a saving for ALC over random.
- Maximin coverage sometimes reached the target sooner than ALC. It saved 0.78 measurements on average in the lead replay (interval 0.28–1.33) and 1.17 from clustered starts (0.61–1.83). From spread starts, both policies reached the target by 24 in every trajectory, the mean difference was 0.11 measurements in maximin’s favor (0.00–0.28), and their learning curves met the practical-equivalence criterion.
- The approved program reached its eight-replay cap. Stopping follows the registered budget rule even though some policy comparisons remain inconclusive.
