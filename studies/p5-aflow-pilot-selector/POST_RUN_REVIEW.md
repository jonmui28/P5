# P5 Experiment 146 independent post-run review

**The frozen provisional selector failed its registered AFLOW test.** Both cutoff rules chose measured-phase optimization on all 48 starts. Their campaign paths and regret were therefore identical to always using measured phase. Independent replay reproduced every result and input seal, including the original ordered pilot identities, both continuations, 2,688 post-pilot acquisition choices, 96 selector decisions, and all ten simultaneous paired intervals. [Independent campaign audit](independent_campaign_audit.json) · [Primary assessment](assessment.json)

| Policy | Mean regret, assays 13–20 | Mean regret at assay 40 | Exact optima at 40 |
| --- | ---: | ---: | ---: |
| Composition-only EI | 1001.16 | 690.97 | 2/48 |
| Always measured phase | 1025.35 | 731.86 | 2/48 |
| Weighted coverage selector | 1025.35 | 731.86 | 2/48 |
| Readability-only selector | 1025.35 | 731.86 | 2/48 |

Units are meV/atom. The weighted selector's mean gain over composition-only EI was −24.19 [−53.07, −3.65] early and −40.89 [−186.04, 110.09] at assay 40. The former breached the registered early-harm safeguard. Terminal efficacy of the fixed measured-phase policy relative to composition remains uncertain. The selector's gain over always using measured phase was exactly zero at both endpoints. [Primary assessment](assessment.json) · [Frozen registration](registration.json)

Every one of the 576 pilot slots had an available structure readout. The weighted score ranged from 0.6324 to 0.6504, above the frozen Li median cutoff of 0.2576911027528043 in every start. The readable fraction stayed at 1.0 and likewise exceeded 0.375. The hypothetical all-readable calculation made the same weighted decisions. The source provides ample readable phases but essentially no variation in pilot availability, so this rule could neither separate campaigns within AFLOW nor outperform its chosen fixed policy. These data still leave room for a different selector. A hindsight choice between the two exact saved continuations would have reduced mean terminal regret by 69.59 meV/atom over always composition and 110.48 over always phase. That upper bound uses completed campaigns and supplies no deployable variable. [Exact development cutoffs](cutoff_receipt.json) · [Primary assessment](assessment.json)

The exact amended AFLOW pool retained 1,036 binary element pairs. The independent source audit checked 2,072 signed enthalpies, exact encoded rewards and measured-phase labels, and the two CeMg source records with unavailable formation enthalpy. CeMg did not occur in any starting panel, and the amendment preserved all 48 original ordered pilot compositions. The result applies to this one AFLOW source family and equiatomic selection across element pairs. [Source completeness amendment](SOURCE_COMPLETENESS_AMENDMENT.md) · [Independent input audit](independent_energy_audit.json)

Locust job 193044 completed successfully in 11 seconds. Its raw result SHA-256 is `cd8fcf0eb73684c414016b42ef0244c5f4e28b82641d424a5fa95c053e8f56b2`. The independent campaign used the prior dense posterior solver to reconstruct decisions separately from the production GP code. [Independent implementation](independent_campaign_audit.py) · [Locust execution receipt](execution_receipt.json)
