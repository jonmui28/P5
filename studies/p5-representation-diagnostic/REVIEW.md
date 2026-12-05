# Independent review: representation and decision-ranking diagnostic

Status: **approved on formal review pass 2 for the single source-bound Locust
diagnostic**. Scientific outcomes and independent saved-result verification are
pending.

The researcher authorized the saved E54 audit and matched representation study.
This covers one bounded Locust fit/evaluation diagnostic after review. It does
not reopen old experiment ledgers or authorize paid BO escalation. Actual
archive/model fits and scientific evaluation run on Locust; local numerical
checks use fabricated fixtures. The E54 audit uses saved predictions and outcomes
only and must inform the final design before source freeze.

## Review requirements

### Saved E54 audit

- Bind the original source, prediction packets, choice commitments and saved
  post-seal outcomes. Map every prediction through its exact eligible row IDs.
- Use the committed EI/ranking vectors; forecast-mixture EI cannot generally
  be reconstructed from its first two Gaussian-approximated moments.
- Verify original selected candidates against the original stable argmax rule.
  Report exact ties and near ties without selecting a different favorable row.
- Evaluate true selected-candidate rank, realized improvement over the common
  initial incumbent, selected-candidate optimism and top-tail ranking alongside
  saved average predictive/calibration metrics. Outcome thresholds are
  evaluator-only scoring objects, never new selector inputs.
- Keep 32 reused starting cases descriptive and dependent. Do not turn their
  spread into independent-library or physical-population confidence intervals.

### Matched representation study

- Compare composition-only, composition plus training-only two-PC spectra,
  and a regularized full-spectrum representation under a common downstream GP
  and fitting/tuning protocol. Interpret this as a comparison of representation
  pipelines, not an isolated causal change in a single physical variable.
- All normalization, centering, feature scales, spectral PCA, bandwidth rules
  and parameter tuning use current training observations only. Full candidate
  spectra are explicitly unpaid oracle inputs for this diagnostic. They must
  not fit an encoder or set hyperparameters. Generator PCA/latents are excluded
  from every feasible model.
- With six initial spectra, centered PCA has at most five nonzero directions.
  Do not describe full-source generator PC3–PC6 as an observed-only encoder.
- Use fixed nested six/ten label sets and lock eligible candidate rows and
  objective direction. If ten rows are reserved from eligibility at both
  horizons, disclose that the six-label arm reserves four unobserved labels
  without using their values. Avoid introducing changed candidate availability
  as an unlabelled extra factor.
- Hold EI and its incumbent definition fixed. Seal candidate scores/choices
  before held-out target access. Gaussian latent versus observation variance
  and numerical variance floors must have explicit definitions.
- Primary decision outcomes must concern high-performing candidate selection,
  such as selected-candidate simple regret and top-tail rankings. RMSE alone
  cannot pass a benefit gate. Register a concrete conditional engineering gate
  before fitting; retain all cases, ties and adverse results.
- Preserve native measured units and dimensionless synthetic units. Any
  within-pool normalizations are evaluator-only, explicitly defined and not
  grounds to pool independent physical effects across domains.
- Clean and leading-signal are the morphology anchors. Nuisance/noisy/weak/
  no-direct-term are stress variants with failed local-roughness similarity
  flags. Even clean is 1.41–1.73 times locally rougher than measured holdout.
- Three synthetic seeds share the same FeCoNi donor archive. The measured pool
  is also reused. No result here establishes independent physical replication.
  Leading versus clean changes target dimensionality and coordinate placement
  together; it is not a pure placement experiment.
- A negative small-label result limits the tested model/representation under
  the registered conditions. It cannot establish absence of useful spectral
  information. A positive result does not authorize an automatic paid BO run.

### Implementation and orchestration

- Check source hashes before decoding arrays. Freeze source/configuration,
  immutable observations, training schedules and review hashes before dispatch.
- Fabricated tests should verify held-out-target invariance of fits/choices,
  held-out-spectrum invariance of training transforms, nested label identity,
  common eligible rows, stable ties, unit-rescaling behavior, EI numerics,
  source mismatch rejection and prediction/choice-before-truth ordering.
- Preserve failures, receipts and partial artifacts; no automatic redraw or
  scientific retry. Require exact returned artifact inventory and final Slurm
  success/resource checks before a completion claim.

Final design/code comments, independent checks and exact-source approval will
be appended after the saved audit and final implementation are available.

## Saved E54 audit review

The audit code and report were inspected. It verifies the completed response,
source archive, saved packets, initial observations, eligible row order, choice
and history commitments, and original stable-argmax decisions before scoring.
It uses sealed EI/cost vectors directly. Average exact-tie ranks and fractional
top-k cutoff membership are explicitly defined. Official selected improvements
and regrets are reproduced against unchanged saved labels. No fits or policy
reruns occur.

The reviewer independently ran `python -m pytest
tmp/p5-representation-diagnostic/test_audit_saved_e54.py -q`: **four fabricated
audit tests passed**. An initial unittest-discovery command found zero tests
because this file uses pytest functions; only the subsequent four-test pytest
execution is counted as verification.

