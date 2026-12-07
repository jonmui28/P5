# Experiment 57: Independent post-run interpretation

<!-- research-factory:report-numbering -->
**Report coverage:** Experiment 57. Labels 56–63 were assigned retrospectively on 6 December 2026; this is not a new execution.
[Open the numbered experiment report](../../experiments/0057-p5-representation-diagnostic.md).
<!-- /research-factory:report-numbering -->

Status: **completed and verified; both preregistered primary benefit gates
failed**. No further scientific run or paid-BO escalation is authorized.

This review uses saved metrics, prediction receipts and audit certificates only.
It introduces no refits, data generation, threshold changes, retrospective
case selection or edits to frozen scientific sources.

## Execution and independent verification

Locust job **181920** completed 0:0 in 34 seconds. The worker reports 28.26
seconds and 139,412 KiB peak resident memory. All **915** final source, input,
output and resource checks passed.

The source-bound independent saved-results verifier passed **448 sealed packets
and 1,344 model cases**. It checked packet/metadata commitments, nested training
and common eligible identities, source observation provenance, allowed tuning
choices, saved transform algebra, analytic EI/stable argmax, selected-label
outcomes and independently derived primary gates. It performed **zero GP and
zero PCA refits**. The reviewer confirmed that the certificate's verifier hash
matches both the frozen and current verifier, that its global-seal hash matches
the saved seal, and that all final-audit flags are true.

The verifier's limit remains explicit: saved provenance/algebra are checked;
GP/CV fits and PCA eigenvectors are not re-estimated. Fold-transform hashes are
provenance records, supported by the reviewed implementation and omission tests.

## Primary ten-label outcomes

Negative selection-gap deltas and positive realized-improvement gains favor the
full-spectrum model. Gap percentages below are **percentage points of the
dataset's target range**, not relative percentage changes in regret. Native
synthetic and measured units are not pooled.

| Primary comparison | Selection-gap delta | Realized-improvement gain |
|---|---:|---:|
| Clean synthetic, full minus composition, equal seed weight | +1.321% of range | -0.000187 synthetic units |
| Clean synthetic, full minus two PCs, equal seed weight | +1.785% of range | -0.082526 synthetic units |
| Measured FeCoNi, full minus composition | +1.014% of range | +0.035853 mT |
| Measured FeCoNi, full minus two PCs | -0.194% of range | -0.081803 mT |

The clean synthetic mechanism gate fails: aggregate selection gaps worsen
against both comparators, and none of the three seeds has favorable directions
against both comparators for both required outcomes. The nearly zero native
improvement difference against composition is not a useful rescue of the failed
gap criterion. Different per-seed range normalizations can change the sign of a
near-zero aggregate gain; the registered native-gain rule remains unchanged.

The measured transfer gate also fails. Compared with composition, full spectra
improve realized improvement slightly but choose worse candidates on the
unclipped gap measure. Compared with two PCs, the small gap reduction is below
the registered one-percentage-point engineering margin and realized improvement
is worse. These different signs are possible because improvement clips outcomes
below the incumbent at zero while the gap continues to distinguish them. The
study deliberately required both metrics to avoid calling a merely less-bad
below-incumbent choice a useful BO improvement.

The secondary six-label results do not replace the registered primary horizon.
On the leading-signal control at ten labels, full spectra are worse than two
PCs on both gap and realized improvement in all three seeds. This supports a
limited conclusion that retaining every channel is not an automatic rescue in
this small-label kernel pipeline. The control changes target dimensionality
and coordinate placement together and does not isolate either mechanism alone.

## What the predictive diagnostics add

On measured FeCoNi at ten labels, mean held-out RMSE is **1.7717 mT** for full
spectra, **1.7776 mT** for two PCs and **1.9457 mT** for composition. Thus better
average prediction again coexists with failed chosen-one benefit gates, as in
the saved E54 audit. Broad predictive or top-decile improvements cannot replace
the registered decision outcomes.

The full-spectrum model chooses nonzero spectral weight in **31 of 32** measured
starts, so its measured failure is not explained by uniformly rejecting the
spectra during tuning. Its nominal 90% observation intervals average **83.86%**
coverage over held-out measured candidates. This is descriptive evidence of
imperfect uncertainty calibration; it does not establish that calibration error
caused the selection failures. The added GP nugget is regularization, not a
measured physical noise estimate.

## Qualified conclusion

This job does not establish a simple two-PC truncation explanation for the
earlier synthetic-to-measured gap. An observed-only full-channel representation
under the new common GP and fixed EI rule did not deliver the required decision
benefit, even with free actual candidate spectra. The tested representation,
kernel geometry, regularization, limited label count and synthetic target
assumptions remain possible limitations. Full-spectrum distances can still be
dominated by high-variance directions; this negative result does not rule out
target-aware or otherwise richer representations.

The common GP is not the historical P5 mixture/function-network controller, and
unpaid oracle spectra do not constitute an operational matched-cost policy.
Three synthetic seeds and all reused measured starts depend on the same FeCoNi
source; there are no independent physical libraries, physical-population
confidence intervals or new assays. Actual laboratory costs and label noise
remain unknown.

Both registered gates and the combined recommendation flag are false. Preserve
the negative and discordant outcomes. **No automatic paid BO, additional
diagnostic, dataset redesign or scientific rerun follows this result.**

## Saved evidence

- `result/output/summary.json`, `records.json` and `diagnostics.json`.
- `saved_result_audit.json` and `final_audit.json`.
- Frozen `DESIGN.md`, `REVIEW.md` and pass-2 `review_approval.json`.
