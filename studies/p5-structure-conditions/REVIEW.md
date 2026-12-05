# Independent review: controlled structure-information conditions

Status: **approved, formal review pass 1 of at most 3**, for the exact sources
and configuration bound by `review_approval.json`. Authorization remains one
scientific Locust block, with no automatic replacement or follow-up.

Independent implementation review is complete subject to the resolved full-block
resource/configuration/source pins. The full fabricated suite passed **33/33**
tests in 2.215 seconds under verified one-thread loaded BLAS libraries, with
unchanged tested hashes throughout; `test_review_result.json` records the
invocation evidence. Eight of those tests exercise the independent verifier.
Coherently rehashed wrong source observations, posterior forecasts and bootstrap
intervals are rejected, beyond merely checking the worker's integrity flags.

The saved verifier reconstructs the full joint observation covariance directly,
rather than importing the implementation's Schur posterior or analytic identity
shortcut. Every saved adaptive forecast is checked with predeclared absolute
`1e-8` and relative `1e-7` tolerances, while redundant-control reconstruction
uses the stricter `1e-9` scale residual requirement. Hashes, scalar source
receipts, selected argmax from stored float64 EI, candidate uniqueness and exact
control paths are checked exactly. Numerical tolerances do not change policy
choices, performance endpoints or primary contrast thresholds.

The two target-free starts are globally fixed across independent libraries, as
now documented. Library-bootstrap inference is conditional on those geometries;
it does not estimate variation over arbitrary initial-design schedules. The
two primary nonproportional contrasts use raw property units, starts averaged
within library, shared PCG64 whole-library resamples and linear percentile
quantiles. The scalar/noiseless/known-prior scope excludes raw-spectrum encoding,
unknown-hyperparameter learning and real-material population inference.

Initial independent source/math checks passed (not formal final approval): the
known property prior is matched between arms, no full-field normalization is
present, and all twenty acquisitions are deferred observations. Three fabricated
reviewer tests independently construct Matérn covariance matrices and compare
full Gaussian block conditioning against the implementation's Schur update in
both regimes at all three rho values. Generic block solves reproduce the
proportional/rho-zero conditional identities, while the nonproportional case
has nonzero conditional cross-covariance. Exact hash tests distinguish a
one-bit numeric change, shape and dtype. No scientific library was generated.

The researcher authorized one bounded controlled-bridge study. This is a new
Locust block, not a restart of old ledgers or a ten-study grant. At most three
formal review passes precede one scientific submission. Actual scientific GP
field draws and optimization episodes run on Locust; local tests/resources use
separate fabricated seeds. No economics or isolated-step performance gate is
part of the study.

## Scientific conditions that must hold

The target is `Y=z+u`. For each independent field library and covariance regime,
the **same realized Y** is used at every rho and by both optimizers. The readout
is `S_rho=rho*z+sqrt(1-rho^2)*v`, with v independent of z/u and sharing z's exact
covariance. Its marginal law is invariant with rho; its finite vector or
histogram is not generally identical. No full-pool empirical centering,
standardization or outcome-selected redraw may change the declared GP law.

The composition-only model uses the true `K_Y=K_z+K_u`. The joint model has the
same Y prior and known hyperparameters, `K_S=K_z`, and `K_YS=rho*K_z`. It must not
gain from a different fitted model, tuning rule or access to latent fields.
Characterization is observed only after selecting a counted material, with
that material's property. Every optimizer runs six initial plus fourteen
adaptive experiments, giving terminal confirmed best-observed regret at twenty
and the complete experiment-count curve. Recommendation quality is separate.

The distinction between raw correlation and useful conditional information is
central. At rho=0, `Cov(Y*,S_X | Y_X)=0`. With noiseless co-located observations
and proportional `K_u=a*K_z`, the same conditional cross-covariance vanishes at
every rho, even when raw Y/S correlation is large. These are algebraic model
identities and implementation controls, not next-action optimizer-performance
gates. A registered analytic redundant-update skip is valid only when checked
against generic Gaussian block conditioning.

Nonproportional kernels can leave nonzero conditional cross-covariance:
`rho*[K_z(*,X) - (K_z(*,X)+K_u(*,X))*(K_z(X,X)+K_u(X,X))^-1*K_z(X,X)]`.
This identifies a possible information mechanism: characterization separates
components with different spatial behavior. It does not guarantee finite-count
EI improvement. Swapping perfectly characterized z and u at rho=1 would be an
information-equivalence control (`u=Y-z`), not another informativeness regime;
the minimal design omits this confounded extra factor.

The agreed prior uses the full 351-row ternary grid of denominator 25, Matérn
5/2 unit-variance components, z length 0.12, and u length 0.12 or 0.45. The latent
diagonal contribution 1e-10 belongs consistently to generation and every prior
block, including cross-covariance. It is not observation noise. Generation and
inference must not add different hidden jitter that creates false value in the
noiseless redundancy controls.

