# Experiment 139 independent plan review

**Approved for exact Castelli source assembly and baseline-only Locust headroom.** The reserved campaign requires an independently reproduced passing baseline receipt. No eligible Castelli lattice or formation-energy values were decoded during this plan review.

This test asks whether acquired lattice measurements improve formation-energy optimization when the model assigns a nonnegative penalty to cubic-reference size mismatch. Experiment 131 used lattice-residual geometry on the Yang SLME search. The present model changes the paid responses entering the property mean at the measured geometry and leaves the query on a public nominal reference. It does not require predicting the unmeasured lattice. E138 used acquired bonds to weight other paid substitution responses. [Experiment 131](https://github.com/jonmui28/P5/blob/main/experiments/0131-p5-yang-lattice-prior.md) · [Experiment 138](https://github.com/jonmui28/P5/blob/main/experiments/0138-p5-max-donor-transfer.md)

## Source and physics convention

The eligible outcomes are from the published Castelli cubic `ABO₂N` calculations as archived by Matminer. The candidate roster takes one nominal representation per unordered cation composition. It contains the 52 same-cation pairs and all 1,326 distinct-cation pairs. The larger covalent-radius species is the nominal A role, with a deterministic element-symbol tie rule. This choice comes from composition before any archive structure is read. Unit occupancy, species counts and conventional cubic cell checks occur during approved assembly. The source cell checks do not assign its individual cation positions to the nominal proxy. The target is negative signed `e_form` divided by five and converted to meV/atom. Matbench documents this field as eV per entire five-atom cell and acquired it from `castelli_perovskites` by retaining the structure and target columns without rescaling. [Castelli data description](https://doi.org/10.1039/C2EE22341D) · [Matbench source transform and units](https://www.nature.com/articles/s41524-020-00406-3.pdf#page=8) · [Exact source projection](https://github.com/hackingmaterials/matbench/blob/main/scripts/mbv01/castelli.py)

The model uses the cubic shell lengths `a/√2` for A–anion and `a/2` for B–anion. It weights A–O, A–N, B–O and B–N by `[8,4,4,2]/18`. With fixed Cordero radius sums as the bond reference, the nominal mismatch is the analytic minimum of the weighted quadratic. The acquired lattice adds the excess `(5/12)(a−a₀)²`, which is nonnegative before and after paid swaps. The scalar describes a cubic-reference geometry proxy. It does not separate a physical strain energy from electronic or chemical contributions to the archived DFT target. Oxygen's publication reference is based on its chemical potential in water vapor. [Covalent-radius reference](https://doi.org/10.1039/B801115J) · [Matminer field definition](https://hackingmaterials.lbl.gov/matminer/dataset_summary.html#matbench-perovskites)

## Matched policies and scientific scope

All policies see the same nominal recipe features, including nominal mismatch, use the same property normalization and Gaussian-process length mixture, and evaluate expected improvement against the true best counted reward. The nominal-only and the acquired-lattice mean models use the identical fixed nonnegative penalty grid and mixture prior. The acquired model uses measured mismatch only on the paid tape. Every unmeasured prediction uses the candidate's nominal mismatch. The fourth policy exchanges only paid nonnegative excess mismatch within disjoint same-A pairs. It preserves each recipient's nominal mismatch. The comparison tests the information in correctly paired paid excess under the model’s assumed sign and scale.

Each policy counts the same 12 starting measurements within 40. The first 24 geometry-only starts run the two actual nonstructural policies to qualify mean confirmed regret of at least 20 meV/atom for both at a common registered endpoint. The other 24 starts remain reserved. Report full regret trajectories and the registered endpoints over assays 13–20 and at assay 40. Assess whether the source swaps are active using paid excess movement, posterior mean shifts at the leading recipe-EI candidates, and realized choices, with the fitted penalty probability reported separately. A static structure-prediction score cannot launch the reserved run.

The independent nominal audit rebuilt the cubic mismatch formula and reproduced all 48 ordered starting tapes. All 288 preassigned pairs shared the nominal A species. Their public geometry distances ranged from 1.4142 to 1.4345 in the common normalized recipe coordinates. Initial pairings measure publicly available support. Actual movement in acquired excess and candidate selections is established from the returned campaigns. The original Hauser proposal did not run after its public attachment did not download. Published Hauser examples shown during source-provenance review were not used to choose inputs or settings for this Castelli study.

## Exact reviewed package

The final fabricated checks passed on independent rerun. They cover paid-only outcome and structure mutation, the nonnegative excess identity, exact no-excess and zero-penalty parity, valid pairing and the true paid incumbent in expected improvement.

| Reviewed file | SHA-256 |
| --- | --- |
| Registration | `7cb31528fd8bb88a04ac8093c57d8d172802739119968628ae6a940d4607438a` |
| Worker | `ba923ffa76e18f7254e59998f88725e8dbf535e5117838992b6eb09f8813fa04` |
| Source assembler | `dfd928da529e367d9d3657ec5113c2f10ae359a3489237ec2712cb50d6cfcf58` |
| Nominal geometry preflight | `5e48eae88fdf8a849c4440bdc9b04131ae7bb38f7d9ec9ca9b9ae70959675811` |
| Canonical trajectory analysis | `469f636927eccae3bbb50f8d63b12d715a43bb2cfb4d71c518a30bf7fe642776` |
| Headroom Locust launcher | `54e69268e2f4b4e72103ef077a490725546f614060806e96118dc8a492524355` |
| Campaign Locust launcher | `9f2330799d38d310112d135cf4cb564b36ea825ab6544e5a1e594addbba2ea7f` |
