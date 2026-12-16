# Experiment 130: Physics prior and acquired lattice in Homm halide search

- Experiment number: **130**
- Experiment key: `study:p5-homm-physics-prior`
- Status: `science_complete`
- [Original report](../studies/p5-homm-physics-prior/FINDINGS.md)
- Original report SHA-256: `3eabbe17431c71bff382a99a5a0d969baa67f3240228ae3df304fe7d17564b72`

The Homm archive passed the source and linkage review. It fell below the registered campaign threshold because composition-only expected improvement was already finding the best archived recipe early. Experiment 130 completed the baseline screen across 24 starts. The paired comparison of the physics prior and acquired cell geometry did not proceed.

## Campaign results

Confirmed simple regret is the score of the best eligible recipe in the archive minus the best eligible score observed so far. The early endpoint averages this regret over assays 13–20. The last endpoint is at assay 40. Counts include the three pure references and nine initial ternary recipes.

| Endpoint | Mean regret (meV/atom) | Starts with zero endpoint regret | Starts with endpoint regret ≥1 meV/atom |
| --- | ---: | ---: | ---: |
| Assays 13–20 | 0.00583 | 23/24 | 0/24 |
| Assay 40 | 0 | 24/24 | 0/24 |

The best eligible recipe was in the initial design for 21 of the 24 starts. The baseline found it by assay 13 on 23 starts and by assay 14 on all 24. The promotion rule required a mean of at least 1 meV/atom at either endpoint. Even a perfect policy on these starts could improve mean early regret by at most 0.00583 meV/atom and mean final regret by zero. The independent audit reconstructed the objective from the source energies and checked all 960 counted observations. [Plan review](https://github.com/jonmui28/P5/blob/main/studies/p5-homm-physics-prior/PLAN_REVIEW.md) · [Independent audit](https://github.com/jonmui28/P5/blob/main/studies/p5-homm-physics-prior/POST_RUN_REVIEW.md)

## Data and experimental scope

One archived terminal cell and energy was selected per exact nominal halide ratio from Homm’s second-stage Pnma trajectories. Each selected trajectory followed five DFT steps from an author ML-relaxed starting configuration. The bank contains 51 ternary CsSn(Cl, Br, I)₃ recipes plus the three pure reference recipes. The target is negative mixing enthalpy relative to the composition-weighted pure references, in meV per atom. The composition baseline uses nominal fractions and radius-derived features available before any assay. [Dataset](https://zenodo.org/records/14056015) · [Source methods](https://doi.org/10.1103/PhysRevMaterials.9.053802)

The planned structural observation was a volume-equivalent lattice length derived from the published cell. There are no measured powder patterns in the replay. The reported campaign result covers only the fixed five-step calculated objective, the 51-recipe roster and the registered budgets. It provides no comparison of the lattice-informed policies and cannot establish efficacy on experimental XRD or equilibrium properties.

## Execution and reproducibility

The replay ran locally after Locust reset SSH before login. No cluster job was submitted. The experiment archive contains the registration, source and result hashes, source assembly code, worker, audited paths and analysis code. To reproduce the result, extract the study directory, download `al_data.json` and `al_data.xyz` from the linked Zenodo record into the study's `source/` directory, and run the commands below with NumPy 2.3.5 and SciPy 1.16.3 available. [Source files](https://zenodo.org/records/14056015)

```sh
cd studies/p5-homm-physics-prior
python prepare.py --output .
python worker.py . preflight preflight-rerun.json
python worker.py . headroom headroom-rerun.json
python analyze.py --base . --headroom headroom-rerun.json --output summary-rerun.json
```
