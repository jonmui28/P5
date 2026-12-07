# Experiments 26–35: P5 cost-aware KG: ten-experiment sequence

<!-- research-factory:report-numbering -->
**Report coverage:** Experiments 26–35. Research experiment identifiers are separate from GitHub issue and Slurm job numbers.
<!-- /research-factory:report-numbering -->

Status: **complete**. Allocated starts: **10/10**. Experiments26–35 maximum.

[Concise findings and figure](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/reports/p5-cost-kg-ten-v1-findings.md) · [Verification](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/reports/p5-cost-kg-ten-v1-verification.json)

Standing authorization: researcher message on2026-12-03, ‘I approve10 sequential experiments’. Every scientific run follows designer → reviewer (at most3 passes) → one Locust job → results analysis. The unexecuted Experiment30v1 proposal was superseded before any dispatch; only30v2 consumes a start.

Primary endpoint: feasible optimum minus the best actually property-measured value after the common charged terminal rule. Recommendation regret is separate. Initialization is charged; a property unit is reserved for confirmation. If the recommendation is already measured, the reserve buys one remaining-point EI assay when possible. Negative KG-minus-control differences favor KG. Intervals are approximate paired-library bootstrap intervals, Bonferroni simultaneous within each experiment’s primary family. Secondary recommendation intervals form a separate family. There is no joint95% coverage claim across all adaptive experiments or both endpoints.

Raw Gaussian scores and Synthetic D properties have different units; do not compare raw magnitudes across those truth modes. Prices are illustrative relative assay costs. All data are simulated; no physical measurements or external publication.

| Experiment | Truth/model | Libraries | Trajectories | Cheap informative/native: KG − EI [interval] | Cheap null: KG − EI [interval] | Slurm job |
|---|---|---:|---:|---|---|---|
| 26 | gaussian / known | 16 | 1152 | 0.00000 [0.00000, 0.00000] | 0.00000 [0.00000, 0.00000] | 180957 |
| 27 | gaussian / known | 16 | 1152 | -0.03032 [-0.10264, 0.00190] | -0.00052 [-0.00260, 0.00000] | 180962 |
| 28 | gaussian / known | 32 | 2304 | -0.04098 [-0.08781, -0.00445] | 0.00000 [0.00000, 0.00000] | 180964 |
| 29 | gaussian / initial_plugin | 32 | 2304 | -0.00143 [-0.01811, 0.00872] | 0.01689 [0.00288, 0.03715] | 180969 |
| 30 | gaussian / finite_mixture | 16 | 1152 | 0.00000 [0.00000, 0.00000] | 0.00146 [0.00000, 0.00729] | 180991 |
| 31 | gaussian / finite_mixture | 16 | 1152 | -0.06754 [-0.20253, 0.07022] | 0.02501 [-0.00268, 0.06502] | 181009 |
| 32 | synthetic_d / initial_plugin | 16 | 960 | 0.07442 [-0.03100, 0.21050] | 0.09135 [0.01987, 0.17420] | 181014 |
| 33 | synthetic_d / initial_plugin | 32 | 2304 | 0.00317 [0.00000, 0.00983] | 0.00868 [-0.03363, 0.05419] | 181022 |
| 34 | gaussian / finite_mixture | 32 | 2304 | -0.01198 [-0.08230, 0.04971] | 0.02858 [0.00706, 0.06024] | 181030 |
| 35 | One-action VOI audit | 32 | 1536 branches | Separate gain/cost endpoint | See diagnostic below | 181044 |

Completed scientific calls: 10. Total completed paths (BO trajectories plus explicitly labeled one-action audit branches): 16320.

## Experiment26: Does the conditional cost-aware joint KG implementation correctly value property/XRD/paired assays and preserve cost and endpoint accounting in a model-correct Gaussian pilot?

[Scientific plan](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-cost-kg-pilot-v1/proposals/733a224520c941baaa67f16dde1534c9/proposal.md) · [Protocol](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_program_pool/p5-cost-kg-pilot-v1/p5-cost-kg-readiness-v1/protocol.md) · [Factory results analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-cost-kg-pilot-v1/reviews/0001-0000.md) · [Raw response](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_program_pool/p5-cost-kg-pilot-v1/p5-cost-kg-readiness-v1/runs/_campaigns/p5-cost-kg-readiness-v1/steps/0001/response.json)

Numerical runtime 64.5s; Slurm180957; 21345 virtual assay actions. Response SHA256 `644124da679b629f2896ccc39b6dbb37f72587ff19cbd42e55a41f2f4733aac4`.

**informative/xrd-price-0.25**

Confirmed regret means: cost_aware_joint_kg=0.000000; property_only_kg=0.000000; cost_blind_joint_kg=0.000000; same_model_ei=0.000000.
KG minus composition-only EI: —. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=23.5365, unused=0.4635; XRD-only fraction of information cost=0.09592459107291378; fallback fraction=0.442523768366465; ranking agreement=1.0. 

**informative/xrd-price-1.0**

Confirmed regret means: cost_aware_joint_kg=0.000000; property_only_kg=0.000000; cost_blind_joint_kg=0.000000; same_model_ei=0.000000.
KG minus composition-only EI: —. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=24.0000, unused=0.0000; XRD-only fraction of information cost=0.0012254901960784314; fallback fraction=0.4497549019607843; ranking agreement=1.0. 

**informative/xrd-price-4.0**

Confirmed regret means: cost_aware_joint_kg=0.000000; property_only_kg=0.000000; cost_blind_joint_kg=0.039025; same_model_ei=0.000000.
KG minus composition-only EI: —. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=24.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.059895833333333336; ranking agreement=0.9791666666666666. 

**null/xrd-price-0.25**

Confirmed regret means: cost_aware_joint_kg=0.000000; property_only_kg=0.000000; cost_blind_joint_kg=0.000000; same_model_ei=0.000000.
KG minus composition-only EI: —. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=23.7500, unused=0.2500; XRD-only fraction of information cost=0.0; fallback fraction=0.5953947368421053; ranking agreement=0.9583333333333334. 

**null/xrd-price-1.0**

Confirmed regret means: cost_aware_joint_kg=0.000000; property_only_kg=0.000000; cost_blind_joint_kg=0.000000; same_model_ei=0.000000.
KG minus composition-only EI: —. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=24.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.5441176470588235; ranking agreement=0.9583333333333334. 

**null/xrd-price-4.0**

Confirmed regret means: cost_aware_joint_kg=0.000000; property_only_kg=0.000000; cost_blind_joint_kg=0.000000; same_model_ei=0.000000.
KG minus composition-only EI: —. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=24.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.15104166666666666; ranking agreement=0.9791666666666666. 

- The pilot supports the implementation’s response to assay price and informativeness. With informative spectra, cost-aware joint knowledge gradient (KG) selected 346 XRD-only and 17 paired assays at XRD price 0.25, one XRD-only assay and no pairs at price 1, and only property assays at price 4. With uninformative spectra, it selected only property assays at all three prices. These counts cover information-gathering decisions.
- The reported costs reconcile at the group level. Each method had 48 trajectories per condition and price across 16 independent libraries, with comparisons paired by library. Mean spending plus mean unused budget equaled 24 units for every group. At informative XRD price 0.25, cost-aware KG spent 23.536 units on average and left 0.464 unused. The summary does not identify each trajectory’s starting observations or random seeds, so exact matching across methods is only partly verifiable.
- Cost-aware KG, property-only KG and same-model expected improvement all achieved zero mean confirmed best-observed regret in every condition. The only nonzero primary contrast was against cost-blind joint KG at informative XRD price 4. Cost-aware minus cost-blind regret was −0.0390, with a simultaneous interval of [−0.0993, 0]. The primary endpoint therefore established no advantage over any comparator.
- Keeping the endpoints separate changes the interpretation at price 4. Before charged confirmation, cost-aware KG had lower recommendation regret than cost-blind KG by 0.0776 on average. The cost-aware minus cost-blind interval was [−0.2197, −0.0079] in the separate exploratory family of 18 contrasts. Cost-blind KG spent 59.9% of its information-gathering budget on paired assays in this condition, while cost-aware KG spent all of it on property assays.
- Eleven analytical and unit checks passed. In the pilot, the reported Monte Carlo ranking agreement was 94.4% across first-step checks and 95.8% to 100% for cost-aware KG across the six conditions. The checks covered only the first information decision. The pilot recorded 5,529 numerical-zero KG fallbacks, which provide no ranking check.

## Experiment27: Does cheap informative XRD improve KG recommendation or confirmed regret before property-only methods reach the zero-regret floor?

[Scientific plan](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-cost-kg-e27-v1/proposals/f281cbea7d084ce199fa8c285de58811/proposal.md) · [Protocol](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_program_pool/p5-cost-kg-e27-v1/p5-cost-kg-short-budget-v1/protocol.md) · [Factory results analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-cost-kg-e27-v1/reviews/0001-0000.md) · [Raw response](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_program_pool/p5-cost-kg-e27-v1/p5-cost-kg-short-budget-v1/runs/_campaigns/p5-cost-kg-short-budget-v1/steps/0001/response.json)

Numerical runtime 90.4s; Slurm180962; 10271 virtual assay actions. Response SHA256 `8c810db24fe5b49f49047bfdecb1c65ccc623a998a0c9202cb4c090fa46cf926`.

**informative/xrd-price-0.25**

