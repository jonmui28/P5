# Reproduce Experiment 215

Start from the numbered artifact and the P5 checkout containing the Experiment 213 artifact. Keep the E215 working directory beside `p5-cameo-upstream`, using the directory layout documented for Experiment 213. Use MATLAB R2024b with Statistics and Machine Learning Toolbox and the authors’ Graph Cut MEX for the campaign. Use Python with NumPy, SciPy, scikit-learn and Matplotlib for staging and analysis. The offline mechanism can run without MATLAB.

The public `feconi/FeCoNi_benchmark_dataset_220501a.mat` and Caltech `NMF_illdiff.zip` are upstream dependencies. Their exact sources and byte hashes are in `registration.json` and `bicuv/provenance.json`. The registration binds both staged MAT files, which are in the artifact. The two properties and all XRD are shown to the campaign only through the measurement evaluator. The tested wrapper was inherited from E213, which was checked against the authors’ released implementation in E212 and E214. The NIST upstream checkout is pinned to the release commit recorded in the registration. Preserve the underlying physical site order.

Run in a clean copy, before creating new panel outputs. Use the included registration and staged arrays to reproduce the original replay. `stage_campaign.py` documents how those arrays and the registered starts were created. Regenerating a MAT file can change its header timestamp and byte hash.

```text
python -B launch.py --workers 6 --chunk 4
python -B analyze_campaign.py
```

The launched worker skips completed panel files. Clear prior output by choosing a fresh copy for a clean execution. The archived `results` directory supports validation and analysis without rerunning MATLAB. `mechanism.py --help` describes the independent offline test and the two public input paths. The derived Bi–Cu–V input is made by `bicuv/stage_bicuv.py` from the Caltech file, using the fixed 1.15 V vs RHE target and exact physical sample IDs.

The Bi–Cu–V amendment has a separate frozen registration and 24 panels under `bicuv-campaign`. To reproduce its replay with the archived MAT inputs, use the following from the E215 directory.

```text
cd bicuv-campaign
python -B launch.py --workers 6 --chunk 4
cd ..
python -B analyze_bicuv_campaign.py
```

The original diffraction ZIP can be inspected with bounded HTTP requests that retrieve only the ZIP tail and three members with checked CRC. The public acquisition manifest and arrays support the exact `(plate_id, sample_no)` join. The two archived Bi–Cu–V NPZ inputs allow portable analysis without network access. [Bi–Cu–V measured data reproduction](BICUV_REPRODUCE.md)

[E213 software conformance and environment](../p5-direct-cameo-comparison/REPRODUCE.md) · [Public CAMEO release](https://doi.org/10.5281/zenodo.3998287) · [Fe–Co–Ni data](https://github.com/usnistgov/remi/tree/nist-pages/data/Combinatorial%20Libraries/Fe-Co-Ni) · [Bi–Cu–V data](https://data.caltech.edu/records/dekcc-2tb35)
