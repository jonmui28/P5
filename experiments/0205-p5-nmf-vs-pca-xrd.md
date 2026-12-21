# Experiment 205: Does NMF improve XRD-augmented composition optimization relative to PCA?

- Experiment number: **205**
- Experiment key: `study:p5-nmf-vs-pca-xrd`
- Status: `science_complete`
- [Original report](../studies/p5-nmf-vs-pca-xrd/FINDINGS.md)
- Original report SHA-256: `13b2b08f771d3282e16c88e9e13c8b7e3166ecb4fbd8100576028f39b7d93201`


The matched replays showed no clear NMF gain over PCA on any archive at either checkpoint. NMF reduced early Synthetic D regret by 0.07481 of the target range versus composition-only expected improvement. Its adjusted interval was 0.01807 to 0.13327. The measured comparisons did not establish a gain over composition-only search.

The four policies replayed 104 matched starts across Cr–Mn–O, Ba–Cu–S, GPSS and eight Synthetic D libraries. Each use of the augmented property input pairs the public composition with two XRD scores from the same paid-only PCA or NMF fitting schedule. The model uses observed scores on paid recipes and ridge predictions from known compositions on unpaid recipes. It receives the target and XRD only after selection.

![Full regret curves and adjusted paired effects](../studies/p5-nmf-vs-pca-xrd/regret_curves.png)

Confirmed regret is measured against each fixed archive optimum. The curves begin after the twelve unordered starting measurements. Positive paired gains favor NMF. Dashed vertical references mark each archive’s practical margin. The uncertainty resamples matched measured starts within each fixed measured archive or whole Synthetic D libraries, with 30,000 draws and adjustment across all 24 reported contrasts.

Locust job `194490` completed all 416 paths. The audits verified 16,640 counted outcomes, 11,648 acquisition choices and 2,912 same-history shadow choices. The source tapes were already nonnegative, so the common paid-channel offset was zero. The NMF solver reached its registered iteration cap in 53 of 8,736 NMF fits, including the live and same-history shuffled controls. [Locust receipt](../studies/p5-nmf-vs-pca-xrd/sacct205.txt) · [Compute-node preflight](../studies/p5-nmf-vs-pca-xrd/approved-preflight205.json) · [Factory analyst record](../studies/p5-nmf-vs-pca-xrd/post-run-analysis.json)

## Cr–Mn–O at 700 °C

Regret and gains use eV. The practical margin is 0.05.

| Policy | Mean regret 13–20 | Mean regret at 40 | Optimum hits by 20 | Optimum hits by 40 |
| --- | ---: | ---: | ---: | ---: |
| Composition EI | 0.19057 | 0.14358 | 4/24 | 7/24 |
| Composition + PCA | 0.19703 | 0.13925 | 3/24 | 7/24 |
| Composition + NMF | 0.18949 | 0.13463 | 5/24 | 8/24 |
| NMF with reassigned XRD | 0.19878 | 0.12892 | 5/24 | 8/24 |

| Endpoint | Comparator | NMF gain | Adjusted 95% interval | Practical assessment |
| --- | --- | ---: | ---: | --- |
| Mean over evaluations 13–20 | Composition EI | +0.00108 | [-0.02039, +0.02150] | Gain of registered size excluded |
| Mean over evaluations 13–20 | Composition + PCA | +0.00754 | [-0.01058, +0.02874] | Gain of registered size excluded |
| Mean over evaluations 13–20 | NMF with reassigned XRD | +0.00928 | [-0.02603, +0.04322] | Gain of registered size excluded |
| Evaluation 40 | Composition EI | +0.00896 | [-0.06399, +0.07932] | Gain of registered size unresolved |
| Evaluation 40 | Composition + PCA | +0.00462 | [-0.04958, +0.05961] | Gain of registered size unresolved |
| Evaluation 40 | NMF with reassigned XRD | -0.00571 | [-0.07168, +0.06049] | Gain of registered size unresolved |

The same-history control materially changed the XRD matches and GP kernel and chose a different site in 643/672 scored decisions. NMF stopped at its solver iteration limit in 38/2016 live and shadow fits.
Mean over evaluations 13–20 fell short of the joint criterion. Active pairing perturbations passed in 24/24 starts, with 18 required.
Evaluation 40 fell short of the joint criterion. Active pairing perturbations passed in 24/24 starts, with 18 required.

## Ba–Cu–S at 300 °C

Regret and gains use eV. The practical margin is 0.05.

| Policy | Mean regret 13–20 | Mean regret at 40 | Optimum hits by 20 | Optimum hits by 40 |
| --- | ---: | ---: | ---: | ---: |
| Composition EI | 0.27004 | 0.09183 | 2/24 | 5/24 |
| Composition + PCA | 0.33876 | 0.13654 | 1/24 | 1/24 |
| Composition + NMF | 0.31790 | 0.11975 | 1/24 | 2/24 |
| NMF with reassigned XRD | 0.30764 | 0.10633 | 0/24 | 2/24 |

| Endpoint | Comparator | NMF gain | Adjusted 95% interval | Practical assessment |
| --- | --- | ---: | ---: | --- |
| Mean over evaluations 13–20 | Composition EI | -0.04786 | [-0.15408, +0.04772] | Gain of registered size excluded |
| Mean over evaluations 13–20 | Composition + PCA | +0.02086 | [-0.04804, +0.09248] | Gain of registered size unresolved |
| Mean over evaluations 13–20 | NMF with reassigned XRD | -0.01026 | [-0.10385, +0.07647] | Gain of registered size unresolved |
| Evaluation 40 | Composition EI | -0.02792 | [-0.09413, +0.01408] | Gain of registered size excluded |
| Evaluation 40 | Composition + PCA | +0.01679 | [-0.05121, +0.10991] | Gain of registered size unresolved |
| Evaluation 40 | NMF with reassigned XRD | -0.01342 | [-0.06362, +0.02638] | Gain of registered size excluded |

