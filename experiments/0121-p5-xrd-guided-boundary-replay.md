# Experiment 121: XRD-guided composition boundaries for Bayesian optimization

- Experiment number: **121**
- Experiment key: `study:p5-xrd-guided-boundary-replay`
- Status: `science_complete`
- [Original report](../studies/p5-xrd-guided-boundary-replay/FINDINGS.md)
- Original report SHA-256: `96eb815583d6f9340017089e94ab964238b81be57f27950a39dd3d3becc13675`

## Question and setup

Can measured XRD help a Gaussian process learn where nearby compositions should share less property information? The matched boundary models used the same candidate splits, likelihood, prior and expected improvement. Each hypothesis reduced covariance to 25% across one candidate split. The stationary option kept covariance unchanged. Only the XRD arm used its acquired structural measurements to update the split weights. A four-arm comparison included stationary composition, property-only boundary learning, XRD-informed boundary learning, and a policy with disrupted structural pairing. Every arm used 12 common counted starts and 40 total assays. Measures 13–20 describe early performance and measurement 40 is the primary endpoint.

The model considered a small bank of axis-aligned splits placed from public composition geometry. This extends E66 and E69, which supplied spatial regimes externally, and differs from E116 and E120, which added structural terms to the property covariance. The aligned software fixture increased the known split's weight from 0.145 using property alone and 0.090 using unrelated markers to 0.913 using aligned markers. All fixture kernels were positive semidefinite. Mutation of unselected data left the next choices unchanged, and a constant marker reproduced the property-only trajectory. The fixture verifies a response in the implementation.

## Measured performance

The experiment reused the exactly site-matched Ba–Cu–S XRF composition, XRD and optical direct-gap records from E83. It retained only the 300 °C wafers from each of the historical disjoint groups, yielding 132 and 88 sites. Wafer records were known context for all policies. The XRD marker was an acquired-only principal score. The independent Nb–Mo–Ta–W chemistry supplied 342 sites from one deposition and the registered E120 log (110) line width. Both archives expose measured composition as a pre-mapped candidate coordinate. They are reused development evidence. No physical phase boundary was established. [Ba–Cu–S provenance](https://github.com/jonmui28/P5/blob/156786bc425a53e2bba6db59a50661a5d9d088da/studies/p5-bacus-cross-process-search/SOURCE_QUALIFICATION.md) · [Nb–Mo–Ta–W data](https://zenodo.org/records/7115356)

| Case | Mean early regret, property only → XRD boundary | Mean regret at 40, property only → XRD boundary | XRD gain at 40, simultaneous 95% interval |
|---|---:|---:|---:|
| Ba–Cu–S A, 300 °C | 0.2165 → 0.2263 eV | 0.0242 → 0.0242 eV | 0.0000 [−0.0242, +0.0193] eV |
| Ba–Cu–S B, 300 °C | 0.0068 → 0.0071 eV | 0.0000 → 0.0000 eV | 0.0000 [0.0000, 0.0000] eV |
| Nb–Mo–Ta–W | 0.2742 → 0.3173 GPa | 0.0208 → 0.0250 GPa | −0.0042 [−0.0333, +0.0250] GPa |

Positive gain is lower regret with correctly paired XRD. Intervals are paired bootstrap intervals with a Bonferroni adjustment over 20 reported early and terminal contrasts. All three measured early and terminal direct upper bounds fall below their respective practical thresholds of 0.05 eV or GPa for this test. Property-only boundary final regret left under 0.05 of possible mean improvement on all three measured sets. Ba–Cu–S B reached the archive optimum on every start and every arm. The early window had appreciable room for improvement on Ba–Cu–S A and Nb–Mo–Ta–W.

Property-only boundary learning reduced mean terminal regret relative to the stationary model from 0.0483 to 0.0242 eV on Ba–Cu–S A and from 0.0333 to 0.0208 GPa on Nb–Mo–Ta–W. These descriptive comparisons show why the matched boundary baseline matters when attributing a gain to XRD.

The registered local swaps passed for 1, 0, and 1 of 24 starts in the three measured cases. Median changes in expected nearest-neighbor covariance multipliers were 0.0067, 0.0005 and 0.0031, respectively, below the 0.01 threshold. The weak perturbation leaves pairing attribution unresolved. The direct comparison with the identical property-only boundary model is independent of that control limitation.

The optimizer responded to XRD. Across the five cases, adding intact XRD changed total boundary weight after the 12 shared observations by 0.067 to 0.117 on average in absolute terms. The intact and property-only boundary arms took different complete paths in all 136 matched case-start settings.

## Archived synthetic stress test

The 32 archived E117 held-out families used the same property values, starting sites and matched independent control in both cells. The two cells varied whether the spatial structural marker was related to the property residual. The generator has no true axis-aligned break in property covariance. In the related cell, the XRD arm gained −0.0392 [−0.2421, +0.0618] target SD early and +0.0080 [−0.0644, +0.0742] at 40 against property-only boundary learning. Its terminal gain against the independent marker was +0.0364 [−0.0137, +0.1068] target SD. The unrelated cell gave −0.0198 [−0.1042, +0.0509] target SD at 40 against property-only boundary learning. All these comparisons remain unresolved at the registered margins.

This test completed 544 trajectories. It supplies no practical measured gain from using XRD to weight this particular split bank. The measured archives have no independently validated transition of the modeled form. The next mechanism question would be whether a reliably observed material transition changes the property covariance enough to affect sampled recipes under the same budget.
