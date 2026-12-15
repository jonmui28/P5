# P5 audit of archived structure benchmarks

This study checks whether existing public data can support a new test of when acquired structure helps composition search. It uses the archived Experiment 117 simulation results, qualifies the public DiffractGPT and JARVIS-DFT releases, and compares the findings with completed GPSS and HTEM reports. The reported comparisons use archived results and no new optimizer trajectories.

## Synthetic mechanism and campaign headroom

Experiment 117 increased local phase-label agreement in the strong-relevance, strong-transfer setting. Held-out recipes were farther from the remaining starting observations than the nominal near-neighbor pairs, and the frozen phase forecast gained little over the marginal phase frequency. The original 12-observation rule also failed to identify terminal gains on the held-out families. [Mechanism audit](E117_MECHANISMS.md)

In a separate calculation from all 16 archived shards, composition-only optimization reached the exact finite-bank optimum in 3 of 64 families by observation 12, 20 of 64 by 20, and 51 of 64 by 40. In the high-relevance, high-transfer cell, the structure policy had 3 terminal wins, 7 losses and 54 ties against composition only. The table breaks this down by the composition policy's eventual result. Gains are in each family's target SD units and positive favors structure.

| Composition-only result at 40 | Families | Structure wins / losses / ties at 40 | Mean gain over 13–20 | Mean gain at 40 |
| --- | ---: | ---: | ---: | ---: |
| Reached the optimum | 51 | 0 / 6 / 45 | +0.02698 | −0.05037 |
| Had remaining regret | 13 | 3 / 1 / 9 | +0.03140 | +0.03904 |
| All families | 64 | 3 / 7 / 54 | +0.02788 | −0.03221 |

The strata use outcomes from observation 40 and describe the completed replay. A practical early rule still needs an indicator computable from the 12 counted starts and a separate held-out test. To reproduce these counts, read `cells.s1_t1` in each archived trajectory shard, divide `confirmed_regret` by the corresponding `world_manifest.objective_sd`, compare `arms.structure` and `arms.recipe`, and treat absolute differences at most 10⁻¹⁰ as ties. [Public Experiment 117 bundle](https://github.com/jonmui28/P5/blob/88f379a75534a7dae35c538164cae74d6155a0f4/artifacts/p5-experiment-0117-p5-synthetic-structure-conditions.zip)

## DiffractGPT and JARVIS qualification

All 81,526 DiffractGPT records joined the pinned JARVIS release by unique material ID and reduced formula. A conservative comparison of the published rounded lattice, ordered species and periodic fractional coordinates retained 54,712 records. After restricting to nominal ABO₃ oxides and excluding formulas with multiple JARVIS records, 632 candidates include an archived diffraction peak list and an OptB88vdW band gap. Of these, 113 have positive gaps. The dataset supplies precomputed peak lists of up to 20 peaks per record. [Qualification and source versions](JARVIS_QUALIFICATION.md)

A composition-only census found 52 candidates in the largest fixed-element subset (Rb), followed by Li with 37 and Ba and Na with 32 each. Broader disjoint formula cohorts include 98 pairings of an alkali or alkaline-earth element with a transition metal and 75 lanthanide–transition metal pairings. Those cohorts share a calculation archive and may share constituent elements. They can support an exploratory archive comparison. The files do not verify a common initial prototype, a fixed synthesis analogue, or optimizer headroom within a chemistry group. A replay needs a declared objective, opaque candidate keys, and a pairing control using only acquired peak lists. Retain candidate identifiers and peak counts in evaluator records.

## Experimental checks

GPSS found that a specimen's own XRD could help explain its conductivity while the forecast at a held-out specimen gave little benefit. The fixed-temperature GPSS replay also reached the exact optimum with every policy by observation 40. HTEM provides examples of small, archive-specific gains and separate depositions where they failed to recur. These reports motivate testing hidden-recipe prediction, a pairing control that changes the structural observations, and headroom over the full campaign. [Measured evidence review](EXPERIMENTAL_CHECKS.md)
