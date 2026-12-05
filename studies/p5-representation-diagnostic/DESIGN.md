# P5 representation and decision diagnostic

## Scope and evidence leading to this design

The researcher requested on 2026-12-04 that the agents perform the recommended saved E54 ranking audit followed by a matched representation study. This is one new bounded diagnostic task: a saved-data audit with no refits, followed by one reviewed Locust fitting/evaluation job. It does not reopen the completed E46–55 grant, authorize Experiment 56, create a ten-experiment budget, perform physical measurements, or authorize an acquisition sweep or automatic BO escalation. Preserve old frozen artifacts and the completed semisynthetic dataset exactly.

The saved-only audit in `e54-saved-audit/audit.json` verifies the original response, global seals, initial model and prediction packets, source archive hash and case/selector identities. It reads the same pinned existing archive labels for post-commit evaluator scoring only. All 160 official selected outcomes reproduce; no predictive model is refitted and no new target is generated.

The audit changes the immediate research emphasis. Oracle candidate spectral scores improved the old mixed model's EI top-decile recall from 0.3828 to 0.4372 and EI–property Spearman correlation from 0.1775 to 0.2416, yet reduced mean selected improvement from 0.7448 to 0.3187 mT and worsened regret by 0.4261 mT. The average true rank of the chosen row worsened from 103.34 to 109.09. Selected posterior-mean errors remained negative on average, so these results do not establish a blanket overoptimism explanation. Better global prediction or top-decile ranking is insufficient to establish better chosen-one decisions.

The focused question is: **at six and ten observed pairs, does retaining more than two spectral dimensions improve the one candidate selected by a common EI rule, and does any gain appear on the reused measured archive as well as the semisynthetic anchors?** The common new model family isolates a practical representation comparison. It is not the historical frozen mixture network, a universal information bound, or an isolated causal explanation of E54.

## Registered datasets

Use the completed `p5-realistic-synthetic` bundle, with all three fixed seeds `[61001, 61002, 61003]`, and only its `clean` and `leading_signal` conditions. These six datasets share one source archive and are not independent physical libraries. The clean target explicitly uses generator PCs3–6; the leading-signal control uses PCs1–2 and changes effective target dimensionality and component placement together. Neither target relationship is calibrated to coercivity. These are the morphology-qualified anchors, although their local spectral roughness is still 41–73% greater than the measured holdout under broad predeclared tolerances. Do not include the rougher nuisance/noisy/weak/no-direct stress variants in this first diagnostic.

Measured transfer uses the unchanged FeCoNi archive SHA-256 `868eb94a5e7a55be736e30076217c8b0d06a455068a95c2233860d9a8131cf16`, original `y` coercivity labels in mT, exact row matching and per-row XRD-sum normalization. This is one previously studied physical archive, not untouched or independent validation. Original label noise and laboratory measurement costs remain unknown. Check all source/output hashes before decoding scientific arrays. Do not use generator PCA, synthetic latent variables or noiseless truth as model-training inputs.

The candidate composition geometry is identical across these datasets. All 921 original ordered rows remain. The three seeds and two target conditions are crossed matched cases, not six independent material studies.

## Fixed nested training schedules and common eligible set

Reuse the 32 target-independent E52/E54 six-row geometry schedules pinned by `e52_geometry_and_pairing_plan.json`, SHA-256 `32058d7922c1feef843d1e71df6ffad8b9f81e97a46fe120cedf067af41a667f`. Extend each ordered six-row initial set to ten rows by repeatedly selecting the unselected composition with greatest minimum Euclidean distance to the already selected compositions; break exact ties by lowest original row ID. Use normalized ternary composition coordinates. No target or spectrum enters this extension. Freeze the resulting row lists before any model fits.

Both horizons exclude the **same union of ten scheduled training rows** from eligible candidates. Thus every matched model/horizon has the same 911 candidate rows in ascending original row order. At horizon six, the four reserved later training labels and spectra are not training inputs and are also not eligible choices. At horizon ten, all ten pairs are training inputs. The incumbent is the best actually available training label at that horizon. This design controls candidate membership while changing training information; it is not a sequential BO episode.

Use the same schedule on every dataset, condition and model. Retain all starts, ties, zero-opportunity cases and adverse results. Starting sets overlap and remain dependent. Do not construct confidence intervals or population claims by treating the 32 starts as independent physical replicates.

## Common predictive family and representations

All three models use a constant training-target mean and the same dimension-generic additive Gaussian process family:

`K = Matern_5/2(composition; ell_x) + w * RBF(spectral_representation; ell_s)`.

The marginal prior variance is `1+w`, without normalization by that quantity. A covariance-diagonal nugget regularizes the fit; it is not an estimate of physical measurement noise. The representations are:

1. `composition`: spectrum weight fixed to zero.
2. `pca2`: row-sum normalize training spectra, subtract their training mean, fit two PCs on training spectra only, then project training and oracle candidate spectra through that fixed training basis.
3. `full_spectrum`: use all row-normalized channels after subtracting the training spectral mean; no dimensional truncation or channel whitening.

For either spectral representation, divide coordinates by the median positive pairwise training distance in that representation. A predeclared numerical-degeneracy fallback is recorded. Never compute a scale, PCA or target transform from candidate observations or full source/generator calibration data. Full-spectrum distances may still be dominated by high-variance directions; failure of this particular regularized model is not evidence that all richer spectral representations are useless.

Target transformation uses the training mean and population standard deviation, with a relative floor `1e-8 * max(abs(training_y))`. If both are zero, use a recorded all-zero scale fallback of one. These operations are repeated separately inside each cross-validation fold. There is no fixed 0.05 native-unit scale floor.

