# Experiment 211 source qualification

Use the exact archive of 3,526 calculated mixed-cation selenium oxides previously used in Experiment 136. Each nominal recipe has two distinct A-site cations and two distinct B-site cations in equal site fractions, with Se(IV) on a B site. The four cations are distinct. The compact tape preserves all 3,526 canonical rows, formulas, exact Materials Project contribution IDs and 75 public nominal coordinates. These comprise separate A- and B-site fractions and two nominal tolerance factors from E136. [Experiment 136 source qualification](https://github.com/jonmui28/P5/blob/main/studies/p5-mixed-se-topology-local/SOURCE_QUALIFICATION.md) · [Bare, Morelock and Musgrave data descriptor](https://doi.org/10.1038/s41597-023-02127-w)

The target is the negative of the signed decomposition enthalpy calculated against competing Materials Project phases, in meV per atom. A selected recipe also supplies the same DFT-relaxed record's binary corner-sharing connectivity flag. The eligible cohort contains 1,622 retained and 1,904 lost networks. This topology concerns the final structure from the source's relaxation workflow. An opposite flag between two nearby archived compositions identifies a difference in network retention at those sampled recipes. Locating an experimental phase boundary would require measurements from the material system. [Dataset documentation](https://doi.org/10.1038/s41597-023-02127-w)

The staging procedure verified the published E136 ZIP's size and SHA-256, all 28 cached source pages against their individual receipts, and the nominal recipe, source identifier, signed enthalpy, and topology in each of the 3,526 compact rows. It independently regenerated the 48 matched E136 unordered initial sets from the fixed nominal-distance algorithm and seed. Exactly 24 constitute development and 24 are reserved, with 12 counted recipes per set and no overlap in complete set membership. The two panel sets share one archive and can share individual starting recipes. The worker receives unchanged E136 arrays and exact saved ordered starts. The E202 residual-forest reference implementation, if used, is separately bound to its archived code and supplies no material records. [E136 published archive](https://github.com/jonmui28/P5/blob/main/artifacts/p5-experiment-0136-p5-mixed-se-topology-local.zip)

The independent availability census treated each starting recipe as a possible anchor and enumerated its nearest unmeasured neighbors in E136's fixed nominal geometry. It used the archive's topology labels for aggregate counting and never used the property to choose anchors or neighbors. An anchor can support a crossing if at least one eligible neighbor has an opposite topology.

| Unmeasured neighbors per anchor | Development anchors with a possible crossing | Reserved anchors with a possible crossing |
| ---: | ---: | ---: |
| 12 | 238/288 | 241/288 |
| 24 | 278/288 | 281/288 |
| 48 | 287/288 | 286/288 |
| 64 | 288/288 | 288/288 |

Even at 12 neighbors, every development and reserved panel contains a starting anchor with an available opposite-topology neighbor. This qualifies availability in the frozen geometry. Actual failed moves, adaptive restart counts, and confirmed regret must come from the blinded campaign. The numerical census and provenance receipts are staged as `source_e136/transition_census.json` and `source_e136/source_receipt.json`.
