# Experiment 129: Physics-prior qualification for halide composition search

- Experiment number: **129**
- Experiment key: `study:p5-physics-prior-qualification`
- Status: `science_complete`
- [Original report](../studies/p5-physics-prior-qualification/FINDINGS.md)
- Original report SHA-256: `14ceebe110fbbe2e3922d893e961bb07f5225c7132cc026a7cc06fc47893209e`


Experiment 129 qualified an independent ionic-size prior and audited composition-only search on the public Yang et al. PBE halide-perovskite archive. Updating the prior with 12 observed cell parameters lowered held-out lattice error from 0.1211 Å for a recipe GP to 0.0669 Å. The composition baseline left 3.6603 absolute efficiency points of early mean regret and reached the archive optimum on all 24 paths by measurement 40. This supports an early-endpoint test. The full four-policy diffraction comparison remains unevaluated.

## Data and prior

The pinned author workbook supplied 488 distinct nominal PBE recipes. Its 76 pure-Cs A-site compositions were designated as development using only nominal chemistry. Their targets are the published spectroscopic limited maximum efficiency (SLME) at a film thickness of 5 μm. They were all evaluated under the same pseudocubic PBE workflow. The workbook contains 488 recipes in its public PBE sheet versus 495 in the paper. The ancillary table provided one lattice constant per canonically matched recipe. A source audit matched all 488 workbook rows to that table by site amounts. The development worker received only the 76 selected rows. [Publisher paper](https://doi.org/10.1039/D3DD00015J) · [Source qualification](../studies/p5-physics-prior-qualification/primary-source.md)

The prior's predicted lattice parameter was twice the sum of the mean B-ion and halide radii, each weighted by nominal site fractions. It used externally published effective radii and the conventional estimate for Sn(II) fixed in the registration, including no fitted source coefficient. It represents ideal pseudocubic size in angstroms. Published relaxed lattice values enter the geometry forecast only for the 12 counted starting samples. [Shannon radius compilation](https://doi.org/10.1107/S0567739476001551) · [Halide radius conventions](https://doi.org/10.1039/C5SC04845A)

The linked Materials Data Facility release documents raw geometry calculations, but the team could not verify a public file-level joint map for the PBE rows. An anonymous Globus listing required authentication, and the pinned author GitHub source did not contain per-recipe coordinate files by name. The joined lattice constants are calculated structural observations. An XRD-based comparison still needs a verified specimen-to-diffraction or relaxed-coordinate link, with any diffraction derivation stated explicitly. [Raw archive catalog](https://doi.org/10.18126/3jn1-o5nk)

## Geometry forecast and campaign headroom

Each of 24 anchor-seeded maximum-distance starts counted 12 recipes and selected from the same finite development bank. Those starts spanned 21 distinct unordered starting sets. Geometry scores are average held-out mean absolute error across the remaining 64 recipes per start. This is validation within one computed chemistry family.

| Lattice forecast | Mean absolute error |
| --- | ---: |
| Mean of the 12 observed lattice values | 0.3070 Å |
| Recipe GP trained on those values | 0.1211 Å |
| Frozen radius prior | 0.2559 Å |
| Radius prior with a GP fitted on the 12 residuals | 0.0669 Å |

The improvement from prior plus acquired cell measurements relative to the recipe GP was 0.0542 Å, or 44.7%. The fixed prior alone was less accurate than the recipe GP. The result shows that centering the structural model on a simple physics calculation can improve prediction after calibration on a small number of observations. It establishes no gain in optimizing SLME.

| Confirmed SLME simple-regret endpoint | Mean composition-only regret | Starts with at least 2 points remaining |
| --- | ---: | ---: |
| Average over assays 13–20 | 3.6603 percentage points | 24/24 |
| At assay 40 | 0.0000 percentage points | 0/24 |

The recipe-only GP used the registered mean-over-starts 2-point margin for feasibility screening. It found the archive optimum on 0/24 paths by measurement 20 and 24/24 by measurement 40. The first window can accommodate a 2-point mean gain. Achieving that gain at 40 is impossible on this bank against this baseline.

A separately qualified source, Homm et al., includes exact matches between relaxed atomic coordinates and energy fields for 71 ternary CsSn(Cl,Br,I)₃ ratios in a fixed Pnma starting protocol. It still requires a registered headroom check and an explicit diffraction-readout plan. It offers an alternate composition domain and property, with its source-selection and pure-reference caveats recorded separately. [Alternate source audit](../studies/p5-physics-prior-qualification/alternatives.md)

## Execution

Locust reset both connections before login and issued no job. The exact reviewed worker completed on local Python with checksum-pinned inputs and SciPy 1.16.3. The artifact records the 24 baseline paths and geometry errors, with source and execution receipts. The next scientific comparison remains the four-policy design, plus the pairing control that holds the prior fixed.
