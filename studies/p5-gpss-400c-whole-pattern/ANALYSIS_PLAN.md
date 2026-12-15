# Experiment 115 — GPSS composition search at 400 °C

## Question and scope

Can XRD from lots already synthesized improve selection of the next composition at a fixed firing setpoint? Maximize corrected room-temperature ionic conductivity in log₁₀(S/cm). Select the largest eligible fixed-setpoint stratum using nominal recipe metadata. The registered cohort contains 167 distinct nominal compositions processed at 400 °C according to the common published preparation and assay methods. It is a development replay on one previously used, adaptively collected archive. Furnace-load linkage and independently prepared repeats are unavailable. [Source data provenance](https://github.com/jonmui28/P5/blob/main/studies/p5-gpss-long-horizon-xrd-replay/DATA_PROVENANCE.md) · [Primary methods](https://arxiv.org/html/2604.11957v1#S4)

## Policies and access

The feasible search bank is the registered composition list. On each of 12 geometry-selected matched starts, give all four policies the same 12 unordered counted recipes. Stop each trajectory after 40 total property observations. Use a shared Matérn composition model with a marginal-likelihood-weighted length-scale ensemble and expected improvement. Compare recipe only, intact whole-pattern XRD, and two matched whole-pattern controls. For the structural policy, add a fixed 0.50-scaled centered RBF covariance from already acquired diffraction patterns. Each future candidate's structural covariance contribution is a weighted combination of the acquired examples based on its nominal composition. The two controls use geometry-local complete derangements of the paid scans at each decision, with fixed distinct seeds. Every policy commits a recipe before the evaluator releases its property value or XRD. All analysis uses confirmed values.

## Endpoints

Register confirmed simple regret after observation 40 and the mean confirmed simple regret over observations 13–20. Regret is the best eligible archive value minus the best measured value found so far. Show the full mean curves from observation 12, when all starting observations are available, and report exact archive-optimum attainment and attainment within 0.10 log₁₀(S/cm) at 20 and 40. Compute two paired contrasts per endpoint, the improvement of intact XRD over recipe only and over the mean of two matched controls within a start. Report individual maps descriptively.

Use 20,000 paired start resamples with seed 115115. Report percentile 95% pointwise intervals and 0.00625–0.99375 percentile intervals for nominal simultaneous 95% coverage over the four registered contrasts. At each endpoint support a practical, pairing-specific benefit when the simultaneous lower bound of direct improvement is above 0.10 log₁₀(S/cm) and the lower bound of pairing-specific improvement is above zero. Exclude the joint criterion when the direct upper bound is below 0.10 or the pairing upper bound is at most zero. Otherwise the result is unresolved. Keep all 12 starts. This uncertainty is conditional on the one archive and start design.

## Mechanism and delivery checks

Reconstruct every optimization path, regret tape and paid donor receipt. Report actual donor displacements and matched-control overlap at the shared starts. On the counted initial points, hold out composition neighborhoods and predict diffraction fingerprints using neighboring measured fingerprints. Compare against the mean training fingerprint. This structural transfer diagnostic cannot change any arm. A phase-boundary interpretation requires credible phase annotations on chemically local neighbors. Coverage from already validated author annotations is evaluated separately using nominal composition and annotation presence.
