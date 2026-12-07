# Experiment 28: p5-cost-kg-precision-replication-v1

- Experiment number: **28**
- Experiment key: `campaign:p5-cost-kg-precision-replication-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-cost-kg-ten-v1.md`.

Original record SHA-256: `f70d64d08f50ac37d7a68d1c3b3ce46ce82f0f68b9136bc54b9e74b01f5e68d5`.

## Experiment28: Does the cheap informative-XRD advantage over property-only policies reproduce on fresh libraries with higher numerical precision?

Scientific plan (local execution artifact) · Protocol (local execution artifact) · Factory results analysis (local execution artifact) · Raw response (local execution artifact)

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
