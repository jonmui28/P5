# Experiment 58: Full-budget repeated KG

- Experiment number: **58**
- Experiment key: `study:p5-repeated-kg`
- Status: `complete`

Numbering provenance: retrospective report label assigned 6 December 2026 after Experiment 55. No new run was performed.

Original publication record: `studies/p5-repeated-kg/FINDINGS.md`.

Original record SHA-256: `86edbb2ab67f8d9d14f729486b5e863889a29ec7f25da113ed1b7b0f50a79e15`.

This record is a build/diagnostic/preflight or a scientific study as stated below; a number does not imply a completed optimizer-efficacy experiment.




Locust job 182110 completed with 140 complete optimization episodes. All 579 source/input/output/resource checks and the independent audit of 140 complete trajectories passed.

**The primary endpoint is ceiling-limited.** Composition EI, intact paired EI and intact repeated KG all reach zero terminal pool regret in every registered episode. Paired EI with shuffled spectra also reaches zero throughout; shuffled KG misses the optimum in four synthetic episodes. These results do not establish a terminal KG advantage or statistical equivalence of the policies.

None of the 14 distinct dataset/start contexts initially contained the pool optimum, so the terminal ties arose after paid sequential optimization. The 49-row pool and full budget nevertheless leave little terminal discrimination. The registered budget and endpoint are preserved; earlier points on the curves are not substituted as a new primary horizon.

Each episode uses 49 target-free candidate rows, six initial property observations and total measurement-cost cap 20.5. There are 2 fixed starts per dataset, three clean and three leading-signal source-conditioned synthetic datasets, and one reused measured FeCoNi archive. Every scan/property observation is paid; the KG controller recomputes after each receipt, followed only by its registered charged closing assay.

## Primary terminal regret comparisons

Values below are differences in terminal confirmed best-observed simple regret, expressed as percentage points of each finite pool's target range. Negative favors the first named policy. Equal-sized starts are averaged within each dataset, and the three synthetic seed means receive equal weights. Raw mT and synthetic units are not pooled. These are descriptive conditional results, with no physical-population intervals.

| Dataset family | XRD price | KG intact − composition | KG intact − paired EI intact | KG intact − KG shuffled | Paired EI intact − shuffled |
|---|---:|---:|---:|---:|---:|
| Clean synthetic | 0.01 | +0.000 | +0.000 | +0.000 | +0.000 |
| Clean synthetic | 0.25 | +0.000 | +0.000 | -3.546 | +0.000 |
| Leading-signal synthetic | 0.01 | +0.000 | +0.000 | -1.845 | +0.000 |
| Leading-signal synthetic | 0.25 | +0.000 | +0.000 | -3.785 | +0.000 |
| Measured FeCoNi | 0.01 | +0.000 | +0.000 | +0.000 | +0.000 |
| Measured FeCoNi | 0.25 | +0.000 | +0.000 | +0.000 | +0.000 |

## Terminal outcomes and actual measurement allocation

| Family | XRD price | Policy | Mean regret (% pool range) | Property count | XRD count | Unused cost |
|---|---:|---|---:|---:|---:|---:|
| Clean synthetic | 0.01 | Composition EI | 0.000 | 20.00 | 0.00 | 0.500 |
| Clean synthetic | 0.01 | Paired EI, intact | 0.000 | 20.00 | 20.00 | 0.300 |
| Clean synthetic | 0.01 | Paired EI, shuffled | 0.000 | 20.00 | 20.00 | 0.300 |
| Clean synthetic | 0.01 | Repeated KG, intact | 0.000 | 20.00 | 49.00 | 0.010 |
| Clean synthetic | 0.01 | Repeated KG, shuffled | 0.000 | 20.00 | 49.00 | 0.010 |
| Clean synthetic | 0.25 | Composition EI | 0.000 | 20.00 | 0.00 | 0.500 |
| Clean synthetic | 0.25 | Paired EI, intact | 0.000 | 16.00 | 16.00 | 0.500 |
| Clean synthetic | 0.25 | Paired EI, shuffled | 0.000 | 16.00 | 16.00 | 0.500 |
| Clean synthetic | 0.25 | Repeated KG, intact | 0.000 | 14.50 | 23.33 | 0.167 |
| Clean synthetic | 0.25 | Repeated KG, shuffled | 3.546 | 14.67 | 22.67 | 0.167 |
| Leading-signal synthetic | 0.01 | Composition EI | 0.000 | 20.00 | 0.00 | 0.500 |
| Leading-signal synthetic | 0.01 | Paired EI, intact | 0.000 | 20.00 | 20.00 | 0.300 |
| Leading-signal synthetic | 0.01 | Paired EI, shuffled | 0.000 | 20.00 | 20.00 | 0.300 |
| Leading-signal synthetic | 0.01 | Repeated KG, intact | 0.000 | 20.00 | 49.00 | 0.010 |
| Leading-signal synthetic | 0.01 | Repeated KG, shuffled | 1.845 | 20.00 | 49.00 | 0.010 |
| Leading-signal synthetic | 0.25 | Composition EI | 0.000 | 20.00 | 0.00 | 0.500 |
| Leading-signal synthetic | 0.25 | Paired EI, intact | 0.000 | 16.00 | 16.00 | 0.500 |
| Leading-signal synthetic | 0.25 | Paired EI, shuffled | 0.000 | 16.00 | 16.00 | 0.500 |
| Leading-signal synthetic | 0.25 | Repeated KG, intact | 0.000 | 14.67 | 22.50 | 0.208 |
| Leading-signal synthetic | 0.25 | Repeated KG, shuffled | 3.785 | 12.17 | 32.67 | 0.167 |
| Measured FeCoNi | 0.01 | Composition EI | 0.000 | 20.00 | 0.00 | 0.500 |
| Measured FeCoNi | 0.01 | Paired EI, intact | 0.000 | 20.00 | 20.00 | 0.300 |
| Measured FeCoNi | 0.01 | Paired EI, shuffled | 0.000 | 20.00 | 20.00 | 0.300 |
| Measured FeCoNi | 0.01 | Repeated KG, intact | 0.000 | 20.00 | 49.00 | 0.010 |
| Measured FeCoNi | 0.01 | Repeated KG, shuffled | 0.000 | 20.00 | 49.00 | 0.010 |
| Measured FeCoNi | 0.25 | Composition EI | 0.000 | 20.00 | 0.00 | 0.500 |
| Measured FeCoNi | 0.25 | Paired EI, intact | 0.000 | 16.00 | 16.00 | 0.500 |
| Measured FeCoNi | 0.25 | Paired EI, shuffled | 0.000 | 16.00 | 16.00 | 0.500 |
| Measured FeCoNi | 0.25 | Repeated KG, intact | 0.000 | 16.00 | 18.00 | 0.000 |
| Measured FeCoNi | 0.25 | Repeated KG, shuffled | 0.000 | 15.50 | 20.00 | 0.000 |

