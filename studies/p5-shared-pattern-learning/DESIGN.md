# Experiment 66: learning a shared unknown spatial pattern

## Question and mechanism

Test whether characterization helps optimization by identifying a property-relevant regime that sparse property labels have not resolved. This targets P5's dataset/observation conditions rather than advancing an acquisition. E60/E61/E65 supplied known covariance models; here the relation is learned through a shared discrete parameter, with no direct property–structure covariance conditional on that parameter.

For each independent library, draw thetaY IID from{0,1} with probabilities{0.5,0.5}. Given thetaY, draw Y~GP(0,KthetaY). Independently draw one standard-normal source innovation. Shared structure is Sshared=LthetaY*xiS. Draw thetaS independently from the same prior and form Snull=LthetaS*xiS using the same source innovation. Y is exactly fixed across all arms. Conditional on thetaY, Y and Sshared are independent fields; their marginal spatial dependence carries information about thetaY. Shared and null structure have the same marginal mixture law, not identical finite histograms. ThetaS is independently sampled, never forced opposite thetaY.

K0/K1 are unit-variance Matérn5/2 kernels at lengthscales0.12/0.45, using Euclidean distance in normalized ternary coordinates, plus fixed latent diagonal1e-10. Means are zero; observation noise is zero. No empirical centering/scaling, encoder or continuous parameter fitting occurs. This is a mechanism abstraction, not physically calibrated XRD. Unlike E60's sum-of-components target, this new target has a single conditional GP covariance; cross-study target difficulty is not held fixed.

## Fixed geometry, observations and policies

Use the full procedural351-point ternary grid with denominator25 and E60's first globally fixed six-point maximin design: PCG64(2026120502), first candidate in its351-row permutation, then sequential largest minimum Euclidean distance, ties lowest rowID. The one common design is reused for every library and arm. It supplies no independent start replication.

Every episode selects20 distinct synthesis/property experiments, including the six initial experiments. Shared and null arms receive their scalar source at the selected row only after committing that experiment. There are no candidate-wide unpaid spectra, standalone scans, uncounted confirmations or economic scores. All unknown-pattern arms receive only public geometry, the two candidate kernels/prior and acquired observations; neither true pattern labels nor unselected arrays enter them.

| Arm | Property posterior weights and criterion |
|---|---|
| property_only_ei | q(theta) proportional to0.5*p(YI|theta); exact mixture EI |
| shared_pattern_ei | q(theta) proportional to0.5*p(YI|theta)*p(SI|theta); exact mixture EI |
| independent_source_null_ei | Factorized thetaY/thetaS posterior; property weights depend only onY; exact mixture EI |
| known_pattern_oracle_ei | Evaluator supplies true thetaY; its one-hot property posterior uses ordinary EI; diagnostic only |

Use stable exact Gaussian likelihoods/logsumexp. EI is the weighted sum of component EIs at the current observed incumbent, not EI of a moment-matched Gaussian. Recompute after each actual receipt through the twentieth experiment; exact ties choose the lowest eligible rowID. Fixed numerical guards may reject invalid conditioning, but no outcome-dependent jitter/refit/fallback is allowed.

The independent-source null must reproduce every property-only posterior, EI vector and complete selected trajectory exactly under its correct factorization. A known-theta source-on/off algebra fixture must also reproduce the property posterior and trajectory. Those are implementation identities, not optimizer efficacy gates. Known-pattern EI is not an upper bound on EI's full-budget performance: a fixed myopic policy need not benefit monotonically from additional information.

## Prior-only prerequisite, before any field draw

On the fixed initial six rows, let Sigma0 andSigma1 be the two registered property covariance matrices. Calculate the Bhattacharyya affinity

`B=exp(.25*logdet(Sigma0)+.25*logdet(Sigma1)-.5*logdet((Sigma0+Sigma1)/2))`.

Use deterministic double-precision Cholesky log-determinants; no target/source samples, BO outcomes or numerical Monte Carlo integration enter this check. For equal priors the Bayes classification error obeys `LB=(1-sqrt(1-B^2))/2` and `UB=B/2`. The independent shared pair(YI,SI) has affinity B². Freeze the engineering admission rule **B>=0.60 AND B−B²>=0.05**. The first certifies at least0.10 prior-average Bayes error from sixY; the second requires a nontrivial affinity reduction from a second independent field. These are proxy thresholds, not physical calibration, conditional-MI estimates or a BO-benefit guarantee.

Strictly positive I(theta;S|Y) follows analytically from distinct positive-definite source laws and finite-Y posterior weights strictly between0 and1. Do not subtract loose error bounds to claim a quantified information gain. A gate failure stops this fixed design: label near-identification only if UB<=0.05; otherwise label prerequisite_not_certified, not “sixY identified theta.” Even a passed prior-average gate does not exclude individual libraries whose initial labels identify theta; retain all of them. No alternate lengths, starts, thresholds or seeds are tried.

## One bounded preflight/development stage

All scientific machinery and resource/output rules are reviewed before the prerequisite. Stage1 runs the prerequisite first. If it passes, run one complete resource-only fabricated maxcohort of256 independent libraries ×4arms, with the identical351-row algorithm and full20 histories. This max workload and its literal full-precision output inventory must admit256 or stop; no lower resource-cohort ladder exists. It covers a later128- or256-library science choice without a second fake cohort. Raw/ZIP actual guards remain mandatory; workload scaling and empirical compression are not mathematical future wall-time/size guarantees.

