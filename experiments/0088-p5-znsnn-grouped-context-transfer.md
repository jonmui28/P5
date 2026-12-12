# Experiment 88: Does wafer-specific XRD coupling help larger measured Zn–Sn–N searches?

- Experiment number: **88**
- Experiment key: `study:p5-znsnn-grouped-context-transfer`
- Status: `science_complete`
- [Original report](../studies/p5-znsnn-grouped-context-transfer/FINDINGS.md)
- Original report SHA-256: `419676833ded7c82687b9fe82d2807a501ea49b56316d94dd6bef435407dc1c2`

Experiment 88 completed 264 measured replays on 4 disjoint Zn–Sn–N tasks. Composition regret left room above 0.05 eV in 4 of 4 pools. Contextual fitting cleared all three registered margins in 1 of 4 pools, with 0 retaining all three under every single-start omission. The equal-pool mean contextual gains were +0.01133 eV over composition, +0.02872 eV over matched shuffles and -0.02083 eV over intact pooling.

![Composition opportunity and contextual final-regret gains](../studies/p5-znsnn-grouped-context-transfer/e88_results.png)

The dashed line marks 0.05 eV of composition-only regret. Positive differences in the right panel favor contextual XRD. The registered useful result requires more than 0.05 eV over composition and positive gains over both the contextual shuffles and pooled intact XRD.

| Pool | Sites | Composition regret (eV) | Composition optimum hits | Context gain over composition (eV) | Context gain over shuffles (eV) | Context gain over pooling (eV) | All margins | Stable to single-start omission |
|---|---:|---:|---:|---:|---:|---:|---|---|
| A | 264 | 0.32883 | 1/6 | -0.00767 | +0.00988 | -0.00350 | No | No |
| B | 264 | 0.37933 | 0/6 | +0.05283 | +0.09658 | +0.01933 | Yes | No |
| C | 220 | 0.36583 | 0/6 | -0.01450 | +0.00000 | -0.02883 | No | No |
| D | 220 | 0.34800 | 0/6 | +0.01467 | +0.00842 | -0.07033 | No | No |

| Policy | A | B | C | D |
|---|---:|---:|---:|---:|
| Composition EI | 0.32883 | 0.37933 | 0.36583 | 0.34800 |
| Pooled intact XRD | 0.33300 | 0.34583 | 0.35150 | 0.26300 |
| Contextual intact XRD | 0.33650 | 0.32650 | 0.38033 | 0.33333 |
| Pooled shuffle 1 | 0.34567 | 0.61733 | 0.30533 | 0.34317 |
| Pooled shuffle 2 | 0.30450 | 0.33417 | 0.37717 | 0.36217 |
| Pooled shuffle 3 | 0.28333 | 0.26550 | 0.33917 | 0.33050 |
| Pooled shuffle 4 | 0.34917 | 0.43917 | 0.34800 | 0.31433 |
| Contextual shuffle 1 | 0.38767 | 0.34750 | 0.38033 | 0.37417 |
| Contextual shuffle 2 | 0.36533 | 0.59533 | 0.38033 | 0.33683 |
| Contextual shuffle 3 | 0.28333 | 0.31033 | 0.38033 | 0.34167 |
| Contextual shuffle 4 | 0.34917 | 0.43917 | 0.38033 | 0.31433 |

The policy table shows mean final regret in eV. Each start counts six initial and 14 adaptive property observations. Both XRD fits use the same raw-PCA1 procedure and the same 4 within-wafer maps. Averaging shuffles inside each start keeps pairing distinct from actual optimization gain. The change in pairing gain combines the intact gain over pooled XRD and the change in the shuffle mean.

| Pool | Paired final contrast | Mean (eV) | Leave-one-start-out range (eV) |
|---|---|---:|---:|
| A | Contextual gain over composition | -0.00767 | [-0.04540, +0.05880] |
| A | Pooled gain over composition | -0.00417 | [-0.04120, +0.03620] |
| A | Contextual gain over pooled XRD | -0.00350 | [-0.02680, +0.02260] |
| A | Contextual gain over its shuffles | +0.00988 | [-0.02320, +0.03445] |
| A | Pooled gain over its shuffles | -0.01233 | [-0.04985, +0.00780] |
| A | Contextual minus pooled pairing gain | +0.02221 | [-0.00160, +0.05345] |
| A | Contextual minus pooled shuffle regret | +0.02571 | [+0.00565, +0.03085] |
| B | Contextual gain over composition | +0.05283 | [-0.04120, +0.17340] |
| B | Pooled gain over composition | +0.03350 | [-0.06440, +0.15020] |
| B | Contextual gain over pooled XRD | +0.01933 | [+0.00000, +0.02320] |
| B | Contextual gain over its shuffles | +0.09658 | [+0.00150, +0.21345] |
| B | Pooled gain over its shuffles | +0.06821 | [-0.03255, +0.15440] |
| B | Contextual minus pooled pairing gain | +0.02837 | [-0.03790, +0.08750] |
| B | Contextual minus pooled shuffle regret | +0.00904 | [-0.06110, +0.06430] |
| C | Contextual gain over composition | -0.01450 | [-0.03160, +0.01420] |
| C | Pooled gain over composition | +0.01433 | [-0.03540, +0.04880] |
| C | Contextual gain over pooled XRD | -0.02883 | [-0.06620, +0.01800] |
| C | Contextual gain over its shuffles | +0.00000 | [+0.00000, +0.00000] |
| C | Pooled gain over its shuffles | -0.00908 | [-0.04255, +0.00930] |
| C | Contextual minus pooled pairing gain | +0.00908 | [-0.00930, +0.04255] |
| C | Contextual minus pooled shuffle regret | +0.03792 | [+0.02455, +0.05780] |
| D | Contextual gain over composition | +0.01467 | [-0.01520, +0.03280] |
| D | Pooled gain over composition | +0.08500 | [+0.03280, +0.10200] |
| D | Contextual gain over pooled XRD | -0.07033 | [-0.09200, +0.00000] |
| D | Contextual gain over its shuffles | +0.00842 | [-0.00170, +0.02615] |
| D | Pooled gain over its shuffles | +0.07454 | [+0.00380, +0.08945] |
| D | Contextual minus pooled pairing gain | -0.06613 | [-0.08925, +0.02235] |
| D | Contextual minus pooled shuffle regret | +0.00421 | [-0.01245, +0.02235] |

The four joint candidate pools use disjoint wafers and share HTEM lineage. The material and the joint search design both differ from E87. Differences across pools do not isolate a physical sign change or a causal effect of pooling more wafers. Matched starts and maps quantify sensitivity on the fixed property surfaces. [Design](../studies/p5-znsnn-grouped-context-transfer/DESIGN.md) · [Data provenance](../studies/p5-znsnn-grouped-context-transfer/DATA_PROVENANCE.md) · [Independent review](../studies/p5-znsnn-grouped-context-transfer/POST_RUN_REVIEW.md)

[Canonical terminal contrasts and map sensitivities](../studies/p5-znsnn-grouped-context-transfer/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0088-znsnn-grouped-context-transfer.zip)
