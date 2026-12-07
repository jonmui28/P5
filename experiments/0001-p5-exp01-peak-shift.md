# Experiment 1: Displaced Synthetic D diffraction peaks

- Experiment number: **1**
- Experiment key: `study:p5-exp01-peak-shift`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `experiments/p5-exp01-peak-shift-results.md`.

Original record SHA-256: `63ddab2cf6bee0277941ba889b0fb379545c02229ece6b0618720f4b55b43523`.




One local experiment completed, with 144 successful fits, 640 arm-specific virtual training spectra and 352 held-out spectra. Every fit used composition and XRD only. The following NRMSEs average two histories per map and four maps with equal weight.

| Training pairs | Spectra | PCA 2 + ridge | PCA 8 + ridge | PIMA K=1 |
| ---: | --- | ---: | ---: | ---: |
| 10 | zero | 0.2790 | 0.2790 | 0.1847 |
| 10 | shifted | 0.3333 | 0.3098 | 0.2346 |
| 20 | zero | 0.1373 | 0.1373 | 0.1307 |
| 20 | shifted | 0.2122 | 0.1536 | 0.1305 |
| 40 | zero | 0.0713 | 0.0713 | 0.1149 |
| 40 | shifted | 0.1726 | 0.0783 | 0.1064 |

## Prespecified gate

| Map | Shifted energy beyond PC 2 | PIMA gain vs PCA 2 | PIMA gain vs PCA 8 | Change vs PCA 8 | Full vote |
| ---: | ---: | ---: | ---: | ---: | --- |
| 719031 | 6.25% | 33.54% | -13.03% | +14.72 pp | Miss |
| 1849067 | 15.51% | 39.11% | 24.65% | +17.55 pp | Pass |
| 3940219 | 5.81% | 37.32% | 14.27% | -5.61 pp | Miss |
| 6077381 | 3.48% | 44.68% | 22.98% | +6.78 pp | Miss |

The zero-shift identity and edge-loss checks passed on all four maps. The shifted rank check passed on three maps, satisfying the run-wide benchmark criterion. At 20 pairs, only map 1849067 met that check and both gain requirements against both PCA ranks. The required three maps did not pass. The reviewed decision stops this peak-shift line.

The point estimates retain the question of whether PIMA helps at small budgets. At 20 pairs in shifted spectra, it had lower mean NRMSE than either PCA rank, but it did not satisfy the interaction criterion against the stronger rank-8 reference. At 40 pairs, rank-8 PCA led both spectral arms. These are descriptive comparisons on four reused maps.

## Provenance

- Model and benchmark specifications: [Experiment 01 design](p5-exp01-peak-shift.md).
- Factory charter: p5-exp01-peak-shift-v1 (SHA-256 prefix f272912382da).
- Completion time: 2026-12-03T05:49:31.736290+00:00.
- MLflow run: c5d3e30079bd4b2c916f7e1e29805249.
- Full response: runs/_program/p5-exp01-peak-shift-v1/runs/_campaigns/p5-exp01-peak-shift-v1/steps/0001/response.json.
- Response SHA-256: 9e9654a0dfafcf9ad804ecd305713fe6528b897e775a90f6e2ad3bc8bd1924eb.
