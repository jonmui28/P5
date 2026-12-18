# Bayesian optimization with XRD-based correction of achieved composition

**No eligible source.** This replay tests whether diffraction from an already selected recipe improves subsequent choices by correcting the bulk elemental composition that assay represents. The controllable action is the published commanded composition. The achieved composition enters the property model as an uncertain input. The existing-source audit found no public calculated P5 release with the required records. [Source qualification](QUALIFICATION.md)

## Source contract

Use an existing public calculated release and existing archived fields. Pin the release, row keys, control settings, and extraction code before scoring.

| Field | Required evidence and visibility |
| --- | --- |
| Commanded composition \(x\) | Component fractions or a recipe fixed before the specimen outcome, with documented units and constituent identities. Public at selection. |
| Specimen and protocol | An exact record join across diffraction and confirmed property. Fix the calculation and processing protocol or replay within documented protocol strata. Composition is the sole controllable variable. |
| Achieved bulk composition \(z\) | Independently archived bulk elemental fractions for the same material state, capable of departing from \(x\) under the recorded protocol. Accept an explicitly released calculated composition realization when the record independently establishes its atom inventory. Pin this reference independently of the diffraction inversion and reserve it for evaluation and the exact paid-composition reference arm. |
| Diffraction \(s\) | An already published calculated pattern or published diffraction-derived measurement with a documented map to the \(z\) coordinate and readout uncertainty. Reveal after selecting the specimen. Apply deterministic extraction to the existing fields. |
| Calibration | A pre-existing, property-blind physical or release calibration for the composition-sensitive feature and its nuisance uncertainty. Freeze the mapping before playback. Exclude candidate-specific unselected geometry and outcomes. Make shared calibration equally available across arms. |
| Confirmed property \(y\) | The exact archived value for the selected specimen, in source units after the documented objective sign convention. Reveal after selection. Keep the roster optimum in the evaluator. |

Use a common one-dimensional bulk compositional contrast first. If the release independently identifies changes in bulk A relative to bulk B, set \(e\) to that signed A–B contrast, with zero total mass. A lattice parameter qualifies as a readout only if the release supplies a bulk composition calibration for the selected contrast and accounts for plausible strain, thermal, ordering, or polymorph effects. Unknown contributions along the same direction must enter the uncertainty or leave the coordinate unidentifiable. A target-phase or substitution-site composition is a separate scope with its own phase definition, independent reference, mapping to commanded composition, and mass-balance interpretation.

Use a fixed eligible roster large enough for twelve counted initial assays and forty total selections. Resolve duplicate nominal commands through a documented outcome-blind rule on source IDs and protocol. Prefer one locked specimen per command, so every arm receives the same archived outcome for the same command. Preserve confirmed outcomes on the frozen roster. A future archive with repeated specimens per command can support its own registered common counting and reveal rule.

### Existing P5 archives

