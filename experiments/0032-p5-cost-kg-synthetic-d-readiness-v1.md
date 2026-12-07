# Experiment 32: p5-cost-kg-synthetic-d-readiness-v1

- Experiment number: **32**
- Experiment key: `campaign:p5-cost-kg-synthetic-d-readiness-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-cost-kg-ten-v1.md`.

Original record SHA-256: `f70d64d08f50ac37d7a68d1c3b3ce46ce82f0f68b9136bc54b9e74b01f5e68d5`.

## Experiment32: Can a conditional fitted joint-Gaussian cost-aware KG policy improve nonlinear Synthetic D property optimization after all initial and follow-up XRD costs are charged?

Scientific plan (local execution artifact) · Protocol (local execution artifact) · Factory results analysis (local execution artifact) · Raw response (local execution artifact)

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
