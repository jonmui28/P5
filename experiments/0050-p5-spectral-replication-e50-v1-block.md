# Experiment 50: p5-spectral-replication-e50-v1-block

- Experiment number: **50**
- Experiment key: `campaign:p5-spectral-replication-e50-v1-block`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-spectral-replication-ten-v1.md`.

Original record SHA-256: `d4ddb8c7610a49860949189f84472bb29500b765e76448bca48e8fee7477c191`.

## Experiment 50: How does the frozen paired-EI policy compare with composition EI on one reused 300-material measured Nb–V–Mn–O archive, under original versus shuffled spectral pairing and a declared near-free sensitivity cost?

State: complete.

Factory analysis (local execution artifact)

- Composition EI had lower mean regret under both spectral pairings. With the original spectra, mean regret was 0.19928 eV for paired EI and 0.18956 eV for composition EI, a paired-minus-composition difference of +0.00971 eV. Paired EI won 4 of 64 starts, tied 51 and lost 9. Regret measures how far the best observed label fell below the archive maximum, so lower is better.
- With shuffled spectra, paired EI averaged 0.20195 eV regret, or +0.01239 eV relative to composition EI. It won 7 starts, tied 50 and lost 7. Original pairing reduced paired EI’s mean regret by 0.00268 eV relative to shuffling, although it did better on only 5 starts, tied on 47 and did worse on 12. All three contrasts had a median of zero.
- The methods shared the same six initial materials and property labels within each seeded start. All 64 starts used one fixed, seeded shuffle, and composition EI followed identical query paths in both conditions. At the assumed XRD price of 0.01 and common budget cap of 10.5, both methods obtained 10 property labels. Paired EI also obtained 10 spectra, spending 10.1 units versus 10.0 for composition EI. All costs reconciled, so displaced property assays cannot explain the observed regret gap.
