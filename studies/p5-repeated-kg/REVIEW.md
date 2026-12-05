# Independent review: full-budget repeated-KG study

Status: **approved on formal review pass 2 for one exact-source Locust study
block**. Actual trajectories and outcomes remain pending.

The researcher authorized implementing and running the proposed full-budget
study. This review covers one bounded Locust study block, not a reset of prior
experiment ledgers or a new ten-experiment grant. Maximum three formal review
passes; one CPU, 2048 MB, 45-minute Slurm limit and 2400-second worker limit.
Failed scientific submission stops without automatic replacement. Real archive
fits and policy episodes run on Locust; local numerical fixtures are fabricated.

## Required scientific scope

`docs/p5-evaluation-policy.md` governs this study. Primary optimizer evidence is
terminal **confirmed best-observed simple regret at matched total measurement
cost**, with cumulative-cost trajectories. An isolated additional measurement,
frozen-posterior diagnostic, RMSE or historical failed gate is neither the
performance endpoint nor a prerequisite for this full-horizon evaluation.

The proposed five arms are composition EI, intact/shuffled paired EI and
intact/shuffled repeated cost-aware KG. The paired EI and KG arms must share the
same conditional joint model, initial-only encoder, empirical fitting rules,
legal observations and real-receipt update equations. Distinct adaptive
histories are expected; this is a whole-policy comparison, not a causal test
of one predictive variance term. The model is a conditional empirical
approximation, not exact or unrestricted function-network KG.

At prices 0.01 and 0.25 and total budget 20.5, all initial, adaptive and terminal
confirmation assays must be charged. The initial property rows are matched.
Composition EI does not pay for spectra it never observes. Candidate XRD is
never granted freely. A property-only restriction to previously scanned rows
must be explicit as an algorithmic restriction, not physical necessity.

KG must recompute actions after every paid receipt throughout the episode.
It must not revert to the old one-information-action-plus-EI-remainder policy.
Any numerically motivated action exclusions, candidate restrictions, deterministic
tie rules or end-of-budget rules are registered before outcomes. No one-step
benefit threshold may stop an otherwise executable full episode.

## Candidate sets, controls and endpoints

- Fix target-free candidate pools and initial schedules before fitting; use
  exactly the same pool and objective direction across arms. Preserve every
  case, including initial optima and adverse outcomes.
- Define terminal regret against the optimum of the registered feasible pool.
  A full-archive optimum outside that pool can only be separate context.
- Use a fixed target-free **within-pool** spectral derangement for shuffled
  controls so the pool's raw spectral multiset is exactly preserved. Record
  candidate-to-source row IDs. Share this map across paired EI/KG and prices.
- Reserve and charge an affordable legal final confirmation if a terminal
  recommendation is unmeasured; include any required spectrum. Unconfirmed
  recommendation quality remains a separate evaluator outcome and never counts
  as confirmed performance.
- Cost curves are receipt-indexed, best-so-far step functions. No future assay
  may improve an earlier cost checkpoint. Unspent residual budget and reasons
  for termination must be visible.
- All seven datasets share the source geometry and reuse one measured FeCoNi
  archive. Synthetic seeds/settings and repeated starts are dependent physical
  evidence. No independent physical-population confidence intervals or calibrated
  laboratory-cost claims are justified. The two prices are sensitivity settings.

## Numerical and runtime requirements

Before the single scientific dispatch, review fabricated complete episodes,
including the cheap-XRD case with enough optional scans to stress repeated
updates and action-count/runtime bounds. One KG-call timing is insufficient.
Existing near-deterministic update guards must be exercised under full histories;
do not relax them after scientific outcomes.

Fabricated checks must establish query-time truth isolation, actual-receipt
posterior dependence, repeated KG recomputation, legal affordable actions,
exact initial/adaptive/confirmation accounting, fixed encoder provenance,
stable ties, honest mixture/Monte Carlo approximations and observed best-so-far
updates. Resource planning must cover the complete frozen configuration and
output volume, with verified remote quota headroom before job reservation.

An independent saved trajectory/receipt verifier will be frozen before dispatch
and run after collection. It will verify source/pool/shuffle identities, receipt
costs and affordability, state/decision commitments, known-parent restrictions,
terminal confirmation, confirmed best/regret and cost-indexed curves without
refitting the GP locally. A positive result recommends further validation;
negative results concern the registered policies/model/budget, not KG or spectra
universally. No automatic next study follows either outcome.

## Formal review record

Initial review (pass 1) requested exact integer cost accounting, explicit
affordability/closing semantics, frozen initial information, a within-pool
shuffle and full-history numerical/resource checks. Those corrections and
clarifications are present in the completed submission. Formal pass 2 approves
the corrected final sources; the maximum of three passes is respected.

