# Experiment 38: p5-nonlinear-kg-e38-v1-block

- Experiment number: **38**
- Experiment key: `campaign:p5-nonlinear-kg-e38-v1-block`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-nonlinear-kg-ten-v1.md`.

Original record SHA-256: `772a9c8377443921b5d8b40cd08699300e789890ecb0587b61a5ac3c1e8a7e21`.

## Experiment 38: Does the nonlinear model miss useful single-scan opportunities because of KG estimation, or do spectra mainly help select a subsequent property assay rather than change the current recommendation?

State: complete.

Factory analysis (local execution artifact)

- KG estimation noise affected which scan the model selected, but the evidence points to few opportunities to improve the current recommendation. E38 compared scans from matched starts with registered library and control seeds. Each condition had 24 starts nested in eight independent synthetic libraries. Every incumbent had already been measured, and only 2 of 24 native starts at each initialization size had any scan that improved the recommendation, even when every candidate scan was examined.
- The control-variate estimator increased independent agreement on the selected native scan from 45.8% to 100% with six initial labels and from 50.0% to 70.8% with twelve. Yet all four feasible selectors, including both high-precision versions, had the same mean immediate recommendation gain at each size: 0 with six labels and 0.0051 with twelve (simultaneous interval 0 to 0.0253). Better agreement did not translate into a demonstrated gain.
- The larger opportunity was in choosing the next property assay. Selecting a scan with hindsight gave mean native gains over baseline expected improvement (EI) of 0.0729 with six labels (0.0091 to 0.1512) and 0.1164 with twelve (0.0069 to 0.2382). The corresponding best immediate gains were 0.0058 and 0.0090. Different scans could be best for the two outcomes. No feasible selector had a next-assay interval strictly above zero, and the scan-then-assay branch bought an extra XRD scan relative to EI.
- Hindsight selection also produced a next-assay gain of 0.1584 with six labels under null spectra (0.0173 to 0.3366). That limits attribution of the native hindsight gains to spectral information. Separate evidence shows that native spectra can inform recommendations when available across candidates: at twelve labels, the nonlinear model with all held-out spectra reduced regret versus composition by 0.2019 (difference −0.2851 to −0.1222). In the subsequent single-scan audit, the mean realized native recommendation gain was −0.0075 (−0.0388 to 0.0090).
- All 96 instrumented property-update reference checks in E38 passed at tolerance 10⁻⁸, with maximum error 8.9 × 10⁻¹⁶. The separate verification of the original E37 records reported 360 passes and 24 unresolved checks. E38 verifies its own updates; the snapshot gives no record-level resolution of those 24 earlier cases.
