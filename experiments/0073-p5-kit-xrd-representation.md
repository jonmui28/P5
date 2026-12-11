# Experiment 73: Does a peak-based XRD representation improve optimization on the KIT oxide library?

- Experiment number: **73**
- Experiment key: `study:p5-kit-xrd-representation`
- Status: `science_complete`
- [Original report](../studies/p5-kit-xrd-representation/FINDINGS.md)
- Original report SHA-256: `70d835f157a49c0ffe04068fab71d968844760c3ab21a21a741b874810b432d0`

Experiment 73 replayed five policies across 32 matched starts on 106 KIT oxide samples. At 20 measurements, peak XRD changed mean regret by 0.0000 eV versus composition EI, -0.0319 eV versus raw XRD, and 0.0000 eV versus locally shuffled peak XRD. The three registered criteria did not jointly pass.

The objective was to maximize the recorded central direct optical bandgap. Each policy measured the same six initial samples within each start, then selected fourteen more. The candidate pool had 106 measured samples joined on physical sample ID. Only the public composition and previously acquired observations were available at each decision. The raw and peak pipelines shared the same one-component structure model and the same composition-local shuffle map.

[Prespecified design](../studies/p5-kit-xrd-representation/DESIGN.md) · [Independent audit](../studies/p5-kit-xrd-representation/independent_audit.json) · [Post-run review](../studies/p5-kit-xrd-representation/POST_RUN_REVIEW.md) · [Source checks](../studies/p5-kit-xrd-representation/source_only_QA.json)

![Full regret curves and matched final regret differences](../studies/p5-kit-xrd-representation/e73_results.png)

## Registered comparisons

| Peak XRD intact minus | Mean (eV) | Required | Criterion | Better / tied / worse starts | Different adaptive paths | Different adaptive sample sets |
|---|---:|---:|---|---:|---:|---:|
| Composition EI | 0.0000 | < -0.05 eV | Missed | 0 / 32 / 0 | 32/32 | 29/32 |
| Raw XRD intact | -0.0319 | < 0.00 eV | Passed | 2 / 30 / 0 | 32/32 | 32/32 |
| Peak XRD shuffled | 0.0000 | < 0.00 eV | Missed | 0 / 32 / 0 | 32/32 | 32/32 |

Negative differences favor peak XRD. The raw intact-minus-shuffle difference was +0.0319 eV. The peak pairing difference minus the raw pairing difference was -0.0319 eV. This diagnostic compares how the two preprocessing pipelines responded to reassigning scans among nearby compositions.

## Policy endpoints

| Policy | Mean final regret (eV) | Recorded optimum reached | Adaptive choices with nonzero XRD loading |
|---|---:|---:|---:|
| Composition EI | 0.0000 | 32/32 | 0/448 |
| Raw XRD intact | 0.0319 | 30/32 | 422/448 |
| Peak XRD intact | 0.0000 | 32/32 | 421/448 |
| Raw XRD shuffled | 0.0000 | 32/32 | 427/448 |
| Peak XRD shuffled | 0.0000 | 32/32 | 424/448 |

The common initial six samples contained a recorded optimum in 2/32 starts. Regret uses the largest recorded gap in the joined pool. The starts overlap within one materials library, so these are descriptive comparisons. The results apply to the fixed peak descriptor followed by one PCA component, the raw one-component pipeline, and the specified property model and budget.

## Final regret by matched start

| Start | Composition EI | Raw intact | Peak intact | Raw shuffled | Peak shuffled |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 2 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 3 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 4 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 5 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 6 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 7 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 8 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 9 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 10 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 11 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 12 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 13 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 14 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 15 | 0.0000 | 0.5100 | 0.0000 | 0.0000 | 0.0000 |
| 16 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 17 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 18 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 19 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 20 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 21 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 22 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 23 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 24 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 25 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 26 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 27 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 28 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 29 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 30 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 31 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 32 | 0.0000 | 0.5100 | 0.0000 | 0.0000 | 0.0000 |

Regrets are in eV. The experiment evidence package includes full acquisition traces.

Velasco et al. published the KIT library, including the central measured direct gap and its reported uncertainty in Table S2. [Paper](https://doi.org/10.1002/adma.202102301) · [Supporting information](https://tuprints.ulb.tu-darmstadt.de/server/api/core/bitstreams/e05f7c28-b610-4b82-bfc1-006c1d4eb3aa/content) · [Composition and XRD release](https://github.com/aimat-lab/ML4HEOs/tree/047f3414e77cbdad2c0264e54f1395b699f7eb31/data)
