# P5 Experiment 140 independent plan review

Approved for exact source verification and assembly, followed by the two baseline-only Locust replays, on the registered files below. The reserved replay requires a passing independently reconstructed baseline gate under the same file bindings. No source coordinates, displacement values or energies were decoded during this review.

## Source and interpretation

The archive contains 1,253 eligible nominal ternary FCC-parent SQS calculations with 27 ions and a 4 × 4 × 4 k-point mesh. They represent 975 formulas in 35 element systems. Of these, 697 formulas have one eligible record and 278 have two. There is no archived independent restart or replicate designation. Keep one record per exact formula by the smallest published FID, chosen using nominal fields alone. Infer performance for those 975 selected calculations under the published workflow. The design estimates no within-formula variance. [Li and Hattrick-Simpers paper](https://doi.org/10.1039/D4TA00982G) · [Zenodo source](https://zenodo.org/records/10854500) · [Authors’ methods](https://arxiv.org/html/2403.15579v1#S2)

After approval, the assembler checks the immutable source bytes and same-row FID/composition joins. It verifies all paired cells and ordered species before converting signed formation energies from eV/atom to negative meV/atom. Any invalid frozen row halts assembly. The position correspondence depends on the source keeping its atom order and lattice coordinate frame. Matching species excludes cross-species mismatches and cannot detect a permutation among identical elements. The calculated displacement summarizes paired endpoints. It removes homogeneous cell deformation and translation, uses periodic distances in the relaxed lattice and divides by the initial volume-equivalent FCC nearest-neighbor distance. The measured structure label in replay denotes calculated relaxed coordinates.

## Policies and controls

All four policies use the same composition features, nominal radius dispersion in the recipe kernel, two Matérn-5/2 length scales, paid-energy standardization, latent query variance and the best confirmed paid energy in expected improvement. Selected rounded standardized EI ties and the reference best-eight ranking use canonical site IDs. Structural leverage acts only on the diagonal of the paid observation covariance, through a nonnegative coefficient multiplying centered paid displacement midranks. It downweights the larger displacements for this tested model. Average log nugget stays fixed at log(0.10); tied ranks can change the distribution’s dispersion. This diagonal is a model weighting device. It uses no unmeasured structural features. P5 Experiment 127 tested a change to the latent covariance, and Experiment 139 tested a mean correction. [Experiment 127](https://github.com/jonmui28/P5/blob/main/experiments/0127-p5-soft-xrd-covariance.md) · [Experiment 139](https://github.com/jonmui28/P5/blob/main/experiments/0139-p5-oxynitride-strain-observation.md)

The equal-flexibility composition control uses centered nominal radius-disorder ranks with the same coefficient prior and inference. The reassigned control preserves the paid rank inventory and exchanges ranks within exact nominal element sets. It tests the value of linking a structure-derived weight to the specific recipe among those chemically admissible swaps. Structural alignment within swapped pairs need not be disrupted enough to matter, so also compare control and intact posterior means and choices on the same paid histories. The geometry-only census verifies 48 distinct 12-recipe memberships, six legal disjoint pairs in each and 35 systems overall. Starts can share recipes across panels. The independently checked median overlap between a development and reserved start is zero, with a maximum of 11. These paired-start intervals describe variation on one fixed calculated candidate bank.

## Decision protocol

The two actual nonstructural campaigns use the first 24 starts. Each must leave at least 20 meV/atom of mean confirmed simple regret at a common registered endpoint. If either endpoint qualifies, the remaining 24 starts can support the reserved replay, with all 12 initial assays counted toward 40. Primary reporting uses the mean confirmed simple regret at assays 13–20 and the confirmed simple regret at assay 40. A practical gain requires at least 20 meV/atom in each comparison with a nonstructural arm, positive multiplicity-adjusted lower bounds against those arms and the reassigned control, the registered adequacy of the same-history reassignment and comparison at the other endpoint against the 20 meV/atom harm margin. No static prediction or one-step outcome gate applies.

The independent review ran the fabricated worker checks and checked nominal memberships and pair identities. The fabricated checks cover constant-structure and zero-coefficient parity, paid-only input isolation, EI ties, and affine, translation, wrapped, and skew-lattice cases. The Locust launch checks the pinned input package, and the reserved script additionally checks the baseline output and gate before the worker reads the displacement field.

| Recorded artifact | SHA-256 |
| --- | --- |
| Registration | `040b5d5d1da5614effea64241b3f654f62d7affbf7c79c0f70c607b92060d333` |
| Worker | `22cbc59c5e03802f3b74db0b7ab753cfc9791a4076267a5a4652f3d85d893874` |
| Source assembler | `1f9004eca3f70f09d38593ace5a7b7d3909c36678a11be8eaca987923c7457f6` |
| Periodic displacement | `b9282495ac383fbaa1ad0414731909cb3fbe0c134f124780c386f32ce56bb7b0` |
| Nominal starting panels | `cb380299a6b31adbe4401b8811118c622d0fe4b190f924f5d2667bc47d26986e` |
| Locust headroom script | `364abe8cae2c2fba3b2c163f00e54f3f7f5c768a09ede6e83e6a52d65752e706` |
| Locust campaign script | `db586feb6bc78e7712870e080d65f779d5f9fa4e617fa9c14b6d3e6c4657783b` |
