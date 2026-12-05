# Independent review: experimental-style synthetic dataset

Status: **approved for the single source-bound Locust dataset build; actual
archive-derived morphology results are pending**.

The researcher requested a synthetic dataset that better mirrors experimental
data on 2026-12-04. This review covers dataset construction and descriptive
validation only. The completed P5 Experiments 46–55 remain unchanged and their
ten-start grant remains exhausted. No BO efficacy comparison, physical assay,
or external publication is covered by this review.

## Scientific acceptance criteria

1. **Remove the exact two-dimensional shortcut.** The zero-added-measurement-
   noise data must retain more than two varying spectral dimensions. Rank
   greater than two alone is insufficient: the report must compare spectral
   energy profiles/effective dimension against held-out source spectra.
2. **Preserve experimental geometry and shape.** Composition rows, column order,
   spectral axis, nonnegative intensities and positive row sums are explicit.
   Compare spectral concentration/roughness and composition-neighbor spectral
   distances as descriptive realism diagnostics. Report failures rather than
   redrawing a favorable library.
3. **Keep measured facts and assumptions separate.** Empirical spectral
   variation is not an estimate of instrument noise. Added spectral/target
   noise and structure–target coupling are registered sensitivity settings;
   unreplicated archives cannot calibrate them as physical noise or causal
   dependence.
4. **Do not use measured target labels to construct the dataset.** Calibration
   reads only registered composition, spectrum and spectral-axis arrays.
   Source hashes, row identities and exact calibration/validation splits are
   recorded. The synthetic property has its own registered mechanism and
   arbitrary synthetic units; it must not inherit an archive's physical units.
5. **Separate shared signal, nuisance and observations.** Target-relevant
   structure is not required to occupy the leading two spectral PCs. Nuisance,
   target coupling and added measurement-noise controls can be varied
   independently. Matched variants reuse base randomness so that contrasts are
   interpretable.
6. **Keep evaluator truth out of policy inputs.** Latent variables, unobserved
   spectra, noiseless target and full measured targets must not appear in a
   policy-facing object. Query-time access must explicitly select observed
   rows; evaluator-only storage is labelled and separated.
7. **State dependence honestly.** A source-conditioned or semisynthetic family
   is not an independent experimental material library. Calibration and
   held-out spectra from one physical archive remain dependent; a row split
   supports a conditional descriptive check, not new physical validation.
8. **Do not select realism by BO performance.** No acquisition result or
   favorable regret threshold enters calibration, build acceptance or seed
   selection. Include adverse and null-coupling variants without dropping
   them. Numerical validity may be a hard gate; descriptive realism metrics
   should remain visible even when they disagree.

## Implementation acceptance criteria

- Validate input SHA before opening numeric arrays; use an explicit input-key
  allowlist and `allow_pickle=False`.
- Freeze generator configuration, library seeds and split seeds before the
  Locust build. Record source-code/configuration hashes and output hashes.
- Fail on invalid dimensions, duplicate compositions, nonfinite arrays,
  negative intensities, invalid row identities, degenerate target/geometry,
  and unregistered parameter values.
- Meaningful fabricated-fixture tests cover reproducibility, control
  isolation, measured-target nonaccess, provenance mismatch, held-out split
  isolation and evaluator/observation separation.
- Actual archive-derived generation/calibration/validation runs on Locust;
  local scientific checks use fabricated fixtures only.
- Preserve failed builds and diagnostic discrepancies. No automatic redraw,
  outcome-driven tuning, or restart of historical experiment manifests.

## Review record

The existing simulator was inspected in the prior project analysis: three
fractions summing to one generate spectra by a fixed linear mixture, while the
same fractions directly generate much of the property. Thus centered spectra
have rank at most two and the two-PC encoder can preserve all spectral
variation. This is a favorable structural assumption, not proof that spectra
cannot help on measured materials.

Existing measured-data context: E54's oracle candidate scores improved mean
RMSE but worsened one-step choices under a frozen two-PC representation/model.
Consequently, dataset realism should not be judged solely by prediction RMSE,
PCA variance, or whether a particular acquisition method wins.

