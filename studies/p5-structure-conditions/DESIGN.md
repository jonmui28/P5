# Conditions for useful structural information: controlled Gaussian-process bridge

## Authorized question and limits

The researcher requested the majority recommendation on 2026-12-05: “do the majority - I would like to figure out what conditions a dataset must have in order for structure to be useful”. The exact one-block scope is recorded in `AUTHORIZATION.md`. This design covers one newly reviewed controlled-information study, not a new ten-start grant or restart of previous programs. Preserve historical frozen experiments and conclusions unchanged. Allow at most three formal review passes and one scientific Locust submission; a failed or uncertain submission consumes the block and has no automatic replacement.

The current evaluation policy applies: no economic advantage, characterization-price sweep or scan-versus-property allocation is investigated. Every optimizer is evaluated through twenty complete synthesis/property experiments, including six initial experiments. Terminal confirmed best-observed simple regret is primary, with full count-indexed trajectories. No isolated additional-measurement outcome or posterior diagnostic replaces that optimizer endpoint.

The mechanistic question is whether structure helps because it provides **additional predictive information beyond the observed properties**, rather than simply because structure and property correlate. A controlled Gaussian model makes these hypotheses distinguishable without a raw-spectrum encoder or an assumed experimental structure–property calibration. The study also asks whether analytically nonredundant information actually improves twenty-experiment EI optimization. The latter does not follow automatically from the former.

This is an explicit scalar structural-readout abstraction. It is not an experimental XRD simulator, a calibration of measured coercivity, or evidence of universal necessary/sufficient conditions for real materials. Conditional cross-covariance characterizes the extra predictive information in this jointly Gaussian law; nonlinear non-Gaussian relationships can carry information even when a linear cross-covariance is zero. Known matched priors deliberately remove hyperparameter learning and encoder misspecification from this first comparison. The historical fitted two-PC pipeline is not forced into this different observation model.

## Public candidate geometry and experiment schedule

Use the complete procedural ternary grid with denominator 25: for integers `i=0..25` and `j=0..25-i`, the candidate is `(i, j, 25-i-j)/25`. This gives **351** finite candidate rows in the stated enumeration order, each with a stable zero-based row ID. Distances use Euclidean distance in these normalized three-component coordinates. No external dataset, field value, optimum or prior optimizer outcome enters geometry selection. Do not subsample a harder pool after seeing fields.

The resolved cohort is **32 independent GP-field libraries and two globally fixed target-free starts**. A single `numpy.random.Generator(numpy.random.PCG64(2026120502))` supplies one permutation of candidate IDs; take its first two anchors. Starting at each anchor, greedily add the unselected candidate farthest from the current selected set in minimum Euclidean distance, with exact ties broken by lowest row ID, until six ordered initial candidates are chosen. Use these same initial schedules across every library, both covariance regimes, all rho values and both optimizer arms. Start generation is independent of the GP-field streams and never uses a library's values. This holds initial geometry fixed to isolate the covariance/coupling comparison; inference is conditional on those starts, not over all possible initialization designs.

Preserve all libraries and starts, including initial-optimum cases and unfavorable outcomes. There are no target-based rejection rules, redraws or seed replacements. The resource-only cohort ladder below is resolved before any scientific field generation and never uses optimizer outcomes.

## Generative model and registered conditions

Let `M_ell` be the unit-variance Matérn-5/2 covariance on the public geometry:

`M_ell(x,x') = (1+r+r^2/3) exp(-r)`, where `r=sqrt(5)*||x-x'||/ell`.

Use `K_ell = M_ell + delta*I`, with `delta=1e-10` a declared independent **latent** diagonal component. The same kernel, including delta, is used in generation and all model priors. It is not observation noise or a likelihood nugget. Do not add an unregistered conditioning jitter or substitute noisy property observations, because doing so would change the redundancy control.

The two regimes are:

| Regime | Characterized component covariance Kz | Other component covariance Ku |
|---|---|---|
| equal, serialized as `proportional` | K at length 0.12 | the same K at length 0.12 |
| nonproportional, serialized as `distinct_scales` | K at length 0.12 | K at length 0.45 |

All machine-readable condition selectors use the exact keys **`proportional`** and **`distinct_scales`**. The words equal/nonproportional below describe those same two conditions, respectively; they are not additional regimes.

