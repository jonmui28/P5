# Experiment 2: Fresh synthetic forecast comparison

- Experiment number: **2**
- Experiment key: `study:p5-exp02-fresh-forecast`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `experiments/p5-exp02-fresh-forecast-results.md`.

Original record SHA-256: `e32f7788943d5eed4d2014cb694d4a4ff0ad195459809b4a0ae8781bb00a3541`.




The local replay completed 48 final pipelines and 720 within-training kernel
validation fits. The four fresh maps contributed 160 distinct simulated
training spectra and 176 held-out spectra. The run used zero physical
measurements and composition was the only forecast input.

## Held-out error

Each row averages the two history means per map, then averages the four maps.
The metric is the mean of the spectrum-by-spectrum relative L2 errors.

| Pairs | Frozen PCA+ridge | PIMA K=1 | Tuned direct kernel ridge |
| ---: | ---: | ---: | ---: |
| 10 | 0.2297 | 0.1681 | 0.1146 |
| 20 | 0.0913 | 0.0938 | 0.0511 |

## Map-level decision

The table shows relative error reduction. Negative values mean the candidate
had higher error than its reference.

| Map | Pairs | PIMA vs. PCA+ridge | PIMA vs. direct kernel ridge | Direct kernel ridge vs. PCA+ridge |
| ---: | ---: | ---: | ---: | ---: |
| 8202601 | 10 | 41.6% | -15.2% | 49.3% |
| 8202601 | 20 | -1.9% | -44.8% | 29.6% |
| 8202602 | 10 | 14.6% | -73.2% | 50.7% |
| 8202602 | 20 | -39.3% | -365.9% | 70.1% |
| 8202603 | 10 | 48.6% | -53.0% | 66.4% |
| 8202603 | 20 | 3.5% | -111.3% | 54.3% |
| 8202604 | 10 | 17.0% | -34.2% | 38.1% |
| 8202604 | 20 | 19.6% | -11.5% | 27.9% |

PIMA beat frozen PCA+ridge on all four maps at 10 pairs and two maps at
20 pairs. Direct kernel ridge beat PIMA and PCA+ridge on every map at both
budgets. PIMA passed the full 5% margin on zero maps. Kernel ridge passed
its 5% margin against PCA+ridge at both budgets on all four. The reviewed
rule carries forward direct kernel ridge and closes the planned neural
fusion and distillation ablation under this result.

The spectra are smooth mixtures of three fixed fingerprints and occupy a
two-dimensional affine subspace. All 16 committed direct-kernel forecasts
stayed in that subspace with a maximum relative projection residual of
5.0 × 10⁻¹⁴. For fixed kernel settings, fitting every centered channel
or fitting both PCs and projecting back is the same linear calculation
on this generator. The comparison with frozen PCA+ridge therefore
reflects the choice of kernel bandwidth and ridge penalty. It does not
separate their individual contributions. PIMA used one initialization.
The evidence covers passive histories on this synthetic generator.
Adaptive selection and property optimization remain open.

## Provenance

- [Reviewed protocol](p5-exp02-fresh-forecast.md)
- Charter p5-exp02-fresh-forecast-v1, SHA-256 prefix bab7dac280df.
- Completion 2026-12-03T06:04:55.227312+00:00. MLflow run e3524c40230e446ea45b8954a0cb9948.
- Response runs/_program/p5-exp02-fresh-forecast-v1/runs/_campaigns/p5-exp02-fresh-forecast-v1/steps/0001/response.json.
- Response SHA-256 59b16f29c08fdc50d80d2fd1725e08e5aa712d904352101b317f7c1784f1b21c.
- Committed forecasts SHA-256 1fd0afbbf9fdd18af6883759051e96066c7fdb5e844cf6c35f3de821b5788f27.
