# Reproduce Experiment 214

Use the archived E214 study sources, the public `KusneNIST/CAMEO_NComm` checkout pinned to `f4f1ef44a4f9dcb8fd8adba2edbcd91fd10feab3`, and MATLAB R2024b with Statistics and Machine Learning Toolbox and the original Graph Cut MEX. Copy the study directory under `Agentic-Research-Factory-v2/tmp` beside `p5-cameo-upstream`. Python analysis uses NumPy, SciPy and Matplotlib. `read_published_figure.py` uses `pdfplumber` to extract the solid curves in the public supplementary PDF. The already-extracted values and public source DOI are in `published-figure.json`.

The supplied `generated` MATLAB source files were checked against the previously verified E212 release bundle by `stage.py`. One diagnostic-only source copy records the graph weights. The main replay uses the same generated author loop as E212. The launcher uses the frozen review plus source checks and skips result files already present. Move archived result files aside before a fresh computation. The Python audit reconstructs the authors’ target directly from the public files and checks each paid value by its recipe ID.

```text
python -B launch.py --workers 10 --chunk 4
python -B analyze.py
```

[Released CAMEO source](https://doi.org/10.5281/zenodo.3998287) · [Original supplemental figures](https://pmc-oa-opendata.s3.amazonaws.com/PMC7686338.1/41467_2020_19597_MOESM1_ESM.pdf) · [Frozen design](DESIGN.md)
