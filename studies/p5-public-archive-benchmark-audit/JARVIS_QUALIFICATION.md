# Public precomputed DiffractGPT–JARVIS qualification

**Qualified as a computational archive for a composition-only search.**
The strict pool contains **632 distinct nominal ABO₃ formulas** with
verified precomputed diffraction peak lists and OptB88vdW band gaps. It
supports 12 counted initial selections and a 40-selection cap. Headroom
against composition-only optimization remains unverified. No search,
new diffraction simulation, DFT calculation, or physical assay ran.

## Pinned sources and join

| Source | Verified release |
| --- | --- |
| DiffractGPT | `knc6/diffractgpt_dft` revision `68aaa60d8c363e2d33912ee7d19845cd50d76d50`. The native `train.json` has 73,374 rows and `val.json` has 8,152, with 81,526 distinct JVASP IDs. |
| JARVIS-DFT | Figshare v11, file `64391379`, `jdft_3d-9-24-2025.json.zip`, 48,447,610 bytes. The file contains 93,902 distinct JVASP IDs. |
| Property | The JARVIS field `optb88vdw_bandgap` is an archived calculated band gap in eV. The matching rows state `func = OptB88vdW`. No search direction or application threshold was selected. |
| Structural record | DiffractGPT `input` holds the authored formula and up to 20 published simulated Cu Kα peak positions and relative intensities. These are rounded peak lists. The accompanying `output` contains rounded lattice parameters, angles, species, and fractional coordinates. |

[Pinned DiffractGPT release](https://huggingface.co/datasets/knc6/diffractgpt_dft/tree/68aaa60d8c363e2d33912ee7d19845cd50d76d50)
· [DiffractGPT methodology](https://doi.org/10.1021/acs.jpclett.4c03137)
· [JARVIS-DFT metadata release](https://doi.org/10.6084/m9.figshare.6815699.v11)
· [JARVIS source methods](https://doi.org/10.1038/s41524-020-00440-1)

The download receipt records original endpoints, byte counts and SHA-256
hashes. The JARVIS ZIP matched the publisher MD5 and the DiffractGPT training
file matched its Git LFS SHA-256. The validator rechecks each source hash
before parsing the data.

All 81,526 DiffractGPT rows joined by exact JVASP ID. Their reduced formula
agrees with the JARVIS metadata formula and the species inventory in the
archived atoms. All have usable published peak lists and a finite,
nonnegative OptB88vdW gap. All also have a finite formation-energy field.
The separate, stricter test found 54,716 matching rounded cells with
exact ordered species and 54,712 that also matched all rounded fractional
coordinates, allowing whole-cell periodic translations. The check compares
archived files numerically and does not calculate a new diffraction pattern.
Rows that fail it may differ in cell or representation conventions, so
their same-run geometry was left unverified under this join.

## Outcome-blind candidate definition

The candidate input is the reduced formula with two distinct nonoxygen
elements having coefficient one and oxygen having coefficient three. The
archive does not establish A/B site assignments, a common starting
prototype, actual synthesis control, or a processing condition. Choose on
nominal stoichiometry, with the published XRD peak list available only
after commitment. Metadata describing relaxed symmetry is excluded from
candidate selection and prediction before commitment.

The source contained 1,943 OptB88vdW rows with the required nominal formula
type. Of those, 1,843 had an exact ID/formula join, usable peaks and finite
gap. I excluded every candidate formula that appeared more than once in
the full 93,902-record JARVIS release, before looking at any property rank.
This yielded 705 formulas. Applying the stricter atomic-record check
yielded the **632**-formula pool. The rule avoids selecting one polymorph
using energy, gap, relaxed symmetry or the availability of its peak list.

The pool spans 79 nonoxygen elements. The largest fixed-element slice has
52 entries, so a fixed-element ladder is a narrow sensitivity case only.
The archived DiffractGPT train/validation split contributes 563/69 rows.
Its split labels describe the publisher's model data partition. Independent
chemistry groups require a separate, nominal-only grouping rule. Groups
formed using an input chemical family are suitable for exploratory
cross-chemistry checks within this release.

For this stoichiometry, plain composition-fraction distance ties all
pairs with one shared nonoxygen element. A future chemistry-matched
control should require shared elements and a preregistered known-chemistry
tiebreaker. Check whether that control materially changes the published
peak lists before attributing a replay difference to structural alignment.

The auditor found 113 distinct gap values and 113 strictly positive gaps
among the 632 rows. Those anonymous counts justify checking objective
ties and the ceiling for any proposed gap-based objective. They do not
measure the performance of a composition-only acquisition policy.

## Reproduction and scope of a later replay

- `public_download_receipt.json` binds the three original downloads.
  Use its pinned URLs and local filenames for another cache. The
  original local cache was staged in the factory workspace under
  `tmp/p5-archive-benchmark-audit/public_sources/`.
- `qualify_jarvis.py` reproduces eligibility. To reuse an existing
  cache, invoke it with `--source-dir <path-to-cache>`. The default is
  the `public_sources` subfolder next to the script. It reads numeric targets
  inside the audit and exports validity and anonymous aggregate counts.
- `jarvis_qualification_receipt.json` records counts and checked pins.
- `jarvis_public_nominal_pool.json` contains anonymous candidate IDs and
  nominal compositions for preselection.
- `jarvis_candidate_provenance.json` crosswalks those IDs to source JARVIS
  IDs, publisher split and retained-peak counts. Keep this with the
  evaluator. The policy should receive the nominal manifest and the
  observations it earns under its own selection tape.

This source qualifies an archive-level test of whether previously
calculated structural information improves prediction or search given
nominal chemistry. Report its results as computational benchmark
evidence. Experimental transfer and lab-workflow efficacy are outside
this archive's scope.
