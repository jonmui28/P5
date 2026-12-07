# Experiment 39: p5-nonlinear-kg-e39-v1-block

- Experiment number: **39**
- Experiment key: `campaign:p5-nonlinear-kg-e39-v1-block`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-nonlinear-kg-ten-v1.md`.

Original record SHA-256: `772a9c8377443921b5d8b40cd08699300e789890ecb0587b61a5ac3c1e8a7e21`.

## Experiment 39: Can a two-step scan-then-property selector prospectively improve the next confirmed property outcome, and can initial-only relationship weighting suppress null-spectrum harm?

State: complete.

Factory analysis (local execution artifact)

- E39 did not establish that scanning before the final property assay improves the confirmed outcome. With initial-data weighting, the native-spectrum ratio selector reduced mean confirmed regret by 0.0087 relative to its own direct expected-improvement (EI) control. The simultaneous interval for selector minus control was [−0.0611, 0.0571], and only 4 of 16 libraries had lower regret. The terminal selector scanned on 97.9% of starts and also had an inconclusive difference of −0.0121 [−0.0654, 0.0539]. The readiness gate failed.
- E39 compared selectors on the same prepaid paired data across 16 registered synthetic library seeds, with three starts per library. The models shared fitted components and differed only in their initial weight on spectral independence. Each arm had a 1.5-unit incremental cap and one remaining property assay. Native empirical ratio selection spent 1.125 units on average versus 1.000 for direct EI. The unused balance could not fund a second property assay, so the comparison measures the incremental value of a scan after spectral startup costs have already been paid.
- Initial-only weighting reduced exposure to null spectra. Mean weight on independence was 0.640 under null spectra and 0.164 under native spectra. Relative to fixed weighting, empirical weighting reduced the null ratio selector’s scan rate from 22.9% to 14.6% and increased its native scan rate from 41.7% to 50.0%.
- Fewer null scans did not reduce the ratio selector’s observed regret penalty relative to direct EI. Under both weighting schemes, mean null regret exceeded the corresponding EI control by 0.0120 [0.0000, 0.0338], with no library showing lower regret. Empirical weighting lowered absolute null selector regret by 0.0022, but it lowered direct-EI regret by the same amount. The empirical selector’s native-minus-null difference in its effect relative to EI was −0.0207 [−0.0672, 0.0291], leaving a native-specific benefit unresolved.
- Earlier diagnostics explain why testing a prospective selector was warranted. With 12 labels and access to every held-out spectrum, the nonlinear model reduced native recommendation regret relative to composition alone by 0.2019 [0.1222, 0.2851]. In the eight-library single-scan audit, hindsight selection improved the next property assay even under null spectra at six initial labels. Neither diagnostic shows that a policy can identify a useful scan before seeing its outcome and recover its cost.
