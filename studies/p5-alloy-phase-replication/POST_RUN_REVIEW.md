# Experiment 144 independent post-run review

Experiment 144 qualified for the early-budget comparison on the predeclared development panel. Actual baseline mean confirmed regret in meV/atom was 157.39 for composition EI and 160.48 for the full nominal VEC model over assays 13–20. At assay 40 the corresponding means were 9.45 and 2.13, below the common 20 meV/atom requirement. The terminal numbers remain a companion observation and harm check. [Verified headroom](independent_headroom_audit.json) · [Exact gate](headroom_gate.json)

The signed-energy reconstruction, held-out 24-start replays and phase controls were verified by independent implementation against the two Locust jobs. The audit recomputed 48 development paths, 120 reserved paths and all 672 intact same-history prefixes, including the actual minimum-cost inventory-preserving reassignment and the paid-only availability-matched labels. It reproduced the paired 12-comparison family, both endpoint decisions and activity checks. [Independent review data](independent_campaign_audit.json) · [Independent audit source](independent_audit.py) · [Locust execution receipt](execution_receipt.json)

| Policy | Assays 13–20 | Assay 40 |
| --- | ---: | ---: |
| Composition EI | 155.08 | 0.00 |
| Full nominal VEC | 165.26 | 3.24 |
| Availability-matched VEC | 154.77 | 9.73 |
| Intact measured phase | 154.90 | 9.73 |
| Strong reassignment | 154.49 | 9.73 |

Regret is in meV/atom and lower is better. Intact phase gained 0.18 [−7.76, 8.28] meV/atom early against composition EI. Availability-matched VEC gained 0.31 [−7.63, 8.43]. Both intervals exclude the registered practical gain of 20 meV/atom on this bank. Against full nominal VEC the respective early gains were 10.36 [−3.90, 26.58] and 10.49 [−3.77, 26.73]. All effects use registered adjusted intervals. The strongest composition baseline found the archive optimum from every reserved start by assay 40, while both availability-aware policies averaged 9.73 meV/atom regret. Their adjusted companion lower bound against composition EI was −25.95 meV/atom, outside the −20 harm safeguard. [Paired assessment](assessment.json)

Only 222 of 968 recipes produced a usable acquired phase label, 113 BCC-like and 109 FCC-like. The intact policy had two to seven recognized labels at every intervention prefix, with median four. Both classes appeared in 533 of 672 prefixes, with at least two observations per class in 235. A paid history with at most seven recognized labels cannot admit four effective label changes after accounting for global phase-name reversal. None met the registered effective perturbation requirement. The active null nonetheless changed 22 choices on the same intact history and masked VEC changed 18. None of the 672 active contrasts reached the 0.01 standardized EI-shift floor. There is no evidence of a practical early optimization gain here. The low realized availability and failure of the strong-null adequacy check leave exact identity attribution unresolved. [Paid support audit](phase_support_audit.json) · [Geometry stage review](GEOMETRY_STAGE_REVIEW.md)

The larger roster tests same-source transfer at a different fixed cell size and k-point mesh. Its 27-ion compositions and parent IDs are disjoint from the favorable 64-ion E141/E142 result. All selected FCC records overlap the previous FCC-only E140 roster, and each fixed 27-ion BCC record supplies the second simulation for this paired objective. The next ablation can test whether the model’s one-sided upper bound contributes to the earlier 64-ion gain while holding the acquired labels, paid rewards and availability fixed. [Source qualification](SOURCE_QUALIFICATION.md)