The fixed hyperparameter grid is composition length `[0.15, 0.35]`; spectral RBF length multiplier `[0.5, 1, 2]`; spectral weight `[0, 0.25, 1]`; nugget variance `[0.01, 0.1]` in standardized-target covariance units. Deduplicate spectral-length choices at weight zero. Composition has four settings; each spectral model has 28 settings and can reject spectral information by selecting weight zero.

Select the setting with the lowest mean exact leave-one-out Gaussian predictive negative log density on training observations. For every omitted observation, refit spectral centering/PCA/distance scaling and target centering/scaling using only the remaining training observations. The omitted spectrum is used only as an observed test feature for that fold. Include the fitted nugget in the observation predictive variance for the fold density score. Break exact hyperparameter-score ties by fixed grid order. Then refit the chosen model on all six or ten observed pairs. Do not optimize hyperparameters or model selection against evaluation labels, selected-candidate outcomes, source target range or later results.

## Oracle candidate information and commitment order

Actual candidate spectra are supplied to spectral models as **unpaid oracle features** to isolate representation/learnability. This is an infeasible information grant for comparison with an operational missing-spectrum policy. It does not establish cost effectiveness or the value of forecasting/acquiring those spectra. Composition-only prediction does not use them.

For every one of the `7 datasets * 32 starts * 2 horizons * 3 models = 1344` model cases, save training identities, fitted-transform records, chosen hyperparameters, fold scores, aligned eligible IDs, candidate posterior means, latent variances and EI vectors. Use the analytic Gaussian EI against that horizon's observed incumbent. Preserve the same criterion across models; no UCB or posterior-mean policy sweep is included. Candidate cost is constant within this diagnostic, so EI determines the ordering. Exact candidate ties go to the lowest original row ID; report numerical near-ties separately without replacing the selected row.

Globally seal all prediction vectors and selected candidate IDs before opening held-out labels for scoring. Training observations are the only labels available to fitting and hyperparameter selection. Store evaluator labels/truth separately from policy-facing predictor inputs. Post-seal scoring may use all target labels and the full target range, but these quantities must not flow back into fitting or selection.

## Primary outcomes and predeclared decision gates

Horizon **ten** is primary. Horizon six and the leading-signal control are secondary diagnostics and must not replace the primary horizon after outcomes are seen.

The primary chosen-one quality measure is the **unclipped eligible selection gap**: `max(y_eligible) - y_selected`. Also require actual one-step utility: realized improvement `max(y_selected - incumbent, 0)`. Report opportunity regret `max(max(y_eligible)-incumbent, 0) - realized_improvement` and confirmed best-observed regret as context. The unclipped selection gap exposes differences between choices below the incumbent, while requiring realized-improvement gain prevents describing a merely less-bad failure as a useful BO improvement.

Compute matched deltas for `full_spectrum minus composition` and `full_spectrum minus pca2`. Normalize selection-gap differences by each dataset's full target range **only during evaluator scoring**. The declared engineering benefit margin is 0.01 of that range. It is not a calibrated laboratory minimum benefit, a significance threshold, or a synthetic margin transferred to native mT as if physically justified.

The clean nonleading **synthetic mechanism gate** requires, for both comparator models at horizon ten:

- The average normalized eligible selection-gap delta, giving equal weight to each of the three seed means, is at most `-0.01`.
- Mean realized-improvement gain is strictly positive; report native synthetic units and normalized gains.
- At least two of the three source-conditioned seeds individually have negative mean selection-gap delta and positive mean realized-improvement gain.

The separate measured FeCoNi **conditional transfer gate** requires, against both comparators at horizon ten, mean normalized selection-gap delta at most `-0.01` and strictly positive mean realized-improvement gain. Report its native mT differences as well. This is a conditional engineering signal on one reused archive, not physical-population efficacy.

A recommendation to seek a future paid-BO validation grant requires both the clean nonleading synthetic mechanism gate and measured transfer gate. Passing either does not authorize another start. Report synthetic-only, transfer-only, both-negative and discordant outcomes explicitly. The leading-signal condition remains a secondary representation sanity check; it cannot rescue a failed primary gate. Report every horizon, comparator, seed and adverse result. No automatic dataset redesign, seed replacement, horizon selection or BO escalation follows this job.

Secondary diagnostics include fractional-tie top-decile recall for EI and posterior means; tie-aware rank correlations against properties and realized improvements; selected-candidate posterior-mean error, predictive uncertainty and EI versus realized improvement; held-out RMSE and Gaussian predictive calibration; hyperparameter-selection and zero-spectral-weight frequencies; transform degeneracy and target-scale-floor counts; and near-argmax ties. None substitutes for the chosen-one decision gates. Aggregate moment or ranking improvements can coexist with worse selected outcomes, as the saved E54 audit demonstrates.

## Execution and interpretation limits

Scientific calibration, fitting and evaluation run in one reviewed Locust job with one CPU, 2048 MB memory, 45-minute Slurm limit and 2400-second worker limit. Before dispatch, freeze source/configuration hashes, the saved E54 audit artifacts, exact schedules, input artifact hashes and independent review. Local tests use fabricated arrays only. Preserve runtime failures and diagnostic mismatches; no automatic scientific retry is authorized.

No new physical measurements, independent material libraries or BO trajectories are produced. New synthetic success would support a representation mechanism under explicit target assumptions. Measured success would justify further validation on independent measured libraries and calibrated modality costs; it would not establish a deployable acquisition policy. Failure could reflect data information, sample size, regularization, target dimensionality or this model family's inductive assumptions, and cannot prove that spectra are universally unhelpful.
