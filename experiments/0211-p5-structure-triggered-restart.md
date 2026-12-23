# Experiment 211: Can acquired topology tell local composition search when to shrink or restart?

- Experiment number: **211**
- Experiment key: `study:p5-structure-triggered-restart`
- Status: `science_complete`
- [Original report](../studies/p5-structure-triggered-restart/FINDINGS.md)
- Original report SHA-256: `6b94bf6dd08fdd33f9467a335bdb956df92ef57a7a92f3fbb6843e3f8054e8fe`


Experiment 211 completed 144 audited Locust campaigns on the public calculated E136 selenium-oxide archive. Using an observed topology change to accelerate a local shrink or restart did not achieve the registered regret benefit. Early regret was 144.67 meV/atom with intact topology versus 145.18 for the matched property-only regional policy and 144.65 for the rate-matched policy. The adjusted intervals excluded a 20 meV/atom gain against all composition-only controls at both endpoints. Same-history topology reassignment changed 13 choices through evaluation 20 and 71 through evaluation 40. At evaluation 40 the global composition forest averaged 70.30 meV/atom regret, versus 111.40 for intact topology. These results describe the tested policy and reused, fixed calculated archive.

## What changed after a paid trial

Every regional policy used the same composition-only expected-improvement model. It could search globally on odd counts and locally on even counts. A local failure meant the counted value did not improve that region's best paid recipe. The intact policy added one failure credit if the first failure in a sequence also changed the corner-sharing topology relative to that recipe. That could make the region shrink or restart sooner. A target improvement remained a success regardless of its topology.

E136 used topology to select a recipe inside a fixed local scope. This experiment used it to change the size or lifetime of the region after a counted trial. The archive contains 3,526 calculated mixed-cation selenium oxide recipes with one archived target and one retained or lost topology label per recipe. The independent source audit verified the archived composition, topology and target joins. All six policies had the same 12 starting recipes on each of 24 previously published reserved panels and selected 28 further distinct candidates. [Design](../studies/p5-structure-triggered-restart/DESIGN.md) · [Source qualification](../studies/p5-structure-triggered-restart/SOURCE_QUALIFICATION.md) · [E136](0136-p5-mixed-se-topology-local.md)

## Confirmed regret on reserved panels

![Mean confirmed simple regret for all six policies from the common 12-recipe start to the budget cap](../studies/p5-structure-triggered-restart/regret_curves.png)

| Policy | Mean regret, evaluations 13–20 | Regret at 40 |
| --- | ---: | ---: |
| Global composition EI | 146.32 | 109.72 |
| Global composition forest | 147.46 | 70.30 |
| Property-only regional search | 145.18 | 111.33 |
| Rate-matched regional search | 144.65 | 107.61 |
| Reassigned topology | 146.13 | 111.12 |
| Intact topology | 144.67 | 111.40 |

Values are meV/atom. The score is the archived optimum minus the best counted target. The best development baseline left 140.54 meV/atom of early regret and 82.20 at evaluation 40. Both windows qualified against the prespecified 20 meV/atom practical improvement. No reserved start was used to set the development rates.

| Comparator | Early gain of intact [adjusted interval] | Gain of intact at 40 [adjusted interval] |
| --- | ---: | ---: |
| Global composition EI | +1.65 [−0.76, +6.51] | −1.68 [−16.82, +8.43] |
| Global composition forest | +2.79 [−5.24, +10.44] | −41.09 [−67.04, −17.84] |
| Property-only regional search | +0.51 [−0.06, +2.11] | −0.06 [−1.33, +1.08] |
| Rate-matched regional search | −0.02 [−0.07, 0.00] | −3.78 [−17.03, +0.81] |
| Reassigned topology | +1.46 [−0.04, +3.98] | −0.27 [−1.08, 0.00] |

Positive values favor intact topology. Intervals use 30,000 whole-panel paired bootstrap resamples with simultaneous 95% Bonferroni adjustment across ten contrasts. Ties contributed to every comparison. [Per-panel gain summaries](../studies/p5-structure-triggered-restart/contrasts.csv) · [Numerical results](../studies/p5-structure-triggered-restart/summary.json)

## Structural influence and interpretation

On the same paid histories, reassigning topology changed 13 of 45 compared recipe choices through evaluation 20 across 12 of 24 starts, and 71 of 196 through evaluation 40 across all 24 starts. Through count 40, 195 maps swapped at least one pair of paid labels and 161 changed the pivotal trial's label and regional update. Reassignment removed 75 extra failures and added 86 on those fixed histories. An intervening global improvement canceled ten different regional updates, three in time to affect the early window.

The rate-only control drew extra failure credits with probabilities 18/58 early and 54/130 later, calibrated only on development panels. On reserved trajectories it credited 24 of 58 eligible first failures through count 20, versus 32 of 63 for intact topology. Through count 40 it credited 87 of 195, versus 82 of 196. The rate-matched and intact policies each had 179 total shrink or restart events including ordinary updates, with different shrink/restart splits and timing. Thus the matching covers the development trigger propensity and similar overall action frequency, while retaining differences in realized early exposure.

Correct pairing therefore changed decisions, while the live regret comparisons against reassignment were inconclusive. Earlier shrink or restart did not deliver a practical benefit. The intact policy had higher terminal regret than the global forest by 41.09 meV/atom, with an adjusted interval of 17.84 to 67.04 for the increase. This comparison does not isolate an effect of topology from the different global-search policy. The matched regional comparisons independently rule out the proposed 20 meV/atom gain on this archive.

Slurm job 195476 ran the 144 reserved campaigns in seven seconds of scheduler wall time. The independent audit reconstructed counted regrets, region states and 196 same-history counterfactual choices, and refitted a sample of 300 composition-EI decisions. All outcomes are offline replays of calculated data. The panels describe variation in initialization on a reused fixed archive. [Plan review](../studies/p5-structure-triggered-restart/review2.json) · [Qualification](../studies/p5-structure-triggered-restart/qualification.json) · [Execution](../studies/p5-structure-triggered-restart/execution.json) · [Audit](../studies/p5-structure-triggered-restart/audit.json) · [Factory analysis](../studies/p5-structure-triggered-restart/factory-analysis.json) · [Reproduction](../studies/p5-structure-triggered-restart/REPRODUCE.md)
