# Experiment 67: a prospective six-pair diagnostic for structural benefit

Status: prospective draft for implementation and independent review. No field generation, calibration, optimization or submission is authorized by this document alone. The researcher authorized this one study; root owns the bounded allocation, execution and publication. Historical E66 sources, protocols, results and excluded average worthwhile gain remain unchanged.

## Question and distinction from E66

Can a score calculated from the first six paired property/structure observations identify libraries on which structure gives a larger, worthwhile improvement in terminal optimization? E66 demonstrated earlier parameter learning and changed decisions, but excluded the registered 0.05-unit average gain at twenty experiments. That does not establish a usable selection rule. E67 tests one frozen rule on independent libraries, rather than selecting favorable E66 cases or replacing its endpoint.

This is a benchmark of a conditional prediction rule under one known two-pattern simulator. Sharing is built into that simulator. Neither a positive score interaction nor a high-group benefit discovers a physical structure–property relation, establishes applicability to real datasets, or makes the score a universal dataset criterion. The proposed score need not identify a beneficial subgroup.

## Fixed model, policy and observation process

Reuse the E66 public 351-point ternary grid, denominator 25, and one fixed six-point initial design: PCG64(2026120502), first permutation anchor, then sequential geometric maximin with lowest-ID exact ties. The same initial rows are used for every library and both arms. This is one initial design, not six starts.

For each independent library draw theta IID from {short, long} with probability 0.5 each. Conditional on theta, draw independent zero-mean fields Y and S from the same Matérn-5/2 covariance Ktheta, lengthscale 0.12 or 0.45, variance 1, fixed latent diagonal 1e-10, and zero observation noise. Y is exactly shared across arms. Means, kernels and the prior are known; the true pattern is not supplied to either optimizer. There is no continuous MAP fit, frozen property learning, spectral encoder or parameter sweep.

The two arms are property_only_ei and shared_pattern_ei. Property-only posterior weights are proportional to 0.5 p(YI|theta); shared weights are proportional to 0.5 p(YI|theta)p(SI|theta). Both update their component GP conditionals and their allowed pattern likelihoods after every actual observation. Use exact weighted component EI, not Gaussian EI of mixture moments. Every episode completes twenty distinct synthesis/property experiments, including the six initial points. Structure becomes available only after committing the corresponding synthesis/property experiment. No unselected source values, true theta, future property values or evaluator regret enter a policy. Exact EI ties select the lowest eligible candidate ID. No uncounted closing assay or economic score is used.

The score is an external benchmark eligibility diagnostic calculated using six paired observations. In a deployment interpretation those six materials must already have been synthesized and characterized. A separate eligibility service may inspect the initial S values, but the property-only controller receives only its Y values: no score, threshold, stratum, membership or eligibility message enters that controller. Membership is itself source-derived information. The unchanged qY/prior is deliberately a fixed operational policy within the selected populations, not a Bayes-optimal source-free policy conditioned on knowing high/low membership. The conditional comparison therefore does not cover selection-aware or otherwise adapted baselines. The shared controller already receives Y6/S6, and deterministic membership adds no information beyond those inputs. Source values from unsynthesized candidates are never used.

## Frozen bounded initial-six score

Let I be the six initial rows and E their 345-row complement. From YI calculate qY(theta), and from (YI,SI) calculate qYS(theta). Let e_theta(i) be the analytic component EI at candidate i, using only YI, the current observed incumbent max(YI), and Ktheta.

For each component define p_theta(i)=e_theta(i)/sum_E e_theta when the sum is positive. If the entire eligible EI vector is exactly zero in double precision, use the uniform vector on E for that component and record the degeneracy. Nonfinite or invalid numerical values stop execution rather than trigger a different model, floor or score. Eligible rows alone enter this normalization.

Define:

- Ambiguity A = 4 qY(short) qY(long).
- Source-induced shift W = abs(qYS(short) - qY(short)).
- Candidate disagreement D = 0.5 sum_E abs(p_short(i) - p_long(i)).
- Score T = A W D, in [0,1].

The three factors describe remaining model ambiguity, an actual source-induced posterior change, and disagreement over EI mass across eligible candidates. This product is a preregistered heuristic. A source-induced shift can favor the wrong pattern; normalized EI disagreement discards absolute EI magnitude and headroom. The score is neither value of information, an information-theoretic bound nor a sufficient condition for improved rankings or terminal regret. No scaling, temperature, fitted weights, alternative score or outcome-based threshold search is allowed. Retain all three factors and the raw score, including zeros and numerical degeneracies, for every calibration and screening library.

## Independent calibration and prospective sampling

Generate exactly 256 independent calibration libraries, using only their initial-six Y/S observations to compute scores. No adaptive selections, terminal regrets, complete-episode utilities or winning fractions may be produced for calibration. Freeze threshold t as NumPy's linear median, quantile(scores, 0.5, method='linear'). Seal the calibration evidence and threshold before opening held-out candidate libraries.

Process one fresh, independent held-out prior-library stream in registered ID order. Assign high when T>t and low when T<=t. Retain the first 512 libraries of each stratum; the maximum stream length is 4096. Record every screened ID, its score factors, membership and acceptance/quota decision. Candidates encountered after their stratum quota is filled are screening-only records, not replacement optimizer outcomes. Stop screening as soon as both quotas are filled. If either quota remains unfilled at the cap, stop with no confirmatory efficacy calculation and no replacement stream, threshold adjustment or smaller cohort. This cap is an actual bound, not a target to extend after a shortfall.