Confirmed regret means: cost_aware_joint_kg=0.002370; property_only_kg=0.032638; cost_blind_joint_kg=0.033178; same_model_ei=0.032689.
KG minus composition-only EI: —. KG minus property-only KG: -0.03027 [-0.10245, -0.00032]. KG minus initial-MAP KG: —.
KG mean spent=9.5521, unused=0.1979; XRD-only fraction of information cost=0.3926247288503254; fallback fraction=0.0; ranking agreement=0.9357429718875502. 

**informative/xrd-price-1.0**

Confirmed regret means: cost_aware_joint_kg=0.032638; property_only_kg=0.032638; cost_blind_joint_kg=0.069741; same_model_ei=0.032689.
KG minus composition-only EI: —. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=12.0000, unused=0.0000; XRD-only fraction of information cost=0.004166666666666667; fallback fraction=0.0; ranking agreement=0.9958333333333333. 

**informative/xrd-price-4.0**

Confirmed regret means: cost_aware_joint_kg=0.032638; property_only_kg=0.032638; cost_blind_joint_kg=0.138003; same_model_ei=0.032689.
KG minus composition-only EI: —. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=21.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.0; ranking agreement=1.0. 

**null/xrd-price-0.25**

Confirmed regret means: cost_aware_joint_kg=0.001975; property_only_kg=0.001975; cost_blind_joint_kg=0.008279; same_model_ei=0.002495.
KG minus composition-only EI: —. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=9.6719, unused=0.0781; XRD-only fraction of information cost=0.0; fallback fraction=0.0; ranking agreement=0.9702127659574468. 

**null/xrd-price-1.0**

Confirmed regret means: cost_aware_joint_kg=0.001975; property_only_kg=0.001975; cost_blind_joint_kg=0.007185; same_model_ei=0.002495.
KG minus composition-only EI: —. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=12.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.0; ranking agreement=0.99581589958159. 

**null/xrd-price-4.0**

Confirmed regret means: cost_aware_joint_kg=0.001975; property_only_kg=0.001975; cost_blind_joint_kg=0.020795; same_model_ei=0.002495.
KG minus composition-only EI: —. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=21.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.0; ranking agreement=1.0. 

- At an informative XRD price of 0.25, cost-aware joint knowledge gradient (KG) achieved mean confirmed property regret of 0.00237. Its regret difference was −0.03027 versus property-only KG (simultaneous interval −0.10245 to −0.00032) and −0.03081 versus cost-blind joint KG (−0.07371 to −0.00249). The estimated gain over same-model expected improvement (EI) was similar, but its interval included zero (−0.03032, interval −0.10264 to 0.00190).
- The comparison matched all four methods within each price and condition on the seeded library, initial observations and cost budget. Across 16 independent libraries and three starts per library, each method had six cost units after initialization, including terminal confirmation. Every trajectory’s costs reconciled. At price 0.25 the total allowance was 9.75 units, and cost-aware KG spent 9.55 on average. The intervals used paired resampling by library.
- Before confirmation, cost-aware KG also recommended better candidates in the cheap informative condition. Mean recommendation regret was 0.00513, compared with 0.05047 for property-only KG, 0.04696 for cost-blind KG and 0.03440 for EI. All three differences favored cost-aware KG in the separate exploratory family of 18 simultaneous intervals. The advantage over EI was therefore clearer for recommendation quality than for the charged, confirmed outcome.
- Assay choices tracked price and informativeness. Across 48 informative trajectories per method and price, cost-aware KG bought 362 XRD-only assays at price 0.25, one at price 1 and none at price 4. It matched property-only KG’s confirmed regret at prices 1 and 4 and in every null condition. At informative price 4 it still beat cost-blind KG by 0.10536 in confirmed regret (simultaneous interval 0.00299 to 0.24768 lower) while buying only property assays after initialization.
- The shorter replay exposed differences that the earlier pilot’s zero-regret floor had hidden. In that pilot, cost-aware KG, property-only KG and EI reached zero confirmed regret in every condition. The shorter replay recorded zero numerical fallbacks, down from 5,529 in the pilot. In the cheap informative condition, an independent calculation using four times as many Monte Carlo draws agreed with 93.6% of cost-aware KG selections and 62.9% of cost-blind KG selections.

## Experiment28: Does the cheap informative-XRD advantage over property-only policies reproduce on fresh libraries with higher numerical precision?

[Scientific plan](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-cost-kg-e28-v1/proposals/6ad4c158a76948e2b35863cf423b8864/proposal.md) · [Protocol](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_program_pool/p5-cost-kg-e28-v1/p5-cost-kg-precision-replication-v1/protocol.md) · [Factory results analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-cost-kg-e28-v1/reviews/0001-0000.md) · [Raw response](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_program_pool/p5-cost-kg-e28-v1/p5-cost-kg-precision-replication-v1/runs/_campaigns/p5-cost-kg-precision-replication-v1/steps/0001/response.json)

Numerical runtime 235.7s; Slurm180964; 20955 virtual assay actions. Response SHA256 `e3a80fe83ef7c75764b11dbce471aa84077c94419273375045df6c24c3ba4e20`.

**informative/xrd-price-0.25**

Confirmed regret means: cost_aware_joint_kg=0.002179; property_only_kg=0.049794; cost_blind_joint_kg=0.046876; same_model_ei=0.043156.
KG minus composition-only EI: —. KG minus property-only KG: -0.04762 [-0.09442, -0.00922]. KG minus initial-MAP KG: —.
KG mean spent=9.7448, unused=0.0052; XRD-only fraction of information cost=0.4343065693430657; fallback fraction=0.0; ranking agreement=0.9927206551410374. 

**informative/xrd-price-1.0**

Confirmed regret means: cost_aware_joint_kg=0.049794; property_only_kg=0.049794; cost_blind_joint_kg=0.092837; same_model_ei=0.043156.
KG minus composition-only EI: —. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=12.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.0; ranking agreement=1.0. 

**informative/xrd-price-4.0**

Confirmed regret means: cost_aware_joint_kg=0.049794; property_only_kg=0.049794; cost_blind_joint_kg=0.218563; same_model_ei=0.043156.
KG minus composition-only EI: —. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=21.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.0; ranking agreement=1.0. 

**null/xrd-price-0.25**

Confirmed regret means: cost_aware_joint_kg=0.002152; property_only_kg=0.002152; cost_blind_joint_kg=0.003295; same_model_ei=0.002152.
KG minus composition-only EI: —. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=9.7500, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.0; ranking agreement=1.0. 

**null/xrd-price-1.0**

Confirmed regret means: cost_aware_joint_kg=0.002152; property_only_kg=0.002152; cost_blind_joint_kg=0.003295; same_model_ei=0.002152.
KG minus composition-only EI: —. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=12.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.0; ranking agreement=1.0. 

**null/xrd-price-4.0**

Confirmed regret means: cost_aware_joint_kg=0.002152; property_only_kg=0.002152; cost_blind_joint_kg=0.007926; same_model_ei=0.002152.
KG minus composition-only EI: —. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=21.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.0; ranking agreement=1.0. 

- Yes. On 32 fresh simulated libraries with informative X-ray diffraction (XRD) priced at 0.25, cost-aware joint knowledge gradient (KG) achieved mean confirmed property regret of 0.00218 after charging for terminal confirmation. Property-only KG averaged 0.04979, and same-model expected improvement (EI) averaged 0.04316. The paired differences, computed as cost-aware KG minus control, were −0.04762 versus property-only KG (simultaneous interval −0.09442 to −0.00922) and −0.04098 versus EI (−0.08781 to −0.00445). Lower regret is better. The advantage over property-only KG reproduced. The earlier EI estimate also favored cost-aware KG, but its interval included zero.
- The replication matched policies on library, condition-specific seed, initial observations and budget within each price condition. Each library contributed three starts, giving 96 trajectories per policy in the cheap informative condition. All individual costs reconciled. Against the common 9.75-unit cap, cost-aware KG spent 9.745 units on average and both property-only controls spent 9.75. The intervals used paired resampling by library.
- The benefit depended on both price and information. In the cheap informative condition, cost-aware KG selected 833 XRD-only, 21 paired and 245 property-only information actions. It also beat cost-blind joint KG on confirmed regret by 0.04470 on average (simultaneous interval 0.01064 to 0.08720 lower). At informative XRD prices of 1 and 4, and at every tested price under the null, cost-aware KG selected only property assays after initialization and matched property-only KG’s confirmed regret exactly.
- An independent audit using four times as many Monte Carlo draws agreed with 99.27% of the cost-aware policy’s 1,099 cheap informative decisions, up from 93.57% in the earlier cohort. Agreement for cost-blind KG was 67.21% in the replication. Neither short-budget experiment recorded a numerical zero-KG fallback.
- The advantage was visible before terminal confirmation as well. Mean recommendation regret was 0.00514 for cost-aware KG, 0.08101 for property-only KG and 0.08088 for EI. Both paired differences favored cost-aware KG in the separate exploratory family of 18 simultaneous intervals.

## Experiment29: Does cost-aware KG still improve charged confirmed property regret when the joint Gaussian relationship is estimated from revealed pairs?

[Scientific plan](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-cost-kg-e29-v1/proposals/3024f10d5b824f5eb22ebd2802c83587/proposal.md) · [Protocol](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_program_pool/p5-cost-kg-e29-v1/p5-cost-kg-learned-joint-model-v1/protocol.md) · [Factory results analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-cost-kg-e29-v1/reviews/0001-0000.md) · [Raw response](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_program_pool/p5-cost-kg-e29-v1/p5-cost-kg-learned-joint-model-v1/runs/_campaigns/p5-cost-kg-learned-joint-model-v1/steps/0001/response.json)

Numerical runtime 118.8s; Slurm180969; 27833 virtual assay actions. Response SHA256 `b0269119b70def47eca8cfb0ddd89a20805bf4bc91869737081dc7f25568f202`.

