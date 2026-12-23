# Experiment 212 implementation audit on the authors’ Fe–Ga–Pd benchmark

The E212 adapter reproduces the authors’ CAMEO phase-mapping decisions on Fe–Ga–Pd when both implementations see the same measurements. Its property-stage choices differ. E212 therefore benchmarks the P5 adaptation of CAMEO.

## Reference and test

The [paper’s archived release](https://doi.org/10.5281/zenodo.3998287) provides 278 Fe–Ga–Pd compositions, their X-ray diffraction patterns, the remanent-magnetization target, and DFT phase labels. The four data files matched the E212 upstream checkout after line-ending normalization. The executable lines matched in all 30 MATLAB files, and the eight compiled MEX files matched byte for byte. The tested P5 adapter also matched the code in the original E212 artifact by SHA-256. [E212 upstream checkout](https://github.com/KusneNIST/CAMEO_NComm/tree/f4f1ef44a4f9dcb8fd8adba2edbcd91fd10feab3) · [Original E212 artifact](../../artifacts/p5-experiment-0212-p5-cameo-archive-replay.zip)

Both controllers used the authors’ smoothed remanent-magnetization target and the public demo’s effective prior setting, with no prior adjustment to the composition graph. Twelve measured compositions per start and the 40-measurement cap match E212’s campaign format. Each controller ran independently from the same start and seed in MATLAB R2024b. At every decision we also gave the E212 controller the reference campaign’s exact measured history, allowing a same-input comparison of decisions after the independent campaigns had diverged.

The reference uses the authors’ released MATLAB campaign loop. The public demo computes the UCB candidate-count term from an empty variable, so the audit fills it with the full library size of 278, as specified by Eq. 9 of the paper. The audit removed the interactive plotting pause and counted both controllers to 40, including runs that found the optimum sooner. The original paper’s Fe–Ga–Pd benchmark starts from a single random measurement, whereas this audit gives both controllers the same 12-point initial design to test E212’s decision logic. [CAMEO paper, Methods M1e](https://www.nature.com/articles/s41467-020-19597-w)

## Decision agreement

| Check | Identical between controllers |
| --- | ---: |
| Phase-map partitions, phase confidence and risk-minimizing proposals given the same history | 336/336 |
| Decisions about whether to switch to property optimization | 336/336 |
| Committed phase-mapping choices | 86/86 |
| Selected phase region during property optimization | 250/250 |
| Selected composition during property optimization | 211/250 |
| Full 40-measurement sequence when run independently | 0/12 |

The phase label partitions and confidence values were identical. This includes the phase model’s risk-minimizing proposal when computed during the property stage. The controllers selected the same phase region at every property-stage check, with disagreement arising at the level of which composition was sampled within that region. In independent campaigns the first different composition occurred between measurements 20 and 37. Both controllers reached the benchmark optimum by measurement 40 in all 12 starts.

E212 used the number of eligible candidates in the selected phase region in the UCB term. Changing only that term to the paper’s full-library count changed 16 of E212’s 250 property decisions. Agreement with the reference rose from 211 to 216 of 250 decisions, leaving 34 differences.

The authors’ property GP fits magnetization in the supplied target units, whereas E212 standardizes targets using the paid history before fitting. This also changes the scale of the fixed boundary penalty relative to the GP mean and uncertainty. E212 skips regions with fewer than two distinct paid coordinates and includes graph-based boundary fallbacks for layouts where its Voronoi test cannot run. The audit measures the discrepancy between the full property selectors without assigning every remaining mismatch to an individual choice.

## Ge–Sb–Te scope

The paper’s Ge–Sb–Te demonstration used premeasured raw ellipsometry as a phase-mapping prior. The DOI package contains Fe–Ga–Pd and lacks the matched Ge–Sb–Te inputs needed to replay that workflow, including the optical prior. This audit establishes the observed Fe–Ga–Pd implementation agreement and differences. The headline GST467 discovery trajectory remains unverified here. [CAMEO paper, Methods M1a and M2e](https://www.nature.com/articles/s41467-020-19597-w) · [Archived release](https://doi.org/10.5281/zenodo.3998287)

The audit archive contains the exact seeds and traces, generated-reference recipe, source hash receipts, release verification, and validation script. Place the scripts in `tmp/p5-cameo-parity` next to `p5-cameo-upstream` and `p5-e212-cameo`. Run `prepare.py` against the pinned checkout and archived E212 adapter, then run `run_parity(0,11)` from that directory with MATLAB R2024b and the Statistics and Machine Learning Toolbox. `verify_release.py` expects the public Zenodo metadata and release ZIP as `zenodo-3998287.json` and `cameo-v0.1-zenodo.zip`. Run `summarize.py` to validate and summarize all traces. [Audit code and raw decisions](../../artifacts/p5-experiment-0212-cameo-implementation-audit.zip)