The resolved cohort is **49 candidates, two starts, seven datasets, two prices
and five arms: 140 complete episodes**. The candidate pool, starts and shuffle
are defined using compositions and fixed random seeds only. No fallback to a
different scientific cohort remains after freeze. The primary reference is the
registered finite-pool optimum; the full 921-row ceiling is separate context.

Code inspection confirms that every adaptive receipt updates the appropriate
posterior, and every following KG step recomputes the complete legal action
ranking under that updated state. There is no EI remainder. Initial spectra
and their encoder are paid/observed-only, raw source bytes are preserved, and
the selected action is flushed to a commitment file before observation. The
closing action is the largest posterior mean among affordable legal unassayed
rows, is fully charged and followed by an assertion that no further permitted
property action is affordable. Unmeasured final recommendations remain separate
from paid best-observed performance.

### Prospective source-covariance residual

Both structured policies receive the same fixed **1e-8** variance on initially
unobserved standardized source-score covariance diagonals. This is a small
prior/model regularization change, not an assertion of physical measurement
noise or numerically identical inference. Known initial rows stay exact.
Ordinary conditioning consumes the residual; it is never replenished after
updates. The channel-variance guard is unchanged.

The registered change was selected before any actual-data fitting from a
fabricated maximum-history stress test. The zero-residual path already passed
all 43 new scans and 14 new properties but reached minimum pre-scan variance
5.29e-12, near the 1e-12 guard. The fixed residual raised that minimum to
1.45e-8. Both records are preserved. Tests compare hypothetical future means
with actual scan/property/paired conditioning after prior updates and verify
parent-state immutability. This is an implementation check, not a one-step
optimizer-performance gate.

### Independent fabricated verification

The reviewer independently ran the entire current test folder with one-thread
BLAS, matching the worker setting: **23 tests passed** in about 29 seconds.
These comprise six controller, five worker, eight dispatch and four independent
trajectory-verifier tests. They cover complete paid episodes, actual-receipt
dependence of the next KG ranking, omission of hidden labels, decision-before-
observation commitments, integer ticks, exact source/permutation receipts,
repeated KG, no EI remainder, maximum source-update histories, immutable
counterfactual updates, hash/uncertain-submission guards and final accounting.

The independent auditor also passed a complete 70-episode small fabricated
cohort witness. This checks its full artifact inventory, legal-score tables,
receipt/state chains, terminal regret and cost curves, matched initialization,
price-invariant composition paths and primary/ablation summaries. An initial
auditor-test edit placed two assertions in the wrong test class; that test-only
issue was corrected before the final passing suite. Scientific code was not
changed by the reviewer or because of this fixture issue.

### Full-block resource evidence

The final twelve scientific source hashes match both `config.json` and the
actual-loaded pins in `resource_fixture_result.json`. The full preferred
fabricated block completed all 140 episodes in **187.50 seconds**, with
**123,486,208 bytes** peak Windows working set and **29,557,583 bytes** output
across 565 files. It exercised up to all 49 spectra and 44 repeated KG decisions
in an episode. Twice that runtime remains below the predeclared 1800-second
planning bound; memory/output bounds also pass. These are planning
measurements, not a guarantee of actual Locust timing.

The copied one-job orchestration verifies existing remote input hashes before
job reservation, uploads code/configuration only, preserves uncertain/failed
submissions and requires exact returned inventories, 140 completed episodes,
terminal Slurm success and resource checks. Fresh quota headroom remains
required immediately before dispatch. No actual archive-derived GP/PCA fit or
optimization episode was run locally during review.

## Frozen post-run verification

`trajectory_verifier.py` is frozen before scientific dispatch. It independently
reads unchanged source observations after complete histories are sealed and
checks the target-free pool/schedule/shuffle, initial paid costs, unique legal
output receipts, raw/normalized/frozen-encoder algebra, full saved action sets,
EI/KG argmax rules, reserve/closing behavior, state-hash chains, confirmed best-
so-far, final pool regret, cost curves and registered contrasts. It verifies
that paired EI/KG begin with identical models for a given pairing, and that
composition trajectories do not depend on an unused spectral price.

Its certificate includes evaluator-only pool minima/maxima/ranges and numerical
KG tie/zero-score/first-audit-agreement counts for descriptive reporting. None
is an isolated-next-action performance endpoint. It performs no GP/PCA refits
or independent KG integration; saved state commitments, update equations and
frozen source are supported by the fabricated receipt-dependence tests.

Approval is bound to `review_approval.json` and covers **one** study job only.
Actual failure stops without automatic replacement. No old ledger reset,
physical assay, independent-population claim, outcome-driven numerical change,
unpaid candidate spectra or automatic follow-on study is authorized.