**informative/xrd-price-0.25**

Confirmed regret means: cost_aware_joint_kg=0.009947; property_only_kg=0.011380; cost_blind_joint_kg=0.011459; same_model_ei=0.011380.
KG minus composition-only EI: —. KG minus property-only KG: -0.00143 [-0.01811, 0.00872]. KG minus initial-MAP KG: —.
KG mean spent=13.2396, unused=0.2604; XRD-only fraction of information cost=0.3648351648351648; fallback fraction=0.06962025316455696; ranking agreement=0.9580498866213152. Initial property calibration: {"coverage90": 0.7532894736842105, "rmse": 0.573677635120656, "mean_nlpd": 1.5847967961716396, "variance_floors": 0.0}.

**informative/xrd-price-1.0**

Confirmed regret means: cost_aware_joint_kg=0.011380; property_only_kg=0.011380; cost_blind_joint_kg=0.030303; same_model_ei=0.011380.
KG minus composition-only EI: —. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=18.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.004273504273504274; ranking agreement=0.9635193133047211. Initial property calibration: {"coverage90": 0.7532894736842105, "rmse": 0.573677635120656, "mean_nlpd": 1.5847967961716396, "variance_floors": 0.0}.

**informative/xrd-price-4.0**

Confirmed regret means: cost_aware_joint_kg=0.011380; property_only_kg=0.011380; cost_blind_joint_kg=0.056114; same_model_ei=0.011380.
KG minus composition-only EI: —. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=36.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.00625; ranking agreement=1.0. Initial property calibration: {"coverage90": 0.7532894736842105, "rmse": 0.573677635120656, "mean_nlpd": 1.5847967961716396, "variance_floors": 0.0}.

**null/xrd-price-0.25**

Confirmed regret means: cost_aware_joint_kg=0.017377; property_only_kg=0.000786; cost_blind_joint_kg=0.004227; same_model_ei=0.000490.
KG minus composition-only EI: —. KG minus property-only KG: 0.01659 [0.00278, 0.03693]. KG minus initial-MAP KG: —.
KG mean spent=13.3203, unused=0.1797; XRD-only fraction of information cost=0.2182603997839006; fallback fraction=0.032981530343007916; ranking agreement=0.9549795361527967. Initial property calibration: {"coverage90": 0.7949561403508772, "rmse": 0.20500103115717205, "mean_nlpd": 0.1686287019746582, "variance_floors": 0.0}.

**null/xrd-price-1.0**

Confirmed regret means: cost_aware_joint_kg=0.000943; property_only_kg=0.000786; cost_blind_joint_kg=0.003229; same_model_ei=0.000490.
KG minus composition-only EI: —. KG minus property-only KG: 0.00016 [0.00000, 0.00078]. KG minus initial-MAP KG: —.
KG mean spent=18.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.029411764705882353; ranking agreement=0.9805194805194806. Initial property calibration: {"coverage90": 0.7949561403508772, "rmse": 0.20500103115717205, "mean_nlpd": 0.1686287019746582, "variance_floors": 0.0}.

**null/xrd-price-4.0**

Confirmed regret means: cost_aware_joint_kg=0.000786; property_only_kg=0.000786; cost_blind_joint_kg=0.013493; same_model_ei=0.000490.
KG minus composition-only EI: —. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=36.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.029166666666666667; ranking agreement=1.0. Initial property calibration: {"coverage90": 0.7949561403508772, "rmse": 0.20500103115717205, "mean_nlpd": 0.1686287019746582, "variance_floors": 0.0}.

- The fitted-model comparison matched all four methods on library, condition, start, six revealed property/XRD pairs, and measurement budget. The audit records library-specific truth, start, and control seeds. At XRD prices 0.25, 1, and 4, the total budgets were 13.5, 18, and 36 units, respectively, leaving six units after initialization at every price. All individual costs reconciled. The uncertainty estimates used paired resampling of the 32 independent libraries across 2,304 simulated trajectories.
- With the relationship estimated from six pairs, the results do not establish that cheap informative XRD improves best-observed property regret after charged confirmation. At price 0.25, mean regret was 0.00995 for cost-aware joint KG and 0.01138 for both property-only KG and same-model expected improvement (EI). The difference against each was −0.00143, with a simultaneous interval of [−0.01811, 0.00872]. The comparison with cost-blind joint KG also included zero. At prices 1 and 4, all three cost-aware and property-only methods had identical observed confirmed regret in the informative condition.
- Cheap uninformative XRD produced an observed disadvantage. At price 0.25, cost-aware KG selected 404 XRD-only and 31 paired information assays across 96 trajectories. Its confirmed regret exceeded property-only KG by 0.01659 [0.00278, 0.03693] and EI by 0.01689 [0.00288, 0.03715]. The separate exploratory analysis also found worse recommendations before confirmation against both controls.
- Cost awareness retained an advantage over cost-blind joint KG when XRD was expensive. At price 4, cost-aware KG selected only property assays after initialization. Its confirmed regret was lower than cost-blind KG by 0.04473 in the informative condition and 0.01271 under the null. Both simultaneous intervals excluded zero. Property-only KG matched cost-aware KG in both conditions.
- Cheap informative XRD had improved confirmed regret over property-only KG in two earlier short-budget cohorts with a known Gaussian relationship. In the 32-library replication, the difference was −0.04762 [−0.09442, −0.00922]. The fitted-model run used different library seeds and six initial pairs instead of three, so the change in observed benefit cannot be attributed to fitting alone.
- The fitted model’s nominal 90% initial property intervals covered 75.3% of outcomes in the informative condition and 79.5% under the null. At price 0.25, independent higher-precision checks agreed with cost-aware KG’s assay choice on 95.8% and 95.5% of non-fallback decisions, respectively. Those checks excluded 66 informative and 25 null decisions that used a zero-score fallback.

## Experiment30: Does integrating uncertainty over a declared finite joint-model prior improve KG decisions relative to collapsing that posterior or using property-only EI?

[Scientific plan](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-cost-kg-e30-v2/proposals/41f967bf9ee14299a537f61c0934a0b0/proposal.md) · [Protocol](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_program_pool/p5-cost-kg-e30-v2/p5-cost-kg-finite-model-kg-v2/protocol.md) · [Factory results analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-cost-kg-e30-v2/reviews/0001-0000.md) · [Raw response](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_program_pool/p5-cost-kg-e30-v2/p5-cost-kg-finite-model-kg-v2/runs/_campaigns/p5-cost-kg-finite-model-kg-v2/steps/0001/response.json)

Numerical runtime 219.8s; Slurm180991; 14802 virtual assay actions. Response SHA256 `bd24e6a75bb94104796a2ad90fca3667b007e84c316e5fbdb3a3056c110223ef`.

**informative/xrd-price-0.25**

Confirmed regret means: cost_aware_joint_kg=0.000000; property_only_kg=0.000000; cost_blind_joint_kg=0.000000; same_model_ei=0.000000; composition_only_ei=0.000000; map_joint_kg=0.000000.
KG minus composition-only EI: 0.00000 [0.00000, 0.00000]. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: 0.00000 [0.00000, 0.00000].
KG mean spent=13.1458, unused=0.3542; XRD-only fraction of information cost=0.24103139013452915; fallback fraction=0.09399477806788512; ranking agreement=0.8126801152737753. Initial property calibration: {"coverage90": 0.9046052631578947, "rmse": 0.4811126647902036, "mean_nlpd": 0.7099015442805529, "variance_floors": 0.0}.

**informative/xrd-price-1.0**

Confirmed regret means: cost_aware_joint_kg=0.000000; property_only_kg=0.000000; cost_blind_joint_kg=0.000000; same_model_ei=0.000000; composition_only_ei=0.000000; map_joint_kg=0.000000.
KG minus composition-only EI: 0.00000 [0.00000, 0.00000]. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: 0.00000 [0.00000, 0.00000].
KG mean spent=18.0000, unused=0.0000; XRD-only fraction of information cost=0.0125; fallback fraction=0.075; ranking agreement=0.9324324324324325. Initial property calibration: {"coverage90": 0.9046052631578947, "rmse": 0.4811126647902036, "mean_nlpd": 0.7099015442805529, "variance_floors": 0.0}.

**null/xrd-price-0.25**

Confirmed regret means: cost_aware_joint_kg=0.001946; property_only_kg=0.000489; cost_blind_joint_kg=0.000489; same_model_ei=0.000489; composition_only_ei=0.000000; map_joint_kg=0.003015.
KG minus composition-only EI: 0.00195 [0.00000, 0.00973]. KG minus property-only KG: 0.00146 [0.00000, 0.00729]. KG minus initial-MAP KG: -0.00107 [-0.01263, 0.00583].
KG mean spent=13.3854, unused=0.1146; XRD-only fraction of information cost=0.02771855010660981; fallback fraction=0.08267716535433071; ranking agreement=0.927038626609442. Initial property calibration: {"coverage90": 0.956140350877193, "rmse": 0.19990537625804058, "mean_nlpd": -0.15779678791503962, "variance_floors": 0.0}.

**null/xrd-price-1.0**

Confirmed regret means: cost_aware_joint_kg=0.000489; property_only_kg=0.000489; cost_blind_joint_kg=0.000489; same_model_ei=0.000489; composition_only_ei=0.000000; map_joint_kg=0.000489.
KG minus composition-only EI: 0.00049 [0.00000, 0.00245]. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: 0.00000 [0.00000, 0.00000].
KG mean spent=18.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.0875; ranking agreement=0.9041095890410958. Initial property calibration: {"coverage90": 0.956140350877193, "rmse": 0.19990537625804058, "mean_nlpd": -0.15779678791503962, "variance_floors": 0.0}.

