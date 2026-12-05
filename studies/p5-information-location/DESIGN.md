# Does structural information concern the promising part of the search space?

## Scope and hypothesis

The researcher authorized the proposed information-location comparison on 2026-12-05: “do this please”. The exact one-block authority is in `AUTHORIZATION.md`. This is one new reviewed Locust study, not a new ten-start grant or a restart of a historical program. Preserve all old frozen fields, protocols, endpoints and audits. At most three formal review passes precede one scientific submission; a failed or uncertain submission consumes that block and has no automatic replacement.

The evaluation policy remains fixed: no economic or characterization-price investigation, and no isolated additional-measurement performance gate. Primary evidence is terminal confirmed best-observed simple regret after twenty expensive synthesis/property experiments, including six initial experiments, with full count-indexed curves.

The hypothesis is that extra structure may be more useful when its transferable information concerns **prior-promising regions**, rather than merely reducing global average uncertainty. The preceding bridge established that conditional predictive information can exist without an established twenty-experiment EI benefit. Here we vary its location while preserving the realized target, property prior, structural marginal law and initial overall information gain. The location is set by a public prior mean before any field generation—not by the realized optimum or successful optimizer trajectories.

This is a scalar, known-prior Gaussian mechanism abstraction, not a calibrated XRD model or universal real-dataset usefulness criterion. Structure arrives only with a counted synthesis/property experiment, so any benefit must transfer to decisions about other untried materials. It cannot screen an unsynthesized material before committing its experiment.

## Two symmetric public regions

The local domain is the complete ternary grid of denominator 25: enumerate integers `i=0..25`, `j=0..25-i`, and use `(i,j,25-i-j)/25`. This gives 351 local rows in a fixed public order. Create independent, identically distributed regional copies **A** and **B**, for **702 total candidates**. Global IDs 0–350 are A; IDs 351–701 are the corresponding B coordinates.

Region identity and local coordinates are public to every optimizer. Regions are independent GP blocks: cross-region covariance is exactly zero, even at mirrored coordinates. Do not approximate this independence by a large spatial separation or by treating the region indicator as an ordinary Euclidean kernel feature. This prevents unintended information leakage across a boundary.

Use **one globally fixed target-free initial schedule**, resolved by the prospective storage rule below. A single PCG64 generator with start seed `2026120509` permutes the 351 local IDs; its first anchor defines this start. Greedily choose two more local candidates maximizing minimum Euclidean distance to the already selected local set, with exact ties broken by lowest local row ID. Mirror those three positions in both regions. Initial experiment order is interleaved `A1,B1,A2,B2,A3,B3`. Every arm and library uses the same mirrored schedule. There is no field-dependent start selection or filtering of initial-optimum cases. Inference is conditional on this one initialization design, not over arbitrary starts.

## Fixed target and known promising-region mean

Within either region, use unit-amplitude Matérn-5/2 components with Euclidean distance in normalized ternary coordinates:

`M_ell=(1+r+r^2/3)*exp(-r)`, `r=sqrt(5)*distance/ell`.

Set `Kz=M_0.12+delta*I`, `Ku=M_0.45+delta*I`, with `delta=1e-10` included consistently as an independent **latent** diagonal component. It is not observation noise. Observations are noiseless; no likelihood nugget, empirical centering or target/source scaling is added.

For each independent field library draw six independent standard-normal innovation vectors, one for each regional z/u/v stream. Define

`z_R=Lz*xi_Rz`, `u_R=Lu*xi_Ru`, `v_R=Lz*xi_Rv`, for `R=A,B`.

The A and B fields are independent despite mirrored geometry. Within a region, v is an independent copy of z. Fix the target once:

`Y_A=1.0+z_A+u_A`, `Y_B=0.0+z_B+u_B`.

The means **mA=+1.0 and mB=0.0** are registered before any scientific or toy field draw and known identically to all arms. The gap is one nominal unit-amplitude component standard deviation, about 0.707 of the stochastic target standard deviation `sqrt(2*(1+delta))` at a fixed candidate. It is not tuned from optimizer efficacy, realized peak locations or the preceding scientific surfaces.

A is therefore prior-promising, not guaranteed to contain the actual optimum. The observed initial properties may also make B posterior-promising; the near/far labels remain the fixed pre-field assignments and do not track posterior or actual winners. Gaussian fields are unbounded and some libraries may have their maximum in B. Retain those libraries, all initial-optimum cases and all adverse outcomes. Record the actual optimum's region for post-seal descriptive reporting only; never use it to select, regenerate or filter a library. Do not force the optimum into A.

All observation worlds and optimizer arms share the **exact same realized Y vector** in a library. They share the same correct property mean and covariance `Ky=blockdiag(Kz+Ku,Kz+Ku)`. The known mean must be subtracted during conditioning and added back before evaluating EI against the actual observed incumbent. No arm receives an empirical mean estimated from the full target pool.

