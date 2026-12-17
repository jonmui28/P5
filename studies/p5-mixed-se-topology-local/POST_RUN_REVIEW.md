# Experiment 136 independent post-run review

## Baseline qualification on Locust

The E136 qualification cleared both registered headroom endpoints on the 3,526-recipe calculated archive. The first 24 fixed starting sets each contributed a global EI path and a matched recipe-local EI path. Both charged 12 initial assays against the 40-assay cap. No path began with or reached the archive optimum. The mean regret of both controls exceeded the common 20 meV/atom threshold at both endpoints, so the reserved panel qualified for the matched efficacy replay. [Registration](registration.json) · [Original audited gate](headroom_gate.json)

| Composition control | Mean regret, assays 13–20 (meV/atom) | Regret at assay 40 (meV/atom) |
| --- | ---: | ---: |
| Global expected improvement | 141.0583 | 82.5255 |
| Matched local allocation | 133.0158 | 86.2538 |

All 48 individual trajectories left at least 20 meV/atom at both endpoints. The median at assay 40 was 60.0312 meV/atom under each baseline. Headroom was present across the starting panel.

I independently checked the read-only Locust return for job `192972` with a dense-solve implementation of the two-scale composition GP and expected improvement. The audit rebuilt the 75 nominal features and all 48 geometry-based schedules, then reproduced every one of the 1,344 adaptive baseline choices and all confirmed regret receipts. It verified the approved registration, worker and input bundle hashes, the exact first panel and the raw and audited headroom digests. The audit accessed nominal metadata and property outcomes. The topology archive member remained unopened during qualification. [Independent baseline audit](independent_headroom_audit.json) · [Independent audit code](independent_audit.py)

## Reserved campaign on Locust

After reproducing the passing gate, I checked the 3,526 public exact-ID joins from the archived publisher responses against the prepared property and topology arrays. I reconstructed the 24 reserved starts, all 2,688 adaptive choices over 96 paths, and all 336 same-history shortlist, swap and selection comparisons. This includes a separate maximum-cardinality check on each eligible swap graph, the cap and incumbent exclusions, all confirmed regrets, and the six adjusted intervals. Both returned output digests match their Locust job logs. [Independent campaign audit](independent_campaign_audit.json) · [Headroom log](headroom-192972.log) · [Campaign log](campaign-192973.log)

| Reserved policy | Mean regret, assays 13–20 (meV/atom) | Regret at assay 40 (meV/atom) |
| --- | ---: | ---: |
| Global composition EI | 146.3227 | 109.7167 |
| Matched recipe-local allocation | 138.9622 | 84.9022 |
| Intact topology-local allocation | 139.9204 | 104.0960 |
| Matched swapped-topology allocation | 143.0118 | 103.8257 |

Both states were adequately represented on 335 of 336 paid local histories. Intact topology activated in 330 local decisions and changed 198 choices relative to recipe-local allocation on the same histories. Through assay 20 it activated in 90 of 96 decisions and changed 50. The matched label swaps altered the selected recipe in 267 same-history local decisions, including 63 through assay 20. The maximum donor distance, 1.7870031, was within the frozen 1.7900318 cap. There were 295 qualifying perturbations and all 24 starts cleared the required five-slot minimum. The registered attribution control passed. [Independent campaign audit](independent_campaign_audit.json)

The intact policy did not establish a practical gain at either endpoint. Every adjusted upper bound for a gain versus the three alternatives was below 20 meV/atom. At assay 40, the intact policy trailed matched recipe-local allocation by 19.1938 meV/atom on average. The paired gain interval was [−41.3615, −1.3515] meV/atom, with zero intact wins, 17 ties and seven losses. The small mean gains versus global composition and the matched topology control did not clear the adjusted bounds. The intervals describe variability across starting sets on one calculated archive. [Registration](registration.json) · [Regret summary](summary.json)

E136 establishes that this incumbent-state allocation can act with both paid connectivity states and materially alter decisions in a campaign with substantial headroom. Those conditions were insufficient for improved confirmed regret on this archive. The result addresses the E134 activation gap and E135 ceiling and control limitations for this allocator. It leaves other uses of acquired structure and other materials domains open.
