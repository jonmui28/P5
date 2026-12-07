# Experiment 29: p5-cost-kg-learned-joint-model-v1

- Experiment number: **29**
- Experiment key: `campaign:p5-cost-kg-learned-joint-model-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-cost-kg-ten-v1.md`.

Original record SHA-256: `f70d64d08f50ac37d7a68d1c3b3ce46ce82f0f68b9136bc54b9e74b01f5e68d5`.

## Experiment29: Does cost-aware KG still improve charged confirmed property regret when the joint Gaussian relationship is estimated from revealed pairs?

Scientific plan (local execution artifact) · Protocol (local execution artifact) · Factory results analysis (local execution artifact) · Raw response (local execution artifact)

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