## Observation worlds and four arms

The arms are:

1. `composition_ei`: conditions only on acquired properties.
2. `joint_near`: receives `S_near=[z_A,v_B]` with its selected experiments.
3. `joint_far`: receives `S_far=[v_A,z_B]` with its selected experiments.
4. `joint_null`: receives `S_null=[v_A,v_B]`, an exact information-null implementation control.

The near/far names mean coupled information in the **prior-promising A** versus **prior-lower B** region. They do not encode oracle knowledge of realized high-value points. Every world uses structural mean zero and the same marginal covariance `Ks=blockdiag(Kz,Kz)`. Thus the full structural GP marginal law is identical, not merely its point variance; finite realized structural histograms need not match.

The property/structure cross-covariances are

`Kys_near=blockdiag(Kz,0)`,

`Kys_far=blockdiag(0,Kz)`,

`Kys_null=0`.

Common latent fields pair the worlds without generating replacement properties. The marginal property law and its mean are identical in every arm. The joint arms know their registered cross-covariance mask; composition EI knows the same property prior and public mean but deliberately ignores S. The null arm must have the same property posterior and deterministic candidate sequence as composition EI, verified analytically and numerically without copying selected indices.

## What is and is not matched about information

At the six mirrored initial locations, each region has the same property covariance and the same three local observations. The deterministic mean shift affects posterior means, not covariance. Near-world conditional information is confined to A; far-world information is the region-swapped version confined to B.

For the registered initial set X and unmeasured set U, compute

`T=Cov(Y_U,S_X|Y_X)=Kys_UX-Ky_UX*inv(Ky_XX)*Kys_XX`,

`W=Cov(S_X|Y_X)=Ks_XX-Ksy_XX*inv(Ky_XX)*Kys_XX`,

`P0=Cov(Y_U|Y_X)`, and `DeltaP=T*inv(W)*T.T`.

Because the independent regions and initial geometry are mirrored, the near/far `DeltaP` matrices are region permutations of one another. Their global trace/mean diagonal variance reductions, relative reductions and conditional-cross-covariance Frobenius norms must match within numerical tolerance. Their reductions within A and B swap: near has positive reduction in A and zero in B; far has the reverse. The null quantities are zero. The structural marginal matrices are exactly the same.

Record these known-prior checks before fields are generated or outcomes are used, with unit-relative tolerance `1e-9` for symmetry/null comparisons and recorded PSD residuals. Verify the null posterior/path identity throughout complete episodes. These are construction and information diagnostics, not one-additional-measurement optimization-performance endpoints.

**Only the initial information gain is matched.** Adaptive histories can select different regional locations and therefore accumulate different subsequent information. That difference is part of the intervention's downstream effect, not a controlled constant. Do not claim that information amount stays equal after divergent decisions, or that global variance reduction alone determines regret.

## Full sequential optimization and availability

Each arm completes exactly **twenty distinct synthesis/property experiments**, counting six initialization experiments and fourteen adaptive ones. Every chosen candidate is synthesized and assayed once. Joint arms receive its scalar S only after the candidate experiment is committed; they cannot screen candidates using unobserved structure, cancel the property assay after seeing S, or query another region for free.

Use analytic Gaussian EI with the common correct property prior and each arm's legitimate observed data. Predict the marginal Y distribution at every unselected candidate; unknown future S is integrated by joint Gaussian conditioning and never supplied from truth. Update after every actual experiment. All arms know the public region indicator and the known prior mean. Break exact acquisition ties by lowest global candidate ID and record numerical near-ties without replacing selections.

There are no standalone structural actions, economic scores, special closing assays, reserves, hyperparameter fitting, encoders or acquisition sweeps. Experiment twenty is selected by the same EI policy as the other adaptive experiments. Every valid episode runs through twenty experiments; small predicted gain is not a stopping rule.

Pre-query commits bind each candidate decision and its saved mean/variance/EI inputs before the evaluator returns observations. Store complete count/row identities, scalar receipts and compact numeric forecast vectors. After sealed histories, evaluate primary terminal simple regret `max(Y_pool)-max(Y_acquired)`, terminal confirmed best property and full count-indexed regret/best-so-far curves. Any unmeasured posterior recommendation is a separate endpoint with no free confirmation. Do not substitute an earlier favorable checkpoint for the count-twenty endpoint.

## Primary comparisons and uncertainty

The two primary contrasts are count-twenty terminal confirmed regret differences:

- `joint_near minus composition_ei`.
- `joint_near minus joint_far`.

Negative values favor near-region information. To support the specific claim that prior-promising information gives a mean optimization benefit, both comparisons must favor near with adjusted upper intervals below zero. Near outperforming far alone could reflect harm in far without demonstrating benefit over the baseline; outperforming composition alone would not establish the importance of location. Do not reinterpret unresolved intervals as equivalence or change the registered comparison family after outcomes.

