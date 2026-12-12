# Fresh Zn–Sn–N measured cohort qualification

**22 complete 44-site wafers are source-qualified**, totaling 968 exact paired site records. The check evaluated all 32 Zn/Sn/N candidates in the official HTEM catalog, rather than selecting wafers using property magnitudes, headroom or optimization outcomes. It made no fits and launched no experiment.

The source is the [official HTEM API](https://htem-api.nlr.gov/api/sample_library). The [database methods](https://doi.org/10.1038/sdata.2018.53) describe its sample-library and measurement organization. Exact source snapshots and hashes are preserved privately. The [QA receipt](SOURCE_COHORT_QA.json), [qualification rules](QUALIFICATION_PLAN.md), [eligible-cohort details](ELIGIBLE_COHORT_DETAILS.json) and [overlap check](OVERLAP_CHECK.json) are public-safe records.

## Verified source coverage

Each admitted wafer has 44 unique sample IDs, exact sample-to-library membership and 44 unique positions. All 1,408 candidate site records were checked. Source IDs do not overlap between candidate wafers, and all 32 deposition keys `(pdac,num)` are distinct.

Each admitted record has finite recorded `opt_direct_bandgap` in eV, an explicit measured XRD attachment, optical transmission/reflection attachments and an XRF attachment. Every admitted wafer has 44 distinct references for each modality. All admitted spectra have finite nonnegative intensities, finite positive totals, and the same strictly increasing 661-channel axis from 19 to 52 degrees. The prospective paired-sort rule changed no row. No clipping, interpolation, range filtering or endpoint-magnitude screening occurred.

The measured composition channels are **Zn and Sn cation concentrations**. They do not measure nitrogen stoichiometry. Channel names preserve their source ordering and can be aligned by name in a future intake. Nineteen eligible wafers have 44 distinct normalized cation compositions; three have 43, while retaining 44 distinct physical sites. Equal rounded compositions do not justify dropping or merging sites.

The complete eligible IDs are: **6648, 6867, 6975, 7002, 7031, 7073, 7077, 7086, 7286, 7287, 7321, 7363, 7417, 7473, 7622, 7708, 7771, 7797, 7857, 7906, 8622, 9990**.

## Deposition and campaign context

| Apparatus code / year | Eligible wafer keys |
|---|---:|
| 1 / 2014 | 10 |
| 1 / 2015 | 8 |
| 5 / 2015 | 3 |
| 1 / 2016 | 1 |

These are metadata strata, not verified independent research campaigns. All sources share the HTEM/NREL research lineage. The 22 library keys represent the replication units available from the source; sites and repeated algorithm starts are not additional independent libraries. Eighteen wafers use Eagle 2k substrates, three are labeled Glass and one EXG. Recorded initial temperatures span several settings, so substrate, apparatus, year and temperature may confound any subsequent dataset-condition association.

No candidate ID overlaps the explicit prior P4 wafer IDs or P5 input-binding lists checked here. The exact scope of that check is retained in `OVERLAP_CHECK.json`; it does not certify undocumented source histories. The Zn–Sn–N chemistry is distinct from the prior P5 Zn–Ni–Co–O cohort and the E78 Zn–Sn–Ti–O library.

## Incomplete candidates remain documented

Ten wafers fail the complete-44 rule: **6768, 6856, 6944, 7342, 8626, 9740, 9814, 9858, 10028, 10058**. All ten contain missing/nonfinite endpoint records. Six also have three concentration entries but only two named Zn/Sn channels; no third element or channel ordering was invented. Some other missing records have incomplete composition or spectral arrays. All failures are retained, including their source metadata, so the complete-wafer selection cannot be presented as neutral coverage of the full catalog population. `COMPOSITION_QA_DETAILS.json` distinguishes schema and missingness failures from negative-value filtering.

## Recommendation and limits

This is the strongest **actually checked** fresh multiwafer cohort among the candidates considered. The catalog also advertises 26 Co–Sn–Ta and 24 Cu–Zn–O wafers, but their individual records have not been qualified in this check, and their metadata have more missing substrate/date/temperature information. Those catalog counts should not be equated with ready paired cohorts.

A future Zn–Sn–N study can test a frozen dataset-condition predictor on new measured wafer groups, retaining every qualified wafer and the full fixed measurement budget. It still has only 44 candidates per wafer, leaving a substantial possibility of terminal ceilings after 20 measurements. The 22 groups provide limited precision for condition subgroups and campaign transfer. Their recorded API field is a derived optical endpoint; the specific backend extraction version was not established here. Initial source diagnostics, ranges or optimization results were not examined, so no useful condition or gain is promised.

The candidate observation model also needs an explicit decision: the public archive supplies measured XRF cation fractions, whereas a prospective synthesis task may initially know only recipe/process settings. Measured candidate XRF and diffraction cannot silently become free information. This qualification is separate from E78 and authorizes no policy fit or allocation.
