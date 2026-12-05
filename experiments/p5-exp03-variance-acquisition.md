# Experiment 03. Can variance-based selection save two XRD acquisitions?

Compare Active Learning Cohn (ALC), sequential maximin and uniform random
selection on four fresh unshifted softened Synthetic D maps. Direct Gaussian
kernel ridge was the lowest-error passive forecaster at 10 and 20 pairs
on all four Experiment 02 maps. This experiment compares selection policies
with the same forecast rule.

## Replay and forecast rule

- Use 177 canonically ordered ternary compositions, the archived three
  fingerprints and 281 XRD channels. Generate maps with P4's transfer
  code and phase seeds 8302601–8302604. Soften the phase fractions with
  power 0.25 and renormalize before mixing fingerprints.
  The four values appeared in Experiment 02 only as PCG64 row-split seeds. They are new phase-map seeds for P4's SplitMix64 generator.
- With map index i from 1 to 4, use PCG64 at 8310000 + i to reserve
  44 evaluation rows. Canonically sort the remaining 133 row IDs.
  For each start j from 1 to 2, let b = 10i + j. Use 8320000 + b to
  permute the visible pool and take the first 10 as the ordered
  initial pairs. Use 8330000 + b for the random arm and 8340000 + b
  for a tie-breaking permutation of the sorted 123 initially eligible IDs.
- All arms share the initial 10 measurements, their 123 eligible
  compositions and the 44 held-out compositions within a start. The
  integration grid contains the 123 initially eligible compositions,
  with uniform weights, at every step. Only the candidate list shrinks.
  Generate training spectra lazily after each policy commits a candidate.
  Share a cache of spectra by map and composition. Each arm receives
  only the initially measured spectra and the rows it selects.
- Tune the kernel once on the common start through the Experiment 02
  worker. Use raw ternary fractions, five deterministic folds by
  initial-history row modulo five, bandwidth multipliers 0.5, 1 and 2
  on fold training median nonzero distance and penalties 0.0001, 0.01,
  0.1. Minimize mean relative per-spectrum validation error. Break exact
  ties by larger penalty and then larger bandwidth multiplier. Recompute
  the bandwidth on all 10 initial pairs and freeze it and the effective
  diagonal penalty at that value for the entire block. Set the kernel
  amplitude to one. At each checkpoint use the mean of the arm's observed
  spectra for target centering, as in Experiment 02. Freeze this centering
  rule across arms and checkpoints.
- On cached Phase 1 map 719031, verify that the plug-in-mean GP
  prediction matches direct kernel ridge at 10, 18 and 20 pairs with
  the chosen initial bandwidth, mean convention and ridge diagonal
  at each size. Use the review tolerances of 1e-10 absolute and 1e-8
  relative. This check uses existing spectra.

## Selection policies

ALC scores candidate c by the mean over g in the fixed integration grid
of squared posterior covariance C(g,c) divided by C(c,c) plus the ridge
diagonal. It selects the largest decrease in integrated latent posterior
variance under the unit-amplitude Gaussian kernel. Treat the empirical
spectral mean as a plug-in estimate and use the fixed-kernel covariance
to score choices. With fixed kernel settings, later choices depend on
selected coordinates. Their measured intensities update the forecast.
The covariance is a design criterion on this noiseless simulator.

Maximin chooses the candidate with greatest Euclidean distance to its
nearest observed composition. Uniform random uses the block's seeded
permutation without replacement. Break exact score ties using the block's
shared tie permutation. Each arm adds one spectrum at a time to 20.
Holdout rows are outside policy tuning, integration and selection. Phase
truth and property values are outside all policy inputs.

## Scoring and advancement

Commit all forecasts before generating held-out spectra. At 10, 18 and
20 pairs, average the relative L2 forecast error across all 44 holdout
rows, then give the two start means equal weight in each map's result.
Record selection order, nearest-measured distance and integrated
posterior variance at every step. Compare ALC against both controls at
equal budgets and compare ALC at 18 with each control at 20. Report the
paired results by start and map, including direction reversals.

Advance ALC only if at least three of the same four maps meet all four
conditions. On each passing map, its 18-pair forecast error is at least
5% lower than each control's error at 18 and no greater than either
control's error at 20. End after the single replay. A result incomplete
at any checkpoint cannot establish advancement.

One local replay uses eight blocks, 24 trajectories, at most 320 training
events before cache deduplication, 176 shared evaluation spectra, 360
kernel validation fits, 56 checkpoint fits and 80 ALC scoring rounds.
Cached-data equivalence checks are separate. Physical acquisitions are zero.

## Review and sources

The factory reviewed proposal 2d75e11436df48efb3700c5373c57659. The
method for integrating variance over a reference distribution follows
the active design criterion of Cohn, Ghahramani and Jordan. The Gaussian
process implementation follows the variance reduction interpretation in
Gramacy and Lee. A distance-based maximin control tests whether ordinary
coverage achieves a similar improvement.

- [Active Learning with Statistical Models](https://proceedings.neurips.cc/paper_files/paper/1994/file/7f975a56c761db6506eca0b37ce6ec87-Paper.pdf)
- [Adaptive Design and Analysis of Supercomputer Experiments](https://arxiv.org/abs/0805.4359)
- [Minimax and maximin distance designs](https://www.sciencedirect.com/science/article/abs/pii/037837589090122B)
