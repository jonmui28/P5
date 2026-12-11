# Measured-library qualification for P5

The next replication needs experimental XRD, composition and a measured property from the same physical specimen. Plate and sample identities establish the join. Eligibility checks were based on source metadata and measurement provenance before examining property magnitudes or optimization outcomes.

## Caltech acidic oxygen evolution

Five distinct plates belong to one related sputtering and electrochemistry campaign. The raw electrochemistry and diffraction records have one shared sample ID across the five plates. Their published coordinates support the same result. The figure-of-merit summary omits sample IDs and coordinates, and its composition rows could not establish a specimen-level join. [Caltech dataset](https://data.caltech.edu/records/tg041-j4g80) · [Qualification receipt](CALTECH_OER_QUALIFICATION.json)

| Plate | XRD sites | Raw electrochemistry sites | Exact shared sites |
|---|---:|---:|---:|
| 5029 | 296 | 64 | 1 |
| 5411 | 66 | 64 | 0 |
| 5412 | 63 | 64 | 0 |
| 5413 | 66 | 66 | 0 |
| 5414 | 8 | 8 | 0 |

## Caltech Bi–Cu–V photocurrent

The photocurrent archive contains 335 unique physical sample pairs on plates 3928, 3930, 3932 and 3933. The public DRNets XRD instance contains 307 unique sample pairs, all on plate 2783. The two releases have zero shared physical IDs. This route needs measured diffraction from the four actual photocurrent plates. The metadata recovery extracted only plate and sample identifiers through a passive parser. [Photocurrent release](https://data.caltech.edu/records/dekcc-2tb35) · [DRNets XRD instance](https://github.com/gomes-lab/DRNets-Nature-Machine-Intelligence/blob/0423d71c7e30df498c36424074744e4aff7639d9/Crystal-Structure-Phase-Mapping/solutions/Bi-Cu-V307_inst_Q300.txt) · [ID recovery receipt](BICUV_ID_RECOVERY.json) · [Reproduction script](recover_physical_metadata.py)

## Ruhr Bochum La–Co–Ni oxides

The 342-site resistance library still needs a measurement rule supported by the four-point-probe protocol. Requiring every repeat to be positive would drop 94 sites and reduce composition coverage. The paper reports oxygen-evolution measurements on a second, thinner deposition on a different substrate. Using that property would require diffraction from that deposition. [Resistance coverage audit](../ruhr-bochum-intake-2026-12-11/RUHR_POSITIVITY_AUDIT.md) · [Experimental methods](https://arxiv.org/pdf/2509.12946)

These checks left the prospective replication without a qualified fresh cohort. The accompanying Experiment 74 analyzes completed HTEM replays. [Numbered report](../../experiments/0074-p5-xrd-dataset-conditions.md)
