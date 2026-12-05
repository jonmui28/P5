# P5 Experiment 01 · composition-dependent XRD peak shifts

The factory analyst, proposer, designer and reviewer selected this comparison
from the verified Phase 1 evidence. The accepted proposal is
runs/_proposals/p5-ten-experiments/f5bbed25a34b44c5ac3b2304196d4c72/proposal.json.
The experiment consumes one program slot when execution begins.

Compare zero displacement with composition-dependent translations of the
three archived fingerprints. The underlying phase fractions are held fixed.
Translations use the strongest peak FWHM of each fingerprint and the two
scaled composition coordinates. This is an artificial displaced-template
counterfactual, inspired by composition-dependent peak motion. It has no
noise or added property model. The two-arm comparison uses identical splits
and PIMA seeds. The code measures the trapezoidal edge loss before
renormalizing to the original template sum.

Before any fit, verify the control's identity, shift magnitudes, and at most
1% area loss. A centered held-out spectral energy check must find at most
1e-8 beyond two PCs in every zero arm and at least 5% in three of four
shifted maps. Failure is a scientifically reportable benchmark gate result
and ends the run before predictor comparisons.

If the gate passes, compare PCA-plus-ridge at ranks 2 and 8 with PIMA K=1.
All models use identical nested training prefixes of 10, 20 and 40 per
history and are queried using composition alone. Phase 1 preprocessing and
PIMA training are reused. Allow 144 fits across 48 conditions and four
archived maps. The maximum is 640 arm-specific virtual training spectra
and 352 reserved evaluator spectra. Training rows and evaluator rows are
in separate checksum-pinned files.

The primary checkpoint is 20 pairs. For each map and PCA rank, let the PIMA
gain be 1 minus mean PIMA NRMSE divided by mean PCA NRMSE, averaging the two
histories first. An advancement vote requires, on the same map, a passing
shifted spectral gate, a shifted gain of at least 10% against both ranks,
and a shifted-minus-zero increase of at least 5 percentage points against
both ranks. Three of four maps must vote to propose independent replication.
Otherwise the approved design stops this peak-shift line. The report also
keeps the 10- and 40-pair results and missing fits. Reused maps support a
descriptive comparison.

## Execution bundle

This local bundle has its own exact charter and does not change the Phase 1
approval, data or ledgers. Its one factory response includes all benchmark
checks, scores, comparison votes, and counts. The experiment is property
free and local. No SSH or physical measurement is required.
