# Garel Nb–Ti–Zr–Cr–Mo archive qualification

**Decision. The archive does not qualify for the proposed raw-XRD synthesis
replay.** The public release establishes 458 initial same-site joins between
indentation hardness and published XRD-derived phase labels. It establishes
zero verified joins from those hardness rows to individual native scans, and
zero sites with verified pointwise nominal or independently calibrated
preselection recipe settings. No replay was started.

## What the archive establishes

| Source or check | Verified result |
| --- | --- |
| Initial raw and corrected nanoindentation tables | 2,320 indent IDs, in five-indent groups at 464 distinct named locations. The initial averaged tables contain exactly the same 464 locations. Hardness is in GPa. |
| Cumulative mechanical and XRD-label tables | The mechanical table contains 531 named locations, including the original 464 and 67 locations from three added binary gradients. The XRD phase table joins 525 of the 531 by normalized sample identity, with exact agreement of all ten measured atomic and mass composition fields. There are 458 initial label joins. The release lists the cumulative tables as augmentations of the original gradients. |
| Native XRD | 412 unique `(gradient, instrument X, instrument Y)` records in ordinary Rigaku `.ras` files across Grad6–25. All parsed patterns have increasing angles and finite nonnegative counts. The native grids contain 3,968, 5,727 or 5,811 points. Other export formats do not provide the missing link to the indentation tables. |
| Mechanical site identifiers | Keys contain the gradient number, the named cathode-end half, and a local sample ordinal. The indentation tables carry no instrument coordinate. The scans encode stage positions, and their filenames carry no matching mechanical sample identifier. |
| Common fabrication | The paper specifies as-grown, two-cathode magnetron co-sputtering on sapphire with common settings including a 400 °C substrate holder, 0.14 Pa working pressure and five-hour deposition. Different cathode target pairs define the different gradients. Distinct strips are identifiable by gradient, and repeated independent preparations at a common site recipe are unverified. |

Each publisher ZIP was checked against its declared byte count and MD5. The
pinned SHA-256 values and a row-level instrument inventory are in the intake
receipt and accompanying CSV. The audit matched original sample keys with
`mesure` and `measure` normalized as spelling variants. It used hardness
headers and site identifiers, with no use of hardness magnitudes or
outcome-based filtering. The published thresholded and outlier-selected
hardness tables were excluded from eligibility decisions.
[Publisher Zenodo v1.3](https://doi.org/10.5281/zenodo.8025653)

## Why the planned replay cannot be registered

The paper describes discrete characterization patches at nominal 4 mm
spacing, with XRD and indentation measured in directly adjacent regions.
This supports the notion of the authors' named sample location. The
measurement schematic and strip photograph give no coordinate registration
from the Rigaku frame to the endpoint-specific indentation ordinal. Several
gradients lack even equal counts for an ordinal match. Grad6 has 25 unique
RAS stage positions and 23 mechanical sites, Grad9 has 5 and 24, and Grad12
has 7 and 25. Grad9 and Grad12 have irregular or much coarser XRD spacing.
Even where counts agree, the source does not establish origin, direction
and which records correspond to which endpoint-specific numbering. No
nearest-row or order-based join was used.
[Primary article, §§5.2–5.4 and Figs. 1–2](https://doi.org/10.1016/j.matdes.2023.112055)

The cathode targets and mixture-design points are specified in mass
fraction. The paper gives typical gradient endpoints and reports
departures from planned compositions, especially for chromium-containing
strips. The composition columns released alongside the hardness and phase
are post-deposition EDX measurements. The paper, supplement and author
repositories supply no calibrated per-site map from preselected controls
to nominal composition. Both author repositories provide generic A–E
planning examples. The reviewed GitHub commit is
`c4dd310dbb4b48c8733ffced768a9680fee1ad94` and the original GitLab commit is
`0d20110b7acb13d592a3fffd1b3069502877fc15`.
[Author planning code](https://github.com/Raphael-Boichot/Accelerated-exploration-of-multinary-systems/tree/c4dd310dbb4b48c8733ffced768a9680fee1ad94/ExperimentsPlannification)
· [Original archive repository](https://gricad-gitlab.univ-grenoble-alpes.fr/boichotr/accelerated-exploration-of-multinary/-/tree/0d20110b7acb13d592a3fffd1b3069502877fc15)

The categorical table could support a separately scoped study of
pre-mapped library screening if that workflow is requested. Close
category swaps would still need qualification. In the present source,
25 of 418 consecutive within-half sample ordinals have different
published XRD classes. This count describes the named order and supplies
no independent evidence that the class table indexes the raw scan
members.

The missing source artifact is an authoritative table joining
`gradient ID + cathode half + measurement ordinal` to raw diffraction
file or instrument X/Y, with the calibration needed for a selectable
recipe. Independent replicate deposition records would also be required
to establish repeatability.

## Files

- `download_receipt.json` records publisher URLs, bytes, MD5 and SHA-256.
- `qualification_receipt.json` records complete group counts, named join
  coverage, stage positions and the eligibility decision.
- `raw_xrd_stage_inventory.csv` records the native stage coordinates,
  angular-grid metadata and content SHA-256 for each RAS scan.
- `qualify_garel.py` reproduces the qualification from the verified
  archives without publishing hardness values.

The separate [independent review](INDEPENDENT_QUALIFICATION.md) confirms the
registered site counts and checks local label variation. Experiment 116 is the
closest prior hardness replay. It used coarse labels and its local controls
rarely changed them. The Garel qualification sought a fresh raw-pattern test
with verified prospective recipes. [Experiment 116](../../experiments/0116-p5-wreos-phase-label.md)

To reproduce the audit, place the three public ZIPs named in the
[download receipt](download_receipt.json) beside [qualify_garel.py](qualify_garel.py)
and run `python qualify_garel.py`.
