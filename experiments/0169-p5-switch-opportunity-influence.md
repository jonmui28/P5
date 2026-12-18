# Experiment 169: How sensitive is AFLOW hindsight opportunity to individual starting histories?

- Experiment number: **169**
- Experiment key: `study:p5-switch-opportunity-influence`
- Status: `science_complete`
- [Original report](../studies/p5-switch-opportunity-influence/FINDINGS.md)
- Original report SHA-256: `cb6ed3aee11177220eeb7649e860a9ce3549222fab0c51197731834ba2ff12e5`

Reoptimizing the hindsight switch after removing one starting history at a time preserved the practical margin for **2 of the 4 early opportunities** and **8 of the 11 terminal opportunities** previously found in E168. These all came from AFLOW. Holding the original switch pattern fixed was more demanding. Only one early and six terminal opportunities remained practical after every omission without refitting the switch. [Numerical results](../studies/p5-switch-opportunity-influence/campaign.json) · [Independent review](../studies/p5-switch-opportunity-influence/POST_RUN_REVIEW.md)

The largest case, E162's terminal forest comparison, fell from 140.17 to a worst-deletion feasible gain of 116.71 meV/atom. In its full-roster witness, 13 selected starts contributed a positive gap over the property-only forest and the largest contributed 18.5% of those positive gaps. The fresh-start repeat E164 retained a worst-deletion feasible gain of 37.18 meV/atom at assay 40. Its early opportunity could fall to 8.79 with one omission. The terminal examples quantify an opportunity on a specific AFLOW archive, including a separate start panel. [Experiment 162](https://github.com/jonmui28/P5/blob/main/experiments/0162-p5-structure-supervised-forest.md) · [Experiment 164](https://github.com/jonmui28/P5/blob/main/experiments/0164-p5-forest-fresh-start-transfer.md)

## Influence analysis

The full-roster comparison uses all 42 original cases and the matched property-only, nominal, reassigned and standard EI paths. The deletion analysis targets the 15 case-windows already known to reach the 20 meV/atom threshold. Each leave-one-out solve uses the remaining-start denominator. Fixed-witness outputs also show what happens when the lost activation is denied while the original denominator is held constant. The companion-window uses the same choices and a 20 meV/atom mean harm limit. Concentration depends on a particular feasible binary witness and may vary among tied solutions. The calculation uses observed future paths and supplies no prospective pilot decision. [Registration](../studies/p5-switch-opportunity-influence/registration.json) · [Experiment 168](https://github.com/jonmui28/P5/blob/main/experiments/0168-p5-archived-pilot-switch-ceiling.md)

The next analysis checks which matched comparisons constrain the remaining practical opportunities. [Locust receipt](../studies/p5-switch-opportunity-influence/execution_receipt.json)
