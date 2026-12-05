# P5 empirical-morphology synthetic dataset, version 1

## Purpose and authorized scope

The researcher requested on 2026-12-04: “can you tell the agents to make a synthetic dataset that better mirrors experimental data?” This work constructs and validates one bounded dataset bundle. It does not authorize another BO comparison, reopen the exhausted Experiments 46–55 grant, estimate laboratory cost, acquire new external data, or perform physical assays. Archive-driven numerical fitting, generation and validation run in one reviewed Locust dataset-build job; local tests use fabricated arrays only. Preserve every prior frozen experiment artifact.

The output is **source-conditioned semisynthetic data**, not a calibrated physical diffraction simulator or independent material libraries. It replaces the earlier generator's exact two-dimensional spectral manifold with empirically grounded higher-dimensional spectra. The target relationship, additional noise and hidden process remain explicit synthetic assumptions, because these archives do not identify a causal structure–property map or replicate-derived noise.

## Source and split

Use only `FeCoNi_coercivity_921.npz`, SHA-256 `868eb94a5e7a55be736e30076217c8b0d06a455068a95c2233860d9a8131cf16`, from the existing audited P5 supporting data. It has 921 normalized ternary compositions and 89 XRD channels. Preserve all composition rows, their original zero-based source IDs, their order, the source spectral axis and element names. Do not decode or use the archived property vector, even to set a target range, select features, tune a difficulty level, or decide success.

A fixed seed `20261204` shuffles source row IDs once: the first `floor(2N/3)` rows form the spectral calibration set, and the remainder form a morphology holdout. Pin the exact row lists before spectral fitting. Only calibration spectra may determine templates, PCA, scales or donor selection. All composition coordinates are permitted geometry inputs, as they are known before a BO query. The NPZ loader may decode the complete `x1` array, but holdout spectral values must never enter fitting or generation; they are consumed only by the post-generation morphology evaluator. A perturbation-invariance check must establish that changing holdout spectra cannot change generated arrays. These rows are not policy holdouts, independent libraries, untouched P4 data, or evidence of physical generalization.

## Clean spectral construction

1. Row-sum normalize calibration XRD spectra. Retain all channels and all available spectral dimensions; do not truncate generated spectra to two components.
2. At each of the 921 composition coordinates, find eight nearest calibration compositions using Euclidean distance in the normalized ternary coordinates. Randomly choose two distinct donors with distance-decaying probabilities. The kernel bandwidth is the median calibration-only eighth-neighbor distance with a numerical floor of `1e-6`. Exact self-donation is allowed for a calibration-coordinate candidate and must be disclosed.
3. Form `0.9 * donor_1 + 0.1 * donor_2`, then apply a small continuous shift drawn uniformly between -0.2 and +0.2 mean spectral-axis bins, with nonnegative interpolation and row normalization. Record donor IDs, weights and shift. This creates new spectra rather than merely assigning synthetic properties to unchanged measured rows.
4. Retain both the unshifted mixed template and shifted clean spectrum in evaluator truth so that rank and complexity can be checked before shifts or added observation noise. Template interpolation and shifting are empirical perturbations, not a crystallographic forward model.

Independent calibration-template contamination of weight `eta` provides a separately controlled nuisance contribution to measured spectra. This nuisance template uses its own named RNG stream and is independent of the target's latent structural component. It changes the spectrum, not the clean latent target.

## Synthetic target and independent random streams

Fit full PCA on calibration normalized spectra only. Use fixed component indices `[2, 3, 4, 5]` (PC3–PC6), with calibration centering and score standard deviations, to compute standardized coordinates `z` for the **clean generated** spectra. These directions are a registered way to make potentially useful signal extend beyond the two highest-variance directions; they are not claimed experimentally causal, property-optimal or universally hard for two-PC models.

Define a structural component `s_raw = sin(z[0]) + 0.5*tanh(z[1]*z[2]) + 0.5*tanh(z[3])`. Independently generate smooth random-Fourier composition component `c_raw` and hidden-process component `h_raw` from different named random streams. Each has 64 cosine features: frequencies are standard-normal draws divided by a length scale, phases are uniform on `[0, 2*pi]`, and weights are standard-normal draws multiplied by `sqrt(2/64)`. Use length scale `0.25` for composition and `0.10` for the hidden field, in normalized composition coordinates. Standardize `s_raw`, `c_raw` and `h_raw` once on the complete clean generated library. These are generator-only truth operations, not a transform an acquisition policy may fit using unseen candidates. Do not restandardize targets by condition.

The latent target is `y_true = c + alpha*s + 0.5*h` in dimensionless synthetic units. Coefficients are declared relative amplitudes, not explained-variance fractions. The hidden process is an independently drawn smooth composition field: it is independent in RNG construction, but finite-pool correlations between components need not vanish and must be reported. It does not directly enter the spectral generator, although common composition dependence means that this is not a claim of physical unobservability or conditional causal independence. Archive target labels and native coercivity units are never used.

