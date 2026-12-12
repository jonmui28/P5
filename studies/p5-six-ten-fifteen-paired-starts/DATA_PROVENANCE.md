# Experiment 107 data provenance

The input contains 192 numbered synthetic recipes and six public coordinates per recipe. It uses the first 192 rows of a fixed scrambled Sobol block. The pinned geometry includes recipe coordinates and identifiers. The registered generator creates the synthetic target and spectrum observations on Locust. [Public geometry receipt](PUBLIC_GEOMETRY.json) · [Exact worker input](input_binding.json)

The simulated diffraction profiles have the same 661 angular channels in every condition. The model uses two synthetic phases and prescribed shifts, widths, texture, background, and count noise. The generated target has one component that can be coupled to those phase profiles. The independent spectrum law keeps the recipe-dependent spectral distribution and breaks that coupling. [Design](DESIGN.md)

The A-Lab GPSS measured archive was qualified as a companion source during preparation. This experiment uses synthetic observations throughout. [GPSS archive](https://zenodo.org/records/19396297)
