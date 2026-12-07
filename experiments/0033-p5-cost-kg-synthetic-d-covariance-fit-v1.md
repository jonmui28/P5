# Experiment 33: p5-cost-kg-synthetic-d-covariance-fit-v1

- Experiment number: **33**
- Experiment key: `campaign:p5-cost-kg-synthetic-d-covariance-fit-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-cost-kg-ten-v1.md`.

Original record SHA-256: `f70d64d08f50ac37d7a68d1c3b3ce46ce82f0f68b9136bc54b9e74b01f5e68d5`.

## Experiment33: Does initial-data-only covariance-aware fitting improve property calibration and the cost-aware KG policy relative to the legacy joint fit and property-only EI?

Scientific plan (local execution artifact) · Protocol (local execution artifact) · Factory results analysis (local execution artifact) · Raw response (local execution artifact)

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