- Integrating uncertainty over the finite prior changed assay choices but showed no improvement in confirmed best-observed property regret over either MAP KG, which retained the most probable model, or property-only expected improvement (EI). With informative XRD, all six methods reached zero confirmed regret at both tested XRD prices, 0.25 and 1.0. The primary endpoint had no room to distinguish them. Preconfirmation recommendation regret was also zero for the mixture, MAP KG, and both EI controls in those cells.
- The comparison matched six starting locations and registered library, start, and control seeds across methods within each condition and price. All 1,152 trajectories completed across 16 independent libraries with three starts each. The cost audit reconciled every trajectory against a common budget within each price, including charged confirmation. Four methods shared the initial joint posterior. MAP KG collapsed that posterior, while composition-only EI bought only properties and could spend the saved XRD cost on additional property measurements.
- With uninformative XRD at price 0.25, the mixture had slightly lower mean confirmed regret than MAP KG. The mixture-minus-MAP difference was −0.00107, with a simultaneous interval of [−0.01263, 0.00583]. The mixture had slightly higher regret than same-model property-only EI, +0.00146 [0, 0.00729], and composition-only EI, +0.00195 [0, 0.00973]. Every interval included zero. At price 1.0, the mixture tied MAP KG and same-model EI, and its difference from composition-only EI was +0.00049 [0, 0.00245].
- At price 0.25, the mixture bought 215 XRD-only and 5 paired assays in the informative condition, compared with 302 and 23 for MAP KG. Under the null, those counts fell to 26 and 0 for the mixture and 39 and 5 for MAP KG. Thus, integrating model uncertainty reduced spectral purchases in both conditions. The regret comparisons leave the value of those savings unresolved.

## Experiment31: Does retaining finite loading uncertainty help at an early charged budget before MAP KG and EI reach the regret floor?

[Scientific plan](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-cost-kg-e31-v1/proposals/94717d9d98c245ce8ec4c0a2876ac74a/proposal.md) · [Protocol](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_program_pool/p5-cost-kg-e31-v1/p5-cost-kg-finite-model-early-window-v1/protocol.md) · [Factory results analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-cost-kg-e31-v1/reviews/0001-0000.md) · [Raw response](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_program_pool/p5-cost-kg-e31-v1/p5-cost-kg-finite-model-early-window-v1/runs/_campaigns/p5-cost-kg-finite-model-early-window-v1/steps/0001/response.json)

Numerical runtime 308.0s; Slurm181009; 7789 virtual assay actions. Response SHA256 `2006bcf906ccea2d2ca75146cbd8ae65f6ca3c9a129d1ef6f6578ed50328ddf1`.

**informative/xrd-price-0.25**

Confirmed regret means: cost_aware_joint_kg=0.070291; property_only_kg=0.146722; cost_blind_joint_kg=0.167805; same_model_ei=0.137834; composition_only_ei=0.175043; map_joint_kg=0.081227.
KG minus composition-only EI: -0.10475 [-0.25041, 0.05906]. KG minus property-only KG: -0.07643 [-0.26079, 0.11652]. KG minus initial-MAP KG: -0.01094 [-0.07490, 0.02939].
KG mean spent=6.7083, unused=0.0417; XRD-only fraction of information cost=0.5957446808510638; fallback fraction=0.0; ranking agreement=0.9389312977099237. Initial property calibration: {"coverage90": 0.8787878787878788, "rmse": 0.7406265758992374, "mean_nlpd": 1.1836998357147739, "variance_floors": 0.0}.

**informative/xrd-price-1.0**

Confirmed regret means: cost_aware_joint_kg=0.148039; property_only_kg=0.148039; cost_blind_joint_kg=0.221331; same_model_ei=0.137834; composition_only_ei=0.024147; map_joint_kg=0.156274.
KG minus composition-only EI: 0.12389 [0.00651, 0.30467]. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: -0.00823 [-0.05158, 0.00833].
KG mean spent=9.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.0; ranking agreement=0.9479166666666666. Initial property calibration: {"coverage90": 0.8787878787878788, "rmse": 0.7406265758992374, "mean_nlpd": 1.1836998357147739, "variance_floors": 0.0}.

**null/xrd-price-0.25**

Confirmed regret means: cost_aware_joint_kg=0.046547; property_only_kg=0.029601; cost_blind_joint_kg=0.053953; same_model_ei=0.021539; composition_only_ei=0.031539; map_joint_kg=0.060145.
KG minus composition-only EI: 0.01501 [-0.00949, 0.05120]. KG minus property-only KG: 0.01695 [0.00000, 0.05081]. KG minus initial-MAP KG: -0.01360 [-0.04398, 0.01772].
KG mean spent=6.7396, unused=0.0104; XRD-only fraction of information cost=0.2879581151832461; fallback fraction=0.0; ranking agreement=0.9382022471910112. Initial property calibration: {"coverage90": 0.9659090909090909, "rmse": 0.37143137274654525, "mean_nlpd": 0.5468804327512191, "variance_floors": 0.0}.

**null/xrd-price-1.0**

Confirmed regret means: cost_aware_joint_kg=0.029601; property_only_kg=0.029601; cost_blind_joint_kg=0.035942; same_model_ei=0.021539; composition_only_ei=0.000000; map_joint_kg=0.026251.
KG minus composition-only EI: 0.02960 [0.00000, 0.10213]. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: 0.00335 [-0.00277, 0.01952].
KG mean spent=9.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.0; ranking agreement=0.9791666666666666. Initial property calibration: {"coverage90": 0.9659090909090909, "rmse": 0.37143137274654525, "mean_nlpd": 0.5468804327512191, "variance_floors": 0.0}.

- An advantage from retaining finite loading uncertainty remains unresolved. With informative XRD priced at 0.25, mean confirmed property regret was 0.0703 for finite-mixture KG and 0.0812 for KG using the single most probable loading model (MAP). The mixture-minus-MAP difference was −0.0109, with a simultaneous interval of [−0.0749, 0.0294]. The difference against same-model expected improvement (EI) was −0.0675 [−0.2025, 0.0702]. Both controls had room to improve at this early budget.
- The comparison matched three starting locations per trajectory across methods, with three starts on each of 16 independent simulated libraries. The audit recorded library, start and control seeds and reconciled costs for all 1,152 trajectories. Within each price condition, methods had the same total allowance, including initialization and terminal confirmation: 6.75 units at price 0.25 and 9 at price 1. Four methods shared the initial joint posterior. MAP collapsed that posterior, while composition-only EI bought only properties.
- Accounting for assay price helped when informative XRD was cheap. Cost-aware KG reduced mean confirmed regret by 0.0975 relative to cost-blind KG using the same mixture [−0.2161, −0.0116]. This was the only one of five primary contrasts in that condition whose simultaneous interval excluded zero. All five preconfirmation recommendation intervals included zero in their separate exploratory family.
- At XRD price 1, cost-aware KG bought only properties after initialization and matched property-only KG exactly on confirmed regret under both informative and null truth. Under informative truth, composition-only EI achieved lower regret, 0.0241 versus 0.1480, a KG-minus-EI difference of +0.1239 [0.0065, 0.3047]. By foregoing initial spectra, composition-only EI could make five follow-up property queries per trajectory at the same total cost. Cost-aware KG made two.
- Cost-aware KG bought 224 XRD-only follow-up assays under cheap informative truth and 110 under cheap null truth. Under the null, its mean confirmed regret exceeded property-only KG by 0.0169 [0.0000, 0.0508]. The interval includes both a tie and a cost to buying uninformative spectra.

## Experiment32: Can a conditional fitted joint-Gaussian cost-aware KG policy improve nonlinear Synthetic D property optimization after all initial and follow-up XRD costs are charged?

[Scientific plan](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-cost-kg-e32-v1/proposals/c9d2bdac8c754da4baa814cb43331ba9/proposal.md) · [Protocol](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_program_pool/p5-cost-kg-e32-v1/p5-cost-kg-synthetic-d-readiness-v1/protocol.md) · [Factory results analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-cost-kg-e32-v1/reviews/0001-0000.md) · [Raw response](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_program_pool/p5-cost-kg-e32-v1/p5-cost-kg-synthetic-d-readiness-v1/runs/_campaigns/p5-cost-kg-synthetic-d-readiness-v1/steps/0001/response.json)

Numerical runtime 44.6s; Slurm181014; 12173 virtual assay actions. Response SHA256 `079496303bf62e598c10a3b92fd78b70489374c94495d5040eb9cfe5734e85a1`.

**native/xrd-price-0.25**

Confirmed regret means: cost_aware_joint_kg=0.184070; property_only_kg=0.106760; cost_blind_joint_kg=0.097889; same_model_ei=0.109648; composition_only_ei=0.091741.
KG minus composition-only EI: 0.09233 [-0.01756, 0.22697]. KG minus property-only KG: 0.07731 [-0.01880, 0.19469]. KG minus initial-MAP KG: —.
KG mean spent=13.1562, unused=0.3438; XRD-only fraction of information cost=0.10626398210290827; fallback fraction=0.07876712328767123; ranking agreement=0.9479553903345725. Initial property calibration: {"coverage90": 0.35964912280701755, "rmse": 0.21307898744315898, "mean_nlpd": 18.898834798008313, "variance_floors": 0.0}.

**native/xrd-price-1.0**