| Previously reviewed archive | Eligibility finding for the correction |
| --- | --- |
| JARVIS ABO₃ in E118 | The diffraction near miss includes archived calculated patterns and formation energy. The nominal formula defines the bulk species inventory. The P5 tape supplies neither a separately realized composition nor a calibrated target-phase offset. [E118](https://github.com/jonmui28/P5/blob/main/experiments/0118-p5-jarvis-formation-energy-xrd.md) |
| Yang and Homm in E129–E131 | The known composition, relaxed geometry, and lattice references link size to recipe. Different configurations and cell lengths at a nominal recipe leave its bulk composition unchanged. [E131](https://github.com/jonmui28/P5/blob/main/experiments/0131-p5-yang-lattice-prior.md) |
| AFLOW, Li/SQS, and selenium oxides | These relaxed records vary configuration, coordination, or network retention at specified composition. The archived phase label, energy branch, or displacement does not supply an independent achieved or phase-specific composition. [AFLOW](https://github.com/jonmui28/P5/blob/main/experiments/0146-p5-aflow-pilot-selector.md) · [Li/SQS](https://github.com/jonmui28/P5/blob/main/experiments/0140-p5-sqs-observation-leverage.md) · [Selenium oxides](https://github.com/jonmui28/P5/blob/main/experiments/0136-p5-mixed-se-topology-local.md) |
| Castelli oxynitrides and Nykiel–Strachan MAX carbides | Source assembly checks ordered cell stoichiometry. The paid lattice parameter or bond length describes relaxed geometry at that stoichiometry. [Castelli qualification](https://github.com/jonmui28/P5/blob/main/studies/p5-oxynitride-strain-observation/SOURCE_QUALIFICATION.md) · [MAX qualification](https://github.com/jonmui28/P5/blob/main/studies/p5-max-donor-transfer/SOURCE_QUALIFICATION.md) |
| Garel graded alloys | The experimental release links many hardness locations to EDX composition and derived phase labels. P5 verified neither a per-site preselection composition nor a native diffraction-to-hardness crosswalk. The required source is calculated. [Garel qualification](https://github.com/jonmui28/P5/blob/main/studies/p5-garel-source-qualification/QUALIFICATION.md) |

Eligibility is a record-integrity and identifiability check. Once a source qualifies, the paired confirmed-regret replay proceeds regardless of diagnostic calibration accuracy, forecast error, early estimated drift, or one-step outcomes. The missing combination is a documented command, an independent reference for achieved bulk composition, physically calibrated same-state diffraction, and a confirmed property. [Source qualification](QUALIFICATION.md)

## Model and acquisition

For command \(x_i\), use \(z_i=x_i+e\delta_i\), with \(\delta_i\) bounded by feasible composition and \(z_i\) on the same elemental composition face. Fix the coordinate units and sign in registration. Let \(t(x)\in[-1,1]\) be the centered fraction along \(e\), scaled using public command geometry.

Define a common small bank \(h\) of drift hypotheses. Each has \(\delta_i\mid x_i,h\sim\operatorname{TruncNormal}(\beta_{0h}+\beta_{1h}t(x_i),\sigma_h^2;I(x_i))\). Use independent symmetric priors over intercept and slope values \(\{-d,0,d\}\) and residual scales \(\{d/2,d\}\). Pin \(d\) from the source's documented composition resolution and plausible deviation scale in fraction units before scoring. This can represent systematic command bias and specimen-level scatter with few paid observations.

Extract features \(m_i=M(s_i)\) for a paid sample. Use the source-supported forward likelihood \(m_i\mid z_i,x_i\sim\mathcal N(g(z_i,x_i),R_i)\), where \(R_i\) includes calibration, readout, and nuisance uncertainty. A linear calibration can use \(g(z_i,x_i)=g(x_i,x_i)+a(x_i)\delta_i\). A documented nonlinear calibration uses the same workflow. A missing feature contributes a constant likelihood. The posterior on the paid input is

\[
q_{ih}(\delta)\propto p_h(\delta\mid x_i)\,p(m_i\mid x_i+e\delta,x_i).
\]

An unselected candidate always uses \(q_{jh}=p_h(\delta\mid x_j)\), averaged over drift hypotheses updated by the paid results. Prediction receives the public command and its allowed fixed context. Input uncertainty in \(z\) and assay noise in \(y\) remain separate.

For each hypothesis, fit the same property GP to paid \(y_i\) with input uncertainty integrated over \(q_{ih}\). Keep the full public descriptor of the commanded composition in every arm. Use the common kernel \(k_\mathrm{run}((x_i,z_i),(x_j,z_j))=\tfrac12 k(x_i,x_j)+\tfrac12 k(z_i,z_j)\), where the second descriptor varies only the registered fraction and preserves public elemental identities and fixed context. The ordinary recipe model is recovered at \(z=x\). Use the same two frozen Matérn \(5/2\) length scales, outcome standardization, observation noise, and EI across arms. Approximate the achieved term using positive quadrature weights at nine equally weighted midpoint quantiles. Form

\[
\bar K_{ijh}=E[k(z_i,z_j)\mid h]\quad(i\ne j),\qquad
\bar K_{iih}=E[k(z_i,z_i)\mid h].
\]

For the diagonal, use the same draw in both arguments. Conditional on a drift hypothesis, the distinct specimen deviations are independent in this design. Average the expected achieved-input Gram matrix and the exact nominal-input Gram matrix, then add the common assay-noise term. This preserves positive semidefiniteness. Check quadrature stability and missing-readout parity before scoring a source.

Update drift and kernel weights with their common prior and paid-property marginal likelihood. The two diffraction arms multiply by the corresponding paid marginal likelihood \(p(m_i\mid x_i,h)=\int p_h(\delta\mid x_i)p(m_i\mid x_i+e\delta,x_i)\,d\delta\), once per received readout. Normalize weights in log space. In the property-only arm this factor is one, with the paid target likelihood still able to favor particular drift hypotheses. Its latent shifts describe model uncertainty. A shift shared by every recipe may be weakly identified by property alone and should retain its prior uncertainty.

Average ordinary expected improvement over possible achieved inputs for a command and over the inferred hypothesis and kernel weights. Evaluate EI at each node before averaging, against the best **confirmed paid** property. Select one eligible commanded recipe, resolving ties by canonical ID. The evaluator returns its original archived \(y\) and permitted readout. Refit on the resulting paid prefix.

## Matched policies

| Arm | Optimization inputs |
| --- | --- |
| Ordinary recipe EI | Point inputs at \(x\). Use the common public composition features, kernel family, target fitting, and EI. |
| Property-only uncertain-input EI | Same drift bank, priors, quadrature, and GP. Learn drift weights only from paid property. |
| Correctly paired XRD | Add the calibrated paid XRD likelihood to the shared uncertain-input model. |
| Reassigned XRD | Use the same likelihood and schedule. Reassign the paid residual readout relative to \(g(x,x)\), with its uncertainty, between comparable commands in the same calibrated phase and chemistry stratum. Reattach it to the recipient's nominal reference. Preserve availability and the residual multiset. Use maximum-cardinality disjoint pairs, then minimize public command distance with stable IDs. Leave unavailable or unmatched records on their corresponding fallback. |
| Direct XRD-to-property residual | Keep full nominal recipe inputs in the property GP. Fit the alternative additive model described below from the same paid readout and property schedules. This arm tests whether the diffraction helps through a direct property residual without a composition correction. |
| Exact paid \(z\) reference | Give this evaluator reference the independently archived achieved bulk composition only on previously selected rows. Use the same property model and prior for unselected inputs. Keep reference labels outside all other arms. |

For the direct residual comparator, use the same calibrated XRD features and paid mask. Project \(m_i-g(x_i,x_i)\) onto the frozen sensitivity direction of the calibration, propagating \(R_i\) and scaling the scalar by the same registered \(d\). Fit an auxiliary GP \(u(x)\) to that scalar on paid recipes using the public nominal kernel. For each signed loading \(\gamma\in\{-1,0,1\}\) with equal prior weights, model the standardized property as \(y=f(x)+\gamma u(x)+\varepsilon\), with \(f\) using the full nominal kernel. Integrating the paid-readout posterior of \(u\) gives property mean \(\gamma E[u]\) and covariance \(K_\mathrm{nominal}+\gamma^2\operatorname{Cov}(u)\) before applying the common property noise and conditioning on paid \(y\). Average EI over loading and kernel weights fitted with the common paid likelihood. This comparator can exploit calibrated XRD directly while retaining the original recipe geometry and receiving zero independent achieved-composition references. Its exact implementation and paid-input boundary are part of the independent plan review once a source qualifies.

On the same paid histories, report how often reassignment moves a readout, changes the input posterior, and changes the selected command. Include starts with little or no perturbation. Limited perturbation leaves correct-pair attribution unresolved. Implementation checks include parity between missing-XRD and property-only fits on identical histories, parity with ordinary EI at zero input uncertainty, positive semidefiniteness, and invariance to changing any unselected readout, achieved composition, or target.

## Registration and evaluation

1. Establish the source contract and record the exact row joins. Separate public commands, paid outcomes, and evaluator-only reference labels or optimum. Register the fixed drift prior, archive roster, property units, and practical margin.
2. Freeze shared composition-only starts with twelve distinct commands per history. Reuse a suitable archive panel or choose memberships deterministically from public command geometry before fitting. Count all twelve initial assays within forty total.
3. Replay all arms through assay forty. Retain the original confirmed property at each selected command. Use paired whole-start intervals within each archive. Report source lineages and apply the registered simultaneous comparison adjustment.
4. Report mean confirmed simple regret across assays 13–20 and confirmed simple regret at assay 40 versus the same evaluator-only optimum. Show absolute regret, paired gains including the direct residual comparator, and actual baseline headroom at each endpoint. Use calibration accuracy, pairing activity, and coordinate corrections as diagnostics.

## Mechanistic interpretation and prior overlap

The physical mechanism is supported if paired XRD practically reduces confirmed regret against ordinary EI and matched uncertain-input EI, improves on an active reassignment, and recovers independent achieved bulk composition offsets. Performance comparable to the direct residual arm leaves the relative value of composition correction unresolved. A correction gain over that arm strengthens input-specific attribution. The exact paid-\(z\) reference helps locate failure. A reference gain alongside weak XRD performance points toward the readout, calibration, or inferred drift. Weak reference performance in a window with headroom suggests little benefit from this input-correction model on that roster. Similar gains in the matched property-only arm support input-uncertainty modeling while leaving the incremental diffraction effect unresolved. Terminal saturation and early performance warrant separate interpretation.

E131 tested lattice and a radii prior while learning properties on fixed-formula recipes. E151 used acquired geometry to change recipe-space distances with a property-derived metric as the matched control. The present model assigns each paid assay to a distribution over its achieved composition while retaining its original commanded recipe. The Garel qualification illustrates why the specimen-level join and independent command matter. [E131](https://github.com/jonmui28/P5/blob/main/experiments/0131-p5-yang-lattice-prior.md) · [E151](https://github.com/jonmui28/P5/blob/main/experiments/0151-p5-geometry-chemistry-metric.md) · [Garel qualification](https://github.com/jonmui28/P5/blob/main/studies/p5-garel-source-qualification/QUALIFICATION.md)
