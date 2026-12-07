# Experiment 26: p5-cost-kg-readiness-v1

- Experiment number: **26**
- Experiment key: `campaign:p5-cost-kg-readiness-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-cost-kg-ten-v1.md`.

Original record SHA-256: `f70d64d08f50ac37d7a68d1c3b3ce46ce82f0f68b9136bc54b9e74b01f5e68d5`.

## Experiment26: Does the conditional cost-aware joint KG implementation correctly value property/XRD/paired assays and preserve cost and endpoint accounting in a model-correct Gaussian pilot?

Scientific plan (local execution artifact) · Protocol (local execution artifact) · Factory results analysis (local execution artifact) · Raw response (local execution artifact)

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
