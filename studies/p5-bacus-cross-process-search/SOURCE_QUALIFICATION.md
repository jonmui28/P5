# Fresh Ba–Cu–S measured-source qualification

Seven source-qualified wafers provide **308 complete, exactly site-linked composition/XRD/direct-gap records**. No target magnitudes, ranges, rankings, prediction scores or optimization outcomes were used. All eight fixed catalog candidates were checked, including the failure.

The [official HTEM API](https://htem-api.nlr.gov/api/sample_library) supplied the source records. Its [published infrastructure methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC8672147/) state that public HTEM data are released under CC BY 4.0. [BACUS_SOURCE_QA.json](BACUS_SOURCE_QA.json) preserves all 352 site IDs, response hashes, source references, checks and missingness. [CANONICAL_INPUT_QA.json](CANONICAL_INPUT_QA.json) binds the compact private input. Raw measured arrays and source responses remain private.

| HTEM wafer | Deposition key | Recorded date | Initial temperature, °C | Jointly complete sites |
|---|---|---|---:|---:|
| 10037 | 4 / 1102 | 2016-12-19 | 300 | 44 |
| 10038 | 4 / 1104 | 2016-12-21 | 300 | 44 |
| 10044 | 4 / 1108 | 2016-12-25 | 300 | 44 |
| 10048 | 4 / 1112 | 2016-12-27 | 20 | 44 |
| 10049 | 4 / 1113 | 2016-12-28 | 300 | 44 |
| 10055 | 4 / 1118 | 2017-01-01 | 100 | 44 |
| 10056 | 4 / 1120 | 2017-01-02 | 300 | 44 |
| 10073 | 4 / 1140 | 2017-02-13 | 350 | 0 |

All source wafers are labeled Quartz substrate and apparatus 4. Distinct deposition keys, site IDs and modality references establish separate source library records. Their common laboratory, chemistry and close dates do not establish independent research campaigns. No candidate ID appeared in the existing P5 input-binding/source-qualification files searched or the explicit prior P4 list; this is a scoped overlap check, rather than a proof about undocumented usage.

## Exact coverage and caveats

The seven admitted wafers each have 44 unique sample IDs, positions and normalized compositions. Every admitted sample has finite scalar `opt_direct_bandgap`, a measured XRD reference, XRF reference and optical transmission/reflection references on that exact sample ID. Each modality has 44 distinct references per wafer; references and site IDs are disjoint between wafers. The recorded direct-gap endpoint is in eV; its backend estimator version remains unspecified here.

Every spectrum across all eight candidates has 661 finite, strictly increasing native angles from 19 to 52 degrees, finite nonnegative intensities and finite positive row totals. The native axes match exactly across wafers. Stable paired sorting changed zero rows. No clipping, interpolation, background replacement or fitted pool transform occurred.

The admitted named composition channels are Ba/Cu/S. The staged input preserves their measured numeric values, aligning columns by source names. Any row normalization belongs to a declared runtime policy. Candidate composition is measured XRF in this archive; considering it known before an optimization query is an explicit replay assumption.

Wafer 10073 has no finite direct-gap label at any of its 44 sites. Its sample composition channels are also Cu/Zn/S, despite the Ba/Cu/S catalog label. It is excluded without endpoint imputation or composition relabeling. These source inconsistencies are preserved in the receipt.

## Disjoint grouping and readiness

Two disjoint four-wafer pools cannot be formed. An outcome-blind proposal using all seven once sorts eligible wafers by recorded date, breaking ties by library ID. The earliest four form group A: **10037, 10038, 10044, 10048** (176 candidates). The remaining three form group B: **10049, 10055, 10056** (132 candidates). Groups share no physical wafer or sample ID. Their differing size, composition coverage and temperature mix prevent attributing a difference in benefit solely to batch count.

The private canonical NPZ is **409,717 bytes**, with 1,648,832 bytes of uncompressed arrays. The private response ZIP is 6,900,930 bytes; its original JSON response bodies total 20,979,242 bytes. The input is small enough for the existing bounded private-input transport. These are source-intake measurements, not a scientific resource admission.

[candidate-actions-bacus.json](candidate-actions-bacus.json) contains two unselected native options: a new cross-process search over the disjoint 4/3-wafer groups, and a lower-change seven-wafer standalone replication. Both retain the full 20-measurement final-regret endpoint, acquired-only source access and dependent-start interpretation. No policy, feature model, initial diagnostic or optimizer has been fitted to these data. A new worker/configuration, source-bound fabricated resource proof, independent review and execution authorization are still required.

Two joint-search groups provide two descriptive examples. Repeated starts and eight shuffle maps do not increase that count. The seven-wafer alternative has seven deposition units, with shared campaign lineage and substantial possible 20-of-44 ceilings. Neither option supports reliable fitting or confirmation of a general dataset-condition predictor from this cohort alone.
