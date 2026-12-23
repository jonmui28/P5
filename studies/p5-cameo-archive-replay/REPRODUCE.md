# Reproduce Experiment 212

Use MATLAB R2024b with Statistics and Machine Learning Toolbox, Python with NumPy, SciPy and Matplotlib, and the authors' original Windows Graph Cut MEX files. The benchmark adapter calls CAMEO's published MATLAB phase routines at commit `f4f1ef44a4f9dcb8fd8adba2edbcd91fd10feab3`. The archived paired outcomes are in the 104 JSON panel files. The original and repaired adapters differ only in handling a Qhull error at the property-stage region boundary. The repaired version retains the original Voronoi calculation where it succeeds and falls back to the nominal graph when it fails.

For a fresh replay, copy the extracted study files into a working folder under `Agentic-Research-Factory-v2/tmp`, leaving the archived `results` directory in the extracted snapshot. Make the original CAMEO checkout available under the sibling `p5-cameo-upstream` directory and save the bundled `source205_inputs.npz` in the sibling `p5-e205-nmf-vs-pca` directory as `inputs.npz`. The staging script reads the already-published E205 outcome archive from the adjacent P5 checkout, verifies its manifest hashes, and reconstructs the MATLAB data and historical EI controls. The shared experiment folder layout is the one used in the source repo on publication.

```text
python -B stage212.py
python -B run212.py --jobs 8
python -B analyze212.py
```

Run the report generation script only alongside the recorded technical recovery receipt. Exact candidate choices under optimization can depend on numerical libraries or MATLAB release; the delivered run records all decisions and panel hashes.

[Original CAMEO repository](https://github.com/KusneNIST/CAMEO_NComm/tree/f4f1ef44a4f9dcb8fd8adba2edbcd91fd10feab3) · [E205 result archive](../../artifacts/p5-experiment-0205-p5-nmf-vs-pca-xrd.zip) · [Design](DESIGN.md)