In each independent library, draw independent standard-normal vectors `xi_z`, `xi_u` and `xi_v`. Define `z=L_0.12 xi_z`, `v=L_0.12 xi_v` and `u_regime=L_regime xi_u`, where `L` is the Cholesky factor of the corresponding registered latent kernel. Thus z and v are independent GP copies, and u is independent of both within either regime. Common innovations intentionally couple the two regimes; the entire library is one statistical cluster.

Set `Y=z+u_regime`. For `rho` in **[0, 0.5, 1]**, set

`S_rho = rho*z + sqrt(1-rho^2)*v`.

Generate the fields once per library and never regenerate them by optimizer, rho, start or performance. **Y is exactly the same realized vector across rho, starts and arms within a regime.** It need not be identical between the two regimes, because the spatial law of u changes. Their property point marginals remain zero-mean Gaussian with variance `2*(1+delta)`, while their full spatial property covariance differs. Because Kz and the z/v draws are shared, the realized `S_rho` vector is also identical between regimes for a fixed library and rho.

For every rho, S has marginal GP covariance Kz: this is equality **in distribution**, not a claim that different rho realizations have identical finite histograms. The same-location property/structure correlation is `rho/sqrt(2)` in both regimes. Thus raw correlation and marginal structure variance alone do not distinguish the redundant versus nonredundant conditions.

No additional characterization-noise axis is included: rho already controls independent same-kernel contamination, while property and auxiliary observations themselves are noiseless. Swapping the characterized z/u roles is omitted from this focused block: at rho=1, knowing `(Y,z)` is equivalent to knowing `(Y,u)` because `u=Y-z`; a swap is not a new information condition there.

Scientific library seeds are integers `202612050100` through `202612050131`, with scientific master seed `2026120506`. Use separately named z/u/v streams: hash the UTF-8 string `master_seed|library_seed|name` with SHA-256, interpret its first eight bytes as a little-endian integer, and initialize `numpy.random.Generator(numpy.random.PCG64(integer))`. Local correctness/resource libraries use the disjoint toy seeds `902612050100` through `902612050131` and toy master seed `9026120506`, never the scientific namespace. All planned scientific GP-field generation and optimization episodes run on Locust. Local numeric tests and full-cohort rehearsals use only the separate fabricated toy libraries.

## Two optimizers with the same correct property prior

The arms are `composition_ei` and `joint_ei`.

Both know the registered zero means, covariance regime, kernel amplitudes/lengths, latent delta and rho. Both use the **same correct property prior** `Ky=Kz+Ku`. Neither estimates a prior from unobserved fields, normalizes targets by the full pool, fits a PCA, or learns hyperparameters. This matched-prior comparison isolates the value of the extra observed channel; it is not a claim that these priors would be known on real experimental data.

- Composition EI conditions only on acquired property values.
- Joint EI conditions on acquired co-located `(Y,S_rho)` pairs, with `Ks=Kz` and `Kys=rho*Kz`.

One counted experiment synthesizes a previously unselected candidate and measures its property. The joint arm also receives the scalar structural observation from that same experiment, after committing the selected candidate. It cannot observe the S value at an unsynthesized candidate or change which property to measure after seeing that candidate's structure. Composition EI deliberately ignores the auxiliary channel. There are no standalone structural queries, extra syntheses, reserves or additional closing assays.

Each arm acquires its six registered initial observations, then selects fourteen more distinct candidates by analytic Gaussian EI under its own updated property posterior. At an unobserved candidate the joint model uses the predictive marginal of Y; the unknown S value is integrated out by joint Gaussian conditioning and is never substituted from truth. Update after every actual counted experiment. All twenty decisions/receipts and their count-indexed confirmed values are recorded. Break exact acquisition ties by lowest candidate row ID, report numerical near-ties separately, and never replace a selected row using evaluator labels.

After twenty experiments, primary performance is `max(Y_pool)-max(Y_acquired)`. The full finite pool is the registered domain, so there is no separate hidden larger empirical-source domain. Any unmeasured posterior recommendation is scored separately and receives no free confirmation. Every episode runs through twenty valid experiments; predicted small gain does not stop it.

## Algebraic redundancy controls and initial information diagnostic

Let X be the acquired locations and U the unacquired locations. Under the known prior,

`T = Cov(Y_U,S_X | Y_X)`

