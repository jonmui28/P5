# Experiment 108 design

## Question and finite measured task

Does acquired diffraction improve the final search for ionic conductivity in the GPSS bank at 20, 40, or 60 paid property observations? Use one horizon-agnostic causal replay per arm and start. Record the first 20, 40 and 60 observations from that trajectory. Six initial property observations count at every checkpoint. All arms use the same acquisition rule through the full 60-observation path. There is no restart, early stop, or retuning at a checkpoint.

Retain all 352 qualified A-Lab GPSS synthesis-lot IDs in canonical published index order, 0 through 351. The fixed objective is to maximize log10 of the publisher-corrected room-temperature ionic conductivity in S/cm. All 352 targets passed positive finite eligibility, and every lot has a scan on the common 8,282-channel native XRD axis. Freeze the exact source receipt, verifier, canonical archives, public feature order and source file hashes before worker access. Do not filter by target values, maturity, phase purity, descriptor coverage, or later headroom. The candidate optimum is the best eligible **measured recipe in this bank**. [GPSS release](https://zenodo.org/records/19396297) · [Source qualification](GPSS_SOURCE_VERIFICATION.json) · [Canonical binding](GPSS_INPUT_RECEIPT.json)

The public inputs are the source-pinned 21 normalized nominal elemental fractions and the recorded synthesis temperature, scaled as `(T−200)/300` in the public matrix. No XRD-derived phase or structural descriptor, assay value, impedance trace, note, batch, or realized synthesis state enters pre-query inputs. XRD and conductivity come from separate aliquots of the same synthesis lot. This is one historically sampled bank, with no new physical measurements.

## Shared synthesis baseline and causal source models

Let `c` be the elemental fraction vector and `t` the scaled temperature. Form the public squared distance

```text
d(i,j)^2 = [ ||c_i−c_j||₂ / median_positive(||c_i−c_j||₂) ]²
           + [ |t_i−t_j| / median_positive(|t_i−t_j|) ]².
```

Each median uses the positive upper-triangle distances of its own component before combining them. Let `ell` be the median positive combined distance. Use Gaussian broad and short banks with lengths `a ell` and `a ell/4` respectively. Add the registered `1e−8 I` and divide each by `1+1e−8` to retain unit marginal variance. The short bank is `H_a` and the broad bank is `L_a`.

At each adaptive query use **only already paid targets** to choose the shared target geometry scale `a` by MAP over the ordered grid `[1, 0.5, 2]` with probabilities `[0.5, 0.25, 0.25]`. Center paid log conductivity by its mean and scale by the larger of population standard deviation and `1e−8`. Use exact Gaussian log likelihood for this standardized paid target conditional on public geometry plus the fixed log prior. In exact ties use the listed order. The same paid-target-only selector applies to synthesis and XRD policies. It may select different scales on histories that acquired different properties. For a fixed paid target history and public coordinates, the XRD arm cannot change that scale by looking at spectra.

Use `K_T=(L_a+H_a)/2+0.10I`, `K_S=H_a+0.10I`, and `K_{TS}=ρH_a/√2`. The predeclared diagonal terms describe unresolved site variation in standardized units. Keep them in predictive variance for unqueried sites. Fit `ρ` only in XRD branches, using exact conditional Gaussian likelihood on paid pairs and zero-first order `[0,−0.2,+0.2,−0.4,+0.4,−0.6,+0.6,−0.8,+0.8,−0.96,+0.96]`. The synthesis baseline conditions on the same target bank with exact zero source loading. Both arms use expected improvement against their own best observed property, with lowest unused canonical ID at an exact acquisition tie. The candidate pool maximum is reserved for the terminal evaluator. This shared target-only MAP scale is a safeguard against attributing a deliberately weak synthesis model to XRD.

## Fixed XRD options

Normalize only paid raw native-axis scans to unit total counts and use one centered PCA score. No peak windows, phase labels, learned classifier or external fit has been validated prospectively for this bank. Unit-area PCA keeps the complete native axis without choosing a measured spectral region by outcome. The unchanged low-rank dimension and GP prior make the two source options comparable. 

1. **Frozen PCA.** Fit on each arm's own first six received spectra. Freeze its origin, basis, score center and scale through observation 60.
2. **Expanding PCA.** Fit using only that arm's own acquired spectra at paid counts 6, 12, 24 and 48. Reproject the entire currently paid raw history under each new transform before the next query. Freeze each transform between these counts. This doubling schedule is independent of the reporting checkpoints. Choose no further refit in response to performance.

Use a deterministic centered SVD, population score standard deviation, and positive orientation at the largest absolute basis entry with lowest-channel ties. For numerically tied leading singular values within `64 eps` relative to the leading value, normalize the nonzero projection of the lowest qualifying channel basis vector into the leading subspace, using a squared projection threshold of `64 eps`. A flat normalized profile and a score scale at most `1e−12` are handled by exact zero source loading without dropping the paid target. An expanding branch can become active at a later fixed refit. The same conventions apply independently to each intact and donor branch. No descriptor sees an unbought scan or a target while fitting. The policies may use the already paid target only through the registered GP step.

Preflight must show both spectra options and the baseline work causally and within measured resource bounds on fabricated full-shape replay and the pinned public registry. If an option cannot be made prospective, retire it before a new exact design seal and review. No post-outcome substitution, fitted-window search, or new optimization arm.

## Matched starts and local donor controls

Use 24 distinct uniform anchors drawn without replacement from the 352 canonical IDs. For each anchor add five sites by greedy global maximin in the shared public distance, breaking ties by lowest canonical ID. All 11 arms begin with the same six ordered sites for that case. Starts depend on public recipe coordinates only. Freeze the exact table and report temperature mix and public coverage. The use of six initial sites does not cover every temperature stratum by construction.

Construct four distinct fixed bijective donor maps on the whole registered bank. The sole 200°C recipe is swapped with the lowest-ID nearest-composition recipe at 250°C, the nearest observed temperature, in all four maps. This two-cycle incurs two 50°C offsets and attains the minimum possible total temperature gap of 100°C for a bijective no-self donor control. All other donor links stay at exactly the same temperature. Within each remaining temperature stratum, recursively split on the largest elemental-fraction span, choosing the lowest column at a tie. Sort by that coordinate then canonical site ID and bisect at the median until each leaf has at most eight and at least two sites. Draw seeded derangements inside each leaf and verify complete permutation, no fixed points, local membership and four distinct resulting maps. Report the exception and public composition donor distances. These controls are temperature-primary and local in composition. They do not assume the entire spectral-target association disappears under local swapping.

On each query the evaluator first commits the physical receiver ID. It reveals the receiver's own property. The intact arm then receives its own raw scan, and a matched branch receives exactly its registered donor's raw scan. The donor's property stays hidden. No other spectra enter the policy. Share the four maps across starts, checkpoints and representations. The four maps are fixed controls and not independent replicates.

Use the reserved masters `2026121310801` for starts, `2026121310802` for paired summaries, `2026121310803` for independent audit sampling, and `2026121310804` for maps. Fabricated verification uses `9026121310803` and never uses the production namespace. Freeze generator library, exact named substreams, and full public start and donor arrays in the sealed implementation before outcomes.

## Endpoints, signs and practical scope

For each matched case, arm and checkpoint `k∈{20,40,60}`, compute confirmed simple regret `R_p(k) = max_pool y − max_paid(1:k) y`. The unit is a **log10 S/cm difference**, sometimes called a decade. A regret of 0.10 means the best eligible bank conductivity is a factor of about 1.26 above the best observed result. The following contrasts use equal paid budgets:

```text
D_m(k) = R_synthesis(k) − R_intact,m(k)
B_m(k) = mean_j R_mapped,m,j(k) − R_intact,m(k)
A_p(k) = R_p(20) − R_p(k), for k = 40 or 60
```

Positive `D` favors intact XRD over synthesis. Positive `B` favors correct physical pairing over that representation's four local donor controls. Report both frozen and expanding results against those controls, with each arm mean, each map and optimum hits by checkpoint. Report `D(40)−D(20)`, `D(60)−D(20)`, `B` analogues, the 60-minus-40 differences and absolute progress `A_p(k)`. Compute each contrast within the same matched case before averaging. Report expanding-minus-frozen `D` and `B` at each checkpoint and their changes from 20. Check every case has nested prefixes and nonincreasing terminal regret along its one path.

Draw one common set of 20,000 paired resamples of the 24 complete matched start cases. Retain all 11 arms, four map outcomes and three checkpoints within each case. Report pointwise linear 2.5% and 97.5% percentile intervals, along with leave-one-start and leave-one-map means or ranges. These are stability checks for the fixed archived bank and its start design. The 24 starts do not constitute 24 independent materials experiments. Do not average maps as additional start observations.

The registered practical direct margin is 0.10 log10 S/cm for each checkpoint and representation. Support requires the lower interval for `D` strictly above 0.10 and the lower interval for `B` strictly above zero. An upper bound strictly below its corresponding limit excludes joint practical support. Other bounds leave it unresolved. Also report sensitivity to direct margins 0.05 and 0.20, about 1.12- and 1.58-fold conductivity respectively, with the matched pairing sign criterion unchanged. These are registered replay thresholds and no claim of process-specific significance.

## Distinguishing headroom, catch-up and source learning

At each checkpoint report synthesis-only mean regret and its optimum-hit count. For a given start, nonnegative XRD regret implies `D_m(k) ≤ R_synthesis(k)`. If mean synthesis-only regret is at or below a practical margin, the bank and baseline leave insufficient mean opportunity to exceed that margin. Keep those cases and report the headroom cap separately from interval evidence. Large remaining headroom permits improvement and does not establish a source benefit.

A shrinking positive direct advantage can arise if synthesis-only improves faster. The paired identity is `D_m(k)−D_m(20) = A_intact,m(k)−A_synthesis(k)`. Describe catch-up only when the early direct gain has a strictly positive lower bound, its later change has a strictly negative upper bound, and the synthesis-only absolute improvement has a strictly positive lower bound. Then examine `B` separately. An informative pairing can remain detectable even when the direct baseline opportunity vanishes.

Describe delayed improvement in paired source usefulness only when the later-minus-20 lower bounds of both `D` and `B` are positive and the intact arm's absolute improvement lower bound is positive. Remaining headroom with weak `B` is evidence about this fitted representation under the local controls. It leaves physical conditional dependence and alternative fits open. Improving expanding-minus-frozen pairing can support a later-learning advantage of the registered update rule. Both methods refit the loading as labels accrue, and their trajectories can diverge, so this does not isolate a general learning-curve mechanism. The measured result does not manipulate intrinsic synthesis dimensionality as E107 did.

## Accounting and independent proof

Run 24 matched cases times 11 arms for 264 fixed causal paths. There are 15,840 simulated paid property observations across paths and 14,256 adaptive decisions. Each of the 792 checkpoint observations is a prefix evaluation, not a separate run. Register an exact fabricated full-shape resource proof, bounded compact tapes, and a separate independent audit before the authorized Locust submission. Audit source hashes, paid feature and MAP inputs, donor temperature/leaf membership, true prefix donor release, PCA refit counts, exact zero-loading equivalence, both selected and counterfactual fit values on fabricated cases, dense Gaussian prediction agreement, within-path checkpoint accounting, preregistered contrasts and final-file literal bounds.
