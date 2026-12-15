# W–Re–Os composition-only phase-label follow-up

The published W–Re–Os library qualifies for an independent measured replay of
whether post-synthesis phase labels help choose nominal compositions within a
fixed fabrication process. The archive supports one campaign with 496 patches.
It supports evaluation of between-composition learning within that library.
Batch-to-batch repeatability and spectra-based methods require additional data.

## Source and exact joins

| Role | Source and audit |
| --- | --- |
| Recipe | Nominal W, Re and Os atomic fractions set by independently controlled, calibrated elemental-powder feeds in laser directed-energy deposition. The author workbook keys the on-grid recipes by integer W, Re and Os at.%. EDS served as a spot check. |
| Fixed processing | One as-deposited library on a common 45-carbon-steel substrate, with argon, 3,000 W laser power and 600 mm/min travel speed. Every on-grid recipe occurs once. |
| Post-selection characterization | Room-temperature XRD phase labels from workbook Figure 2a. The study reports XRD analyses for all patches. It reports representative EBSD verification and gives no sample assay timestamps or independent repeat phase assignments for the 496 recipes. |
| Objective | Maximize the room-temperature (25 °C) Vickers hardness in Figure 3a, reported in HV. The common protocol specifies a 10 kg applied load and 15-second dwell after polishing. |
| Join | Figure 2a has 496 unique W/Re/Os keys. Figure 3a has exactly those keys and three pure-element reference keys outside the ternary campaign. All 496 campaign keys join to a finite objective without rounding or imputation. The pinned GraphFLA mirror agrees exactly for the nominal triplet, normalized phase label and room-temperature hardness on each campaign row. |

The paper gives the BCT phase in HCP+BCT as ReW-type and in BCT+BCC as
W₇Os₃-type. The Figure 2a source sheet and mirror use a ReW string in both
two-phase headings. The release therefore uses the author's five structural
families, in code order HCP, HCP+BCT, BCT, BCT+BCC and BCC.
[Primary article](https://doi.org/10.1038/s41467-025-67301-7)

The publisher ZIP contains the source workbook and 13 representative EBSD
files. Workbook Figures S2a–d contain five XRD traces each, of four
representative patches measured at multiple temperatures. Figures S3a–d
contain two XRD traces each, comparing representative as-printed and annealed
material. Figure S8 contains five XRD traces for separately prepared
representative bulk specimens. Figure S16 gives a representative neutron
diffraction series. This archive has no complete set of same-patch
spectra for the 496 labels. The resulting study evaluates supplied phase
labels and cannot compare XRD preprocessing or PIMA.
[Publisher Source Data ZIP](https://static-content.springer.com/esm/art:10.1038%2Fs41467-025-67301-7/MediaObjects/41467_2025_67301_MOESM5_ESM.zip),
[pinned GraphFLA mirror](https://github.com/COLA-Laboratory/GraphFLA/blob/a9c75bd9428f95dc8ee665754ac69413e3bffc4c/tutorials/datasets/data/wreos.csv)

## Registered replay design

- Reveal the nominal candidate recipes at initialization. Give every arm the same
  12 counted starts and up to 40 total counted selections per run. Reveal each
  selected patch's hardness to its own arm and its phase label to the arm's assay
  interface. Use measured phase only for paid selections. Marginalize predicted
  phase uncertainty before proposing unsampled recipes. Fit and tune only inside
  the paid observations. Treat this as replay on an already synthesized fixed
  library with simulated sequential assay access.
- Compare composition-only expected improvement with the same composition
  model augmented by measured phase. Use Hellinger distance on nominal
  fractions and average three Matérn predictors using likelihoods from paid
  observations. Add an unordered categorical phase term to the property model,
  forecast phase probabilities from paid recipe–label pairs, and integrate
  expected improvement over those probabilities. Published maps, optimum
  locations and hardness associations are excluded from policy initialization
  and tuning.
- Run two one-hop alignment controls with fixed seeds 116401 and 116402. One hop
  exchanges 3 at.% between any two elements and has nominal L1 distance 6 at.%.
  The resulting graph gives 1,395 edges across all 496 connected recipes, with
  2–6 neighbors per recipe. Outcome-blind selection of six dispersed anchors
  and one unused one-hop neighbor per anchor gave six valid starting swaps in
  256 geometry-only checks. The registration uses 12 distinct sets of 12
  common starts, and both mappings must supply all six initial swaps in
  every set.
- For each control, find a maximum-cardinality disjoint one-hop matching among
  that arm's already measured recipes. Resolve ties using Hellinger distance
  and fixed seeded priorities, independently of phase and hardness. Swap
  labels within matched pairs and retain the true phase label at unmatched
  recipes. This gives the intact and mapped phase policies the same phase
  feature availability. Apply both maps again in the evaluator to the
  same intact paid histories at all 28 acquisition states, from 12 to 39
  observations. Call the perturbation adequate only if both mappings have
  a median of at least four changed labels and a median change fraction of
  at least 15% for at least 75% of the same registered starts. Report matching
  coverage and effective phase changes. Retain all starts in the results and
  treat the alignment contrast as inconclusive if the convention is unmet.
- The primary outcome is paired simple regret at 40 measurements in native
  HV. Mean regret over measurements 13–20 is secondary and captures
  early differences after the common start. Estimate both the composition-only
  minus intact-phase contrast and the mean of the two mapped-phase arms minus
  the intact-phase contrast. Paired starts quantify within-library variation.
  The 10 HV and 35 HV descriptive references reflect the rounded scale of
  repeatability and interlaboratory reproducibility on ASTM standard blocks
  at the same nominal load. Material-specific uncertainty and a practical
  margin remain unestablished for this archive.
  [ASTM E92-23, Table 6](https://doi.org/10.1520/E0092-23)

The primary purpose is to test the incremental value of a measured structural
representation beyond nominal composition. The published study was selected
because its phase labels are complete and a phase–hardness association is
scientifically plausible. One measured library with one recorded label per
recipe cannot identify repeat-lot phase effects or establish a generally
applicable rule. The workbook has no per-patch crack suitability flag.
Hardness-only usefulness is the estimand and some hard patches may be
unsuitable engineering materials.

## Local intake and validation

The reproducible parser `qualify_wreos.py` verifies both source SHA-256 hashes,
the author-to-mirror joins, and the saved array alignment. The audit disclosed
no objective values. Its exact input and output checksums are in
`source_receipt.json`.

| Local input | Contents |
| --- | --- |
| `public_nominal_recipes.npz` | `ids`, `x` with the three fractions in 0–1 units, and `elements` in W/Re/Os order. |
| `sealed_phase_hardness25_evaluator.npz` | The exactly aligned `ids`, integer `phase` in the declared family order, and native `y` in HV. |

Keep the evaluator and raw archives local and separate from the policy's
execution inputs. This intake prepared source inputs only. No acquisition code,
regret calculation or experiment was run.
