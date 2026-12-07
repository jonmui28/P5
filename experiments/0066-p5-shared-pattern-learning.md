# Experiment 66: Learning a shared unknown spatial pattern

- Experiment number: **66**
- Experiment key: `study:p5-shared-pattern-learning`
- Status: `science_complete`
- [Original report](../studies/p5-shared-pattern-learning/FINDINGS.md)
- Original report SHA-256: `019c657ce10721d990f2bab8efbe8cf2bf97e30260f37839397c43ab5d40804a`


**The registered0.05 worthwhile shared-pattern gain is excluded by this interval in the specified setting; this is not universal structural uselessness.**

Science job184817 completed1024 full episodes across256 independent libraries, with the same351 candidates, one fixed six-point initial design and exactly20 synthesis/property experiments per arm. Supporting structure was received only after selecting the counted material.

| Policy | Mean confirmed terminal regret | Finite-pool optima found |
|---|---:|---:|
| Property-only mixture EI | 0.122650 | 194/256 |
| Shared-pattern mixture EI | 0.117283 | 197/256 |
| Independent-source null EI | 0.122650 | 194/256 |
| Known-pattern oracle EI | 0.115542 | 194/256 |

The primary contrast, shared-pattern minus property-only mixtureEI, is **-0.005367**, approximate95% interval **[-0.029920,+0.018591]**. Support requires upper<−0.05; exclusion requires lower>−0.05; otherwise the worthwhile gain remains unresolved.

The interval includes zero, leaving the sign of a smaller effect uncertain. Its lower endpoint is above−0.05, so the registered analysis excludes that predefined worthwhile mean reduction. This is not proof of exactly zero effect.

The interval is the saved20000-resample paired whole-library percentile bootstrap. It is approximate, not an exact finite-sample guarantee. The independent development cohort selected N by variance only; it is not pooled into this contrast. Full count curves remain secondary. No earlier checkpoint, subgroup or oracle ordering rescues a primary nonpass.

![Complete experiment-count curves and registered terminal contrast](../studies/p5-shared-pattern-learning/shared_pattern_results.png)

## Mechanism and controls

The fixed model makes property and source independent conditional on theta. Shared source affects property inference only by updating the two regime weights. At fixed public indices under the unconditional prior, scalar property/source pairs are independent and all cross-covariances are zero; the dependence lives in spatial vectors and their shared correlation pattern. One isolated source scalar cannot identify theta. These fixed-index prior identities do not apply automatically after conditioning or adaptive selection. In the known-theta boundary, source is redundant; in the independent-theta null, source and property-regime posteriors factorize.

The correctly factorized null retained exact property-only forecasts and complete selected trajectories. Known-pattern EI is an explicitly oracle reference, not a performance upper bound or operational competitor. All four absolute results remain visible regardless of their ordering.

Actual hidden property regimes: ell0.12 in115 libraries,ell0.45 in141. These are evaluator-only labels, never unknown-policy inputs; all initial high-confidence, adverse, tied and ceiling cases were retained.

Saved mechanism diagnostics (parameter entropy/true-label log score at initial6 and20) are explanatory, not alternative efficacy gates. Initial-six comparisons share locations; later adaptive histories can differ.

| Policy | Entropy at6 | Entropy at20 | True-pattern log score at6 | At20 |
|---|---:|---:|---:|---:|
| Property-only mixture EI | 0.6311666 | 5.42654e-05 | -0.6272669 | -5.479438e-06 |
| Shared-pattern mixture EI | 0.5602762 | 1.781446e-09 | -0.5743794 | -8.786178e-11 |
| Independent-source null EI | 0.6311666 | 5.42654e-05 | -0.6272669 | -5.479438e-06 |
| Known-pattern oracle EI | 0 | 0 | 0 | 0 |

At the shared initial-six design, source observations lowered mean pattern entropy from0.6311666 to0.5602762 and improved the evaluator-only true-pattern log score from-0.6272669 to-0.5743794. By20, property-only entropy was already5.42654e-05, versus1.78145e-09 with shared source. These descriptive changes are consistent with property labels catching up before the budget ends; they do not establish catch-up as the causal explanation for the regret result.

Shared-pattern terminal outcomes were better/tied/worse in14/233/9 libraries against property-only. The optimum was already present in30/256 unique initial library contexts; every such case and every terminal ceiling remained in the primary analysis. These are descriptive counts, not filtered efficacy comparisons.

Shared source changed the ordered full20 candidate sequence in181/256 libraries;75 sequences were identical. Of the changed sequences,158 still tied terminal regret,14 improved and9 worsened;13 ended with the same selected set in a different order. Thus the source affected actual choices, while most changed paths left the confirmed terminal best unchanged. These are descriptive counts only, not a new gate or subgroup analysis. Exact path identity applies to the independent-source null, not to shared source.

## Scope

This is a correctly specified, noiseless, scalar-source Gaussian-mixture mechanism with two known candidate kernels and one unknown pattern index. It does not calibrate real spectra, measurement noise, representation learning or physical causation. Parameter learning is not itself an optimization success. The0.05 margin is an engineering criterion in native synthetic units, not a calibrated laboratory benefit. The result applies to fixedEI and20 experiments; it is not an information-theoretic ceiling or universal dataset criterion.

CONTINUATION_FINDINGS.md preserves the original prior/resource checkpoint with scientific_admission_pass=false, its archive projection nonpass, the separately approved operational continuation and independentDEV64 variance planning. Fake/development effects were never a win-selection gate. Exact source/config/spec, independent audits, every receipt/commitment and complete histories/trajectories remain in the reviewed artifact bundle. No economics, isolated-step optimizer endpoint, new fitting, bootstrap resampling or field generation was introduced by this saved-only report.

This closes the registered study; no automatic additional cohort, parameter pair, acquisition change or follow-on job is authorized.
