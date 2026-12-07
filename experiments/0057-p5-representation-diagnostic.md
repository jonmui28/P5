# Experiment 57: Representation and candidate selection

- Experiment number: **57**
- Experiment key: `study:p5-representation-diagnostic`
- Status: `diagnostic_gates_not_passed`

Numbering provenance: retrospective report label assigned 6 December 2026 after Experiment 55. No new run was performed.

Original publication record: `studies/p5-representation-diagnostic/FINDINGS.md`.

Original record SHA-256: `a343a95a4c2fe320d1bab3b33cae3f1b92c9020232799b427cd3e2bb36986720`.

This record is a build/diagnostic/preflight or a scientific study as stated below; a number does not imply a completed optimizer-efficacy experiment.




Locust job 181920 completed. All 915 final source, input, output and resource checks passed.

The registered synthetic mechanism and measured transfer gates both failed. Retaining all channels did not consistently improve the single candidate selected by the tested small-sample GP. This does not support a compression-only rescue or escalation to a paid BO campaign under this protocol. It does not establish that spectra lack useful information.

## Saved E54 audit

The saved audit reproduced all 160 original selected outcomes without refitting. Oracle spectral scores improved EI top-decile recall from 0.383 to 0.437, while mean selected improvement fell from 0.745 to 0.319 mT. Selected mean errors remained negative in aggregate; broad overoptimism was not established. This motivated selected-one outcomes as the new primary endpoint.

## Registered primary gates

- Clean/nonleading synthetic mechanism gate: **False**.
- Reused measured FeCoNi transfer gate: **False**.
- Both gates support considering a further design: **False**.
- Automatic BO escalation: **False**.

At ten training labels, the full-spectrum model must beat both composition and two-PC models by at least 0.01 of target range in eligible selection gap, and improve mean realized improvement. The synthetic gate additionally requires favorable directions in at least two of three source-dependent clean seeds. These are descriptive engineering flags, not significance tests.

## Ten-label primary comparisons

Negative gap deltas and positive realized-improvement gains favor the full-spectrum model. The gap is measured against the best eligible candidate without clipping at the incumbent. Improvements are clipped at zero relative to the observed incumbent.

| Dataset | Comparator | Selection-gap delta (% target range) | Realized-improvement gain (native units) |
|---|---|---:|---:|
| measured-feco-coercivity | composition | +1.014% | +0.035853 |
| measured-feco-coercivity | pca2 | -0.194% | -0.081803 |
| synthetic-61001-clean | composition | +2.232% | +0.056756 |
| synthetic-61001-clean | pca2 | +8.685% | -0.288624 |
| synthetic-61001-leading_signal | composition | -6.717% | +0.252319 |
| synthetic-61001-leading_signal | pca2 | +10.120% | -0.176026 |
| synthetic-61002-clean | composition | +1.437% | -0.093557 |
| synthetic-61002-clean | pca2 | -2.239% | -0.006332 |
| synthetic-61002-leading_signal | composition | -1.812% | +0.011939 |
| synthetic-61002-leading_signal | pca2 | +3.169% | -0.095597 |
| synthetic-61003-clean | composition | +0.293% | +0.036241 |
| synthetic-61003-clean | pca2 | -1.092% | +0.047378 |
| synthetic-61003-leading_signal | composition | +12.700% | -0.037213 |
| synthetic-61003-leading_signal | pca2 | +14.211% | -0.202511 |

Native units are dimensionless synthetic units for generated datasets and mT for measured coercivity. Raw differences across those units are not pooled.

Clean equal-seed aggregate contrasts:

```json
{
  "full_spectrum-minus-composition": {
    "mean_normalized_selection_gap_delta": 0.013208711840344606,
    "mean_native_realized_improvement_gain": -0.00018655412593284368,
    "mean_normalized_realized_improvement_gain": 0.00033651837666674793
  },
  "full_spectrum-minus-pca2": {
    "mean_normalized_selection_gap_delta": 0.01784883213803862,
    "mean_native_realized_improvement_gain": -0.08252574854213097,
    "mean_normalized_realized_improvement_gain": -0.013021544149811092
  }
}
```

## Six-label secondary comparisons

| Dataset | Comparator | Selection-gap delta (% target range) | Realized-improvement gain (native units) |
|---|---|---:|---:|
| measured-feco-coercivity | composition | +2.663% | +0.231959 |
| measured-feco-coercivity | pca2 | -0.048% | +0.053603 |
| synthetic-61001-clean | composition | -2.550% | +0.078469 |
| synthetic-61001-clean | pca2 | +1.890% | -0.090158 |
| synthetic-61001-leading_signal | composition | +5.428% | +0.151063 |
| synthetic-61001-leading_signal | pca2 | +12.506% | -0.080837 |
| synthetic-61002-clean | composition | +2.666% | -0.127031 |
| synthetic-61002-clean | pca2 | -0.468% | +0.030906 |
| synthetic-61002-leading_signal | composition | -5.829% | +0.345855 |
| synthetic-61002-leading_signal | pca2 | +3.070% | -0.091592 |
| synthetic-61003-clean | composition | -1.089% | +0.075166 |
| synthetic-61003-clean | pca2 | +0.734% | -0.013866 |
| synthetic-61003-leading_signal | composition | +6.079% | +0.025110 |
| synthetic-61003-leading_signal | pca2 | +11.187% | -0.223075 |

## Prediction versus chosen-one outcomes

The full-spectrum model has lower average RMSE than two PCs in 3/3 clean synthetic seeds at ten labels. On the measured archive, RMSE is 1.7717 mT with full spectra, 1.7776 mT with two PCs, and 1.9457 mT with composition alone. These prediction gains did not satisfy the selected-one benefit gates.

The measured endpoints are mixed: full spectra slightly improve realized improvement against composition while worsening average eligible selection gap; against two PCs the small gap gain accompanies lower realized improvement. This is mathematically consistent because improvement is clipped at each case's incumbent while selection gap is not. A failed combined gate is not a claim of worse performance on every metric.

## What this study establishes

All three predictors use a new common dimension-generic GP family. Its two-PC arm shares a representation type with historical P5, but does not reproduce the earlier mixture/function-network model. All transforms and hyperparameter choices use training data only, including within leave-one-out tuning folds. All selections are globally sealed before held-out scoring.

All eligible candidate spectra are unpaid oracle information. This isolates representation under the tested model; it is not an operational missing-spectrum policy or matched-cost BO result. No full BO episode, new physical assay or independent material library was produced. The three synthetic seeds and all starts depend on the same reused FeCoNi source. Synthetic property maps remain assumptions, and measured label noise/costs are unknown.

A negative result does not prove that spectra contain no useful information: sample size, kernel/regularization and target assumptions remain possible limitations. A positive synthetic result alone does not establish measured-data utility.

## Artifacts

- `e54-saved-audit/E54_RANKING_AUDIT.md`: original-model audit.
- `DESIGN.md` and `review_approval.json`: frozen protocol and source review.
- `result/output/diagnostics.json`: registered gates and integrity checks.
- `result/output/summary.json`: all predictive, ranking and chosen-one summaries.
- `result/output/records.json`: all 1,344 model-case results.
- `result/output/global_predictions_seal_before_truth.json`: sealed case packets.
- `final_audit.json`: exact source/input/output and terminal resource checks.
