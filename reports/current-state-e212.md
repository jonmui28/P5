# P5 current state after Experiment 212

Experiment 212 audited 104 matched starts across three measured archives and eight Synthetic D libraries. The no-prior CAMEO adaptation lowered regret against both composition-only controls on Cr–Mn–O at 700 °C (evaluation 40). At least one composition-only comparator had lower regret with simultaneous interval support on Ba–Cu–S at 300 °C (mean evaluations 13–20), Ba–Cu–S at 300 °C (evaluation 40), GPSS at 400 °C (evaluation 40).

The Fe–Ga–Pd implementation audit verified that the E212 adapter reproduces CAMEO phase mapping and the phase-to-property switch on identical measured histories. The property-stage choices diverged. E212 evaluates the P5 adaptation of CAMEO. [Implementation audit](../studies/p5-cameo-archive-replay/CAMEO-IMPLEMENTATION-AUDIT.md)

The authors’ MATLAB controller is now packaged as an offline CAMEO entry point. It matched the corrected author reference on 336 of 336 next-recipe choices and all 12 uninterrupted Fe–Ga–Pd paths. The paired P5 transfer remains a separate validation stage. [Runnable reference and verification](../studies/p5-cameo-archive-replay/DIRECT-CAMEO.md)

[Numbered report](../experiments/0212-p5-cameo-archive-replay.md)