Final design/code review, commands, test outcomes and any qualifications will
be appended below before scientific build authorization.

### Initial design and orchestration review

The proposed calibration-only local donor-mixture construction is acceptable
for a **source-conditioned semisynthetic benchmark**. It retains empirical
spectral shapes and candidate geometry while creating perturbed spectra. The
PC3–PC6 structural target is a registered stress scenario, not an estimated
experimental structure–property law. The leading-PC target control changes
both the number and placement of target coordinates and must not be described
as isolating coordinate placement alone.

The `no_direct_spectral_term` condition removes the explicit spectral target
coefficient. Composition can still associate spectra with the target; this is
not an independence null. The hidden target field is an independently drawn
smooth composition field, not an inferred physical process or calibrated
measurement noise. Unknown original variation in donor spectra remains present
even in zero-*added*-noise settings.

Requested revisions before source freeze included full singular-energy curves,
calibration-basis projection diagnostics, pairwise-distance quantiles, donor
reuse, component correlations, clipping fractions, mandatory finite-data/control
checks, and saved diagnostics before a structural failure. These do not select
data by acquisition performance.

The dispatch review required exact-source approval of both orchestration files,
rejection of duplicate/invalid result envelopes, and a distinct final accounting
audit before marking a collected worker result complete. The revised finalizer
checks terminal Slurm success, resource limits, source/configuration/artifact
bindings, exact output inventory, and absence from the active user queue.

Independent local checks performed using fabricated data only:

- A 48-row/13-channel gamma-spectrum fixture passed exact holdout-spectrum
  perturbation invariance for calibration and every generated base array;
  unshifted rank greater than two; exact clean/nuisance/noisy target-truth
  invariance; shared noisy/weak/no-direct spectra and target-noise draws;
  matching clean/leading spectra; and finite nonnegative normalized rows.
- `python -m unittest discover -s tmp/p5-realistic-synthetic -p
  test_dispatch.py -v` passed all seven dispatch fixtures. These cover repeat
  or uncertain submissions, quota failure without reservation, wrong-job result
  rejection before extraction, preserving existing state, terminal-accounting
  requirements, and artifact tampering.

No measured-array PCA, synthetic generation from actual archives, BO replay,
or scientific job dispatch was performed by the reviewer locally.

### Final pre-build signoff

The final generator, worker, registered configuration, design and orchestration
were inspected together. The fixed configuration contains seeds 61001–61003;
six matched conditions; 64 random-Fourier features with composition/hidden
length scales 0.25/0.10; the explicit heteroscedastic spectral perturbation;
and target-noise scaling fixed to the clean-anchor target. The configuration's
scientific-code hashes match the inspected files.

All requested revisions listed above are present. The final full fabricated
suite was independently run with
`python -m unittest discover -s tmp/p5-realistic-synthetic -p 'test_*.py' -v`:
**15 tests passed** (eight generator/worker and seven dispatch checks).
The additional structural-failure fixture verifies saved failure diagnostics
and preservation of partial files. These checks use no measured numerical
calibration or generated scientific dataset.

The builder's same-dimension fabricated resource fixture covers 921 candidates,
89 channels, three seeds and six conditions. It reports about 3.95 seconds,
86.2 MB peak working set on Windows and 30.6 MB of output. This is a planning
bound, not a guarantee of Locust performance; the independently reviewed remote
time/memory limits and terminal resource audit remain mandatory.

**Approved scope:** freeze the exact files bound in `review_approval.json`,
then submit at most one dataset-construction job after verified quota headroom.
This approval does not authorize BO trajectories, selection of favorable seeds,
retuning after morphology inspection, automatic scientific retries, or physical
validation claims. The morphology engineering flags are descriptive and may
fail without invalidating otherwise structurally valid retained data. Report
such failures explicitly.

The dataset will better preserve measured spectral geometry and dimensional
complexity if those descriptive diagnostics support it. The target dependence,
noise levels, hidden-field mechanism and absence of instrument saturation are
still synthetic assumptions. No pre-build review can establish that these
assumptions match the actual coercivity mechanism or explain all prior
synthetic-to-measured performance differences.
