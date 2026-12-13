# Experiment 109: Does acquired XRD improve early Cr–Mn–O optimization under a 40-measurement cap?

- Experiment number: **109**
- Experiment key: `study:p5-crmno-early-xrd-replay`
- Status: `science_complete`
- [Original report](../studies/p5-crmno-early-xrd-replay/FINDINGS.md)
- Original report SHA-256: `34e2f4a9ed31390edba6e967614812637ff507471fd7a3edf7b78c2efc64d81b`

Experiment 109 compared acquired XRD with composition-only EI and local mapped controls across two 175-site Cr–Mn–O pools, using 24 matched starts per pool and 40 measurements per path. The equal-pool direct gain averaged -0.0100 [-0.0208, +0.0007] eV across measurements 7–20 and was -0.0003 [-0.0031, +0.0025] eV at 40. The practical early result was excluded at the registered margin and the terminal result was excluded at the registered margin.

Locust job 191065 completed 288 retrospective paths. Each path included six
matched starting observations. The original 350 measured records came from
Experiment 100. This replay used new matched starts and no new physical
experiments. Bands below are paired pointwise 95% bootstrap intervals over
starts within fixed pools. A positive gain favors correctly paired XRD.

![Confirmed regret and target attainment through 40 measurements](../studies/p5-crmno-early-xrd-replay/e109_results.png)

## Confirmed regret by budget

The primary endpoint is measurement 40. The predeclared early summary is the
mean of measurements 7–20 from the same trajectories. Practical improvement
requires a lower interval bound above 0.05 eV over composition and above zero
over local mapped spectra.

| Pool | Measurements | Gain over composition (eV) | Gain over local maps (eV) | Practical improvement |
|---|---:|---:|---:|---|
| A | 7–20 mean | -0.0152 [-0.0308, +0.0001] | +0.0021 [-0.0068, +0.0118] | Excluded at the registered margin |
| A | 40 | -0.0007 [-0.0056, +0.0046] | -0.0008 [-0.0030, +0.0013] | Excluded at the registered margin |
| B | 7–20 mean | -0.0048 [-0.0200, +0.0093] | -0.0030 [-0.0117, +0.0049] | Excluded at the registered margin |
| B | 40 | +0.0000 [-0.0024, +0.0024] | -0.0003 [-0.0012, +0.0004] | Excluded at the registered margin |
| Equal-pool mean | 7–20 mean | -0.0100 [-0.0208, +0.0007] | -0.0004 [-0.0066, +0.0059] | Excluded at the registered margin |
| Equal-pool mean | 40 | -0.0003 [-0.0031, +0.0025] | -0.0005 [-0.0017, +0.0006] | Excluded at the registered margin |

| Pool | Measurement | Composition regret (eV) | Acquired XRD regret (eV) | Mapped XRD regret (eV) | Composition within 0.05 eV | XRD within 0.05 eV |
|---|---:|---:|---:|---:|---:|---:|
| A | 10 | 0.1029 | 0.1262 | 0.1302 | 7/24 | 2/24 |
| A | 15 | 0.0993 | 0.1080 | 0.1114 | 7/24 | 4/24 |
| A | 20 | 0.0840 | 0.1000 | 0.0974 | 9/24 | 4/24 |
| A | 30 | 0.0496 | 0.0461 | 0.0501 | 15/24 | 18/24 |
| A | 40 | 0.0273 | 0.0280 | 0.0272 | 23/24 | 24/24 |
| B | 10 | 0.0445 | 0.0413 | 0.0411 | 13/24 | 15/24 |
| B | 15 | 0.0233 | 0.0370 | 0.0324 | 19/24 | 16/24 |
| B | 20 | 0.0130 | 0.0209 | 0.0181 | 23/24 | 20/24 |
| B | 30 | 0.0030 | 0.0024 | 0.0019 | 24/24 | 24/24 |
| B | 40 | 0.0008 | 0.0008 | 0.0005 | 24/24 | 24/24 |

## When each policy reached the target

The mean measurement count assigns 41 to starts that had yet to reach target
at 40. The final two columns compare composition-only with acquired XRD. The
four timing categories cover all 24 matched starts in each pool.

| Pool | Target relative to optimum | Composition count | XRD count | Mapped count | Hits at 40, composition vs XRD | XRD earlier / same and reached / later / neither reached |
|---|---|---:|---:|---:|---:|---:|
| A | Exact | 38.46 | 39.83 | 39.25 | 3/24 vs 1/24 | 1 / 0 / 2 / 21 |
| A | Within 0.05 eV | 22.79 | 24.75 | 24.81 | 23/24 vs 24/24 | 7 / 4 / 13 / 0 |
| B | Exact | 25.12 | 21.75 | 22.57 | 23/24 vs 23/24 | 13 / 1 / 10 / 0 |
| B | Within 0.05 eV | 10.08 | 10.62 | 10.05 | 24/24 vs 24/24 | 8 / 8 / 8 / 0 |

These two tasks share HTEM lineage. The fixed local maps preserve
within-wafer and composition-local spectral similarity. The reported starts
measure replay sensitivity within the two archives. The comparison tests one
acquired PCA representation and one optimizer.

[Registered design](../studies/p5-crmno-early-xrd-replay/DESIGN.md) · [Data provenance](../studies/p5-crmno-early-xrd-replay/DATA_PROVENANCE.md) · [Audited estimates](../studies/p5-crmno-early-xrd-replay/result/evidence/summary.json) · [Post-run review](../studies/p5-crmno-early-xrd-replay/POST_RUN_REVIEW.md)
