# Experiments 26–35: Cost-aware KG: findings from Experiments26–35

<!-- research-factory:report-numbering -->
**Report coverage:** Experiments 26–35. Research experiment identifiers are separate from GitHub issue and Slurm job numbers.
<!-- /research-factory:report-numbering -->

All ten authorized experiments completed sequentially. The budget is exhausted:
10starts used,0 remaining. All ten Locust jobs completed with exit0; result
analyses completed and no controller locks remain. There were14,784 full BO
trajectories and1,536 separate one-action counterfactual audit branches, all
simulated. No physical assays or publication.

Cost-aware KG has a demonstrated proof of concept when the joint observation
model is known and informative XRD is cheap. The current fitted policy does not
yet justify replacing composition-only EI on nonlinear Synthetic D.

## Findings that change the decision

- **The acquisition can value useful cheap information.** In Experiment28's
  fresh32-library Gaussian cohort, confirmed regret was0.00218 for joint KG,
  0.04316 for same-model EI and0.04979 for property-only KG. Joint-minus-EI was
  −0.04098 with a simultaneous interval[−0.08781,−0.00445]. This is a model-correct
  Gaussian result, not material efficacy. The earlier cohort supported the
  property-only-KG contrast while its EI contrast remained inconclusive.
- **Learning the relationship is consequential.** The six-pair plug-in Gaussian
  fit lost the clear informative-XRD advantage and harmed the cheap-null case.
  Integrating over five loading hypotheses did not establish a benefit over
  MAP or EI. Those tests knew component means/scales/kernels and integrated
  only discrete loading uncertainty, not general parameters or an encoder.
- **Better marginal calibration was insufficient.** On the same32 Synthetic D
  libraries in Experiment33, covariance-aware fitting improved native90% interval
  coverage from34.9% to84.7%, lowered RMSE from0.248 to0.213 and lowered NLPD from
  34.91 to5.70. The combined fitting intervention did not establish lower BO
  regret than legacy KG. Composition-only EI won all four native/null and
  price comparisons. At cheap native XRD, KG regret was0.0980 versus0.0310 for
  composition-only EI; the paired excess was0.06696[0.02074,0.12237].
- **Forced spectral initialization is a policy choice with a cost.** In
  Experiment34's declared Gaussian-prior setting, starting with properties alone
  instead of forced pairs reduced regret at XRD price1: adaptive-minus-forced
  −0.11571[−0.23379,−0.02684] under informative truth. This compares initialization
  policies, changing early information and affordable property count together.
  It did not establish superiority over EI, and cheap null XRD still harmed
  the adaptive policy. It assumes an available score representation; it does
  not demonstrate learning PCA from zero spectra.
- **The final information-value audit found no observed native advantage.**
  On32 fresh Synthetic D libraries with3 starts, joint KG's one-action true
  recommendation gain per assay cost matched property KG and EI in the native
  cells. It chose95 property and1 paired action at price0.25, and96 property
  actions at price1. Pure XRD produced zero observed mean recommendation gain
  in both native cells, while the fitted model predicted a very small positive
  gain. Zero events in96 states do not establish exactly zero expected value;
  rare gains can be below this audit's resolution. Cheap-null joint-minus-EI
  gain per cost was−0.04320[−0.11404,0.00051], inconclusive. The audit assesses
  one action from initial states, not full-budget BO or globally optimal actions.

These results support studying KG as an information-acquisition rule, while
leaving the fitted nonlinear observation model and assay economics as obstacles
to adoption in this P5 implementation. They do not establish that UCB is the
missing ingredient, and they do not refute cost-aware KG in general.

## Scope and interpretation

The realistic tests used a composition-only25-candidate subset of the original
177-point grid, two illustrative XRD prices, initial-observed PCA and a linear
shared/private Gaussian surrogate for a nonlinear property. They are not PIMA,
full177-point validation, continuous parameter integration or physical evidence.
All initial and follow-up assays and terminal confirmation were charged.

Full BO uses confirmed best-observed regret; negative KG-minus-control favors
KG. The final diagnostic instead uses realized true recommendation improvement
per action cost; positive favors KG. It has optional confirmation but no extra
reserve-funded EI query. Actual branch spending differs, so its result is not
a matched-total-cost full BO efficacy claim.

Intervals are approximate whole-library paired bootstrap intervals, with three
starts averaged within each independent library. Multiplicity is controlled
within each experiment's stated family. There is no joint95% claim across the
adaptive ten-experiment sequence or both endpoints. Tiny or rare-event effects
and degenerate empirical intervals need particular caution; observed ties are
not a formal equivalence result.

## Verification and artifacts

The staged implementation passed39 analytical/unit checks, including Gaussian
and mixture posterior identities, likelihood reweighting and recovery after
probability underflow, effective-rank KG integration, observed-only fitting/PCA,
query receipts, budgets and counterfactual isolation. The numerical workers,
charters, protocols, manifests, proposals and result fingerprints verified.

Two orchestration versions were used. The change between Experiments33 and34
wraps the planning evidence snapshot with project context. Each job's archived
dispatch-time programs.py matched its recorded runner hash; all scientific
worker/source pins remained intact. Existing factory edits were preserved.

- [Complete per-experiment report, reviews and raw-result links](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/reports/p5-cost-kg-ten-v1.md)
- [Machine-readable aggregate](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/reports/p5-cost-kg-ten-v1.json)
- [Verification metadata](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/reports/p5-cost-kg-ten-v1-verification.json)
- [Exportable SVG figure](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/reports/figures/kg-model-and-cost-evidence.svg)

The bars in panelsA/B below are descriptive means; panelD shows simultaneous
paired intervals. Gaussian and Synthetic D raw units are deliberately separate.

![Model accuracy and assay economics](C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/reports/figures/kg-model-and-cost-evidence.png)
