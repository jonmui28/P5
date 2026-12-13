# Experiment 108: Does XRD improve Bayesian optimization after 20, 40, and 60 property measurements on GPSS?

- Experiment number: **108**
- Experiment key: `study:p5-gpss-long-horizon-xrd-replay`
- Status: `science_complete`
- [Original report](../studies/p5-gpss-long-horizon-xrd-replay/FINDINGS.md)
- Original report SHA-256: `8b2c44603d3896977476798016f32adabd31f21a0a961f3a76dba368b286fde2`

Experiment 108 compared XRD-assisted and synthesis-only Bayesian optimization in the fixed 352-recipe GPSS archive. At 20, 40 and 60 matched property observations, mean synthesis-only regret was 0.28608, 0.01300, 0.00102 log10 S/cm, respectively. The number of XRD policies clearing the joint practical criterion was 0, 0, 0 out of two at those endpoints. The paired intervals excluded 6 of the six tested practical gains.

![Regret and paired XRD gains at each observation budget](../studies/p5-gpss-long-horizon-xrd-replay/e108_results.png)

## Final performance at matched budgets

Within each of the 24 matched cases, every policy began with the same six recipe observations and continued causally to 60. The first 20 and 40 observations of those same histories define the matched earlier endpoints. Reported intervals pair whole starts within this fixed recipe bank. A positive effect favors correctly paired XRD. Practical support requires a lower 95% bound above 0.10 log10 S/cm for the gain over synthesis-only EI and a lower bound above zero for the gain over temperature- and composition-local maps. A 0.10 log10 gain corresponds to about 1.26 times higher conductivity for a paired comparison.

| Observations | XRD policy | Mean final regret | Optimum hits | Gain over synthesis-only EI | Gain over own matched maps | Joint practical result |
|---|---|---:|---:|---:|---:|---|
| 20 | Fixed PCA | 0.37577 | 1/24 | -0.08970 [-0.18157, +0.01739] | -0.11055 [-0.17751, -0.04430] | Excluded |
| 20 | Expanding PCA | 0.35743 | 1/24 | -0.07135 [-0.16980, +0.03921] | -0.05988 [-0.14556, +0.02663] | Excluded |
| 40 | Fixed PCA | 0.04341 | 17/24 | -0.03041 [-0.08497, +0.01751] | -0.01614 [-0.07296, +0.03270] | Excluded |
| 40 | Expanding PCA | 0.04545 | 16/24 | -0.03245 [-0.07949, +0.01190] | -0.02695 [-0.07251, +0.01334] | Excluded |
| 60 | Fixed PCA | 0.00102 | 22/24 | +0.00000 [-0.00153, +0.00153] | +0.00013 [-0.00089, +0.00115] | Excluded |
| 60 | Expanding PCA | 0.00102 | 22/24 | +0.00000 [-0.00153, +0.00153] | +0.00274 [+0.00000, +0.00771] | Excluded |

At 20 observations, both intact XRD policies had higher mean regret than synthesis-only EI. Their direct-gain intervals spanned zero. The fixed representation also trailed its own donor controls by a pairing contrast of -0.11055 [-0.17751, -0.04430]. At 60, the synthesis-only and both intact XRD policies had the same mean regret and the same number of optimum hits.

## Remaining room for improvement

The mean synthesis-only regret bounds how much mean regret any policy could recover over the same starts. The count shows how often the baseline was already within the practical margin on that particular start. The bound uses the best observed recipe in the fixed archive.

| Observations | Mean synthesis-only regret | Optimum hits | Starts within 0.10 of optimum | Mean headroom above 0.10 |
|---|---:|---:|---:|---|
| 20 | 0.28608 | 8/24 | 9/24 | Yes |
| 40 | 0.01300 | 20/24 | 23/24 | No |
| 60 | 0.00102 | 22/24 | 24/24 | No |

The baseline left room to exceed the 0.10 margin at 20. At 40 and 60, even an optimizer that reached the bank optimum on every start could improve mean final regret by at most 0.01300 and 0.00102, respectively. Both ceilings also fell below the lower sensitivity margin of 0.05.

## How the advantage changed at longer budgets

Progress is the drop in a policy's own final regret between endpoints. The change in XRD gain over synthesis equals XRD progress minus synthesis-only progress. Pairing effects compare each XRD representation with its own four donor histories. The registered diagnostics distinguish convergence of the baseline from gains that emerge as correctly paired scans accumulate.

