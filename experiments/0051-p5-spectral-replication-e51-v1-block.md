# Experiment 51: p5-spectral-replication-e51-v1-block

- Experiment number: **51**
- Experiment key: `campaign:p5-spectral-replication-e51-v1-block`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-spectral-replication-ten-v1.md`.

Original record SHA-256: `d4ddb8c7610a49860949189f84472bb29500b765e76448bca48e8fee7477c191`.

## Experiment 51: At a common total budget of 16.5 on the same reused measured archive and E50 cases, how does allocating twelve rather than six initial observations change paired EI relative to composition EI?

State: complete.

Factory analysis (local execution artifact)

- The comparison used the same 64 E50 anchors on one 300-material archive. The protocol specified reuse of the E50 seeds, and the completed replay verified the same anchors, fixed spectral shuffle, and first six coordinates and property values in both allocations. Under the common 16.5 budget, every arm measured 16 properties. Paired EI spent 16.16 including 16 XRD scans, and composition EI spent 16.00. Scheduling 12 initial observations left four adaptive choices, down from ten.
- With native spectra, allocating 12 initial observations improved paired EI’s mean standing relative to composition EI by 0.01220 eV. The paired-minus-composition difference in best-observed regret went from +0.01070 eV at six initial observations to −0.00150 eV at twelve, where lower regret is better. The relative difference improved on 11 starts, stayed unchanged on 42, and worsened on 11. At twelve, the two policies tied on 60 of 64 starts.
- Both policies found worse band gaps on average with twelve initial observations. Native paired EI’s mean regret rose from 0.11908 to 0.21822 eV (+0.09914 eV), and composition EI’s rose from 0.10838 to 0.21973 eV (+0.11134 eV). Paired EI gained ground because composition EI lost more.
- The relative gain was larger with shuffled spectra. The paired-minus-composition regret difference moved from +0.03741 to −0.01651 eV, a change of −0.05392 eV. The native change minus the shuffled change was +0.04172 eV, with a median of zero across starts. This fixed shuffle therefore provides no evidence that correct spectral pairing drove the relative gain.
