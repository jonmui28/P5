# Experiment 67: Can six paired measurements predict structural benefit?

- Experiment number: **67**
- Experiment key: `study:p5-six-pair-diagnostic`
- Status: `science_complete`
- [Original report](../studies/p5-six-pair-diagnostic/FINDINGS.md)
- Original report SHA-256: `600bca375609f6927c36160b1cd2c6d66215fdb9eebec87ec844b7932c021068`


Experiment 67 did not support both registered claims: the high-score structural effect was -0.010925 (simultaneous interval [-0.035007, +0.011705]) and the high-minus-low effect interaction was -0.019864 ([-0.049773, +0.007898]). The predefined 0.05-unit high-group gain was excluded; the interaction remained unresolved. Both optimizers updated continuously through twenty matched property experiments. The result concerns this fixed six-pair diagnostic, calibrated threshold and synthetic model; it does not establish a physical mechanism or a real-dataset selection rule.

Independent audit: [independent_audit.json](../studies/p5-six-pair-diagnostic/independent_audit.json).

The score is `A × W × D`: property-model ambiguity `A=4qY(0)qY(1)`, source-induced weight shift `W=|qYS(0)−qY(0)|`, and total-variation disagreement between the two normalized component-EI vectors `D`. It is a heuristic, not value of information.

The independent 256-library initial-only calibration fixed median threshold **0.040624834857372463**. High means strictly above the threshold; low includes equality. Sampling retained the first 512 libraries per stratum, without using optimization outcomes. Both policies completed twenty distinct property experiments, including one fixed six-point initial design; structure was revealed after selection. No MAP fitting or frozen-learning ablation was used.

| Stratum | Property-only regret | With-structure regret | Paired structural effect |
|---|---:|---:|---:|
| High score | 0.137896 | 0.126971 | -0.010925 |
| Low score | 0.130254 | 0.139192 | 0.008939 |

| Registered contrast | Mean | Simultaneous interval | Classification |
|---|---:|---|---|
| High-group effect; worthwhile threshold −0.05 | -0.010925 | [-0.035007, +0.011705] | excluded |
| High-minus-low effect; threshold 0 | -0.019864 | [-0.049773, +0.007898] | unresolved |

The diagnostic claim requires both a favorable interaction and a worthwhile high-group effect. An interaction alone could reflect low-group harm; a high-group effect alone does not establish score discrimination. The low-group effect is descriptive. Neither contrast establishes superiority to every baseline.

![Full count curves and registered terminal contrasts](../studies/p5-six-pair-diagnostic/e67_results.png)

## Paired and ceiling outcomes

High score: structure better/tied/worse in 33/450/29 paired terminal outcomes.

High score ceiling counts (all retained): initial optimum=56; Property only terminal optimum=377; With structure terminal optimum=384.

Low score: structure better/tied/worse in 20/467/25 paired terminal outcomes.

Low score ceiling counts (all retained): initial optimum=43; Property only terminal optimum=384; With structure terminal optimum=376.

## Interpretation and limits

Inference is conditional on this realized calibration median. The strata may differ in pattern mixture, initial incumbent, headroom and difficulty. This is predictive effect modification, not a causal intervention on catch-up or source information. Equal stratum sizes must not be pooled without population weights to estimate the prior-wide effect. Score, threshold and stratum belong to an external study service and never enter the property-only controller. Membership is itself source-derived information; the unchanged property-only EI is a fixed operational baseline, not a selection-aware Bayes-optimal policy. This comparison does not establish superiority to a baseline that incorporates eligibility information. The source shift can be wrong-way, and normalized EI disagreement discards absolute EI magnitude. No beneficial stratum was assumed.

The approximate paired-library bootstrap intervals condition on the fixed score and threshold; they do not incorporate threshold-calibration uncertainty. All initial optima, adverse and tied cases remain. Earlier curves are descriptive and do not replace the terminal20 endpoint. The two preset covariance patterns and built-in sharing are a synthetic mechanism abstraction, not independently validated experimental spectra or a general real-dataset criterion. Experiment 66's excluded average worthwhile gain remains unchanged.

## Operational chronology

The initial HOME staging mkdir failed on quota before upload or sbatch; the reviewed command chain and saved scheduler reconciliation established zero allocations. The [original quota receipt](../studies/p5-six-pair-diagnostic/original_home_quota_receipt.json) was preserved. A [reviewed delivery-only amendment](../studies/p5-six-pair-diagnostic/DELIVERY_AMENDMENT.md) then used private shared staging with the same frozen input/design and unchanged scientific limits. The [independent operational review](../studies/p5-six-pair-diagnostic/DELIVERY_RECONCILIATION_REVIEW.md) authorized reconciliation before the single successful job, 185661. No scientific replacement or extra allocation occurred.