## Measured archive in native units

| XRD price | Policy | Terminal confirmed regret (mT) |
|---|---|---:|
| 0.01 | Composition EI | 0.000000 |
| 0.01 | Paired EI, intact | 0.000000 |
| 0.01 | Paired EI, shuffled | 0.000000 |
| 0.01 | Repeated KG, intact | 0.000000 |
| 0.01 | Repeated KG, shuffled | 0.000000 |
| 0.25 | Composition EI | 0.000000 |
| 0.25 | Paired EI, intact | 0.000000 |
| 0.25 | Paired EI, shuffled | 0.000000 |
| 0.25 | Repeated KG, intact | 0.000000 |
| 0.25 | Repeated KG, shuffled | 0.000000 |

## Numerical and cost-resolution limitations

Across 1821 registered KG decisions, 1245 have every legal action's finite-fantasy gain estimate exactly zero. There are 1229 selected-score ties. The registered cost/index tie rule still executes the policy, but scanning therefore cannot be interpreted as evidence that every purchased scan had positive information value. Estimated zero is not proof of zero exact value.

The independent larger-fantasy ranking agrees at the first decision in 53/56 KG episodes. Only the first decision was audited at the larger fantasy count; this does not establish precision of late-stage near-zero rankings. No action or result was replaced by the audit.

At XRD price 0.01, buying every spectrum in the 49-row pool costs 0.49, which fits inside the 0.50 remainder left after twenty property assays. Both cheap KG arms therefore buy all 49 spectra while still buying twenty properties. This regime does not impose a property-count opportunity cost for those extra scans. The more expensive regime changes that tradeoff.

## Full cost trajectories

![Full-budget confirmed regret versus cumulative total cost](../studies/p5-repeated-kg/cost_trajectories.png)

The curves use stepwise saved confirmed outcomes at actual paid costs. XRD-only purchases do not invent an immediate confirmed property gain. Unused fractions carry the final confirmed outcome to the cost cap. Lines are conditional means over the fixed starts/source seeds, not confidence bands.

## Scope and interpretation

The primary reference optimum is the declared target-free finite candidate pool, not the full 921-row archive. Full-source ceiling gaps are reported separately as context in records.json. Two starts and source-conditioned synthetic seeds are a resource-bounded pilot, not independent physical validation.

The XRD prices are sensitivity assumptions. The structured policies use a frozen initial two-PC encoder, empirical kernel parameters and a conditional-network mixture with paid-history updates. A fixed 1e-8 latent source-score covariance residual is added once at initially unobserved nodes; it is not physical noise. Property-only structured actions require a previously observed spectrum. This is approximate constrained repeated KG, not fully Bayesian or unrestricted KG.

KG versus paired EI changes both the acquisition criterion and the ability to allocate standalone scans, so that contrast is a repeated-policy increment, not an isolated causal effect of scan allocation. The fixed within-pool shuffle preserves the spectral multiset while disturbing its assignment to composition/property rows. A single shuffle is not a population null.

All results are complete-budget outcomes. No single-additional-measurement performance metric or advancement gate is used. Unmeasured recommendation quality remains separate from confirmed performance. No further job follows automatically.

## Evidence

- `DESIGN.md`, `SCIENTIFIC_SPEC.json`, `frozen/config.json`, `review_approval.json`.
- `result/output/records.json`, `summary.json`, `pool_and_schedule.json`.
- `result/output/episodes/`: paid receipts, decisions, model commitments and full histories.
- `final_audit.json` and `trajectory_audit.json`.
