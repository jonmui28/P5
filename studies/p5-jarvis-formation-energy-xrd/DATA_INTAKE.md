# P5 Experiment 118 data intake

The two frozen cohorts contain 98 Group 1 or 2 metal–transition metal formulas
and 75 lanthanide–transition metal formulas from the 632 strict nominal ABO₃
candidates in the prior archive qualification. Membership uses only the
unordered nonoxygen elements. The cohorts have disjoint formulas and share
calculation sources and some transition metals. The input formula establishes
stoichiometry. Initial prototype, oxide site assignment, synthesis conditions
and laboratory repeatability are unverified.

The registered objective minimizes the archived OptB88vdW
`formation_energy_peratom` in eV/atom. Stage the value in its published sign
and units. The target represents formation from elemental references. Convex-hull
stability and synthesizability require other evidence.
[JARVIS-DFT release](https://doi.org/10.6084/m9.figshare.6815699.v11)
· [Field schema](https://jarvis-materials-design.github.io/dbdocs/thedownloads/)
· [JARVIS-DFT methods and units](https://jarvis-materials-design.github.io/dbdocs/jarvisdft/)

Each row contains the previously published DiffractGPT rounded
Cu Kα 2θ and relative-intensity pairs, in source order with zero padding
to 20 pairs. Exact JVASP IDs, nominal formula and ordered species, cell
lengths and angles, and rounded fractional coordinates under periodic
wrapping were checked against JARVIS. The same reduced formula appears
only once in the full JARVIS release under its atomic species inventory.
All 173 eligible rows have formation energy and archived peaks.
[Pinned DiffractGPT release](https://huggingface.co/datasets/knc6/diffractgpt_dft/tree/68aaa60d8c363e2d33912ee7d19845cd50d76d50)
· [Diffraction methodology](https://pubs.acs.org/doi/full/10.1021/acs.jpclett.4c03137)

| File | Contents |
| --- | --- |
| `public.npz` | Opaque IDs, nominal chemistry stratum, sorted nonoxygen atomic numbers and elemental fractions with column index Z−1. |
| `evaluator.npz` | Identically ordered IDs, archived formation energies and archived peak lists. The evaluator controls release after selections. |
| `DATA_RECEIPT.json` | Source, qualification and staged-file hashes, array schema and completeness counts. |

The staging script reads the exact pinned source bytes and the verifier and
manifests from the prior P5 qualification. Pass the prior qualification
directory as `--audit-dir` and the cached three-file public archive directory
as `--source-dir`. The published receipt lists the pinned source URLs and local
filenames. The script checks existing outputs byte-for-byte on a repeated run.
The intake performed no optimization, calculated no new property or diffraction
projection, and reported no archived property magnitudes.