The fullfake science workload must finish<=4200seconds. Before opening development fields require `elapsed_stage +1.25*(64/256)*elapsed_fullfake +300 <=4200`, reserving600seconds inside the4800-second hard stage ceiling. The300seconds cover fresh setup, development sizing and metadata/I/O. The same job then runs exactly64 independent development libraries ×4arms. Actual full stage must remain<=4800seconds with the fixed memory/IO guards. Any resource failure stops without development/science replacement.

Development is independent of confirmation. Its only role in admission is paired variance planning; no realized mean, winning fraction, oracle ordering, favorable subgroup or interim efficacy enters the size decision. Preserve all development outcomes, including unfavorable ones. The admission function must be invariant to adding a common constant to every paired difference.

## Variance-only planning and held-out confirmation

For each development library compute d=Rshared−Rproperty atcount20. Bootstrap the64 whole-library differences20000times with PCG64(2026120714), sorted seed order, `integers(0,64,size=(20000,64),dtype=int64)`. Compute each resample SD with ddof1 and its linear95th percentile q95. Freeze `sigma_plan=1.25*max(0.10,q95)` and

`n_required=ceil(((z(.975)+z(.80))*sigma_plan/0.05)^2)`.

The planning alternative is true Delta=−0.10 versus the worthwhile threshold−0.05; desired normal-approximation power is80% with conservative one-sidedalpha0.025 corresponding to the upper endpoint of a two-sided95% interval. If n_required<=128 select128; if128<n_required<=256 select256; otherwise stop before confirmatory fields. The variance inflation, percentile estimate, floor and normal approximation are explicit engineering planning assumptions for skew/unbounded GP-regret differences, not guaranteed conservative bounds or a promise of80% actual power. No mean-based futility or smaller unpowered cohort is allowed. Seal N and the variance-only receipt before any confirmatory field generation.

The scientific cohort uses the first N fresh registered science seeds and no development/library reuse. One paired primary contrast is mean(Rshared−Rproperty), in native approximately unit-SD synthetic units. Use terminal confirmed finite-pool regret `R=max(Ypool)−max(Yacquired_after20)`; all twenty-count curves are secondary. A20000-resample whole-library percentile bootstrap with PCG64(2026120713), sorted science seeds, int64 index draws and linear quantiles0.025/0.975 gives an approximate95% interval. Support a worthwhile improvement only when upper<−0.05; exclude that margin only when lower>−0.05; otherwise it remains unresolved. This is one primary family, with no posthoc subgroup/horizon selection or cohort extension.

Report all four absolute policy outcomes. Null identity and oracle reference are descriptive/implementation controls, not extra confirmatory efficacy contrasts. Mechanism diagnostics include initial-six and full-count posterior regime weights/entropy and evaluator-only true-theta log score. Initial-six comparisons share observation locations; later adaptive trajectories may differ, so their diagnostic differences do not isolate information at fixed locations. True-theta labels never enter unknown-arm selection. Better regime inference without a primary BO benefit shows this mechanism is insufficient under the fixedEI/count20 setting, not universal uselessness. A favorable primary result supports this particular shared-pattern condition, not physical causal or universal dataset claims.

## Seeds, resources, evidence and authority

Science master2026120710, library base202612076000, maximum256; DEV master2026120711, base202612076300, exactly64; resource fake master9026120712, base902612076500, exactly256. Each field stream hashes UTF-8 `E66|master|library|name` with SHA-256, takes the first8bytes as little-endian uint64, and seeds PCG64. Names are `theta_y`, `theta_s_independent`, `xi_y`, `xi_s`; the two discrete streams use independent uniform integers0/1. Scientific bootstrap0713 and development SD bootstrap0714 are distinct. Field generation and full native episodes occur only on Locust after approval. No prerequisite quantity or native field has been evaluated to select this protocol.

Each of at most two allocations is8CPU/16GiB/90Slurmminutes/4800worker seconds. Aggregate RSS<=12GiB, raw<=512MiB in private scratch, returned ZIP<=256MiB aggregate,<=128MiB per part,<=64MiB logical groups, maximum9parts, HOMEfloor384MiB and private scratchfree>=4GiB. Source-bound literal component counts, manifests, transport tests and resource evidence must support these bounds before launch. Retain float64 component means/variances/EIs, mixture weights/EIs, eligibility, acquired receipts, pre-query commitments and complete trajectories; content sharing of exact-null duplicate arrays is allowed with hashes and independent reconstruction. All property scoring occurs only after actual histories seal. No unique historical evidence is deleted.

Runtime source-six is generator.py,joint_gp.py,controller.py,worker.py,preflight_worker.py,resource_fixture.py. Root owns orchestration/publication; reviewer independently approves each stage, at most three formal passes. A submitted/uncertain start consumes its stage, with no replacements. Source/config/resource/approval receipts remain separate from these documents to avoid circular hashes. Any prerequisite, resource, power or execution stop ends the authorized cycle; science requires independent stage1 completion plus a separately reviewed exact config. E65 and all historical gates remain closed and unchanged.

Status: prospective E66 protocol awaiting source/schema/resource alignment and independent stage review; no gate calculation or field draw is authorized by this file alone.
