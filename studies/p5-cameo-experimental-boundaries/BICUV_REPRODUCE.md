# Bi–Cu–V experimental inputs

The photoanode study deposited a ternary Bi–Cu–V oxide library and three binary companion libraries. The campaign uses the 288 exactly matched sites on ternary plate 3928. The mechanism test uses all 335 paired sites. The older 307-site DRNets source belongs to plate 2783. It verifies the separate archive’s zero overlap. The correct Caltech diffraction record, parented to plate 3928, provides 353 spectra across all four study plates. [Photoanode study](https://doi.org/10.1038/s41524-022-00747-1) · [Electrochemistry and phase-fraction archive](https://data.caltech.edu/records/dekcc-2tb35) · [Diffraction archive](https://data.caltech.edu/records/qba6n-ses41) · [Ternary plate record](https://data.caltech.edu/records/6yf1f-c2p80)

Use Python with NumPy and a curl executable. From this directory, run these commands in a fresh copy of the reproduction files.

```sh
curl -fsSL -o NMF_illdiff.zip https://data.caltech.edu/api/records/dekcc-2tb35/files/NMF_illdiff.zip/content
curl -fsSL -o Bi-Cu-V307_inst_Q300.txt https://raw.githubusercontent.com/gomes-lab/DRNets-Nature-Machine-Intelligence/0423d71c7e30df498c36424074744e4aff7639d9/Crystal-Structure-Phase-Mapping/solutions/Bi-Cu-V307_inst_Q300.txt
python stage_bicuv.py --archive NMF_illdiff.zip --xrd Bi-Cu-V307_inst_Q300.txt
python xrd_archive.py --fetch
python stage_campaign.py
```

`stage_bicuv.py` passively decodes the paper’s recorded measurement arrays, checks the full physical-key join, and writes `bicuv_mechanism.npz` and `provenance.json`. The physically measured cathodic sweeps are linearly interpolated at the common potential of 1.15 V vs RHE in the paper’s Figure 3c window. No extrapolation is needed. The source composition and all 21 phase-fraction columns reproduce the published NumPy arrays.

`xrd_archive.py` downloads a ZIP directory and three compact text members with exact HTTP range checks and ZIP CRC validation. The 1.5 GB full diffraction archive is not needed to reproduce these inputs. The authoritative campaign pattern is the released 864-bin instrument-derived Q trace. Its acquisition and deterministic merge are documented in the analysis manifest.

`stage_campaign.py` verifies the study’s phase/photocurrent sample IDs against the source’s XRD filenames and cross-checks the composition fractions. It writes `bicuv_campaign.npz` and an independent `campaign_source_audit.json`. The campaign’s preregistration records the original `campaign_provenance.json` and the same NPZ hash. The later source audit adds a check of the published merge’s selection of scan 151 for site 14060, which has an additional source attempt.
