# Experiment 47: p5-spectral-replication-e47-v1-block

- Experiment number: **47**
- Experiment key: `campaign:p5-spectral-replication-e47-v1-block`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-spectral-replication-ten-v1.md`.

Original record SHA-256: `d4ddb8c7610a49860949189f84472bb29500b765e76448bca48e8fee7477c191`.

## Experiment 47: Does a large independent paired-EI cohort resolve the null-spectrum harm margin while retaining native benefit, and does a matched KG subset rule in or out a meaningful incremental gain?

State: complete.

Factory analysis (local execution artifact)

- Yes. At the registered XRD price of 0.01, E47 retained the native benefit of paired expected improvement (EI) and bounded mean null-spectrum harm below +0.02. Lower confirmed regret is better. Paired EI minus composition EI was −0.06209 on native spectra (simultaneous interval [−0.07055, −0.05368]) and +0.00336 on null spectra ([−0.00179, +0.00846]). The native-minus-null difference was −0.06545 ([−0.07404, −0.05682]). All three primary criteria passed. The null interval still allows a small mean harm.
- The primary comparison used 3,328 libraries with one matched start per library, six common initial property coordinates, and the same property landscape under native and null spectra. Both EI methods completed 10 property assays under the 10.5 total budget. Paired EI also acquired 10 XRD scans and spent 10.1, while composition EI spent 10.0. The native benefit therefore arose with equal property-assay counts. The intervals used 20,000 paired whole-library bootstrap resamples with adjustment for the three primary contrasts.
- The matched 384-library subset ruled out the registered 0.01 incremental native gain for the tested one-action knowledge-gradient (KG) policy. KG minus paired EI was −0.00122 on native spectra (secondary simultaneous interval [−0.00563, +0.00228]) and −0.00100 on null spectra ([−0.00425, +0.00189]). The native lower bound exceeded −0.01, and action agreement exceeded 0.80 in both conditions. These contrasts use paired EI on the same prespecified subset. Both intervals allow smaller gains or losses.
- E46 had already observed a native benefit on 128 libraries. Its null estimate of +0.02250 had an interval spanning the +0.02 margin ([−0.01096, +0.05961]), leaving excess harm unresolved. E47 resolved that decision using its own cohort and interval, without pooling the experiments.
