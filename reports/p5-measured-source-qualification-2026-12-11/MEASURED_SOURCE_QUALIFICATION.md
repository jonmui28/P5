# Measured source qualification for P5

The search looked for diffraction, composition and an independently measured property attached to the same recorded wafer locations. It used physical identifiers and data-quality checks before looking at property magnitudes or optimization outcomes.

## Priority candidate · Sm–Fe–V coercivity

The public NOMAD release has **221 complete nominal site joins** on one newly identified annealed Sm–Fe–V wafer. The raw HDF5 indexes 229 diffraction sites, 229 EDX sites and 221 magnetometry sites. All 221 locations in their exact coordinate intersection have finite published coercivity in A/m and valid three-element compositions. Eight sites fall outside the intersection because their coordinates are absent from the magnetometry group. These counts come from the raw coordinate indexes and the complete set of 229 public site metadata records. [Methods paper](https://doi.org/10.1002/adem.70884) · [NOMAD release](https://doi.org/10.17172/nomad.8wfe-0shj) · [Exact join receipt](SMFEV_COMPLETE_SITE_JOIN.json)

The archive contains experimental detector images and integrated one-dimensional scans. Three fixed sites passed an array spot check. Their 3,000-channel 2θ grids are identical, and their integrated intensities are finite, nonnegative and have positive sums. Full-cohort spectral checks remain open. The paper estimates instrument registration uncertainty of about ±2.5 mm and documents an etching step before the magnetic maps. Treat the matches as nominal wafer sites and retain the different modality histories. The 221 sites form one materials library. They can support a within-library replay after complete spectral QA, while cross-library validation still needs more independently prepared materials. [Diffraction spot checks](NOMAD_HDF5_XRD_SPOT_QA.json)

The [nominal metadata join script](qualify_nomad.py) uses the filtered public site archive and HDF5 indexes. The [bounded HDF5 reader](inspect_nomad_hdf5.py) calls the published offset and length interface, with no need to redistribute the 1.47 GB file. The fixed [diffraction QA script](probe_nomad_spectra.py) records array checks only.

## Other leads

- The public CAMEO demonstration uses Fe–Ga–Pd, which P4 already used. The paper also describes a 177-position Ge–Sb–Te optical experiment. The search did not establish a paired public release for that cohort. [NIST demonstration archive](https://catalog.data.gov/dataset/closed-loop-autonomous-materials-exploration-and-optimization-1-0-f03a3) · [Optical experiment](https://doi.org/10.1038/s41467-020-19597-w)
- The related autoXRD repository exposes 88 measured diffraction files for a perovskite-inspired thin-film study. The files include repeat and processing variants, and the inspection did not establish a same-film match to the optical bandgap table. [Thin-film study](https://arxiv.org/abs/1812.01025) · [Diffraction repository](https://github.com/PV-Lab/autoXRD)

The search did not start a measured-data optimization replay. The separately designed [synthetic Experiment 75](../../experiments/0075-p5-structure-opportunity.md) evaluates the mechanism under known generative assumptions.
