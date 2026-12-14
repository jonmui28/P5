# Experiment 111: PCA1 versus PCA1+PC2 replay stopped before verified results

- Experiment number: **111**
- Experiment key: `study:p5-pca-component-dimension-replay`
- Status: `stopped`
- [Original report](../studies/p5-pca-component-dimension-replay/FINDINGS.md)
- Original report SHA-256: `70c68d3786f64e386302cfbf393204e294888e31359b6fe02ea5bc299c2a420c`

Experiment 111 was stopped on Locust before it returned a verified result. The submitted worker still recorded both planted XRD coefficients for the synthetic one-score control. The exact implementation review required one coefficient at that boundary and a fabricated invariance check before submission.

The deployment launcher treated the draft review as permission to submit the already staged worker. The staged worker passed both coefficients into the synthetic one-score observation history and receipt hash. The model used only the first coefficient when fitting the one-score arm. The receipt and access boundary still violated the registered control. Slurm recorded cancellation of job 191973. No confirmed-regret or timing comparison was collected or scored.

The next implementation review requires an outcome-free check that changing the unused second coefficient leaves every one-score receipt and acquisition unchanged. The exact corrected worker and its combined resource profile must pass the review before a replacement submission.

[Design](../studies/p5-pca-component-dimension-replay/DESIGN.md) · [Staged review](../studies/p5-pca-component-dimension-replay/FACTORY_STAGED_REVIEW.json) · [Scheduler receipt](../studies/p5-pca-component-dimension-replay/scheduler_receipt.json) · [Closure](../studies/p5-pca-component-dimension-replay/CLOSURE.json)
