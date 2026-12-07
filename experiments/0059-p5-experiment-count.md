# Experiment 59: Optimization at matched experiment counts

- Experiment number: **59**
- Experiment key: `study:p5-experiment-count`
- Status: `complete`

Numbering provenance: retrospective report label assigned 6 December 2026 after Experiment 55. No new run was performed.

Original publication record: `studies/p5-experiment-count/FINDINGS.md`.

Original record SHA-256: `69f5398395864a08865ea6a4a02abedd681ca595dff37a6903b7193ac6013d5d`.

This record is a build/diagnostic/preflight or a scientific study as stated below; a number does not imply a completed optimizer-efficacy experiment.




Locust job 182649 completed 70 full optimization episodes. All 299 source/input/output/resource checks and the independent audit of 70 complete trajectories passed.

**The result is a narrow synthetic improvement, without demonstrated measured-data or incremental KG benefit.** Intact paired EI and paired KG each find the pool optimum in 12/12 and 12/12 synthetic cases, respectively, versus 10/12 for composition EI. But shuffled paired EI also finds it in 12/12: the observed EI endpoint improvement cannot be attributed to intact spectral association from this control.

Intact KG and intact paired EI have identical terminal confirmed outcomes in 14/14 matched cases; this is not evidence of policy equivalence. On measured FeCoNi, mean regret is 0.021 mT for composition EI and 0.042 mT for both intact structured policies. The larger pool partly removes the complete terminal ceiling, but most cases still saturate. These results do not establish general dataset conditions for structural-information benefit.

Each episode has exactly **20 synthesis/property experiments**, including six initialization experiments, on a common **177-candidate** target-free geometric pool. There are 2 fixed starts per dataset: three clean synthetic seeds, three leading-signal seeds, and the reused measured FeCoNi archive. These are numerical replays, not new physical experiments.

Structured policies receive the selected material's spectrum and property only after committing its experiment. They do not see prospective candidate spectra in advance. Composition EI observes properties only. The KG policy uses 13 successive receipt-updated paired KG decisions at experiments 7–19 and one integrated paired-EI terminal boundary at experiment 20. This boundary is included in the 20-experiment budget; it is not pure all-steps KG or the historical one-KG-action/EI-remainder policy. There is no economic comparison, characterization-price parameter, standalone scan or extra closing experiment.

## Registered primary terminal outcomes

Regret is relative to the declared candidate-pool optimum. Values are percentages of each dataset's pool target range, averaged over starts within each dataset and equally over the three source-conditioned seeds within each synthetic family. Native synthetic units and mT are not pooled. Results are descriptive conditional cases, without physical-population intervals.

| Dataset family | Composition EI | Paired EI intact | Paired EI shuffled | Paired KG + terminal EI intact | Paired KG + terminal EI shuffled |
|---|---:|---:|---:|---:|---:|
| Clean synthetic | 0.764 | 0.000 | 0.000 | 0.000 | 0.764 |
| Leading-signal synthetic | 2.039 | 0.000 | 0.000 | 0.000 | 1.423 |
| Measured FeCoNi | 0.239 | 0.479 | 0.479 | 0.479 | 0.479 |

Negative differences below favor the first named policy. Better/tied/worse counts describe matched dataset/start cases; they are not independent physical replications.

