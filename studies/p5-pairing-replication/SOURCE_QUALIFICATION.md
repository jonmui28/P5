# Fe–Co–V source qualification for Experiment 77

The [2017 paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC5402764/) describes three separately deposited libraries, RUB, UMD1 and UMD2. Its magnetometry includes different measurement directions and MOKE/VSM methods. A repeatable endpoint would require the same recorded assay type and direction throughout an admitted library.

The historical Materials Project route currently returns HTTP 404. The correct archived MPContribs contributor module is `swf`; its current public portal and API requests return HTTP 403. Citrination's original route also returns 403. These responses establish access failures in this check, rather than proof that the underlying data no longer exist.

The public [MPContribs importer](https://github.com/materialsproject/MPContribsUsers/blob/c6b0d657ef2957de950b8a7755776cd6dcbec228/mpcontribs-users/mpcontribs/users/swf/pre_submission.py) identifies an [author Google spreadsheet](https://docs.google.com/spreadsheets/d/18Q9ozAMmhqF6PGLbnEwqCTmMCq7WA-3LEF6khQN9WmE/edit). Its [downloadable XLSX](https://docs.google.com/spreadsheets/d/18Q9ozAMmhqF6PGLbnEwqCTmMCq7WA-3LEF6khQN9WmE/export?format=xlsx) was recovered successfully: **29,285 bytes**, SHA256 `3a1b6e5d61e3d83408c00826f55342d0d65a5b4d05182fe641f680dd4d943346`.

| Sheet | Rows | Source fields |
|---|---:|---|
| MOKE | 115 | Fe/V/Co composition, thickness, in-plane coercivity in Oe |
| VSM | 68 | Fe/V/Co composition, thickness, in-plane coercivity in Oe |
| IP Energy Product | 146 | Energy product and Fe/V/Co composition |
| total | 177 | Composition only |
| formula | 1 | Composition only |
| Kondorsky | 16 | Angle and model/experimental switching field |

All MOKE and VSM endpoint cells are finite. Their magnitudes and rankings were not inspected. The workbook contains **no raw diffraction tab, wafer identifier, site identifier or coordinates**. The importer rounds compositions and uses formula strings as contribution identifiers. Its implementation does not import raw XRD. Rounded composition cannot establish physical specimen identity across these sheets or across diffraction measurements.

**Current decision: not eligible for a fresh paired-XRD replay.** The verified public route recovers property tables, but establishes zero complete raw-XRD/physical-site joins. This is an unresolved availability/provenance result, not a statement about the scientific value of the measured films. No optimizer or predictor was fitted, and no external contact was made.

Safe machine receipt: [FE_CO_V_QUALIFICATION.json](FE_CO_V_QUALIFICATION.json). Original source responses and workbook remain in the ignored private intake directory.