Confirmed regret means: cost_aware_joint_kg=0.106760; property_only_kg=0.106760; cost_blind_joint_kg=0.139532; same_model_ei=0.109648; composition_only_ei=0.015703.
KG minus composition-only EI: 0.09106 [0.02209, 0.19654]. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=18.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.18143459915611815; ranking agreement=0.9587628865979382. Initial property calibration: {"coverage90": 0.35964912280701755, "rmse": 0.21307898744315898, "mean_nlpd": 18.898834798008313, "variance_floors": 0.0}.

**null/xrd-price-0.25**

Confirmed regret means: cost_aware_joint_kg=0.186245; property_only_kg=0.094890; cost_blind_joint_kg=0.124389; same_model_ei=0.094890; composition_only_ei=0.091741.
KG minus composition-only EI: 0.09450 [0.02834, 0.16754]. KG minus property-only KG: 0.09135 [0.01987, 0.17420]. KG minus initial-MAP KG: —.
KG mean spent=13.1875, unused=0.3125; XRD-only fraction of information cost=0.16666666666666666; fallback fraction=0.11641791044776119; ranking agreement=0.9695945945945946. Initial property calibration: {"coverage90": 0.4144736842105263, "rmse": 0.21075221013046863, "mean_nlpd": 20.572863243947012, "variance_floors": 0.0}.

**null/xrd-price-1.0**

Confirmed regret means: cost_aware_joint_kg=0.103445; property_only_kg=0.094890; cost_blind_joint_kg=0.121835; same_model_ei=0.094890; composition_only_ei=0.015703.
KG minus composition-only EI: 0.08774 [0.02207, 0.19007]. KG minus property-only KG: 0.00855 [0.00000, 0.04277]. KG minus initial-MAP KG: —.
KG mean spent=18.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.16317991631799164; ranking agreement=0.975. Initial property calibration: {"coverage90": 0.4144736842105263, "rmse": 0.21075221013046863, "mean_nlpd": 20.572863243947012, "variance_floors": 0.0}.

- The fitted cost-aware knowledge gradient (KG) policy showed no improvement in confirmed best-observed property regret in any tested Synthetic D condition. At XRD price 1, composition-only expected improvement (EI) achieved lower regret with both native and null spectra. At price 0.25, the native result was inconclusive, while the null result favored the property-only controls.
- The comparison matched six starting compositions across five policies, with three starts on each of 16 independently seeded libraries. Native and null conditions shared property realizations and starts. Within each price, all arms had the same total budget, 13.5 units at price 0.25 and 18 at price 1. All costs reconciled, including initialization and terminal confirmation. Four arms shared the initial joint posterior. Composition-only EI bought only properties, so its comparison measures the whole policy, including the cost of obtaining initial spectra.
- With native spectra at price 0.25, mean confirmed regret was 0.1841 for cost-aware KG, 0.0917 for composition-only EI, 0.0979 for cost-blind KG, 0.1068 for property-only KG and 0.1096 for same-model EI. All four simultaneous intervals for KG minus control included zero. The difference versus composition-only EI was +0.0923 [−0.0176, +0.2270]. Before confirmation, KG had higher recommendation regret than all four controls, with each interval above zero in the separate exploratory family.
- With null spectra at price 0.25, cost-aware KG made 150 XRD-only and 10 paired follow-up purchases across 48 trajectories. Its confirmed regret exceeded both property-only KG and same-model EI by 0.0914 [0.0199, 0.1742]. These controls shared the initial fitted posterior, so the deficit persisted even after matching the initial spectral cost. The contrast with cost-blind KG remained inconclusive.
- At price 1, cost-aware KG exceeded composition-only EI in confirmed regret by 0.0911 [0.0221, 0.1965] with native spectra and 0.0877 [0.0221, 0.1901] with null spectra. In the native condition, it bought just three paired follow-ups, bought no XRD-only follow-ups and exactly matched property-only KG on confirmed regret. Composition-only EI used its budget for 11 follow-up property measurements per trajectory, compared with five for property-only KG after paired initialization.
- The fitted joint model's nominal 90% initial property intervals covered 36.0% of held-out values with native spectra and 41.4% with null spectra. No initial encoder rank fallbacks occurred. Independent higher-precision checks agreed with 94.8–97.5% of the cost-aware arm's non-fallback choices across conditions. The audit excluded zero-KG fallback decisions, which accounted for 7.9–18.1% of that arm's choices.
- Cheap informative XRD reduced confirmed regret versus property-only KG in two short-budget experiments with a known Gaussian model. With a six-pair plug-in fit on a different Gaussian cohort, the informative contrast included zero and cheap null XRD increased regret versus property-only KG. The known-model benefit therefore has narrower support than a claim about fitted policies on nonlinear Synthetic D.

## Experiment33: Does initial-data-only covariance-aware fitting improve property calibration and the cost-aware KG policy relative to the legacy joint fit and property-only EI?

[Scientific plan](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-cost-kg-e33-v1/proposals/1fd06d80043c4f1e808533696e580a3e/proposal.md) · [Protocol](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_program_pool/p5-cost-kg-e33-v1/p5-cost-kg-synthetic-d-covariance-fit-v1/protocol.md) · [Factory results analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-cost-kg-e33-v1/reviews/0001-0000.md) · [Raw response](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_program_pool/p5-cost-kg-e33-v1/p5-cost-kg-synthetic-d-covariance-fit-v1/runs/_campaigns/p5-cost-kg-synthetic-d-covariance-fit-v1/steps/0001/response.json)

Numerical runtime 157.0s; Slurm181022; 29023 virtual assay actions. Response SHA256 `d34c7c69ad2e32a2ab19c5199cd3f840ccdf85a80e4a8176eabb3e7beca9d22d`.

**native/xrd-price-0.25**

Confirmed regret means: cost_aware_joint_kg=0.098000; property_only_kg=0.094830; cost_blind_joint_kg=0.129368; same_model_ei=0.094830; composition_only_ei=0.031038; legacy_joint_kg=0.107730.
KG minus composition-only EI: 0.06696 [0.02074, 0.12237]. KG minus property-only KG: 0.00317 [0.00000, 0.00983]. KG minus initial-MAP KG: —.
KG mean spent=13.3802, unused=0.1198; XRD-only fraction of information cost=0.015474919957310566; fallback fraction=0.03909465020576132; ranking agreement=0.9507494646680942. Initial property calibration: {"coverage90": 0.8470394736842105, "rmse": 0.21316948052514859, "mean_nlpd": 5.6999691717095375, "variance_floors": 0.0}.

**native/xrd-price-1.0**

Confirmed regret means: cost_aware_joint_kg=0.094830; property_only_kg=0.094830; cost_blind_joint_kg=0.140518; same_model_ei=0.094830; composition_only_ei=0.007849; legacy_joint_kg=0.100172.
KG minus composition-only EI: 0.08698 [0.04057, 0.14433]. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=18.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.04411764705882353; ranking agreement=0.9868131868131869. Initial property calibration: {"coverage90": 0.8470394736842105, "rmse": 0.21316948052514859, "mean_nlpd": 5.6999691717095375, "variance_floors": 0.0}.

**null/xrd-price-0.25**

Confirmed regret means: cost_aware_joint_kg=0.099655; property_only_kg=0.090974; cost_blind_joint_kg=0.082299; same_model_ei=0.090974; composition_only_ei=0.031038; legacy_joint_kg=0.113454.
KG minus composition-only EI: 0.06862 [0.01211, 0.13821]. KG minus property-only KG: 0.00868 [-0.03363, 0.05419]. KG minus initial-MAP KG: —.
KG mean spent=13.3359, unused=0.1641; XRD-only fraction of information cost=0.10931610123855681; fallback fraction=0.036065573770491806; ranking agreement=0.9081632653061225. Initial property calibration: {"coverage90": 0.836622807017544, "rmse": 0.2101793879827273, "mean_nlpd": 4.111009453462676, "variance_floors": 0.0}.

**null/xrd-price-1.0**

Confirmed regret means: cost_aware_joint_kg=0.090974; property_only_kg=0.090974; cost_blind_joint_kg=0.109095; same_model_ei=0.090974; composition_only_ei=0.007849; legacy_joint_kg=0.092547.
KG minus composition-only EI: 0.08312 [0.03009, 0.15560]. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=18.0000, unused=0.0000; XRD-only fraction of information cost=0.0125; fallback fraction=0.07291666666666667; ranking agreement=0.9730337078651685. Initial property calibration: {"coverage90": 0.836622807017544, "rmse": 0.2101793879827273, "mean_nlpd": 4.111009453462676, "variance_floors": 0.0}.

- Covariance-aware fitting improved initial property calibration on the same Synthetic D libraries. For nominal 90% intervals, coverage rose from 34.9% to 84.7% with native spectra and from 40.1% to 83.7% with null spectra. Prediction error also fell: native RMSE decreased from 0.248 to 0.213 and null RMSE from 0.245 to 0.210. Both conditions still fell short of nominal coverage.
- The comparison matched six initial candidate locations across methods, with three starts on each of 32 independent libraries and registered seeds for library generation, starts and controls. All 2,304 trajectories completed. Within each XRD price, methods had the same total budget, including initialization and terminal confirmation: 13.5 units at price 0.25 and 18 units at price 1. The four main joint-model arms shared the initial posterior. Composition-only expected improvement (EI) bought only properties, so it could afford more property measurements.
- Better calibration did not establish lower confirmed regret than legacy knowledge gradient (KG). All four mean differences favored covariance-aware KG, but every simultaneous interval included zero. With native spectra, the new-minus-legacy differences were −0.0097 [−0.0804, 0.0533] at price 0.25 and −0.0053 [−0.0767, 0.0545] at price 1. The intervals allow both benefit and harm.
- Composition-only EI achieved lower confirmed regret in all four conditions. At XRD prices 0.25 and 1, respectively, covariance-aware KG’s excess regret was 0.0670 [0.0207, 0.1224] and 0.0870 [0.0406, 0.1443] with native spectra, and 0.0686 [0.0121, 0.1382] and 0.0831 [0.0301, 0.1556] with null spectra. All four simultaneous intervals exclude zero. Preconfirmation recommendation regret also favored composition-only EI in its separate exploratory interval family.
- Against EI that shared KG’s initial spectral data and joint model but bought only properties afterward, the confirmed-regret difference was exactly zero at price 1 in both conditions. At price 0.25, KG’s excess regret was 0.0032 [0, 0.0098] with native spectra and 0.0087 [−0.0336, 0.0542] with null spectra. Cost awareness did help against cost-blind KG with native spectra at price 1, reducing regret by 0.0457 [0.0065, 0.1290].