All membership uses initial observations only. Hidden theta, unselected Y/S, full-pool maxima, optimization paths and regret never determine acceptance. The two accepted strata are samples from the simulator conditional on the realized calibration threshold. They are intentionally balanced by sampling, not estimates of the original population's high/low prevalence. Inference conditions on the frozen random threshold; it does not include calibration uncertainty or establish robustness to another threshold realization. Preserve the calibration and screening distributions separately. Do not pool the two equal-size strata without population weights to estimate the original prior's average effect. The strata may differ in true pattern mixture, initial incumbent, evaluator headroom and inherent difficulty. Their contrast tests predictive effect modification, not a causal intervention on learning, source information or catch-up.

Once membership and accepted IDs are sealed, run both policies on all 1024 accepted libraries, giving 2048 complete twenty-experiment episodes. Every initial optimum, later ceiling, adverse case and tied trajectory remains in its registered stratum and all analyses. There is no selection of a different horizon, target regime, score bin or winning seed.

## Endpoint and registered two-contrast family

For each accepted library and arm calculate terminal confirmed regret R=max(Ypool)-max(Yobserved after 20). The pool maximum is evaluator-only. Define the paired difference d=Rshared-Rproperty. Negative is favorable to structure. The two primary contrasts are:

1. Interaction J=mean(d_high)-mean(d_low), tested against zero.
2. High-group absolute effect H=mean(d_high), tested against the registered worthwhile threshold -0.05 native units.

Use 20000 whole-library paired bootstrap replicates, resampling independently within each 512-library stratum. Sort accepted IDs within strata. Initialize rng=Generator(PCG64(2026120804)); draw high_indices=rng.integers(0,512,size=(20000,512),dtype=int64), followed by low_indices with the same call shape. One shared high-stratum resample is used for H and J in each replicate; low-stratum resampling is independent. Use linear quantiles 0.0125 and 0.9875 for each contrast. These approximate 97.5% two-sided intervals give an approximate 95% simultaneous two-contrast family by Bonferroni.

The claim that this diagnostic identifies a condition with a larger AND worthwhile structural benefit requires both upper(J)<0 and upper(H)<-0.05. High-group worthwhile gain is excluded if lower(H)>-0.05; otherwise that margin is unresolved. Interaction is favorable if upper(J)<0, reverse if lower(J)>0, and otherwise unresolved. Strict inequalities apply. An interaction alone can reflect low-group harm and does not establish worthwhile high-group benefit. A worthwhile high effect without a supported interaction does not validate the score's discrimination. No result implies superiority to every possible optimizer or a real-data rule.

Report both arms' absolute means in both strata, all complete count-indexed curves, the low-group mean effect descriptively, empirical score distributions, tie/ceiling counts and all adverse outcomes. Low-group directions, earlier curves, mechanism traces and theta-specific evaluator summaries do not add confirmatory gates. Full curves retain the terminal20 primary endpoint; they cannot rescue a failed primary result.

## Fixed precision and scope

Fix 512 independent accepted libraries per stratum rather than choosing N from optimization means. Under a normal planning approximation with z(0.9875)+z(0.8), this offers approximately 80% power to support H<-0.05 when true H=-0.10 if the high-stratum paired SD is at most about 0.367. For J<0 at true J=-0.10, the corresponding equal-stratum SD is about 0.519. E66's variance planning supplies context, not a guarantee of these conditional variances. GP-regret differences are unbounded and potentially skew; bootstrap coverage and power are approximate. No conditional effect is presumed, no actual power is promised, and no variance- or mean-triggered extension is allowed after confirmation. The finite result may remain inconclusive.

## One bounded allocation and compact independently replayable evidence

One allocation only: 8 CPU, 16 GiB, 45 Slurm minutes, hard worker cap 2400 seconds. Raw output must be <=128 MiB and returned archive <=64 MiB. Require HOME free space >=192 MiB and private scratch free >=4 GiB. The HOME floor covers the <=64 MiB result, <=8 MiB input, staging/log allowances and reserve; exact transport rules are root-owned in transport_spec.json. Root supplies reviewed aggregate-RSS, private-scratch, transport and wall-time guards, literal maximum-output proof and source-bound fabricated resource admission before scientific fields are opened. No local native scientific worlds or hidden efficacy pilot is permitted. A resource, calibration, quota or execution failure stops this cycle without replacement or protocol relaxation.

Use a compact replay contract rather than repeated full forecast tapes: immutable public priors and initial IDs; exact generator namespace/stream law, float64 innovations and field digests; calibration and every screened initial observation/score record; accepted-library mapping and sealed membership; ordered selected IDs and all actual Y/S receipts; per-decision observed-state and complete prediction/EI-vector hashes committed before each receipt; complete count curves; terminal evaluator summaries; and manifests binding all artifacts to reviewed sources/configuration. Avoid silently reducing numerical precision. The independent auditor reconstructs each complete accepted field and every posterior, score, eligible argmax, receipt, curve and primary bootstrap from this evidence without scientific reruns or new random draws. If byte-exact replay is platform-limited, a prospectively declared numerical comparison tolerance and same-platform digest checks must be reviewed; it cannot be loosened after outcomes.

Compact storage changes the evidence representation, not the observations, model, policy, endpoint or audit coverage. It is not a promise that field innovations alone prevent an oracle leak: source-bound interfaces, hidden-field invariance fixtures and receipt-order reconstruction must verify that selectors see only allowed observations. The selected spectrum remains unavailable until its counted experiment is committed.

Fresh namespaces are calibration master2026120801, library IDs202612081000..202612081255; held-out master2026120802, IDs202612082000..202612086095 (maximum4096); fabricated resource master9026120803, base902612083000; bootstrap2026120804. The initial geometry seed remains2026120502. Before submission, builder and reviewer must bind the exact field stream construction, serialization and vector-hash rules, output bounds and failure statuses in the machine-readable specification and approval. At most three formal review passes are allowed; no field computation or submission occurs before exact-source approval. No further experiments or follow-on grants are implied.
