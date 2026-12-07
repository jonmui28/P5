# Experiment 43: p5-nonlinear-kg-e43-v1-block

- Experiment number: **43**
- Experiment key: `campaign:p5-nonlinear-kg-e43-v1-block`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-nonlinear-kg-ten-v1.md`.

Original record SHA-256: `772a9c8377443921b5d8b40cd08699300e789890ecb0587b61a5ac3c1e8a7e21`.

## Experiment 43: Can analytic conditional-network KG choose useful information at matched total cost when every network property assay has an observed spectral parent?

State: complete.

Factory analysis (local execution artifact)

- E43 failed the registered readiness test for repeated use of analytic conditional-network KG. On native spectra, network KG had higher mean confirmed regret than composition-only EI, 0.1303 versus 0.0749. The paired difference was +0.0554, with a simultaneous interval of [−0.0215, +0.1792]. The interval permits a native benefit, but the observed mean missed the required improvement of 0.01. On null spectra, network KG had higher regret by +0.0724 [+0.0023, +0.1967], and the upper bound exceeded the allowed harm margin of 0.02.
- The comparison matched the 12 initial property coordinates and the 17.5-unit budget cap across arms, using one registered start per library on 16 fresh synthetic libraries. The 128 trajectories represent paired comparisons within those libraries. Network arms paid 15 units for initial properties and spectra, spent 17.5 in total, and measured two additional properties. Composition EI paid 12 units initially, spent 17, and measured five additional properties. All costs and receipts reconciled. The economic comparison therefore includes the property assays forgone to obtain spectra.
- Against paired KG and paired EI, which paid the same spectral startup cost and measured the same number of properties, network KG reduced native mean regret by 0.0102 in each comparison. Both simultaneous intervals reached zero [−0.0363, 0]. Both null differences were exactly zero in this replay. The native-minus-null contrast against composition EI also favored native spectra, −0.0171 [−0.0449, 0]. Neither the paired-EI contrast nor the interaction met its required upper bound strictly below zero.
- Independent numerical evaluations agreed on the network action in 15 of 16 native libraries and 13 of 16 null libraries. Both cleared the 80% agreement threshold. The readiness failure came from the regret comparisons despite adequate numerical agreement.
- Native spectra did contain predictive information in an earlier held-out task. With 12 property labels and access to every held-out spectrum, the nonlinear model reduced recommendation regret versus composition by 0.2019 [0.1222, 0.2851]. A separate prospective test on 64 fresh libraries, where all arms had prepaid initial spectra, found a much smaller and uncertain native regret difference for the empirically weighted scan selector versus direct EI, −0.0038 [−0.0256, +0.0181]. These experiments address different decisions and costs.