## Experiment34: Does letting KG decide whether to buy XRD from a property-only start avoid the cost penalty of forced paired initialization under a finite joint-model prior?

[Scientific plan](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-cost-kg-e34-v1/proposals/58727efd55c64698be31219c19b94284/proposal.md) · [Protocol](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_program_pool/p5-cost-kg-e34-v1/p5-cost-kg-adaptive-initial-modalities-v1/protocol.md) · [Factory results analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-cost-kg-e34-v1/reviews/0001-0000.md) · [Raw response](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_program_pool/p5-cost-kg-e34-v1/p5-cost-kg-adaptive-initial-modalities-v1/runs/_campaigns/p5-cost-kg-adaptive-initial-modalities-v1/steps/0001/response.json)

Numerical runtime 794.5s; Slurm181030; 17690 virtual assay actions. Response SHA256 `9b3ce4193e01bde2f0ce2b2a5512ce476df9d3cc9629cd6986c64d2edd4c4eba`.

**informative/xrd-price-0.25**

Confirmed regret means: cost_aware_joint_kg=0.124424; property_only_kg=0.169273; cost_blind_joint_kg=0.142275; same_model_ei=0.136409; composition_only_ei=0.136409; forced_paired_kg=0.164471.
KG minus composition-only EI: -0.01198 [-0.08230, 0.04971]. KG minus property-only KG: -0.04485 [-0.14974, 0.02178]. KG minus initial-MAP KG: —.
KG mean spent=6.6016, unused=0.1484; XRD-only fraction of information cost=0.4494494494494494; fallback fraction=0.0; ranking agreement=0.8515358361774744. Initial property calibration: {"coverage90": 0.8513257575757575, "rmse": 0.8196681499270086, "mean_nlpd": 1.311803517300899, "variance_floors": 0.0}.

**informative/xrd-price-1.0**

Confirmed regret means: cost_aware_joint_kg=0.013240; property_only_kg=0.013240; cost_blind_joint_kg=0.060903; same_model_ei=0.019675; composition_only_ei=0.019675; forced_paired_kg=0.128949.
KG minus composition-only EI: -0.00644 [-0.03149, 0.00836]. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=9.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.0; ranking agreement=0.9479166666666666. Initial property calibration: {"coverage90": 0.8513257575757575, "rmse": 0.8196681499270086, "mean_nlpd": 1.311803517300899, "variance_floors": 0.0}.

**null/xrd-price-0.25**

Confirmed regret means: cost_aware_joint_kg=0.070798; property_only_kg=0.049818; cost_blind_joint_kg=0.066086; same_model_ei=0.042213; composition_only_ei=0.042213; forced_paired_kg=0.089564.
KG minus composition-only EI: 0.02858 [0.00706, 0.06024]. KG minus property-only KG: 0.02098 [0.00287, 0.05110]. KG minus initial-MAP KG: —.
KG mean spent=6.4323, unused=0.3177; XRD-only fraction of information cost=0.1905781584582441; fallback fraction=0.0; ranking agreement=0.9100817438692098. Initial property calibration: {"coverage90": 0.9947916666666666, "rmse": 0.36969705938798975, "mean_nlpd": 0.5719033869561654, "variance_floors": 0.0}.

**null/xrd-price-1.0**

Confirmed regret means: cost_aware_joint_kg=0.009575; property_only_kg=0.009575; cost_blind_joint_kg=0.020918; same_model_ei=0.007291; composition_only_ei=0.007291; forced_paired_kg=0.043997.
KG minus composition-only EI: 0.00228 [-0.00164, 0.00956]. KG minus property-only KG: 0.00000 [0.00000, 0.00000]. KG minus initial-MAP KG: —.
KG mean spent=9.0000, unused=0.0000; XRD-only fraction of information cost=0.0; fallback fraction=0.0; ranking agreement=0.9416666666666667. Initial property calibration: {"coverage90": 0.9947916666666666, "rmse": 0.36969705938798975, "mean_nlpd": 0.5719033869561654, "variance_floors": 0.0}.

- The comparison matched six policies on 32 independent simulated libraries, three seeded starts per library, and the same three initial property observations within each comparison. It completed all 2,304 trajectories, reconciled individual costs, and used a paired library bootstrap. Each policy had the same budget at a given XRD price, including terminal confirmation. Forced-paired KG also bought three initial spectra, raising its starting cost from 3 to 3.75 at price 0.25 and from 3 to 6 at price 1.
- Yes at XRD price 1. Starting with properties alone reduced mean confirmed regret relative to forced pairing by 0.1157 under informative spectra (simultaneous interval for adaptive minus forced, −0.2338 to −0.0268) and by 0.0344 under null spectra (−0.0645 to −0.0106). Both policies spent the full 9 units and chose only properties after initialization. The adaptive policy could afford five follow-up property measurements per trajectory before confirmation, versus two with forced pairing. It matched property-only KG on confirmed regret in both conditions.
- At XRD price 0.25, the advantage over forced pairing remains uncertain. Mean confirmed regret was lower with the property-only start, but both simultaneous intervals included zero. The adaptive-minus-forced difference was −0.0400 under informative spectra (−0.1380 to +0.0381) and −0.0188 under null spectra (−0.0753 to +0.0298).
- Cheap optional XRD had a measurable downside under null spectra. Across 96 trajectories, adaptive KG bought 178 XRD-only measurements and had higher confirmed regret than property-only KG by 0.0210 (simultaneous interval +0.0029 to +0.0511) and than same-model expected improvement by 0.0286 (+0.0071 to +0.0602). Under informative spectra it bought 449 XRD-only measurements and two paired assays. Its mean confirmed regret was lower than both property-only controls, but both intervals included zero.

## Experiment35: one-action recommendation-value audit

[Scientific plan](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-cost-kg-e35-v1/proposals/e2aa24c262404f3bb54b44a9220f0d45/proposal.md) · [Protocol](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_program_pool/p5-cost-kg-e35-v1/p5-cost-kg-synthetic-d-update-audit-v1/protocol.md) · [Factory analysis](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_programs/p5-cost-kg-e35-v1/reviews/0001-0000.md) · [Raw response](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/runs/_program_pool/p5-cost-kg-e35-v1/p5-cost-kg-synthetic-d-update-audit-v1/runs/_campaigns/p5-cost-kg-synthetic-d-update-audit-v1/steps/0001/response.json)

The endpoint is realized TRUE recommendation improvement per information-action cost; positive joint-minus-control favors joint KG. It differs from the full BO regret endpoint above. It does not establish global action-ranking accuracy or full-policy efficacy. Selections and independent audit estimates were committed before branch truth; each branch had exactly one information assay and optional property confirmation, with no reserve-funded EI step.

Runtime17.2s; Slurm181044; response SHA256 `dc9451992728167f243f00085d01609f9e8296134fe47562c7265a8e44b5e64b`.

- native/xrd-price-0.25/vs/property_kg: 0.000000 [0.000000, 0.000000].
- native/xrd-price-0.25/vs/property_ei: 0.000000 [0.000000, 0.000000].
- native/xrd-price-1.0/vs/property_kg: 0.000000 [0.000000, 0.000000].
- native/xrd-price-1.0/vs/property_ei: 0.000000 [0.000000, 0.000000].
- null/xrd-price-0.25/vs/property_kg: -0.043201 [-0.114041, 0.000512].
- null/xrd-price-0.25/vs/property_ei: -0.043201 [-0.114041, 0.000512].
- null/xrd-price-1.0/vs/property_kg: 0.000000 [0.000000, 0.000000].
- null/xrd-price-1.0/vs/property_ei: 0.000000 [0.000000, 0.000000].

Secondary calibration residual = independent predicted KG/c minus realized gain/c; positive means overprediction. The primary and calibration intervals form separate simultaneous families with no joint coverage claim.

**native/xrd-price-0.25**