The same-history control materially changed the XRD matches and GP kernel and chose a different site in 612/672 scored decisions. NMF stopped at its solver iteration limit in 15/2016 live and shadow fits.
Mean over evaluations 13–20 fell short of the joint criterion. Active pairing perturbations passed in 24/24 starts, with 18 required.
Evaluation 40 fell short of the joint criterion. Active pairing perturbations passed in 24/24 starts, with 18 required.

## GPSS at 400 °C

Regret and gains use log₁₀(S/cm). The practical margin is 0.10.

| Policy | Mean regret 13–20 | Mean regret at 40 | Optimum hits by 20 | Optimum hits by 40 |
| --- | ---: | ---: | ---: | ---: |
| Composition EI | 0.19495 | 0.00000 | 21/24 | 24/24 |
| Composition + PCA | 0.23149 | 0.00000 | 19/24 | 24/24 |
| Composition + NMF | 0.21476 | 0.00000 | 19/24 | 24/24 |
| NMF with reassigned XRD | 0.31188 | 0.00000 | 15/24 | 24/24 |

| Endpoint | Comparator | NMF gain | Adjusted 95% interval | Practical assessment |
| --- | --- | ---: | ---: | --- |
| Mean over evaluations 13–20 | Composition EI | -0.01980 | [-0.11746, +0.06524] | Gain of registered size excluded |
| Mean over evaluations 13–20 | Composition + PCA | +0.01673 | [-0.03108, +0.06052] | Gain of registered size excluded |
| Mean over evaluations 13–20 | NMF with reassigned XRD | +0.09712 | [-0.02003, +0.23311] | Gain of registered size unresolved |
| Evaluation 40 | Composition EI | +0.00000 | [+0.00000, +0.00000] | Gain of registered size excluded |
| Evaluation 40 | Composition + PCA | +0.00000 | [+0.00000, +0.00000] | Gain of registered size excluded |
| Evaluation 40 | NMF with reassigned XRD | +0.00000 | [+0.00000, +0.00000] | Gain of registered size excluded |

The same-history control materially changed the XRD matches and GP kernel and chose a different site in 573/672 scored decisions. NMF stopped at its solver iteration limit in 0/2016 live and shadow fits.
Mean over evaluations 13–20 fell short of the joint criterion. Active pairing perturbations passed in 24/24 starts, with 18 required.
Evaluation 40 fell short of the joint criterion. Active pairing perturbations passed in 24/24 starts, with 18 required.

## Synthetic D

Regret and gains use fraction of target range. The practical margin is 0.02.

| Policy | Mean regret 13–20 | Mean regret at 40 | Optimum hits by 20 | Optimum hits by 40 |
| --- | ---: | ---: | ---: | ---: |
| Composition EI | 0.39187 | 0.05940 | 5/32 | 25/32 |
| Composition + PCA | 0.31274 | 0.00000 | 20/32 | 32/32 |
| Composition + NMF | 0.31705 | 0.00427 | 18/32 | 31/32 |
| NMF with reassigned XRD | 0.37427 | 0.10600 | 8/32 | 20/32 |

| Endpoint | Comparator | NMF gain | Adjusted 95% interval | Practical assessment |
| --- | --- | ---: | ---: | --- |
| Mean over evaluations 13–20 | Composition EI | +0.07481 | [+0.01807, +0.13327] | Point gain meets margin and interval excludes zero |
| Mean over evaluations 13–20 | Composition + PCA | -0.00432 | [-0.04399, +0.05707] | Gain of registered size unresolved |
| Mean over evaluations 13–20 | NMF with reassigned XRD | +0.05722 | [-0.02021, +0.14364] | Gain of registered size unresolved |
| Evaluation 40 | Composition EI | +0.05513 | [-0.01573, +0.20327] | Gain of registered size unresolved |
| Evaluation 40 | Composition + PCA | -0.00427 | [-0.01707, +0.00000] | Gain of registered size excluded |
| Evaluation 40 | NMF with reassigned XRD | +0.10173 | [+0.02360, +0.20669] | Lower bound reaches margin |

The same-history control materially changed the XRD matches and GP kernel and chose a different site in 843/896 scored decisions. NMF stopped at its solver iteration limit in 0/2688 live and shadow fits.
Mean over evaluations 13–20 fell short of the joint criterion. Active pairing perturbations passed in 32/32 starts, with 24 required.
Evaluation 40 fell short of the joint criterion. Active pairing perturbations passed in 32/32 starts, with 24 required.

These results compare two score representations inside the same augmented GP. The paired measured replays reuse fixed archives. Synthetic D remains a controlled simulation. Every archive uses the same previously counted starting sites within each matched panel. No new materials were made.

[Numerical results](../studies/p5-nmf-vs-pca-xrd/summary.json) · [Campaign curves](../studies/p5-nmf-vs-pca-xrd/regret_curves.csv) · [Independent outcome rescoring](../studies/p5-nmf-vs-pca-xrd/independent_audit.json) · [Acquisition audit](../studies/p5-nmf-vs-pca-xrd/audit205.json) · [Source receipt](../studies/p5-nmf-vs-pca-xrd/source205.json) · [Registered design](../studies/p5-nmf-vs-pca-xrd/registration205.json)
