# Experiment 40: p5-nonlinear-kg-e40-v1-block

- Experiment number: **40**
- Experiment key: `campaign:p5-nonlinear-kg-e40-v1-block`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-nonlinear-kg-ten-v1.md`.

Original record SHA-256: `772a9c8377443921b5d8b40cd08699300e789890ecb0587b61a5ac3c1e8a7e21`.

## Experiment 40: Do fixed or initial-evidence-weighted continuation-ratio selectors reliably improve the next confirmed property outcome on fresh native libraries without material null-spectrum harm?

State: complete.

Factory analysis (local execution artifact)

- Neither continuation-ratio selector demonstrated a reliable improvement over direct expected improvement (EI) on fresh native libraries. Lower confirmed regret is better. The mean selector-minus-EI difference was −0.00379 for initial-evidence weighting (simultaneous interval −0.02565 to +0.01806) and +0.00095 for fixed weighting (−0.02220 to +0.02419). Both readiness gates failed, supporting the decision to hold off on a full adaptive campaign.
- The comparison used 64 independent synthetic libraries with registered seeds and three matched starts per library. Within each comparison, both arms paid for the same initial property and spectral data and had one property assay remaining under a 1.5-unit incremental cap. Actual spending differed. On native libraries, the weighted and fixed selectors spent 1.172 and 1.155 units on average, respectively, versus 1.000 for direct EI.
- Mean effects with null spectra were close to zero. The regret difference was +0.00002 for initial-evidence weighting (−0.01173 to +0.00895) and −0.00179 for fixed weighting (−0.01299 to +0.00569). Those upper bounds quantify the worsening compatible with the data. Both native-minus-null intervals also crossed zero, leaving a native-specific advantage unresolved.
- Scans often changed the next assay without reliably improving its outcome. On native starts, the weighted selector scanned 68.8% of the time and changed the property choice on 37.5% of starts. It forecast a mean gain of 0.0110 and realized 0.0038. The fixed selector scanned on 62.0%, changed the choice on 35.4%, forecast 0.0053 and realized −0.0010. Both forecast-error intervals included zero. Independent action choices agreed on about 72% of native starts for each selector.
