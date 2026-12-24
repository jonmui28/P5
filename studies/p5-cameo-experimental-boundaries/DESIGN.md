# Experiment 215 design

Test whether diffraction separates nearby compositions that have a sharp measured property difference missed by a composition-only GP, and whether the released CAMEO controller improves optimization when it acquires that diffraction over the course of the campaign.

## Experimental inputs

- Public NIST REMI Fe–Co–Ni benchmark. Use all 921 unique compositions and their aligned measured XRD, Kerr rotation and coercivity. Close the reported compositions to sum to one and use the measured diffraction intensities on the reported 2θ grid. The two property objectives use the same recipe IDs and spectra.
- Public CaltechDATA Bi–Cu–V dataset. Use paired measured photocurrent and diffraction-derived phase fractions for the mechanism test. A native CAMEO replay requires exact physical-sample matching with measured XRD. Diffraction from a different wafer at a similar composition fails that requirement.

## Mechanism analysis

Use same-wafer local triplets where wafer is known. Match between- and within-structure neighbor distances for each anchor, using holdout composition blocks for the GP predictions of property differences. A positive contrast is excess absolute error of the GP's predicted difference on between-structure pairs relative to matched within-structure pairs. Report raw property differences and support, block-level uncertainty and grid-offset sensitivity. Use released Bi–Cu–V phase mixtures and target-blind diffraction regimes for Fe–Co–Ni. The latter are a proxy for structural boundaries. The full maps are available for analysis only.

## Closed-loop analysis

Use 24 reproducibly sampled six-recipe initial sets from a frozen seed, matched across policies and objectives. Count all six starting observations and all later selections against a budget of 40 unique recipes. Use the verified E213 author controller with its timing wrapper, no externally supplied structure or property prior, and Equation 9 with full library size. Each callback returns only the committed recipe's measured property and diffraction. Compare to fitted composition-only GP-EI and GP-UCB using the same E213 baseline code. The UCB comparator is the standard composition GP-UCB, distinct from the additive UCB benchmark reported by Wang et al.

Primary contrasts are the per-start average simple regret over total recipe counts 10–20 and the simple regret at 40, CAMEO minus EI in native objective units, with paired bootstrap intervals over starts. CAMEO minus UCB and within-1%-of-maximum hit rates are descriptive. For a native policy stop, retain the last valid measurements and carry forward its incumbent, and report full completion and stop reasons. The native graph must be connected before running. This is a new six-start replay on the published measured archive.
