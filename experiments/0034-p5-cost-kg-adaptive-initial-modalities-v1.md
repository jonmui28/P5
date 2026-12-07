# Experiment 34: p5-cost-kg-adaptive-initial-modalities-v1

- Experiment number: **34**
- Experiment key: `campaign:p5-cost-kg-adaptive-initial-modalities-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-cost-kg-ten-v1.md`.

Original record SHA-256: `f70d64d08f50ac37d7a68d1c3b3ce46ce82f0f68b9136bc54b9e74b01f5e68d5`.

## Experiment34: Does letting KG decide whether to buy XRD from a property-only start avoid the cost penalty of forced paired initialization under a finite joint-model prior?

Scientific plan (local execution artifact) · Protocol (local execution artifact) · Factory results analysis (local execution artifact) · Raw response (local execution artifact)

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
