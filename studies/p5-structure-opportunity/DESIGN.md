# Experiment 75: residual information and prior-known objective concentration

## Question and scope

Test whether acquired information about a target-relevant residual component improves a fixed EI policy at twenty property measurements, and whether that effect changes when a public mean concentrates promising candidates. This is a controlled synthetic boundary test, not empirical confirmation of a measured-XRD rule. The intervention is **prior-known objective concentration**, not uniquely statistical catch-up: all covariance parameters are known, and the public mean changes the target landscape across regimes.

E60 already showed that component revelation can be redundant or informative depending on covariance structure, without established terminal benefit. E61 moved information between two regions of unequal prior promise; E65 changed acquisition planning with limited precision. E66â€“E68 tested learning a shared unknown covariance pattern, and E69 changed global versus regional sharing. This study returns to direct residual revelation, crosses it with a newly fixed mean-concentration intervention, and uses independent generated libraries for precision. Revealing the long rather than short component is not, by itself, a new mechanism. There is no learned spectral representation, unknown pattern label, adaptive kernel fitting or physical calibration.

## Public domain and paired world law

Use all 351 points of the denominator-25 ternary composition grid, in the unchanged E60/E66 row order. Every episode begins with the same six IDs `[62,350,25,0,272,260]`, followed by fourteen distinct adaptive selections. All candidates remain eligible except already assayed IDs. No outcome-based domain, start or library selection is permitted.

Let Kshort and Klong be unit-variance MatÃ©rn-5/2 kernels on the public composition fractions, with lengths 0.12 and 0.45 and fixed material-ID diagonal 1e-10. Independently draw g~N(0,Kshort), u~N(0,Klong), v~N(0,Klong), and standard-normal row vectors etaY and etaS. There are no empirical centering, normalization or rescaling operations on generated fields.

Fix C as the 24 grid rows closest in Euclidean distance to composition `(0.32,0.36,0.32)`, breaking exact distance ties at the lowest row ID. The cap is larger than the complete twenty-measurement budget. Define two means: mflat=0 and mconcentrated=4*1_C. Every policy knows the correct mean for its regime.

For each library and regime a, define

`Y_a = m_a + (g+u)/sqrt(2) + sqrt(0.1)*etaY`.

Define informative source `Sinfo=u+0.25*etaS` and independent source `Snull=v+0.25*etaS`. They have the same marginal GP law, including the same noise variance, but different dependence on Y. Reusing etaS across the two source realizations is a pairing device and does not create dependence between the independent source and Y. The same residual innovations, informative source and null source are shared across mean regimes. Within a regime, all policies observe the exact same Y values.

EtaY and etaS are material-specific latent residuals observed once at an assayed row, not repeat-measurement noise. Policies select unique material IDs. Target marginal covariance is `0.5*Kshort+0.5*Klong+0.1*I`; source covariance is `Klong+0.0625*I`; informative cross-covariance is `Klong/sqrt(2)` and null cross-covariance is zero. Same-ID short/long cross-output terms include their registered latent diagonal where applicable; distinct-ID cross-covariances do not.

The two regimes have identical residual covariance and source law, but different public means and hence different joint target laws. Concentration is not guaranteed to lower realized baseline regret or to put the optimum in C: Gaussian residuals are unbounded. Retain and report every outside-cap optimum, initial optimum, saturated, tied and adverse library. No realized opportunity check can filter libraries, retune the cap or replace this intervention.

## Six policies and lawful observation timing

Run composition-only EI, informative-source EI and correctly factorized independent-source EI in each mean regime. All use the same correct target marginal prior, known covariance parameters and current observed incumbent. The source policies receive their source only after committing each counted material's property experiment. No unselected actual Y or S enters prediction, scoring or candidate selection.

Compute exact Gaussian posterior marginal means and variances at all eligible candidates, integrating unobserved source values. Apply analytic Gaussian EI; an exact tie chooses the lowest eligible row ID. Continue own-history updates throughout the full twenty observations. There is no alternative horizon, standalone source scan, candidate-wide characterization, fitted encoder, oracle recommendation, economic endpoint or final uncounted assay.

The independent-source policy uses its correct zero cross-covariance law. Its property posterior and complete property trajectory must match composition EI in each regime; do not intentionally fit informative coupling to null spectra. This is a source/factorization implementation identity, not a favorable efficacy comparison. All six episodes still compute and preserve their legal receipts. The informative model is deliberately correctly specified, so a positive result would establish an idealized mechanism benchmark, not that a measured model can learn the relationship from six pairs.

## Fixed mechanism descriptions

Before any policy outcome is scored, retain the initial-six conditional covariance algebra for Y alone and Y plus informative or null source. Report the reduction in posterior variance of every eligible candidate difference `Y_jâˆ’Y_k`, summarized for all pairs, capâ€“cap pairs, capâ€“outside pairs and outsideâ€“outside pairs. The null reductions are zero. These initial covariance calculations do not depend on sampled labels or on the mean regime; they show whether the source can resolve relative values rather than merely a common offset. Numerical tolerance and exact summary fields will be pinned with the scientific specification before execution.

