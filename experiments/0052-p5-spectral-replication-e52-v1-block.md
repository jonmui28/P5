# Experiment 52: p5-spectral-replication-e52-v1-block

- Experiment number: **52**
- Experiment key: `campaign:p5-spectral-replication-e52-v1-block`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-spectral-replication-ten-v1.md`.

Original record SHA-256: `d4ddb8c7610a49860949189f84472bb29500b765e76448bca48e8fee7477c191`.

## Experiment 52: On one reused 921-material FeCoNi coercivity archive, how does the frozen paired-EI policy compare with composition EI under original versus shuffled spectral pairing at the declared near-free sensitivity cost?

State: complete.

Factory analysis (local execution artifact)

- The comparison used 32 seeded starting cases on the same 921-row FeCoNi archive. Both policies began with the same six property observations per case and made four adaptive property queries. Native pairing used each row’s recorded XRD spectrum. The shuffled condition used one fixed seeded permutation with no row left in place. Composition EI followed identical paths in both conditions. At an assumed XRD price of 0.01 and a common budget cap of 10.5, paired EI spent 10.1 on ten properties and ten spectra. Composition EI spent 10.0 on ten properties.
- With original spectral pairing, paired EI had higher mean confirmed regret than composition EI. The shortfall from the best archived coercivity averaged 2.4365 mT for paired EI and 2.3900 mT for composition EI, a difference of +0.0466 mT. Paired EI did better in 4 starts, tied in 20 and did worse in 8. The median difference was zero.
- With shuffled spectra, paired EI averaged 2.4464 mT regret, or +0.0565 mT relative to composition EI. It did better in 4 starts, tied in 22 and did worse in 6. Original pairing reduced mean regret by 0.0099 mT relative to this shuffle, about 0.10% of the archived coercivity range. Original pairing did better than shuffled pairing in 5 starts, tied in 20 and did worse in 7. Both comparisons had a median difference of zero.
