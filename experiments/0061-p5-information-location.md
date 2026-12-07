# Experiment 61: Structural information in promising regions

- Experiment number: **61**
- Experiment key: `study:p5-information-location`
- Status: `complete_inconclusive`

Numbering provenance: retrospective report label assigned 6 December 2026 after Experiment 55. No new run was performed.

Original publication record: `studies/p5-information-location/FINDINGS.md`.

Original record SHA-256: `659dffb34e1f3c5f4d6a3689124aa6e235130d6c8e4b12550aa9151beefe8709`.

This record is a build/diagnostic/preflight or a scientific study as stated below; a number does not imply a completed optimizer-efficacy experiment.




Locust job 182768 completed 256 full optimization episodes across 64 independent generated libraries, 1 fixed mirrored initialization and 702 candidates. All 1049 source/artifact/resource/scheduler checks and the independent complete source/trajectory/statistical audit passed.

**The registered comparisons do not establish the claimed location-specific terminal optimization benefit.**

## Controlled intervention

The candidate domain contains two independent, symmetric regions A and B. Both have the same local Matérn 5/2 component kernels (lengths 0.12 and 0.45, unit component variance and a declared 1e-10 latent diagonal). The known property mean is +1 in A and 0 in B, fixed before any field is drawn. Every arm shares the exact realized property landscape Y=m+z+u, the same correct property prior and exactly twenty synthesis/property experiments.

Near characterization reveals z in A and independent v in B. Far characterization reverses those assignments. The null channel uses independent v in both regions. All structural channels have the same full marginal Gaussian process law. Their realized arrays need not have identical histograms. Six mirrored initial observations, three per region, match the initial global variance reduction for Near and Far. Equal information is not imposed after adaptive histories diverge. Structure arrives only after committing the selected material.

The mean initial global property-variance reductions are 3.617% for Near, 3.617% for Far and 0.000% for Null. These are known-prior mechanism calculations, not isolated-step performance metrics or gates.

## Registered terminal outcomes

Regret is relative to the full declared finite-pool optimum after experiment twenty. Values are raw dimensionless GP-property units. Starts are averaged within each library, then libraries receive equal weight.

| Policy | Mean terminal confirmed regret | Pool optimum found / episodes | Mean experiments in A / B |
|---|---:|---:|---:|
| Composition EI | 0.400133 | 28 / 64 | 16.500 / 3.500 |
| Information in prior-promising A | 0.316901 | 33 / 64 | 16.172 / 3.828 |
| Information in other region B | 0.353921 | 30 / 64 | 16.062 / 3.938 |
| Independent null information | 0.400133 | 28 / 64 | 16.500 / 3.500 |

Negative differences favor Near. The two registered comparisons form one family; 20,000 shared whole-library paired bootstrap resamples and Bonferroni percentile limits (0.0125,0.9875) give approximate simultaneous 95% intervals. Both upper bounds must be below zero to support the prespecified claim of a location-specific mean optimization gain.

| Comparison | Mean terminal regret difference | Approximate simultaneous interval | Better / tied / worse libraries |
|---|---:|---:|---:|
| Near − composition | -0.083232 | [-0.251728,+0.065145] | 17 / 33 / 14 |
| Near − Far | -0.037020 | [-0.228244,+0.156236] | 18 / 33 / 13 |

## Region outcomes and complete trajectories

The realized optimum is in A in 54 libraries and in B in 10. All are retained; the prior promising-region label is never redefined using the realized optimum.

1/64 distinct initial contexts contain the pool optimum. All ceilings, nulls, adverse outcomes and fixed starts remain in the registered analysis. Independent libraries, rather than arms or repeated starts, are the inferential units.

![Full twenty-experiment trajectories, initial information and terminal contrasts](../studies/p5-information-location/information_location.png)

Curves and experiment allocations are descriptive complete-episode context. They do not replace the terminal endpoint or select a favorable earlier horizon. Region-specific subgroup outcomes, if inspected, remain exploratory and cannot replace the registered cohort.

## Scope of the conclusion

This study isolates the assignment of useful characterization to a prior-promising region within a correctly specified known-prior Gaussian model. It holds the target realization, structural marginal law, observation budget and initialization fixed. Adaptive sampling can change how much useful structural information is actually collected; that is part of the policy response to information placement, not an additional matched-history invariant.

The known regional mean, independent blocks, noiseless scalar readouts, fixed kernels and fixed initialization are deliberate mechanism assumptions. This is not calibrated XRD, learned-representation evidence, measured-material validation or universal sufficient conditions for structural usefulness. An inconclusive comparison does not prove that information location or structural BO is generally ineffective.

## Evidence

- DESIGN.md, SCIENTIFIC_SPEC.json, review_approval.json and frozen/config.json.
- result/output/summary.json, primary_contrasts.json, records.json and sealed evaluator fields.
- result/output/episodes/ and vector_store/: pre-query commitments, full histories and float64 forecasts.
- trajectory_audit.json, final_audit.json, POST_RUN_REVIEW.md and DESIGN_INTERPRETATION.md.

The single authorized scientific block is complete; no automatic further start follows.
