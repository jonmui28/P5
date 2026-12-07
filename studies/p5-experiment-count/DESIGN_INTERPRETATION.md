# Experiment 59: Scientific interpretation of the fixed-experiment-count study

<!-- research-factory:report-numbering -->
**Report coverage:** Experiment 59. Labels 56–63 were assigned retrospectively on 6 December 2026; this is not a new execution.
[Open the numbered experiment report](../../experiments/0059-p5-experiment-count.md).
<!-- /research-factory:report-numbering -->

This interpretation uses saved summaries, records and hash-checked histories only. It adds no fits, new data, reruns or changes to the registered design. Locust job 182649 completed all 70 episodes. Root's 299 source/input/Slurm/resource checks and the independent audit of 70 episodes, 1400 property observations and 980 adaptive decisions passed. The registered endpoint remains confirmed best-observed finite-pool simple regret after twenty synthesis/property experiments.

## What changed relative to the saturated pilot

The 177-row domain partly removed the earlier universal terminal ceiling. None of the fourteen distinct dataset/start cases contained the pool optimum among its six initial observations. Thus the later optimal outcomes were discovered during optimization rather than supplied at initialization.

Nevertheless, saturation remains substantial: intact paired EI and repeated paired KG with terminal EI boundary find the registered pool optimum in every one of the twelve synthetic cases. Composition EI finds it in ten of twelve. The measured archive has nonzero regret for most arms. This study is therefore more discriminating than the 49-row pilot, but most synthetic terminal comparisons still tie at zero. A terminal tie neither establishes equivalence nor proves that the trajectories were identical.

## Synthetic terminal outcomes

The following are equal-seed means of terminal regret, expressed as percentage points of each dataset's pool target range. Each seed mean first averages its two starts. They are descriptive source-conditioned results, not physical-population estimates.

| Synthetic family | Composition EI | Paired EI intact | Paired EI shuffled | Paired KG intact | Paired KG shuffled |
|---|---:|---:|---:|---:|---:|
| Clean/nonleading | 0.764 | 0.000 | 0.000 | 0.000 | 0.764 |
| Leading-signal | 2.039 | 0.000 | 0.000 | 0.000 | 1.423 |

Both apparent intact-structure benefits against composition are concentrated in **seed 61002, case 1**. Composition misses the pool optimum there by 0.32832097 synthetic units in clean and 0.84263273 in leading-signal; its other ten synthetic episodes reach the optimum. These two target conditions share source geometry, spectral construction, random components and the start, so they are not two independent confirmations of a general benefit.

Paired EI with shuffled spectra also finds all twelve synthetic pool optima. Consequently, the observed paired-EI advantage over composition **cannot be attributed to intact spectral association in this block**. A different kernel/regularization effect, trajectory response to generic features, or this particular fixed permutation remains compatible with the result. The experiment does not identify which explanation is responsible.

Intact paired KG has exactly the same terminal regret as intact paired EI on every synthetic case. Its shuffled version misses the two seed-61002/case-1 optima, with regrets 0.32832097 and 0.58791355 synthetic units. This shows conditional sensitivity of that KG policy to the registered spectral assignment, but does not establish an incremental KG advantage over intact paired EI. A single fixed shuffle is not a population null, and it changes the fitted initial representation as part of the association intervention.

The larger normalized composition deficit in leading-signal than clean does not locate a universal condition under which characterization helps. It comes from one start on one seed, different objective landscapes and target-range normalizations. The target-map intervention also changes dimensionality and coordinate placement together. Both intact structured policies already hit the ceiling in both families.

## Measured FeCoNi in native units

At twenty experiments, composition EI has mean registered-pool regret **0.021 mT**, while all four structured arms have **0.042 mT**. Composition finds the pool maximum in case 0 and misses it by 0.042 mT in case 1; every structured arm misses by 0.042 mT in both cases. Thus the structured-versus-composition contrast is one loss and one tie, with a mean adverse difference of 0.021 mT. Intact versus shuffled and paired KG versus paired EI all tie terminally on these two starts.

There is no measured-data benefit in this comparison. The small absolute gap is descriptive archived-label behavior, not an established practically or statistically meaningful physical effect: the archive is reused, only two starts are present, and replicate-derived measurement noise is unknown. The registered pool maximum is also 0.878 mT below the full 921-row source maximum; that domain gap is separate context and was not used to select the pool.

## What the study supports

The result is now aligned with the researcher's scientific objective: every arm receives twenty property experiments, structured information arrives only with the selected synthesized material, and no economic allocation or free candidate-wide spectra can explain the comparison. Paired KG executes thirteen updated KG decisions and its declared count-twenty EI boundary. The KG-versus-paired-EI contrast here shares the observation channel and model, unlike the earlier standalone-scan policy comparison.

The narrow conclusions are: some synthetic starts benefit from the structured-model pipeline relative to composition, the paired-EI benefit is not intact-association-specific under the registered shuffle, paired KG supplies no terminal increment over intact paired EI, and the measured comparison does not improve. These results do not show that spectra are universally useless, that KG generally fails, or that any broad dataset condition has been established. Source-conditioned targets and overlapping starts remain limited evidence about physical materials.

Full count-indexed curves may describe early or delayed discovery, but cannot replace the registered terminal endpoint or turn a selected early checkpoint into a new performance gate. All zero, adverse and tied terminal outcomes remain part of the result.

## Most informative next scientific question — advice only

The next question is **whether any full-budget optimization gain is specific to meaningful structural information, rather than the generic effect of adding a spectral kernel**. Another acquisition change is less informative while intact and shuffled paired EI have the same terminal outcomes and KG has not improved on intact EI.

A focused future comparison would keep the paired-EI model/acquisition and twenty-experiment endpoint fixed, compare intact characterization against composition and a small preregistered set of target-independent shuffled controls, and use more target-free starts and independent measured material pools where available. Preserve operational availability: each characterization is revealed only after the corresponding synthesis/property experiment. Report every start and control; do not select a favorable permutation, dataset, budget or curve checkpoint after outcomes. Extra starts on this source improve conditional characterization but do not create independent physical libraries.

Such a study would test the structural-information claim through complete optimization episodes rather than requiring a prior one-step diagnosis. If saturation remains, report the lack of terminal resolution instead of declaring equivalence or choosing a shorter horizon retrospectively. This is a proposal for possible future authorization, not an automatic follow-on, dataset acquisition or execution instruction.

Evidence: `result/output/summary.json`, `records.json`, the source-bound histories listed in each record, and the completed trajectory/source/resource audits. Historical files and registered endpoints remain unchanged.