Average starts equally within each library first, and weight independent libraries equally. Use raw dimensionless GP-property regret as primary. Start-level curves, null-minus-composition identity, far-minus-composition effects, actual optimum-region frequencies and per-region sampling counts are descriptive secondary results. Do not filter or redefine primaries by realized optimum region. Fixed-prior-SD or pool-range scaling is descriptive only, never a policy input or alternative primary weighting.

Use 20,000 whole-library paired bootstrap resamples with `numpy.random.Generator(numpy.random.PCG64(2026120510))`. Sort libraries by ascending registered scientific seed; draw `integers(0,L,size=(20000,L),dtype=numpy.int64)`, reusing the same index matrix for both primary contrasts and every arm. Compute percentile endpoints using `numpy.quantile(...,method='linear')` at **0.0125 and 0.9875**, giving Bonferroni-adjusted approximate simultaneous 95% intervals for the two-contrast family. State bootstrap approximation and finite-library precision limits; do not claim exact coverage.

The independent unit is the full field library, not starts, arms, regions or observations. The resolved single start is globally fixed; null/comp trace duplication creates no additional independent information. Confidence statements concern this registered Gaussian mechanism and initialization design, not physical material populations or all possible starts.

An advantage for near over both references would support the conditional hypothesis that alignment with prior-promising regions matters beyond matched initial global information. A near/far difference without baseline benefit, or baseline benefit without near/far separation, supports a narrower conclusion. Unresolved or adverse effects remain valid results. If even near information does not establish improvement, location is not demonstrated sufficient for this EI/horizon setting; it does not prove information is absent or that all acquisitions fail. Full curves remain secondary and no new horizon is chosen retrospectively.

## Reproducibility, resources and freeze

Scientific master seed is `2026120508`, with library seeds the registered prefix of **202612050200 through 202612050263**. Separate fabricated-fixture master/library namespaces are `9026120508` and **902612050200 through 902612050263**. Construct independent streams by SHA-256 hashing `location|master_seed|library_seed|region/component`, including the literal `location|` prefix, taking the first eight bytes as a little-endian integer, then using PCG64; region/component names distinguish A/z,A/u,A/v,B/z,B/u,B/v. All planned scientific fields and episodes run on Locust, while local correctness and full-cohort resource tests use only the toy namespace.

The resolved plan is **64 independent libraries and one start**, with four arms: **256 complete episodes**, 5120 property observations and 3840 scalar structural observations. The prospective resource-only ladder was `(64 libraries,2 starts)`, then `(64,1)`, then `(32,1)`, retaining both 351-row regional domains, the mean gap and every arm. The first full toy plan completed but exceeded the fixed output cap at **70837888 bytes**, so it was rejected solely for storage. The next plan passed and preserves all 64 independent libraries rather than adding a correlated second start. No scientific outcomes, realized optimum regions or ceiling rates selected the cohort; seed prefixes were fixed before generation. There is no further fallback after scientific freeze.

Planning bounds are twice fabricated whole-block runtime at most 1800 seconds, peak working set below 1.5 GiB, and **total outputs below 64 MiB**. Use compact content-addressed numeric evidence and deduplicate mathematically identical null/composition forecasts. Root's separately reviewed storage profile may require at least 192 MiB verified home-quota headroom based on these bounds; it does not authorize cleaning old artifacts or changing historical profiles. Actual execution remains one CPU, 2048 MiB, 45 Slurm minutes and 2400 worker seconds.

The selected full toy rehearsal executed **256 episodes in 9.286285700000008 seconds**, with peak Windows working set **129716224 bytes**, **38163395 output bytes** across **1037 files**, and **192 unique forecast objects**. The actual wrapper archive was **31757985 bytes**, giving **69921380 bytes** of stage output plus result archive; the test also included the registered dummy wrapper logs. All structural checks and the selected runtime/memory/output/storage bounds passed. The rejected first-plan measurement is preserved alongside the selected plan. Exact resource evidence: `resource_fixture_result.json`, SHA-256 `17c56b46c0b6d915872a2c205a093e93f41633e2e2f520eefdc0f9c0ae1356b8`. These are toy-namespace planning observations, not scientific efficacy data or guarantees of exact actual runtime.

The resolved execution configuration is `config.json`, SHA-256 `1b1e4b77e9f1917a25583ddd174044db1fd78ba540c0acb30a8063f89f196c5b`. Four scientific files and the resource driver had identical before/after/current hashes during the rehearsal. Thirty-nine correctness/audit/storage tests passed, including the explicit reviewed 192-MiB storage profile. Independent review binds sources, known-prior symmetry/null proofs, full-episode tests, seeds, configuration, compact evidence and storage/orchestration before the single scientific submission. No scientific field was generated locally. Preserve failed scientific starts, null/ceiling cases and all adverse outcomes. No follow-on job, economic study, archive acquisition or physical measurement follows automatically.
