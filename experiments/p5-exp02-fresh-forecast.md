# Experiment 02. Fresh-map composition-to-XRD forecasting

Does PIMA K=1 lower XRD forecast error at 10 and 20 measured pairs on fresh
softened Synthetic D maps against both Phase 1 PCA+ridge and a tuned direct
kernel ridge predictor? Experiment 01's peak-shift gate remains closed.
Earlier low-budget averages reused the Phase 1 maps and motivated this
independent-seed comparison. The factory analyst, proposer, designer and
reviewer accepted the design in proposal eb06e0b69d4c48de99365ef01749def9.

## Data and controls

Use the P4 transfer generator with fresh phase seeds 8202601 through 8202604,
the archived 177-row ternary grid and three fixed 281-channel fingerprints.
Raise the phase fractions to 0.25 and renormalize each row before mixing the
fingerprints. Forecast unshifted spectra. The staged manifest records the
versions, artifact hashes, historical seed audit and the selected row IDs.

For each map, PCG64 at phase seed plus 100000 permutes the grid. Reserve the
first 44 rows for evaluation. Use rows 44 through 63 and 64 through 83 of
the permutation as two disjoint ordered training histories. Fit each method
on the first 10 and all 20 pairs of each history. All methods receive the
same pairs and held-out compositions. The worker commits the forecast
arrays and their SHA-256 before generating the held-out target spectra.
No property labels or phase-fraction labels enter the fit or decision.

## Forecasts

- **PIMA K=1.** Freeze Phase 1's two-dimensional latent, one-component
  Gaussian prior, network and loss. Use the training spectrum mean
  and pooled centered RMS for scaling. Train with 500 Adam paired updates
  and 500 composition-student distillation updates and use seed 1701
  for every fit. Decode the student mean and restore the original scale.
- **PCA+ridge.** Use the same Phase 1 preprocessing, two PCs, Gaussian
  bandwidth 0.20 and diagonal penalty 0.01. Predict the two scores
  from raw composition fractions and invert PCA and the preprocessing.
- **Direct kernel ridge.** Predict all spectrum channels with a Gaussian
  kernel on the three raw composition fractions. Center targets using the
  fit's training mean, solve with a diagonal penalty and restore the mean.
  For each training history and budget, assign fold by zero-based row
  modulo five. Cross bandwidth multipliers 0.5, 1 and 2 with penalties
  0.0001, 0.01 and 0.1. Multiply by the median nonzero within-fold training
  distance for each fold. Choose the smallest mean validation error per
  spectrum, then prefer a larger penalty and larger multiplier for exact
  ties. Recalculate the distance median and mean on the full training
  history at the corresponding budget.

## Decision

Take the Euclidean norm of each spectrum's forecast error divided by the
norm of its true spectrum. Average the ratios over all 44 evaluated
compositions per history, then average the two history means for each map
and method at each budget. Report relative error reduction as one minus the
ratio of candidate to reference error.

Propose a property-free fusion and distillation ablation if at least three
of the same four maps give PIMA a reduction of at least 5% against both
references at both budgets. If PIMA misses, carry direct kernel ridge
forward if at least three maps give it at least 5% reduction over PCA+ridge
at both budgets. Otherwise retain PCA+ridge. A missed threshold guides model
selection for these recipes and leaves statistical equivalence unresolved.
Each map contributes one vote. Incomplete comparisons receive no
advancement decision.

One local factory replay covers 160 distinct training and 176 distinct
evaluation spectra, 720 kernel validation fits and 48 final pipelines.
The design measures one neural initialization, more tuning compute for
direct kernel ridge and scope limited to this generator. No SSH or physical
measurements are required.
