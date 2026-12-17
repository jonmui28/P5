# Experiment 134 follow-up connectivity census

## Exact archive and the alternate cohort

The original Sr cohort cannot activate the frozen E134 guard. It contains 254 retained perovskite networks and one loss. After excluding the incumbent, a campaign can have at most one example of the loss state, while the guard needs two observations in each state.

The alternate cohort was fixed before inspecting its row-level connectivity. It consists of all released `A(B₀.₅Se₀.₅)O₃` recipes in the same public computed archive. `A1=A2` within each recipe, A varies across recipes, and Se must have nominal oxidation +4 on its own B site. The two equimolar B elements must differ, and both source orders were included. The source publication reports 1,956 network losses and 1,770 retentions for B-site Se⁴⁺ across its complete archive, which motivated this chemistry-level rule. No contribution was selected by its connectivity or property. [Source paper and connectivity validation](https://pmc.ncbi.nlm.nih.gov/articles/PMC10147628/#Sec11) · [Publisher archive](https://contribs.materialsproject.org/projects/Multinary_Oxides)

The exact alternate count is 136 unique recipes with 18 A-site species and 25 B-site species. The source provides 116 retentions and 20 losses. The canonical roster uses A and the ordered B pair as its key and freezes the contribution IDs. The nominal freeze covered 12 pages from two explicitly paginated, ID-sorted queries, with 42 eligible recipes from the B1 query and 94 from the B2 query. The follow-up requested the same fields and added only `data.perovskite`. It verified the exact metadata join before recording class counts. [Nominal API, B1 page 1](https://contribs-api.materialsproject.org/contributions/?project=Multinary_Oxides&data__elements__B1__exact=Se&_fields=id%2Cidentifier%2Cformula%2Cdata.elements%2Cdata.oxidation%2Cdata.tolerance&_limit=500&_sort=id&page=1) · [Nominal API, B2 page 1](https://contribs-api.materialsproject.org/contributions/?project=Multinary_Oxides&data__elements__B2__exact=Se&_fields=id%2Cidentifier%2Cformula%2Cdata.elements%2Cdata.oxidation%2Cdata.tolerance&_limit=500&_sort=id&page=1)

## Support under geometry-only starts

The check uses 48 distinct 12-recipe maximin starts selected by composition alone, extending each start through 40 recipes by the same maximin rule. Distances use separate A identity and equimolar B fractions plus the nominal tolerance factors `t` and `tau`, each at half its standardized roster scale. The median 12-recipe start spans 11 A species. Every potential incumbent is checked against the frozen requirement of at least two previous observations per state after removing that incumbent. With three observations per state, any incumbent satisfies the count requirement. With exactly two in the smaller class, only an incumbent in the other class does.

| Number of geometry-selected recipes | Histories that clear the count guard for at least one incumbent | Histories that clear the count guard for every incumbent |
| --- | ---: | ---: |
| 12 | 28/48 | 8/48 |
| 13, before the first local choice at assay 14 | 31/48 | 11/48 |
| 20 | 48/48 | 48/48 |
| 40 | 48/48 | 48/48 |

At the first local slot, 31/48 histories also have at least one possible incumbent that clears the 0.05 forecast-spread requirement. None clears the spread requirement for every incumbent. Of the 672 local slots in the geometry schedule, 646 can activate for some incumbent and 150 activate for every incumbent. The registered rotation thresholds can be met in five or more slots for all 48 starts when allowing the qualifying incumbent to vary by slot. No start guarantees five qualifying rotations across every possible incumbent. These bounds use hypothetical incumbents on a geometry-only schedule. The target-dependent incumbent, realized adaptive activation and optimization performance require a campaign.

## Reproduction and scope

Run `python -B census.py . nominal` followed by `python -B census.py . support` from this directory. The script requires NumPy, SciPy and `curl.exe`. The receipts record exact URLs and digests for each downloaded page. The canonical nominal roster digest is `4b162e8bc4e12dc3001743db16ebe41a7d4289a6b8284108e0369b29aadc6355`. The geometry-only schedule digest is `285c95dca47f9cae54261e8f4a813a35864bade86fc697fee3dfaf8c645170b4`.

The Se⁴⁺ archive can support an active test of the original guard. It leaves genuine uncertainty about how often the structural allocator will activate early and whether it will improve regret. The census fetched no enthalpies, ran no outcome optimization and retained no candidate-level connectivity labels. No synthetic dataset was needed to check class support. [Nominal receipt](nominal_receipt.json) · [Support receipt](support_receipt.json) · [Census code](census.py)