- joint_kg: {"realized_true_gain_per_cost": 0.02877031915805386, "realized_true_raw_gain": 0.02877031915805386, "realized_model_max_gain_per_cost": 0.02877031915805386, "independent_predicted_gain_per_cost": 0.005399611620858759, "confirmed_best_observed_regret": 0.3054163969132011, "recommendation_regret": 0.3054163969132011, "spent": 8.502604166666666, "unused": 1.2473958333333333, "mode_counts": {"property": 95, "xrd": 0, "paired": 1}, "fallback_count": 0, "mean_selected_audit_se_per_cost": 1.5905497675091065e-06, "encoder_rank_fallback_fraction": 0.0, "joint_independent_ranking_agreement": 0.9895833333333334}.
- property_kg: {"realized_true_gain_per_cost": 0.02877031915805386, "realized_true_raw_gain": 0.02877031915805386, "realized_model_max_gain_per_cost": 0.028770319158053854, "independent_predicted_gain_per_cost": 0.005404742444365014, "confirmed_best_observed_regret": 0.3054163969132011, "recommendation_regret": 0.3054163969132011, "spent": 8.5, "unused": 1.25, "mode_counts": {"property": 96, "xrd": 0, "paired": 0}, "fallback_count": 0, "mean_selected_audit_se_per_cost": 0.0, "encoder_rank_fallback_fraction": 0.0, "joint_independent_ranking_agreement": 0.9895833333333334}.
- property_ei: {"realized_true_gain_per_cost": 0.02877031915805386, "realized_true_raw_gain": 0.02877031915805386, "realized_model_max_gain_per_cost": 0.028770319158053854, "independent_predicted_gain_per_cost": 0.005404742444365014, "confirmed_best_observed_regret": 0.3054163969132011, "recommendation_regret": 0.3054163969132011, "spent": 8.5, "unused": 1.25, "mode_counts": {"property": 96, "xrd": 0, "paired": 0}, "fallback_count": 0, "mean_selected_audit_se_per_cost": 0.0, "encoder_rank_fallback_fraction": 0.0, "joint_independent_ranking_agreement": 0.9895833333333334}.
- xrd_kg: {"realized_true_gain_per_cost": 0.0, "realized_true_raw_gain": 0.0, "realized_model_max_gain_per_cost": -5.204170427930421e-18, "independent_predicted_gain_per_cost": 0.00013160332655782046, "confirmed_best_observed_regret": 0.334186716071255, "recommendation_regret": 0.334186716071255, "spent": 7.75, "unused": 2.0, "mode_counts": {"property": 0, "xrd": 96, "paired": 0}, "fallback_count": 0, "mean_selected_audit_se_per_cost": 1.607603353383864e-06, "encoder_rank_fallback_fraction": 0.0, "joint_independent_ranking_agreement": 0.9895833333333334}.

**native/xrd-price-1.0**

- joint_kg: {"realized_true_gain_per_cost": 0.02877031915805386, "realized_true_raw_gain": 0.02877031915805386, "realized_model_max_gain_per_cost": 0.028770319158053854, "independent_predicted_gain_per_cost": 0.005404742444365014, "confirmed_best_observed_regret": 0.3054163969132011, "recommendation_regret": 0.3054163969132011, "spent": 13.0, "unused": 2.0, "mode_counts": {"property": 96, "xrd": 0, "paired": 0}, "fallback_count": 0, "mean_selected_audit_se_per_cost": 0.0, "encoder_rank_fallback_fraction": 0.0, "joint_independent_ranking_agreement": 1.0}.
- property_kg: {"realized_true_gain_per_cost": 0.02877031915805386, "realized_true_raw_gain": 0.02877031915805386, "realized_model_max_gain_per_cost": 0.028770319158053854, "independent_predicted_gain_per_cost": 0.005404742444365014, "confirmed_best_observed_regret": 0.3054163969132011, "recommendation_regret": 0.3054163969132011, "spent": 13.0, "unused": 2.0, "mode_counts": {"property": 96, "xrd": 0, "paired": 0}, "fallback_count": 0, "mean_selected_audit_se_per_cost": 0.0, "encoder_rank_fallback_fraction": 0.0, "joint_independent_ranking_agreement": 1.0}.
- property_ei: {"realized_true_gain_per_cost": 0.02877031915805386, "realized_true_raw_gain": 0.02877031915805386, "realized_model_max_gain_per_cost": 0.028770319158053854, "independent_predicted_gain_per_cost": 0.005404742444365014, "confirmed_best_observed_regret": 0.3054163969132011, "recommendation_regret": 0.3054163969132011, "spent": 13.0, "unused": 2.0, "mode_counts": {"property": 96, "xrd": 0, "paired": 0}, "fallback_count": 0, "mean_selected_audit_se_per_cost": 0.0, "encoder_rank_fallback_fraction": 0.0, "joint_independent_ranking_agreement": 1.0}.
- xrd_kg: {"realized_true_gain_per_cost": 0.0, "realized_true_raw_gain": 0.0, "realized_model_max_gain_per_cost": -1.3010426069826053e-18, "independent_predicted_gain_per_cost": 3.2900831634952696e-05, "confirmed_best_observed_regret": 0.334186716071255, "recommendation_regret": 0.334186716071255, "spent": 13.0, "unused": 2.0, "mode_counts": {"property": 0, "xrd": 96, "paired": 0}, "fallback_count": 0, "mean_selected_audit_se_per_cost": 4.01900838345966e-07, "encoder_rank_fallback_fraction": 0.0, "joint_independent_ranking_agreement": 1.0}.

**null/xrd-price-0.25**

- joint_kg: {"realized_true_gain_per_cost": 0.03227817665237459, "realized_true_raw_gain": 0.04298252194916471, "realized_model_max_gain_per_cost": 0.06360715570714794, "independent_predicted_gain_per_cost": 0.008306187876279028, "confirmed_best_observed_regret": 0.2867884809293361, "recommendation_regret": 0.29120419412209025, "spent": 8.364583333333334, "unused": 1.3854166666666667, "mode_counts": {"property": 72, "xrd": 24, "paired": 0}, "fallback_count": 0, "mean_selected_audit_se_per_cost": 5.126704645782973e-05, "encoder_rank_fallback_fraction": 0.0, "joint_independent_ranking_agreement": 0.9791666666666666}.
- property_kg: {"realized_true_gain_per_cost": 0.07547923156638213, "realized_true_raw_gain": 0.07547923156638213, "realized_model_max_gain_per_cost": 0.0754792315663821, "independent_predicted_gain_per_cost": 0.0053124457519517195, "confirmed_best_observed_regret": 0.25870748450487285, "recommendation_regret": 0.25870748450487285, "spent": 8.5, "unused": 1.25, "mode_counts": {"property": 96, "xrd": 0, "paired": 0}, "fallback_count": 0, "mean_selected_audit_se_per_cost": 0.0, "encoder_rank_fallback_fraction": 0.0, "joint_independent_ranking_agreement": 0.9791666666666666}.
- property_ei: {"realized_true_gain_per_cost": 0.07547923156638213, "realized_true_raw_gain": 0.07547923156638213, "realized_model_max_gain_per_cost": 0.0754792315663821, "independent_predicted_gain_per_cost": 0.0053124457519517195, "confirmed_best_observed_regret": 0.25870748450487285, "recommendation_regret": 0.25870748450487285, "spent": 8.5, "unused": 1.25, "mode_counts": {"property": 96, "xrd": 0, "paired": 0}, "fallback_count": 0, "mean_selected_audit_se_per_cost": 0.0, "encoder_rank_fallback_fraction": 0.0, "joint_independent_ranking_agreement": 0.9791666666666666}.
- xrd_kg: {"realized_true_gain_per_cost": -0.07312653303638667, "realized_true_raw_gain": -0.018281633259096666, "realized_model_max_gain_per_cost": 0.043126393500711645, "independent_predicted_gain_per_cost": 0.005138583394653829, "confirmed_best_observed_regret": 0.3326318689918643, "recommendation_regret": 0.3524683493303517, "spent": 7.854166666666667, "unused": 1.8958333333333333, "mode_counts": {"property": 0, "xrd": 96, "paired": 0}, "fallback_count": 0, "mean_selected_audit_se_per_cost": 6.942943162014215e-05, "encoder_rank_fallback_fraction": 0.0, "joint_independent_ranking_agreement": 0.9791666666666666}.

**null/xrd-price-1.0**

- joint_kg: {"realized_true_gain_per_cost": 0.07547923156638213, "realized_true_raw_gain": 0.07547923156638213, "realized_model_max_gain_per_cost": 0.0754792315663821, "independent_predicted_gain_per_cost": 0.005304595980458342, "confirmed_best_observed_regret": 0.25870748450487285, "recommendation_regret": 0.25870748450487285, "spent": 13.0, "unused": 2.0, "mode_counts": {"property": 95, "xrd": 1, "paired": 0}, "fallback_count": 0, "mean_selected_audit_se_per_cost": 3.3164534625315147e-06, "encoder_rank_fallback_fraction": 0.0, "joint_independent_ranking_agreement": 0.9895833333333334}.
- property_kg: {"realized_true_gain_per_cost": 0.07547923156638213, "realized_true_raw_gain": 0.07547923156638213, "realized_model_max_gain_per_cost": 0.0754792315663821, "independent_predicted_gain_per_cost": 0.0053124457519517195, "confirmed_best_observed_regret": 0.25870748450487285, "recommendation_regret": 0.25870748450487285, "spent": 13.0, "unused": 2.0, "mode_counts": {"property": 96, "xrd": 0, "paired": 0}, "fallback_count": 0, "mean_selected_audit_se_per_cost": 0.0, "encoder_rank_fallback_fraction": 0.0, "joint_independent_ranking_agreement": 0.9895833333333334}.
- property_ei: {"realized_true_gain_per_cost": 0.07547923156638213, "realized_true_raw_gain": 0.07547923156638213, "realized_model_max_gain_per_cost": 0.0754792315663821, "independent_predicted_gain_per_cost": 0.0053124457519517195, "confirmed_best_observed_regret": 0.25870748450487285, "recommendation_regret": 0.25870748450487285, "spent": 13.0, "unused": 2.0, "mode_counts": {"property": 96, "xrd": 0, "paired": 0}, "fallback_count": 0, "mean_selected_audit_se_per_cost": 0.0, "encoder_rank_fallback_fraction": 0.0, "joint_independent_ranking_agreement": 0.9895833333333334}.
- xrd_kg: {"realized_true_gain_per_cost": -0.018281633259096666, "realized_true_raw_gain": -0.018281633259096666, "realized_model_max_gain_per_cost": 0.010781598375177911, "independent_predicted_gain_per_cost": 0.0012846458486634573, "confirmed_best_observed_regret": 0.3326318689918643, "recommendation_regret": 0.3524683493303517, "spent": 13.104166666666666, "unused": 1.8958333333333333, "mode_counts": {"property": 0, "xrd": 96, "paired": 0}, "fallback_count": 0, "mean_selected_audit_se_per_cost": 1.7357357905035537e-05, "encoder_rank_fallback_fraction": 0.0, "joint_independent_ranking_agreement": 0.9895833333333334}.