z, v and S are shared across regimes; Y is fixed across rho **within** a regime,
not across regimes with different u covariance. The same underlying normal
draws may couple regimes for variance reduction, but regimes, rhos and starts
within one library remain one statistical cluster. These independent GP-field
libraries are simulation units, not independent experimental-material libraries.

## Primary comparisons and statistics

The two primary contrasts are joint EI minus composition EI terminal confirmed
regret in the nonproportional regime at rho=0.5 and rho=1. Predeclare the effect
scale, whole-library aggregation, simultaneous interval family and resampling
seed before any scientific draw. Preserve all libraries, starts, initial
optima, null/adverse cases and ceilings. Starts are averaged within library;
resampling whole library identities must preserve all cross-regime/rho/policy
dependence. Do not count repeated control trajectories as independent evidence.

Conditional-cross-covariance or variance-reduction calculations at the fixed
initial geometry are analytic model support, not a substitute for twenty-step
optimizer outcomes. A finite-budget EI policy need not improve monotonically
with rho. No result establishes a universal threshold or physical transfer.

## Implementation, provenance and resource requirements

- Keep latent/full fields evaluator-owned. Predictors receive known prior
  blocks, public coordinates and only their actually acquired outputs.
- Commit each candidate, current-state fingerprint and exact float64 forecast
  row hash before querying its property/readout. Run every declared episode
  independently even if identical vector blobs are deduplicated for storage.
- Preserve exact target equality across rho and the correct same-law readout
  construction; never regenerate fields at policy or rho boundaries.
- Verify full legal EI argmax, unique synthesis, actual receipt-dependent
  posterior updates, known-prior Gaussian algebra, and zero-information controls.
- Compact binary full-candidate mean/variance/EI stacks are acceptable if every
  saved row is bound to its earlier commitment. No float32 quantization or
  replacing an acquisition after larger-precision checks is permitted.
- Freeze a saved trajectory/source verifier before dispatch. It may reconstruct
  known-kernel conditioning algebra after completion without fitting any
  hyperparameters or redrawing scientific fields locally.
- Require complete fabricated-block timing, memory and compact-output evidence
  for the resolved library/start count. Prefer independent libraries over extra
  dependent starts in the prospective resource ladder. Recheck explicit home
  quota allowance immediately before job reservation; preserve old evidence.

The actual job retains one CPU, 2048 MiB, 45-minute Slurm and 2400-second worker
limits. Failure consumes the single study start and has no automatic replacement.
Historical artifacts remain unchanged. No physical assay, economic study,
automatic follow-up or one-step performance metric is authorized.

## Final resource and source assessment

The preferred full fabricated cohort passed: 351 candidates, 32 independent
libraries, two globally fixed starts, two covariance regimes, three rho values
and two arms, totaling 768 separately executed complete twenty-experiment
episodes. The recorded rehearsal took 16.61131 seconds, with 93,216,768-byte
peak working set and 53,628,233 output bytes across 2,603 files. All declared
trajectory/count checks passed; 256 content-addressed forecast objects remove
duplicate storage without replacing any episode's execution. Twice measured
runtime (33.223 seconds), memory and output all satisfy the prospective bounds.
No resource fallback is needed or permitted after freeze.

All four current scientific source hashes match configuration, resource record
and the independent test snapshot. The resource script records file hashes at
completion rather than directly instrumenting imported-byte hashes at start;
recorded file modification times, the separate source-continuity snapshot and
the builder's explicit unchanged-source declaration support continuity here.
No claim of exact snapshot/rehearsal clock overlap is required or made.

The explicit prospective 256-MiB home-quota profile allows 160 MiB for output
plus its returned archive, 16 MiB each for source copies, uploaded/extracted
code and logs/metadata, and 48 MiB extra reserve. Source inputs are deliberately
empty; the geometry and scientific fields are generated on Locust from the
frozen program. Actual headroom must still be freshly checked before reserving
the single job. This review does not alter a historical quota threshold or
authorize deletion/movement of old evidence.

The guarded dispatcher binds review pins before preparing code-only input,
reserves one attempt before submission, preserves uncertain/failed starts,
checks result inventory and terminal Slurm/resource receipts, and never loops
to a replacement. Postprocessing helpers are outside the scientific worker;
they may summarize only after the frozen independent trajectory verifier
passes. Save its certificate outside immutable worker output. The verifier
checks sealed innovations and known-covariance linear algebra without local
scientific GP redraws, hyperparameter fitting or new optimizer episodes.

Approval is an implementation/protocol/resource decision. It predicts neither
the direction nor statistical significance of full-budget effects. A genuine
conditional-information null must remain an algebraic identity; the informative
regime may still give null or adverse twenty-experiment EI results. Preserve
and report those outcomes under the registered analysis.
