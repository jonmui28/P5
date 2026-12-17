# Experiment 135 source qualification

## Frozen public cohort

Experiment 135 uses the 136 canonical `A(B₀.₅Se₀.₅)O₃` recipes retained in the Experiment 134 support census. Both nominal A sites contain the same element within a recipe. A varies across the archive. Se occupies either B position with the source's nominal oxidation of +4, and the other equimolar B element differs. Each released recipe contributes one DFT-relaxed structure and one matching decomposition enthalpy. The parent study reports both retained and lost octahedral connectivity among B-site Se⁴⁺ entries, motivating this chemistry rule before the present target outcomes were requested. [Source article](https://doi.org/10.1038/s41597-023-02127-w) · [Publisher archive](https://contribs.materialsproject.org/projects/Multinary_Oxides)

The copied census receipt pins 12 nominal-only source pages from the B1/B2 queries. The assembler refetched all pages by their exact URLs, verified every byte digest and recovered all 136 original contribution IDs in canonical `(A, B, B′)` order. The original row-identity digest is `4b162e8bc4e12dc3001743db16ebe41a7d4289a6b8284108e0369b29aadc6355`. The qualified roster has 18 A-site elements and 25 B-site elements. Every policy sees the same 45 nominal features. They comprise 18 A-site indicators, 25 B-site fractions and the Goldschmidt and Bartel tolerance factors, each centered and scaled by its roster population standard deviation and multiplied by 0.5. This reproduces the geometry that was frozen in the support census. [Nominal census receipt](nominal_receipt.json) · [Nominal records](nominal_roster.json)

## Same-record outcomes

The official outcome projection was requested by exact contribution ID in three batches of 48, 48 and 40 recipes. It separately requests `data.perovskite` and `data.dH.decomposition`. All admitted rows must join exactly to their copies of the source nominal metadata. The signed enthalpy is stored in eV/atom and is compared as its negative in meV/atom, with no truncation. `Yes` maps to retained network (1) and `No` to lost network (0). The published classifier uses corner-sharing connectivity of the DFT-relaxed geometry. The published enthalpy is relative to Materials Project competing phases and includes structure-type-dependent anion corrections. This benchmark treats connectivity as an observation of a particular computed structure under the source workflow. An experimental phase assignment is outside its scope. [Publisher data records](https://pmc.ncbi.nlm.nih.gov/articles/PMC10147628/#Sec8) · [Connectivity classification](https://pmc.ncbi.nlm.nih.gov/articles/PMC10147628/#Sec11)

| Source artifact | SHA-256 |
| --- | --- |
| Nominal census receipt | `1da1ecc2da02336a2758aa1c2561b46060d4fbe6f3d3098d0ab37b30339b476a` |
| Exact nominal roster file | `7574eb393a87ce0bee62d3efbb399fa92a8a1232cbce8ce8eaea71bb97957036` |
| Outcome source archive | `0286a71f6dc44287b371448d9cc58aac7a98222c419fa180c2cea763651bd1c0` |
| Outcome page receipt | `2d33b7ff97fad86ab597cae27c0f974e6021b070d3edbe363d2cc22752127bac` |

The outcome receipt records all exact query URLs, member byte counts and SHA-256 digests. The assembler opens the outcome archive only in its explicit assembly mode with the preregistered source and nominal hashes. [Outcome page receipt](source_outcome_receipt.json) · [Assembler](prepare.py)
