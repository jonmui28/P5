# Experiment 192: Can acquired lattice shifts predict crossed substitution gains?

- Experiment number: **192**
- Experiment key: `study:p5-castelli-signed-lattice-interactions`
- Status: `science_complete`
- [Original report](../studies/p5-castelli-signed-lattice-interactions/FINDINGS.md)
- Original report SHA-256: `c24e7abbdd2a7d1227eb395ff9b54cd49c80747e68715ed26d85204ea30e6c38`


E192 completed 192 audited Castelli paths. Gains over the matched property-only interaction were -1.43 [-12.76, +9.91] early and +2.75 [-8.58, +14.08] at 40 in meV/atom.

Positive gains mean lower intact regret. Thirty thousand whole-grid paired resamples yielded one simultaneous confidence width across both windows and all controls. Early is the mean from counts 13–20, and final is count 40.

| Contrast | Gain | Adjusted 95% interval |
| --- | ---: | --- |
| early ordinary | -1.77 | [-13.10, +9.56] |
| early property | -1.43 | [-12.76, +9.91] |
| early reassigned | -2.30 | [-13.64, +9.03] |
| final ordinary | +3.42 | [-7.92, +14.75] |
| final property | +2.75 | [-8.58, +14.08] |
| final reassigned | +3.33 | [-8.00, +14.67] |

- Early practical gain of 20 meV/atom against both nonstructural controls is excluded. Pairing is unresolved. Reassignment was adequately active on 2/48 starts. The ten-minus-eight eligible-corner gain was -8.78 meV/atom descriptively.
  Fewer than two nonstructural intervals have lower bounds above zero.
  The ordinary point gain falls below 20 meV/atom and its interval excludes 20 meV/atom.
  The property point gain falls below 20 meV/atom and its interval excludes 20 meV/atom.
- Final practical gain of 20 meV/atom against both nonstructural controls is excluded. Pairing is unresolved. Reassignment was adequately active on 26/48 starts. The ten-minus-eight eligible-corner gain was -7.75 meV/atom descriptively.
  Fewer than two nonstructural intervals have lower bounds above zero.
  The ordinary point gain falls below 20 meV/atom and its interval excludes 20 meV/atom.
  The property point gain falls below 20 meV/atom and its interval excludes 20 meV/atom.

The starts have different recipes and starting rewards. Inference is conditional on the fixed calculated Castelli source. [Numerical results](../studies/p5-castelli-signed-lattice-interactions/summary.json) · [Independent audit](../studies/p5-castelli-signed-lattice-interactions/independent_audit.json) · [Data provenance](../studies/p5-castelli-signed-lattice-interactions/SOURCE_QUALIFICATION.md)