The additional `leading_signal` control defines a separate structural target using the same nonlinear formula evaluated on `[PC1, PC2, PC1, PC2]`, and standardizes it once on the same clean synthetic library. This makes that explicit structural term representable by the two leading generator components. It is a target-map control that changes effective dimensionality and component placement together, not an isolated intervention on placement. Use identical clean spectra, composition/hidden components and amplitude to the clean condition; no separate synthetic row, seed or source selection is permitted.

Use named independent streams for split, local donors, shifts, nuisance donors, composition process, hidden process, spectral noise and property noise. Reuse each stream across matched conditions. Save all seed assignments. All factor controls must be exact: coupling changes `y` only; nuisance changes `X` only; measurement noise changes observations only. Target noise has a fixed scale relative to the clean-anchor target standard deviation, not the current condition's standard deviation.

## Fixed first-build conditions

| Condition | Structural amplitude alpha | Nuisance eta | Assumed spectral noise | Assumed property-noise fraction |
|---|---:|---:|---:|---:|
| leading_signal | 1.00 (leading target map) | 0.00 | 0 | 0 |
| clean | 1.00 | 0.00 | 0 | 0 |
| nuisance | 1.00 | 0.25 | 0 | 0 |
| noisy | 1.00 | 0.25 | 0.02 | 0.05 |
| weak | 0.25 | 0.25 | 0.02 | 0.05 |
| no_direct_spectral_term | 0.00 | 0.25 | 0.02 | 0.05 |

Spectral-noise magnitude is an assumed relative heteroscedastic intensity perturbation, not estimated measurement error or calibrated photon counts. For pre-noise normalized intensity `shape[i,j]` and `P=89` channels, perturb it by `spectral_noise * sqrt(shape[i,j]/P) * epsilon[i,j]`, where the shared `epsilon` consists of independent standard-normal draws. Clip negative results to zero and row-sum normalize; report the fraction clipped. Property observation noise is `target_noise * std(clean-anchor y_true) * epsilon_y`, using shared standard-normal draws independent of the spectral draws. Export observation arrays separately from clean latent truth. In particular, `noisy`, `weak` and `no_direct_spectral_term` have exactly identical spectra and property-noise draws; their target structural amplitude is the only difference. `no_direct_spectral_term` means the registered explicit structural term is absent, not a statistical null or guarantee of independence between spectra and target given composition in a finite source-conditioned pool.

## Output and provenance

Produce one versioned bundle with three fixed library seeds `[61001, 61002, 61003]` and six conditions per seed. Its public `candidates.npz` contains `composition`, `spectral_axis`, `row_ids`, `calibration_row_ids` and `holdout_row_ids`. Each `seed-<seed>/<condition>/assay_store.npz` contains evaluator-owned `xrd_observed` and `y_observed` arrays in row alignment with the public candidates. The `evaluator_only` directory stores the calibration basis and clean spectra, `y_true`, component targets, donors and perturbations. An artifact manifest records dimensionless units, deterministic build specification, source and source-code hashes, and all output hashes; a separate machine-readable morphology/validation report records the diagnostics. Reuse one common composition/axis and common clean truth rather than silently treating six settings as independent physical libraries. All three simulated seeds remain conditional on one measured source library and cannot supply physical-population intervals.

Provide a query-time data-access interface that discloses composition/axis globally and returns only requested spectra/property observations. Full calibration arrays, held-out source spectra, donor IDs, source PCA and synthetic truth belong to the generator/evaluator, not a BO policy. A future policy encoder must fit only queried observations; it cannot reuse the generator's full-source PCA.

## Validation and realism qualification

Structural correctness is mandatory: verify source checksum before decoding arrays; forbid archive target access; validate disjoint complete row split; verify template donors all belong to calibration; finite nonnegative spectra and positive row sums; unique ordered composition identities; deterministic fixed-seed rebuild; higher-than-two rank and nonzero residual spectral energy in the **unshifted** clean mixed templates; and exact cross-condition invariants above. Failure stops the build and is preserved; no automatic scientific rerun or replacement is authorized.

Report descriptive spectral metrics for calibration, held-out measured rows, unshifted/shifted clean synthetic spectra and each condition: self-fit two-PC retained energy and retained energy under the calibration PCA; full singular-energy curve and effective rank; spectral channel roughness; pairwise spectral-distance quantiles; nearest-composition spectral dissimilarity; donor-use counts and unique generated-row rates. Exact metric definitions are pinned in the implementation/specification. The clean-anchor engineering checks are absolute **self-fit** two-PC retained-energy difference from holdout at most `0.10`, effective-rank ratio to holdout in `[0.5, 2.0]`, and ratio of median nearest-composition-neighbor spectral L2 distance to holdout in `[0.5, 2.0]`. These declared tolerances are engineering diagnostics, not inferential tests or physical-validation guarantees. Compare calibration against holdout as a reference mismatch. Show all deviations, without selecting a seed, modifying parameters, discarding rows, or choosing a dataset based on BO performance. Calibration versus holdout differences provide context, not independent statistical replicates.

These checks qualify empirical morphology only. No claim is made that the synthetic property distribution, spectral–property dependence, hidden-process amplitude, noise level, saturation, phase boundaries or actual assay costs match the measured system. The first bundle intentionally exposes those assumptions for later falsifiable comparisons. No acquisition method is run during construction, and no win/loss is an acceptance criterion.
