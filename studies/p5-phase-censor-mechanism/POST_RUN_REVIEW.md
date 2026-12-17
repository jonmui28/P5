# P5 Experiment 145 independent post-run review

Dropping the alternate phase’s upper bound preserved most of the measured-label policy’s assay-40 advantage in the original E142 bank. The masked-VEC policy did benefit from the bound at that endpoint on the same bank. On E144, the headroom-qualified early effects of retaining the bound were small and the adjusted intervals included zero. [Registered assessment](assessment.json)

| Bank and endpoint | Censoring gain with acquired labels | Censoring gain with availability-matched VEC |
| --- | ---: | ---: |
| E142, assays 13–20 | 1.35 [−8.96, 17.96] | 4.72 [−7.54, 21.64] |
| E142, assay 40 | 1.39 [−0.02, 6.83] | 11.58 [0.99, 25.74] |
| E144, assays 13–20 | 3.00 [−1.82, 11.04] | 1.28 [−5.64, 9.53] |
| E144, assay 40, descriptive | −3.34 [−10.02, 0.00] | −2.23 [−7.79, 0.00] |

Positive gain is lower confirmed regret under censoring, in meV/atom. The brackets are simultaneous 95% intervals from the registered family of 40 endpoint contrasts. For E142, measured-label mean regret at assay 40 was 1.43 with censoring and 2.83 with Gaussian equality alone. The equality-only measured policy still gained 44.22 meV/atom over recipe EI [2.53, 96.60] and 57.86 over full VEC [12.81, 107.42]. This retains nearly all of the measured-label terminal gain on the same archive and start distribution. The larger masked-VEC effect concerns a modeling convention for the opposing pseudo-class. Its mean gain was below the parent campaigns’ 20 meV/atom practical margin. [Registered assessment](assessment.json)

Removing the bound changed acquisition proposals even when the arms saw exactly the same history. It changed 341 of 672 measured-label decisions and 333 masked-VEC decisions on E142, and 244 and 249 respectively on E144. The policies held all paid scalar rewards, the paid availability mask, known-label count, recipe kernel, mixture and confirmed incumbent fixed for those decisions. The equality-only branch updates use confirmed winner observations and retain the prior when one class has no assigned winners. These counts verify that the ablation affected choices. They do not stand in for optimization performance. [Plan review](PLAN_REVIEW.md) · [Registered assessment](assessment.json)

E142 is a developmental ablation of its already studied 281-recipe bank. E144 contains 968 different paired recipes from the same publisher and qualifies only at the early endpoint. Both banks remain separate. E143 supplies no reserved structural outcomes. The one positive matched contrast does not establish a universal censoring mechanism. The intervals overlapping zero do not establish equivalence. [Parent-bank audit](PARENT_BANK_AUDIT.md)

The independent replay verified 192 matched parent paths, 96 new equality-only paths and 2,688 same-history decisions across both banks. It used a direct Gaussian covariance solve for equality-only and the independently verified whitened phase fit for censoring. It reproduced every candidate, confirmed assay regret, all 40 adjusted intervals and the reported activation counts from the exact Locust job 192999. The job completed in 31 seconds, with a reported peak batch memory of 84,660 KiB. [Independent audit](independent_campaign_audit.json) · [Audit code](independent_audit.py) · [Inherited independent phase routines](frozen_independent_audit.py) · [Locust log](campaign-192999.log) · [Scheduler receipt](campaign-192999-sacct.txt)
