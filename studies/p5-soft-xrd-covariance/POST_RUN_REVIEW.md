# Experiment 127 independent post-run review

The independent results reviewer verified all 12 compute shard hashes, 640 trajectories, and 17,920 adaptive assay receipts. The 80 contextual expected-improvement paths exactly reproduced their Experiment 126 controls. They reconstructed 4,480 same-history paid-spectrum rotations and recomputed all 42 adjusted estimates and intervals and all qualification decisions independently of the primary analyzer.

Both acquisitions passed the rotation adequacy rule on all 24 starts in both measured cases. Rotating XRD changed expected improvement's next choice on 221/672 Cr–Mn–O and 181/672 Ba–Cu–S decisions on the same paid history. The changes under Thompson sampling were 63/672 and 57/672 with matched draws. The reviewer separately verified the stored zero-mean control tallies.

The measured trials failed all registered efficacy gates. The mean Cr–Mn–O terminal gain with XRD under expected improvement was 0.01729 eV [−0.04690, 0.07813]. The mean Ba–Cu–S terminal gain under Thompson sampling was 0.02738 eV [−0.03383, 0.13054]. In Ba–Cu–S, contextual recipe EI still had lower absolute terminal regret than any Thompson arm. All adjusted acquisition interactions included zero.

Synthetic D reached the optimum in all 32 intact-XRD Thompson trajectories. The adjusted lower bounds for gains versus the matched recipe, zero-mean, and rotated controls were all zero. The paired acquisition interaction also included zero. Descriptive synthetic results do not establish measured, acquisition-specific, or pairing-specific effectiveness.

The exact worker and source code passed the independent fabricated preflight. The reviewer also rebuilt the source posterior and compared five analytic RBF entries against an estimate using 50,000 seeded correlated draws. The maximum absolute difference was 0.001713. A separately calculated mixture-covariance Thompson sample selected the same recipe in its fabricated fixture. The verified launch manifest binds all six worker inputs.