These are information diagnostics, not a sufficient condition for EI efficacy or a source-quality gate selected by outcomes. Later adaptive histories may differ, so differences in later posterior uncertainty cannot uniquely identify a causal learning mechanism. Report all six terminal means and optimum frequencies, paired signs and changed paths, complete count curves, mean baseline remaining regret and cap/outside visitation and optimum counts. Realized baseline regret is an evaluator-only upper bound on possible improvement; it never enters a policy or prospective library selection.

## Primary full-budget tests and independent units

Let dflat=Rflat,info(20)âˆ’Rflat,composition(20) and dconcentrated=Rconcentrated,info(20)âˆ’Rconcentrated,composition(20), with R equal to finite-pool maximum Y minus the best Y among all twenty assayed rows. Lower differences favor informative source.

There are exactly two primary comparisons:

1. Mean dflat, with a worthwhile threshold of âˆ’0.05 native synthetic target units.
2. Mean(dflatâˆ’dconcentrated), with threshold zero.

The combined claim requires both upper interval endpoints strictly below their respective thresholds. This prevents an interaction caused only by harm in the concentrated setting from establishing worthwhile flat-regime benefit. Report the absolute concentrated effect and all six means even if both tests pass. An interaction identifies effect modification by the registered mean-concentration intervention, not uniquely catch-up, headroom, or a physical mechanism. If baseline opportunity does not change as intended, report that boundary rather than relabel the factor.

Fix 512 independent generated libraries, each contributing all six paired episodes, provided the literal resource proof admits them before any scientific fields. No smaller outcome-driven cohort or replacement field is allowed. Use 20,000 shared whole-library bootstrap resamples: one int64 `(20000,512)` index array, with both contrasts computed from the same rows. Linear percentile endpoints at 0.0125 and 0.9875 give approximate simultaneous 95% coverage for the two-comparison family. Support when upper<threshold; exclude the specified gain/direction when lower>threshold; otherwise unresolved. Neither crossing zero nor failure to pass establishes equivalence.

For planning only, under a normal paired-difference approximation, N512 provides about 80% power for true dflat=âˆ’0.10 versus âˆ’0.05 if its paired SD is at most about 0.367. For an interaction of âˆ’0.10 versus zero, the analogous SD ceiling is about 0.734. These are explicit assumptions, not variance estimates, guaranteed power or grounds for selecting a favorable generator. No scientific efficacy pilot, favorable-subgroup screen, cohort extension or threshold relaxation is registered.

## Streams, execution and evidence

Derive each field stream from the first eight SHA-256 bytes, interpreted as a little-endian uint64, of UTF-8 `E75|master|library|name`, then use PCG64. Scientific master is 202612117501 with library IDs 0..511 and independent stream names `gp.short.innovation`, `gp.long.innovation`, `gp.null.long.innovation`, `target.residual.innovation`, `source.noise.innovation` (canonical innovation axis order gshort, ulong, vlong, etaY, etaS). Fabricated-resource master is 902612117503 and is disjoint from science. Bootstrap master is 202612117502, using the same namespace with library `0` and name `primary_bootstrap`. No alternate stream or seed may be tried based on outcomes.

Use exactly one reviewed Locust allocation: 45 Slurm minutes, 8 CPUs, 16 GiB allocation, guarded worker 2400 seconds and 12 GiB process-tree RSS, private scratch at least 4 GiB free, raw evidence at most 128 MiB and returned ZIP at most 64 MiB. Require source-bound literal output and fabricated computational proofs before science; empirical timing is not a guaranteed future bound. Maximum source-only input is 8 MiB and HOME headroom at least 192 MiB. A failed or uncertain start has no automatic replacement. No native fields or outcome-driven prerequisite calculation runs before exact independent approval.

Retain public geometry, means/cap/initial IDs, all exact priors and factors, all five canonical innovations and all Y/source fields, full selected-ID/property/source receipts, complete twenty-count regret paths and compact per-decision state, scalar witnesses, tie metadata and producing-host vector commitments. Independent replay checks innovations numerically within fixed prospectively registered host-compatibility bounds, canonical world/receipt bytes, all Gaussian conditioning/EI choices and whole-library bootstrap statistics. Missing dense forecast vectors remain host commitments whose numerical consequences are independently reconstructed. Compact serialization must preserve all unique scientific evidence without precision loss.

Root owns authorization, source/config freeze, transport, single allocation and publication. Reviewer owns independent mathematical replay, at most three formal prospective reviews, and post-run report/figure bindings. Exact implementation/API, numerical tolerances and resource profile are resolved in hash-bound specification/configuration before release; this document alone is not a launch approval. Fresh empirical sources remain separately qualified and cannot be declared validated by this synthetic result.
