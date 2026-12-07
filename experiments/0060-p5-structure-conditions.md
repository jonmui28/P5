# Experiment 60: Controlled structural-information conditions

- Experiment number: **60**
- Experiment key: `study:p5-structure-conditions`
- Status: `complete_inconclusive`

Numbering provenance: retrospective report label assigned 6 December 2026 after Experiment 55. No new run was performed.

Original publication record: `studies/p5-structure-conditions/FINDINGS.md`.

Original record SHA-256: `0c4284b56a763aec9c875a09d1f843e2c6f4c6c10745c759e3ddd49ba2b21a59`.

This record is a build/diagnostic/preflight or a scientific study as stated below; a number does not imply a completed optimizer-efficacy experiment.




Locust job 182736 completed 768 full optimization episodes across 32 independent generated GP libraries and 2 fixed starts on a 351-candidate domain. All 2617 artifact, source, resource and scheduler checks and the independent complete-trajectory audit passed.

**Correlation alone is insufficient.** In the matched known-prior model, structure is redundant when its contribution has the same covariance pattern as the other property component and both outputs are observed together without measurement noise. This holds even at the strongest coupling. Different covariance patterns can make the observed structural component informative about properties of untested candidates.

Neither registered interval establishes lower terminal regret for joint EI in this cohort. Additional predictive information and improved terminal optimization remain separate conclusions; the complete results below preserve all null, adverse and saturated cases.

## Controlled construction and observation rules

The property is Y=z+u. Characterization is S_rho=rho*z+sqrt(1-rho^2)*v, where z, u and v are independent zero-mean Gaussian fields within each regime and v has the same covariance as z. Y is byte-identical across rho within each library/regime. The structural marginal law is identical across rho, although realized structural vectors and histograms differ. The same S is reused across covariance regimes; Y changes between regimes because u has a different spatial covariance.

Component kernels are unit-variance Matérn 5/2: z length 0.12, u length 0.12 or 0.45. Each component includes the declared latent diagonal contribution 1e-10. Observation noise is zero; fields are never empirically centered or scaled. Pointwise prior correlation of S and Y is rho/sqrt(2) in both regimes. Thus a difference between regimes cannot be reduced to stronger same-point correlation.

Both policies know the exact same marginal property prior and covariance parameters. Every episode contains twenty synthesis/property experiments, including six initial experiments. Joint EI receives the selected material's scalar characterization only after committing its experiment. No candidate-wide future characterization, extra confirmation, economic allocation, KG arm or learned spectral encoder is used.

## Terminal optimization and conditional information

Lower regret is better; a negative joint-minus-composition difference favors joint EI. Units are raw dimensionless GP-property units. Initial variance reduction is known-prior algebra at the six initial locations, averaged across starts. It is a mechanism diagnostic, not an isolated-action performance metric or advancement gate.

| Component scales | Coupling rho | Initial property variance reduction | Composition EI regret | Joint EI regret | Joint − composition |
|---|---:|---:|---:|---:|---:|
| Matching component scales | 0 | 0.000% | 0.431020 | 0.431020 | +0.000000 |
| Matching component scales | 0.5 | 0.000% | 0.431020 | 0.431020 | +0.000000 |
| Matching component scales | 1 | 0.000% | 0.431020 | 0.431020 | +0.000000 |
| Different component scales | 0 | 0.000% | 0.145212 | 0.145212 | +0.000000 |
| Different component scales | 0.5 | 2.323% | 0.145212 | 0.160459 | +0.015247 |
| Different component scales | 1 | 14.768% | 0.145212 | 0.134342 | -0.010869 |

The primary inferential family contains exactly the following two distinct-scale contrasts. Starts are first averaged within each independent field library. Twenty thousand shared whole-library bootstrap resamples preserve all cross-condition dependence; Bonferroni-adjusted percentile limits use quantiles 0.0125 and 0.9875. These are approximate simultaneous 95% intervals, not exact finite-sample guarantees.

| Coupling rho | Mean terminal regret difference | Approximate simultaneous interval | Better / tied / worse libraries |
|---|---:|---:|---:|
| 0.5 | +0.015247 | [-0.058228, +0.092127] | 6 / 20 / 6 |
| 1 | -0.010869 | [-0.103643, +0.070587] | 7 / 17 / 8 |

## Controls, ceilings and complete trajectories

The recorded exact redundant-control trajectory identities total 256. The independent verifier checks full Gaussian conditioning and every saved EI argmax, rather than treating a hardcoded identity as performance evidence. Shared forecast blobs deduplicate identical float64 arrays only; every episode runs and records its own receipts.

4/128 distinct initial contexts already contain the pool optimum, and 400/768 terminal outcomes attain it. All these cases are retained. The twenty-experiment horizon and candidate domain remain unchanged after outcomes.

![Complete optimizer trajectories and controlled information conditions](../studies/p5-structure-conditions/structure_conditions.png)

Curves include all initialization and adaptive experiments. Means give equal weight to starts within each library and then to libraries. Curve panels are descriptive; only the two registered terminal contrasts have the intervals shown.

## What this does and does not identify

Within this known Gaussian model, zero conditional cross-covariance between untested properties and acquired characterization, given the observed properties, means the additional characterization cannot change the objective posterior. Nonzero conditional cross-covariance can reduce predictive uncertainty by revealing components with different spatial behavior. Whether that changes useful decisions by experiment twenty is tested by the full episodes, rather than inferred from correlation or predictive variance alone.

This is an explicit scalar mechanism benchmark, not physically calibrated XRD, a test of learning a spectral representation from six labels, or independent experimental validation. Known covariance parameters, noiseless co-location and a finite domain are essential assumptions. Proportional-kernel redundancy here does not rule out benefits from learning unknown parameters, different observation locations, nonlinear mappings or other real material processes. No universal necessary-and-sufficient dataset condition or empirical correlation threshold is established.

## Evidence

- DESIGN.md, SCIENTIFIC_SPEC.json, review_approval.json and frozen/config.json.
- result/output/primary_contrasts.json, summary.json and records.json.
- result/output/source_fields_index_before_episodes.json and evaluator_only/: sealed fields and innovations.
- result/output/episodes/ and vector_store/: pre-query commitments, full histories and float64 forecasts.
- trajectory_audit.json, final_audit.json and POST_RUN_REVIEW.md.

The one authorized scientific study block is complete; further scientific execution does not follow automatically.
