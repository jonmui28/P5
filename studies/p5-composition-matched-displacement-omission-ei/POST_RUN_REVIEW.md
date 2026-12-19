# E190 post-run review

All 240 ordered paths, 9,600 counted observations and 1,344 common-history decisions passed replay. [Audit](independent_audit.json) · [Execution receipt](execution_receipt.json)

The original local replay identified platform-dependent exact ties. The supplementary check independently recomputed each dispersion, verified archived inputs within the fixed rounding allowance, and applied the registered exact-ranking rule to the archived dispersions. The audit checked 6720 dispersion vectors and found 8 platform weight disagreements. Every archived proposal was independently reconstructed: True.

A separate reconstruction in the Locust Python environment recovered 4 of eight disputed weight vectors and 8 of their proposals from paid prefixes. The original audit failure remains in effect. [Disputed-prefix comparison](blind_tie_comparison.json)
