# Experiment 31: p5-cost-kg-finite-model-early-window-v1

- Experiment number: **31**
- Experiment key: `campaign:p5-cost-kg-finite-model-early-window-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-cost-kg-ten-v1.md`.

Original record SHA-256: `f70d64d08f50ac37d7a68d1c3b3ce46ce82f0f68b9136bc54b9e74b01f5e68d5`.

## Experiment31: Does retaining finite loading uncertainty help at an early charged budget before MAP KG and EI reach the regret floor?

Scientific plan (local execution artifact) · Protocol (local execution artifact) · Factory results analysis (local execution artifact) · Raw response (local execution artifact)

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
