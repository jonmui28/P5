# Experiment 135 independent post-run review

Paid connectivity activated the unchanged E134 allocator and changed actual recipe selections in the separate Se⁴⁺ replay. The registered efficacy stage stayed closed because the composition-only baselines left too little regret on the qualification panel. The activation replay also fell short of the registered standard for a strong paid-label rotation. [Registration](registration.json) · [Activation registration](activation_registration.json) · [Activation summary](activation_summary.json)

## Source and replay audit

I rebuilt the public 45-column geometry from the frozen 136 nominal recipes and independently verified the aligned source IDs, signed enthalpy conversion and 116 retained/20 lost states. I checked the pinned input, source-page and output hashes and reconstructed all 4,032 adaptive selections using an independent implementation of the GP, expected improvement and local allocation calculations. This covers 48 baseline paths and 96 activation paths, including all 336 same-history shortlist and rotation checks. The two panels each contained 24 distinct initial memberships. The original baseline audit accessed feature and property arrays only. The separate activation output binds the same frozen worker and the original failed gate. [Source qualification](SOURCE_QUALIFICATION.md) · [Headroom gate](headroom_gate.json) · [Activation plan review](ACTIVATION_PLAN_REVIEW.md)

## Original qualification

The composition-only controls needed at least 20 meV/atom of mean regret at a common endpoint to release the efficacy stage. Global EI left 2.1491 meV/atom over assays 13–20 and 0.7232 at 40. Matched recipe-local EI left 2.6312 and 0.8220. The optimum was already included in 12/24 starts. Both controls were within 2.372 meV/atom of the optimum on every trajectory by assay 40. The gate failed at both registered endpoints. [Headroom gate](headroom_gate.json)

## Separately reviewed activation replay

| Same-history diagnostic | Assays 14, 16, 18 and 20 | All local slots through assay 40 |
| --- | ---: | ---: |
| Local assay choices evaluated | 96 | 336 |
| Met the paid class-count requirement | 67 | 259 |
| Fell back due to insufficient class counts | 29 | 77 |
| Fell back due to insufficient forecast spread after count support | 10 | 30 |
| Intact structure allocation active | 57 | 229 |
| Intact choice differed from matched recipe allocation | 30 | 142 |
| Intact choice differed from paid-label rotation | 32 | 151 |

The allocator activated at least once in 16/24 starts by assay 20 and 20/24 by assay 40. At the first local assay it activated in 13/24 and changed the recipe-only choice in 3/24. Rotation changed choices frequently, while the combined label-movement and forecast-shift rule was met in only 34/336 same-history slots. One of 24 starts met the five-slot rule, below the registered 18/24 standard. [Activation summary](activation_summary.json)

## Descriptive optimization outcomes

| Policy | Mean regret, assays 13–20 (meV/atom) | Mean regret, assay 40 (meV/atom) |
| --- | ---: | ---: |
| Global composition EI | 3.3742 | 0.7430 |
| Matched recipe-local allocation | 4.7988 | 0.8003 |
| Intact connectivity local allocation | 3.6146 | 0.7222 |
| Rotated connectivity local allocation | 3.6368 | 0.7430 |

The intact policy's early gain versus recipe-local allocation was 1.1842 meV/atom with adjusted bounds [−0.0889, 4.8257]. That comparison had one win, one loss and 22 ties. The early gain versus global EI was −0.2404 [−1.1253, 0.3855] and versus rotation was 0.0222 [0, 0.0889]. Every terminal mean paired gain was below 0.08 meV/atom. These comparisons describe the reserved finite-bank replay and do not reopen the original efficacy stage. [Activation summary](activation_summary.json)

This cohort demonstrates that enough paid observations of both connectivity states, together with forecast variation in the active neighborhood, can bring this allocator into use. Its ability to improve campaign regret when a strong recipe-only baseline leaves meaningful headroom remains unresolved. [Activation registration](activation_registration.json) · [Activation summary](activation_summary.json)
