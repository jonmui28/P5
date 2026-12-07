# Experiment 30: p5-cost-kg-finite-model-kg-v2

- Experiment number: **30**
- Experiment key: `campaign:p5-cost-kg-finite-model-kg-v2`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-cost-kg-ten-v1.md`.

Original record SHA-256: `f70d64d08f50ac37d7a68d1c3b3ce46ce82f0f68b9136bc54b9e74b01f5e68d5`.

## Experiment30: Does integrating uncertainty over a declared finite joint-model prior improve KG decisions relative to collapsing that posterior or using property-only EI?

Scientific plan (local execution artifact) · Protocol (local execution artifact) · Factory results analysis (local execution artifact) · Raw response (local execution artifact)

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