`  = rho*Kz_UX - Ky_UX*inverse(Ky_XX)*(rho*Kz_XX)`.

If `Ku=a*Kz`, then `Ky=(1+a)*Kz` and

`T = rho*Kz_UX - (1+a)*Kz_UX*inverse((1+a)*Kz_XX)*(rho*Kz_XX) = 0`.

Therefore, for noiseless co-located observations, the Gaussian property posterior conditioned on `(Y_X,S_X)` is exactly the posterior conditioned on Y_X alone, for **every rho** in the proportional-kernel regime. The tested equal regime has a=1. Also, rho=0 gives zero cross-covariance and no auxiliary information in either regime.

This equality concerns both posterior mean and covariance. Starting from the same initial X and Y, the analytic EI vectors and deterministic argmax must be identical; by induction the complete twenty-candidate optimizer paths and terminal outcomes must match in those controls. The result requires the registered known priors and noiseless co-location. If covariance parameters were unknown, an auxiliary channel could inform their learning; if structure were observed at additional locations, the conditioning set would also differ. Those mechanisms are deliberately outside this study, so proportional kernels are not declared a universal condition for useless structure. Do not merely assume that high correlation helps, and do not replace this mathematical check with a favorable performance statistic.

The implementation may apply this exact symbolic simplification to avoid numerical cancellation, but must also verify the unsimplified Schur-complement residual on fabricated tests and in saved checks. It must never copy another arm's selected indices as a substitute for calculating the same posterior. At minimum, verify null/proportional initial and sequential posterior differences within `1e-9` times the appropriate unit covariance/mean scale, verify the analytically simplified correction is exactly zero, and verify complete candidate sequences agree. A failure is an implementation/numerical-control failure, not evidence that the redundant auxiliary channel genuinely improves optimization.

Predeclare an **initial known-prior information diagnostic**, before any adaptive observation: using the six target-free initial locations, compute T above and

`W = Cov(S_X | Y_X) = Kz_XX - rho^2*Kz_XX*inverse(Ky_XX)*Kz_XX`,

`P0 = Cov(Y_U | Y_X)`,

`variance_reduction = T*inverse(W)*transpose(T)`.

Report the Frobenius norm of T, mean diagonal variance reduction, its ratio to mean initial composition-posterior variance, and numerical PSD/residual checks. These depend only on public geometry and known kernels, not realized Y or selected-candidate outcomes. Confirm zero at rho=0 and in the equal regime, and report actual nonzero values in nonproportional informative cells rather than promising a fixed magnitude. These diagnostics identify additional predictive information under this model; they are **not isolated-measurement optimization endpoints or advancement gates**. Nonzero conditional information does not guarantee lower twenty-experiment regret for the EI heuristic.

## Primary analysis and independent-library uncertainty

The primary contrast family contains exactly two means: `joint_ei minus composition_ei` in terminal confirmed regret at count twenty, for the **nonproportional regime, serialized `distinct_scales`**, at rho=0.5 and rho=1. Negative values favor joint EI. Average matched start differences within each library first; the independent unit is the complete GP-field library, not starts, rho values, regimes or optimizer arms. The two global starts are a fixed nested design, so the resulting intervals describe field-library variation conditional on that design rather than uncertainty over arbitrary starts.

Use raw dimensionless GP-property units as primary. The nominal unit-amplitude property standard deviation is sqrt(2); including the declared latent diagonal, its exact value is `sqrt(2*(1+delta))`, the same in every condition. Fixed-prior-SD scaling may be reported for interpretation. Empirical pool-range normalization is evaluator-only descriptive context and must not change primary weighting or enter the policies. Give starts equal weight within each library and libraries equal weight in each condition; do not weight a library by the number of favorable starts, achieved range or remaining regret.

For uncertainty, use **20,000 whole-library paired bootstrap resamples** with registered bootstrap seed `2026120507`. Order libraries by ascending registered scientific seed, and average starts in each library with equal weight before resampling. Construct `numpy.random.Generator(numpy.random.PCG64(2026120507))`, then draw the library-index matrix using `integers(0, L, size=(20000, L), dtype=numpy.int64)`, where L is the frozen library count. Reuse each resampled library-index vector for all conditions, preserving the within-library starts/fields/arm pairing. For the two primary contrasts, report Bonferroni-adjusted approximate simultaneous 95% intervals using marginal bootstrap quantiles **0.0125 and 0.9875**, evaluated by `numpy.quantile(..., method='linear')`. Record NumPy/version and resampling definitions. State the approximation and small-cohort precision limits; do not promise finite-sample exact coverage. Do not inflate sample size using duplicated composition traces across rho or algebraically identical null paths.

