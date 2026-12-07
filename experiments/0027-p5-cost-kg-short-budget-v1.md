# Experiment 27: p5-cost-kg-short-budget-v1

- Experiment number: **27**
- Experiment key: `campaign:p5-cost-kg-short-budget-v1`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-cost-kg-ten-v1.md`.

Original record SHA-256: `f70d64d08f50ac37d7a68d1c3b3ce46ce82f0f68b9136bc54b9e74b01f5e68d5`.

## Experiment27: Does cheap informative XRD improve KG recommendation or confirmed regret before property-only methods reach the zero-regret floor?

Scientific plan (local execution artifact) · Protocol (local execution artifact) · Factory results analysis (local execution artifact) · Raw response (local execution artifact)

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