The important new finding is that oracle candidate spectral scores improve
broad ranking while worsening the single selected candidate's outcome. Mean EI
top-decile recall increases from about 0.383 to 0.437, but mean confirmed regret
increases by 0.4261 mT. Therefore even broad top-tail recall cannot serve as the
new positive gate by itself. The registered study must demonstrate selected-one
decision gain. Mean selected prediction errors remain negative in both cases;
an aggregate overoptimism explanation is not established by this audit. EI minus
one realized improvement is descriptive, not a proper calibration statistic.

The new common GP family is a matched representation diagnostic, not an exact
reproduction of historical P5's fitted mixture/function-network controller.
Keeping EI fixed separates acquisition choice from representation-pipeline
changes within this new family; it does not identify one sole cause of the
historical synthetic-to-measured gap.

## Design review

The completed design is acceptable in principle. It reserves the same ten
scheduled rows from eligibility at both training horizons, uses horizon ten as
primary, and requires selected-one decision benefit against both composition
and two-PC comparators. The synthetic mechanism gate combines equal-seed mean
normalized selection-gap benefit of at least 0.01 of target range, positive
mean realized-improvement gain, and consistent favorable directions in at least
two of three clean seeds. Measured transfer is a separate conditional gate;
leading-signal and horizon six cannot rescue a failed primary outcome.

A recommendation for a future paid-BO grant requires both primary gates and is
not execution authorization. These are engineering criteria on dependent
source-conditioned cases, not significance tests or physically calibrated
minimum benefits.

Initial implementation review found mismatches requiring correction before
source-bound approval: the clean aggregate/joint gate was incomplete; top-k
metrics used deterministic cutoff ordering rather than the registered
fractional tie rule; several promised selected-candidate/tie diagnostics were
missing; and finalizer input inventory needed to include the frozen uploaded
schedule JSON as well as the nine remotely reused data files. These findings
were sent to the implementation/coordinator agents before any scientific run.

## Formal review pass 2: approved

The corrected worker now implements the registered clean equal-seed aggregate,
both-comparator selected-gap and realized-gain requirements, seed-direction
check, separate measured transfer and combined recommendation flag. It records
fractional cutoff ties, exact/near argmax ties, selected EI versus realized
improvement, normalized gains, hyperparameter frequencies and transform/scale
degeneracy flags. The finalizer binds all ten configured inputs: nine remotely
reused files plus the uploaded pinned schedule JSON.

The final common predictor uses explicit training-only leave-one-out folds,
refitting every fold's spectral transform and target scaling. Weight zero nests
the composition kernel exactly. EI uses latent GP variance; cross-validation
and calibration use observation variance including the regularization nugget.
Gaussian EI is clipped at numerical zero. The source-bound final configuration
matches the scientific design and the inspected implementation pins.

The reviewer independently ran the entire local suite:
`python -m pytest tmp/p5-representation-diagnostic -q`:
**24 tests passed**. These comprise four saved-audit fixtures, eight dispatch
fixtures, ten predictor/worker fixtures and two independent saved-verifier
fixtures. Meaningful checks include held-out-target invariance of sealed
predictions/choices, candidate-spectrum invariance of training transforms,
per-fold omission, positive target-unit rescaling, analytic EI/ties, nested
common eligibility, global commitment before scoring, a hand-constructed
both-comparator/gain/seed/transfer gate contract, checksum rejection, uncertain
submission protection and result tampering.

The reviewed full-size fabricated rehearsal covers all 1,344 model cases and
reports 60.90 seconds, 148.7 MB peak Windows working set, and 69.7 MB of output
across 901 files. Its implementation pins match the final code. This is a
planning estimate, not a Locust resource guarantee; the remote resource limits
and terminal accounting checks remain mandatory.

Formal pass accounting: **pass 1 requested corrections; pass 2 approves the
corrected exact sources**. Routine coordination, fabricated checks and saved
post-hoc audit calculations are not additional scientific starts. This remains
within the maximum three review passes.

## Independent saved-result audit planned before dispatch

`saved_results_verifier.py` and its fabricated witnesses are source-bound before
the scientific run. After collection it will independently verify global
packet/metadata commitments, exact training/eligible identities, source subset
hashes, allowed hyperparameters and saved CV-score selection, training-transform
origin/distance algebra, PCA basis orthonormality, latent/observation variance
distinction, analytic EI and stable argmax. It recomputes selected-label gap,
improvement, opportunity/confirmed regret and both primary gates from the saved
source observations without fitting a GP or PCA.

Its limit is explicit: it checks saved transform provenance/algebra, not a new
PCA eigendecomposition or recomputed GP/CV fit. Fold-transform hashes are
provenance records, supplemented by the inspected source and omission tests.
It writes a separate certificate outside immutable output and preserves any
discrepancy instead of changing worker results or rerunning science.

Approval authorizes at most one bounded Locust fit/evaluation diagnostic with
the exact sources in `review_approval.json`, verified quota headroom and final
resource/output audits. No old budget is reset; no automatic retry, paid BO,
physical assay, dataset redesign or external publication is approved. All
engineering outcomes, including failed benefit gates, must be reported.
