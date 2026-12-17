# Experiment 156 independent result review

Locust job 193075 completed with exit 0:0 and matched the sealed plan and synthetic manifest. I independently reconstructed all six evaluator arrays from the public geometry and three fixed seeds. All 2,106 topology labels matched, and the maximum absolute reward discrepancy was 4.65 × 10⁻¹² synthetic units. I independently verified 240 paths with 40 distinct assays, 1,344 recipe EI proposals, 1,344 same-history diagnostics, 270 sampled proposals across five arms, and all 48 adjusted intervals. [Execution receipt](execution_receipt.json) · [Registration](registration.json) · [Independent audit](independent_audit.json)

No generated condition passed either registered efficacy criterion. The interaction below subtracts the null condition’s regret gain over the uncoupled GP from the shared condition’s gain, paired by starting history. Positive numbers favor the shared mechanism. The ranges show how the interaction mean changes when removing one matched start from that map. All entries are in synthetic reward units. [Paired assessment](assessment.json) · [Independent audit](independent_audit.json)

| Independent map | Assays 13–20 | Leave-one-start-out range | Assay 40 | Leave-one-start-out range |
| --- | ---: | ---: | ---: | ---: |
| 1 | +2.39 | +0.69 to +2.74 | −7.24 | −8.64 to −3.95 |
| 2 | +5.56 | +0.94 to +6.36 | −5.87 | −6.71 to −0.24 |
| 3 | −7.60 | −8.97 to −3.15 | +12.89 | +6.38 to +15.21 |

The sign reversed between the early window and assay 40 for every map. It remained the same for each window when omitting any one start in that map. Reassignment met the bank-level activity requirement on all three shared maps and on the third null map. The first two null maps each had 5/8 qualifying starts, short of the required 6/8. The three maps provide three independent tests of this synthetic coupling. Under these fixed campaign and prior settings, adding a common topology field to the reward did not consistently improve search. [Independent audit](independent_audit.json) · [Generator receipt](synthetic_topology_receipt.json)