| Family | First policy − second policy | Regret difference (percentage points of pool range) | Better / tied / worse |
|---|---|---:|---:|
| Clean synthetic | Paired EI, intact − Composition EI | -0.764 | 1 / 5 / 0 |
| Clean synthetic | Paired KG + terminal EI, intact − Composition EI | -0.764 | 1 / 5 / 0 |
| Clean synthetic | Paired KG + terminal EI, intact − Paired EI, intact | +0.000 | 0 / 6 / 0 |
| Clean synthetic | Paired EI, intact − Paired EI, shuffled | +0.000 | 0 / 6 / 0 |
| Clean synthetic | Paired KG + terminal EI, intact − Paired KG + terminal EI, shuffled | -0.764 | 1 / 5 / 0 |
| Leading-signal synthetic | Paired EI, intact − Composition EI | -2.039 | 1 / 5 / 0 |
| Leading-signal synthetic | Paired KG + terminal EI, intact − Composition EI | -2.039 | 1 / 5 / 0 |
| Leading-signal synthetic | Paired KG + terminal EI, intact − Paired EI, intact | +0.000 | 0 / 6 / 0 |
| Leading-signal synthetic | Paired EI, intact − Paired EI, shuffled | +0.000 | 0 / 6 / 0 |
| Leading-signal synthetic | Paired KG + terminal EI, intact − Paired KG + terminal EI, shuffled | -1.423 | 1 / 5 / 0 |
| Measured FeCoNi | Paired EI, intact − Composition EI | +0.239 | 0 / 1 / 1 |
| Measured FeCoNi | Paired KG + terminal EI, intact − Composition EI | +0.239 | 0 / 1 / 1 |
| Measured FeCoNi | Paired KG + terminal EI, intact − Paired EI, intact | +0.000 | 0 / 2 / 0 |
| Measured FeCoNi | Paired EI, intact − Paired EI, shuffled | +0.000 | 0 / 2 / 0 |
| Measured FeCoNi | Paired KG + terminal EI, intact − Paired KG + terminal EI, shuffled | +0.000 | 0 / 2 / 0 |

## Measured archive in native units

| Policy | Mean confirmed terminal regret (mT) |
|---|---:|
| Composition EI | 0.021000 |
| Paired EI, intact | 0.042000 |
| Paired EI, shuffled | 0.042000 |
| Paired KG + terminal EI, intact | 0.042000 |
| Paired KG + terminal EI, shuffled | 0.042000 |

## Ceiling and numerical diagnostics

0/14 distinct initial contexts contain the pool optimum. All registered cases are retained, including initial optima if present.

| Policy | Terminal pool optimum found / episodes |
|---|---:|
| Composition EI | 11 / 14 |
| Paired EI, intact | 12 / 14 |
| Paired EI, shuffled | 12 / 14 |
| Paired KG + terminal EI, intact | 12 / 14 |
| Paired KG + terminal EI, shuffled | 10 / 14 |

Across 364 registered KG decisions, 29 have all estimated gains exactly zero and 29 have an exact leading-score tie. Finite-fantasy zero estimates do not prove exact information value is zero. The registered candidate-index tie rule remains unchanged; any larger-fantasy audit is numerical diagnostics only and does not replace the policy action.

The independently seeded 128-fantasy ranking agrees with the registered 64-fantasy first choice in 24/28 KG episodes. Only the first choice is audited this way; this does not establish late-stage ranking precision.

## Complete experiment-count trajectories

![Confirmed regret through all 20 synthesis/property experiments](../studies/p5-experiment-count/experiment_count_trajectories.png)

Curves show confirmed best-observed regret at every counted experiment, including initialization. Lines are conditional family means, not confidence bands. The terminal endpoint remains experiment 20; no favorable earlier horizon is substituted after seeing results.

## Interpretation limits

The clean and leading-signal families change target dimensionality and coordinate placement together. A family difference cannot isolate either factor, establish a universal dataset condition, or demonstrate independent measured transfer. Synthetic seeds and starts depend on one reused physical source. Intact-versus-shuffled comparisons use one fixed artificial within-pool derangement, preserving the spectral multiset; this is not a population null.

Paired EI and KG share the frozen initial-only two-PC encoder and conditional empirical mixture model; actual receipts update the fitted source/property posteriors, while initial hyperparameters/encoder are fixed. The one-time 1e-8 latent covariance residual is model regularization, not calibrated physical noise. These are approximate policies, not fully Bayesian or unrestricted function-network inference. Failure of this model does not establish that structural information is intrinsically useless.

The reference optimum is the fixed target-free subset, not necessarily the full 921-row archive or a global physical optimum. Full-source ceiling gaps and unmeasured posterior recommendation quality are reported separately in records.json. The primary metric uses only properties actually observed within the 20 counted experiments.

## Evidence

- DESIGN.md, SCIENTIFIC_SPEC.json, frozen/config.json and review_approval.json.
- result/output/records.json, summary.json and pool_and_schedule.json.
- result/output/episodes/: decisions committed before receipts, initial models, full histories and curves.
- final_audit.json, trajectory_audit.json and POST_RUN_REVIEW.md.

The authorized one-block study is complete. No automatic follow-on or replacement run is authorized.
