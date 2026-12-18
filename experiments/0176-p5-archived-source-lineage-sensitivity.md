# Experiment 176: How much does repeated source use shape the headline benchmark comparison?

- Experiment number: **176**
- Experiment key: `study:p5-archived-source-lineage-sensitivity`
- Status: `science_complete`
- [Original report](../studies/p5-archived-source-lineage-sensitivity/FINDINGS.md)
- Original report SHA-256: `7846965e85f8687fc456ab71206ea29edc3cfb5a44322d7ca164e7c569cfab59`

The descriptive terminal gain over ordinary composition EI fell from **33.92 to 17.00 meV/atom** when each source lineage received equal weight. Omitting the AFLOW lineage left a mean gain of **0.71 meV/atom** and zero case-level practical gains over ordinary EI. The three original case-level gains all use the same full AFLOW archive. [Exact source summaries](../studies/p5-archived-source-lineage-sensitivity/campaign.json) · [Independent review](../studies/p5-archived-source-lineage-sensitivity/POST_RUN_REVIEW.md)

| Weighting or retained cases | Early vs EI | Early vs matched property | Terminal vs EI | Terminal vs matched property |
| --- | ---: | ---: | ---: | ---: |
| Equal case | −2.28 | −4.73 | +33.92 | −4.01 |
| Equal lineage | −1.98 | −1.93 | +17.00 | −0.79 |
| Equal remaining case, omitting AFLOW | −2.06 | +0.95 | +0.71 | +2.22 |
| AFLOW cases alone | −2.58 | −12.30 | +78.20 | −12.31 |

Mean confirmed regret gains are in meV/atom. The 42 recorded cases include 18 AFLOW, 12 Li-derived, 6 Castelli oxynitride, 4 MAX carbide, and 2 selenium-oxide cases. The equal-lineage calculation averages the five lineage means. The leave-one-lineage-out calculation weights equally across retained cases. Both describe the exact adaptive archive record, with no pooled interval or new material replication. The next analysis asks what the recorded reassignment activity permits us to say about the remaining structure-specific effects. [Registration](../studies/p5-archived-source-lineage-sensitivity/registration.json) · [Experiment 167](https://github.com/jonmui28/P5/blob/main/experiments/0167-p5-archived-structure-attribution.md) · [Execution receipt](../studies/p5-archived-source-lineage-sensitivity/execution_receipt.json)