| Endpoints | XRD policy | Synthesis progress | XRD progress | Change in direct gain | Change in pairing gain | Catch-up support | Delayed paired benefit support |
|---|---|---:|---:|---:|---:|---|---|
| 40 vs 20 | Fixed PCA | +0.27308 [+0.17782, +0.37230] | +0.33237 [+0.25543, +0.40404] | +0.05929 [-0.06447, +0.16923] | +0.09441 [-0.00205, +0.18344] | No | No |
| 40 vs 20 | Expanding PCA | +0.27308 [+0.17782, +0.37230] | +0.31198 [+0.23634, +0.38699] | +0.03890 [-0.08633, +0.15389] | +0.03293 [-0.07111, +0.13495] | No | No |
| 60 vs 20 | Fixed PCA | +0.28506 [+0.18446, +0.38941] | +0.37475 [+0.30174, +0.44526] | +0.08970 [-0.01752, +0.18180] | +0.11068 [+0.04478, +0.17726] | No | No |
| 60 vs 20 | Expanding PCA | +0.28506 [+0.18446, +0.38941] | +0.35641 [+0.29142, +0.41948] | +0.07135 [-0.03922, +0.17001] | +0.06262 [-0.02504, +0.14907] | No | No |
| 60 vs 40 | Fixed PCA | +0.01198 [+0.00000, +0.03543] | +0.04239 [+0.00153, +0.09133] | +0.03041 [-0.01886, +0.08511] | +0.01627 [-0.03261, +0.07311] | — | — |
| 60 vs 40 | Expanding PCA | +0.01198 [+0.00000, +0.03543] | +0.04443 [+0.01002, +0.08715] | +0.03245 [-0.01292, +0.07995] | +0.02969 [-0.00753, +0.07364] | — | — |

The fixed representation's pairing gain changed by +0.11068 [+0.04478, +0.17726] from 20 to 60 as its early deficit closed. The expanding representation reached a 60-observation pairing gain of +0.00274 [+0.00000, +0.00771]. The lower bound at zero leaves strictly positive pairing unresolved. Neither earlier positive direct benefit followed by catch-up nor delayed paired benefit met the registered criteria.

| Observations | Expanding minus fixed direct gain | Expanding minus fixed pairing gain |
|---|---:|---:|
| 20 | +0.01835 [-0.00510, +0.05107] | +0.05067 [+0.01093, +0.09757] |
| 40 | -0.00204 [-0.03481, +0.03872] | -0.01081 [-0.06223, +0.03921] |
| 60 | +0.00000 [+0.00000, +0.00000] | +0.00261 [-0.00038, +0.00822] |
| 40 vs 20 change | -0.02039 [-0.07587, +0.03151] | -0.06148 [-0.14736, +0.01096] |
| 60 vs 20 change | -0.01835 [-0.05107, +0.00510] | -0.04806 [-0.09546, -0.00816] |

## Sensitivity to the practical margin

| Direct gain margin | Observations | Fixed PCA | Expanding PCA |
|---|---:|---|---|
| 0.05 | 20 | Excluded | Excluded |
| 0.05 | 40 | Excluded | Excluded |
| 0.05 | 60 | Excluded | Excluded |
| 0.20 | 20 | Excluded | Excluded |
| 0.20 | 40 | Excluded | Excluded |
| 0.20 | 60 | Excluded | Excluded |

## Matched control regrets

| Observations | Representation | Map 1 | Map 2 | Map 3 | Map 4 |
|---|---|---:|---:|---:|---:|
| 20 | Fixed PCA | 0.27560 | 0.28240 | 0.23070 | 0.27220 |
| 20 | Expanding PCA | 0.29044 | 0.35791 | 0.27103 | 0.27080 |
| 40 | Fixed PCA | 0.03277 | 0.06144 | 0.01069 | 0.00417 |
| 40 | Expanding PCA | 0.01996 | 0.03362 | 0.01838 | 0.00204 |
| 60 | Fixed PCA | 0.00102 | 0.00153 | 0.00102 | 0.00102 |
| 60 | Expanding PCA | 0.01198 | 0.00102 | 0.00051 | 0.00153 |

Fixed PCA uses the first six paid scans. Expanding PCA refreshes the representation only at the registered paid counts. Published GPSS recipes form a single historical candidate bank. Repeated starts quantify within-bank sensitivity. [Design](../studies/p5-gpss-long-horizon-xrd-replay/DESIGN.md) · [Data provenance](../studies/p5-gpss-long-horizon-xrd-replay/DATA_PROVENANCE.md) · [Independent review](../studies/p5-gpss-long-horizon-xrd-replay/POST_RUN_REVIEW.md) · [All contrasts and sensitivity results](../studies/p5-gpss-long-horizon-xrd-replay/result/evidence/primary_contrasts.json) · [Evidence archive](../artifacts/p5-experiment-0108-gpss-long-horizon-xrd-replay.zip)
