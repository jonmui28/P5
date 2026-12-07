# Experiment 53: p5-spectral-replication-e53-v1-block

- Experiment number: **53**
- Experiment key: `campaign:p5-spectral-replication-e53-v1-block`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-spectral-replication-ten-v1.md`.

Original record SHA-256: `d4ddb8c7610a49860949189f84472bb29500b765e76448bca48e8fee7477c191`.

## Experiment 53: On the distinct reused 278-material FeGaPd pool, does unchanged paired EI improve best-observed raw archived SQUID response over composition EI, and does native pairing differ descriptively from one fixed shuffled pairing?

State: complete.

Factory analysis (local execution artifact)

- Both policies started from the same six measured rows for each of 64 FeGaPd anchors and obtained ten property readings under a common 10.5-unit budget. Paired EI also obtained ten XRD scans, spending 10.1 units versus 10.0 for composition EI. All anchors used the same fixed, seeded spectral shuffle, and composition EI followed identical paths under native and shuffled pairing. The spectral measurements therefore displaced zero property readings.
- Native paired EI had worse average best-observed raw SQUID response than composition EI in this replay. Mean regret, the gap from the recorded maximum to the best paid observation, was 0.15609 for native paired EI and 0.07922 for composition EI. The paired difference was +0.076875 archived response units. Native paired EI did better on 5 starts, tied on 51 and did worse on 8. The median difference was zero.
- Native pairing also had higher mean regret than the fixed shuffle by 0.05125 archived response units. Native did better on 7 starts, tied on 49 and did worse on 8. The median difference was zero. Shuffled paired EI itself had 0.025625 units higher mean regret than composition EI.
- All 278 raw SQUID labels matched the first column of the original source table in row order. Nineteen rows tied at the recorded maximum of 10. Three starts already reached it at initialization. Composition EI finished at the ceiling on 54 of 64 starts, native paired EI on 52 and shuffled paired EI on 51. Native pairing thus reached the ceiling once more than shuffled pairing despite its larger average shortfall.
- At the same ten-property horizon, the earlier native paired-EI replays also had higher mean regret than composition EI on Nb–V–Mn–O (+0.00971 eV) and FeCoNi coercivity (+0.04656 mT). The three results describe distinct, previously used chemical pools. The benefit observed on independent synthetic libraries has yet to be demonstrated on an independent measured library.