The equal-regime/rho-zero identities are analytical implementation controls, not extra benefit tests or retrospective success gates. Report all six condition cells, each arm's absolute terminal regret, initial-optimum frequencies, paired library effects, better/tied/worse library counts and complete experiment-count curves. Report within-regime rho-dose differences and cross-regime baseline difficulty as secondary context; the property spatial law changes between regimes, so comparisons of their raw regret levels do not isolate information value alone. No monotonic realized BO benefit is guaranteed from increasing rho.

If an adjusted upper interval is below zero, it supports conditional mean optimization benefit under that registered generative law, model and twenty-experiment horizon. An interval crossing zero is unresolved, not proof of no information or equivalence. An adverse interval is an adverse optimizer result even when T is nonzero. Do not import effect-size gates from earlier cost, one-step or semisynthetic studies. No claim of universal dataset sufficiency, experimental calibration or real-material population significance follows from this benchmark.

## Resource plan, provenance and stopping

The resolved plan is **351 candidates, 32 independent libraries and two starts**, with two regimes, three rho values and two arms: **768 complete twenty-experiment episodes**. Half of these are joint episodes; nominal replay totals are 15360 property observations and 7680 scalar structural observations. These are simulated observations on independently generated GP libraries, not physical assays. Shared fields/controls may be stored once with explicit references, without implying additional independent draws. There are 32 independent analysis clusters, not 768 independent libraries.

The prospective resource-only cohort ladder was `(32 libraries, 2 starts)`, then `(32,1)`, then `(16,1)`, retaining the same 351-candidate geometry and all six conditions. Its first plan passed, so the registered study keeps all 32 libraries and both starts with **no post-freeze fallback**. This resolution uses fabricated full-cohort correctness/resource evidence only, never scientific targets, EI outcomes or observed ceiling rates. Scientific seed prefixes were fixed before generation; no favorable cohort or replacement seed may be selected after freezing.

Store candidate posterior means, variances/EI and decisions in compact numeric arrays with pre-query digest commitments, rather than duplicating large JSON dictionaries. Preserve count/row identities, generation/configuration/source hashes, exact seeds, scalar observation receipts, full trajectories, control checks and primary resampling definitions. No unobserved field values may flow into selection; evaluator truth is used only after sealed histories for scoring.

Planning limits are twice fabricated full-block runtime at most 1800 seconds, peak working set below 1.5 GiB and total outputs below 80 MiB. Actual scientific execution is one CPU, 2048 MiB, 45 Slurm minutes and 2400 worker seconds. The independent review binds the exact resolved plan, source/configuration, analytical identities, fabricated tests/resource record and orchestration before the single scientific submission. Preserve any failed start and every adverse, null or saturated outcome; notify the researcher on a blocker. No automatic follow-on study, economic investigation or new physical measurement is authorized.

The complete toy-namespace rehearsal executed **768 episodes in 16.611309999992955 seconds**, with peak Windows working set **93216768 bytes**, output **53628233 bytes** across **2603 files**, and all structural/control/count checks passing. Content-addressed storage used **256 unique forecast objects**, reflecting the exact analytical path identities without inflating independent sample size. The exact record is `resource_fixture_result.json`, SHA-256 `5d77f456cea9dd5820dfd8b84e819049de1591b5caf0393384f17356a9fe20d7`. The rehearsal used toy master/library namespaces only and generated no planned scientific fields locally. These are planning measurements, not a claim about scientific optimizer performance or exact future execution time; actual limits and the single-start/no-retry rule remain binding.

The resolved execution configuration is `config.json`, SHA-256 `1925f62d734e544b1a309782fd4809c196bc44955cb55d35cd28eb711be84e1f`. Its four scientific implementation pins match the complete resource rehearsal and current files: `generator.py`, `joint_gp.py`, `controller.py` and `worker.py`. Thirty-three correctness/audit/storage tests passed before final review. Independent approval binds this design/specification, the exact configuration and those source pins before scientific generation; historical files remain untouched.