- native/xrd-price-0.25/joint_kg/model_gain_calibration_residual: {"mean": -0.023370707537195105, "secondary_simultaneous_interval": [-0.055073405730752235, 0.001036402018967889]}.
- native/xrd-price-0.25/joint_kg/true_gain_calibration_residual: {"mean": -0.023370707537195105, "secondary_simultaneous_interval": [-0.055073405730752235, 0.0010364020189678864]}.
- native/xrd-price-0.25/property_kg/model_gain_calibration_residual: {"mean": -0.023365576713688847, "secondary_simultaneous_interval": [-0.05506700021828114, 0.001041532842474145]}.
- native/xrd-price-0.25/property_kg/true_gain_calibration_residual: {"mean": -0.02336557671368885, "secondary_simultaneous_interval": [-0.05506700021828114, 0.0010415328424741416]}.
- native/xrd-price-0.25/property_ei/model_gain_calibration_residual: {"mean": -0.023365576713688847, "secondary_simultaneous_interval": [-0.05506700021828114, 0.001041532842474145]}.
- native/xrd-price-0.25/property_ei/true_gain_calibration_residual: {"mean": -0.02336557671368885, "secondary_simultaneous_interval": [-0.05506700021828114, 0.0010415328424741416]}.
- native/xrd-price-0.25/xrd_kg/model_gain_calibration_residual: {"mean": 0.0001316033265578257, "secondary_simultaneous_interval": [1.38229608298768e-05, 0.00032744556272611293]}.
- native/xrd-price-0.25/xrd_kg/true_gain_calibration_residual: {"mean": 0.0001316033265578205, "secondary_simultaneous_interval": [1.382296082983153e-05, 0.00032744556272619]}.
- native/xrd-price-1.0/joint_kg/model_gain_calibration_residual: {"mean": -0.023365576713688847, "secondary_simultaneous_interval": [-0.05506700021828114, 0.001041532842474145]}.
- native/xrd-price-1.0/joint_kg/true_gain_calibration_residual: {"mean": -0.02336557671368885, "secondary_simultaneous_interval": [-0.05506700021828114, 0.0010415328424741416]}.
- native/xrd-price-1.0/property_kg/model_gain_calibration_residual: {"mean": -0.023365576713688847, "secondary_simultaneous_interval": [-0.05506700021828114, 0.001041532842474145]}.
- native/xrd-price-1.0/property_kg/true_gain_calibration_residual: {"mean": -0.02336557671368885, "secondary_simultaneous_interval": [-0.05506700021828114, 0.0010415328424741416]}.
- native/xrd-price-1.0/property_ei/model_gain_calibration_residual: {"mean": -0.023365576713688847, "secondary_simultaneous_interval": [-0.05506700021828114, 0.001041532842474145]}.
- native/xrd-price-1.0/property_ei/true_gain_calibration_residual: {"mean": -0.02336557671368885, "secondary_simultaneous_interval": [-0.05506700021828114, 0.0010415328424741416]}.
- native/xrd-price-1.0/xrd_kg/model_gain_calibration_residual: {"mean": 3.2900831634954003e-05, "secondary_simultaneous_interval": [3.4557402074692e-06, 8.186139066802099e-05]}.
- native/xrd-price-1.0/xrd_kg/true_gain_calibration_residual: {"mean": 3.29008316349527e-05, "secondary_simultaneous_interval": [3.4557402074578824e-06, 8.186139066804024e-05]}.
- null/xrd-price-0.25/joint_kg/model_gain_calibration_residual: {"mean": -0.0553009678308689, "secondary_simultaneous_interval": [-0.10325048387950615, -0.013892511697073198]}.
- null/xrd-price-0.25/joint_kg/true_gain_calibration_residual: {"mean": -0.023971988776095562, "secondary_simultaneous_interval": [-0.08293111972903443, 0.05610623990212988]}.
- null/xrd-price-0.25/property_kg/model_gain_calibration_residual: {"mean": -0.0701667858144304, "secondary_simultaneous_interval": [-0.14408368936375862, -0.018681812160415083]}.
- null/xrd-price-0.25/property_kg/true_gain_calibration_residual: {"mean": -0.0701667858144304, "secondary_simultaneous_interval": [-0.14408368936375862, -0.01868181216041509]}.
- null/xrd-price-0.25/property_ei/model_gain_calibration_residual: {"mean": -0.0701667858144304, "secondary_simultaneous_interval": [-0.14408368936375862, -0.018681812160415083]}.
- null/xrd-price-0.25/property_ei/true_gain_calibration_residual: {"mean": -0.0701667858144304, "secondary_simultaneous_interval": [-0.14408368936375862, -0.01868181216041509]}.
- null/xrd-price-0.25/xrd_kg/model_gain_calibration_residual: {"mean": -0.03798781010605782, "secondary_simultaneous_interval": [-0.10068442372416121, 0.0017229024559202698]}.
- null/xrd-price-0.25/xrd_kg/true_gain_calibration_residual: {"mean": 0.07826511643104049, "secondary_simultaneous_interval": [-0.0033682363246499577, 0.24965777840664993]}.
- null/xrd-price-1.0/joint_kg/model_gain_calibration_residual: {"mean": -0.07017463558592377, "secondary_simultaneous_interval": [-0.14409838928740676, -0.01868671213496446]}.
- null/xrd-price-1.0/joint_kg/true_gain_calibration_residual: {"mean": -0.07017463558592378, "secondary_simultaneous_interval": [-0.14409838928740676, -0.018686712134964464]}.
- null/xrd-price-1.0/property_kg/model_gain_calibration_residual: {"mean": -0.0701667858144304, "secondary_simultaneous_interval": [-0.14408368936375862, -0.018681812160415083]}.
- null/xrd-price-1.0/property_kg/true_gain_calibration_residual: {"mean": -0.0701667858144304, "secondary_simultaneous_interval": [-0.14408368936375862, -0.01868181216041509]}.
- null/xrd-price-1.0/property_ei/model_gain_calibration_residual: {"mean": -0.0701667858144304, "secondary_simultaneous_interval": [-0.14408368936375862, -0.018681812160415083]}.
- null/xrd-price-1.0/property_ei/true_gain_calibration_residual: {"mean": -0.0701667858144304, "secondary_simultaneous_interval": [-0.14408368936375862, -0.01868181216041509]}.
- null/xrd-price-1.0/xrd_kg/model_gain_calibration_residual: {"mean": -0.009496952526514455, "secondary_simultaneous_interval": [-0.025171105931040303, 0.00043072561398006744]}.
- null/xrd-price-1.0/xrd_kg/true_gain_calibration_residual: {"mean": 0.019566279107760123, "secondary_simultaneous_interval": [-0.0008420590811624894, 0.06241444460166248]}.

- The fitted knowledge-gradient (KG) model predicted a small benefit from an XRD-only measurement on native spectra, but the mean realized improvement in the true property of the recommendation was zero at both prices. At XRD price 0.25, the model overpredicted gain per unit cost by 0.000132 (secondary simultaneous interval [0.0000138, 0.000327]). At price 1, it overpredicted by 0.0000329 [0.00000346, 0.0000819]. The fourfold difference reflects the cost denominator. Both prices had zero mean raw gain.
- The audit compared four selectors from matched initial histories on 32 fresh simulated libraries, with three starts per library. It registered library and start seeds, committed selections before revealing branch outcomes, and reconciled all costs and receipts. Each branch took one information action. Actual spending differed by assay, and unused funds bought no additional property measurements. The 1,536 branch trajectories therefore measure one-step utility across 32 independent libraries.
- With null spectra at price 0.25, XRD-only KG predicted a gain of 0.00514 per unit cost. After measurement, the model's maximum predicted property rose by 0.04313 per unit cost, while the true property of its recommendation fell by 0.07313 per unit cost. The mean prediction error against truth was +0.07827, with a secondary simultaneous interval spanning zero [−0.00337, 0.24966]. The observed divergence leaves the magnitude and sign of systematic null-spectrum bias uncertain.
- When allowed to choose the assay, joint KG selected 95 property measurements and one paired measurement in 96 cheap-native branches, and 96 property measurements at price 1. Its realized gain per cost matched both property-only KG and expected improvement (EI) at both native prices and at null price 1. With cheap null spectra, it selected XRD alone in 24 of 96 branches and averaged 0.04320 less gain per cost than either property control. The primary simultaneous interval [−0.11404, 0.00051] includes zero.
- Independent score estimates agreed on the joint action in 98.96% of cases, and the audit recorded no fallbacks. This supports numerical reproducibility of the selected actions. In an earlier matched Synthetic D comparison, covariance-aware fitting raised native coverage of nominal 90% property intervals from 34.9% to 84.7%, yet composition-only EI achieved lower confirmed regret in all four price and spectrum conditions. Better marginal property calibration alone did not establish that XRD purchases improved decisions.

