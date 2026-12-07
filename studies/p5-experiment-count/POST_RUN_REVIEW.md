# Experiment 59: Independent matched-experiment-count post-run review

<!-- research-factory:report-numbering -->
**Report coverage:** Experiment 59. Labels 56–63 were assigned retrospectively on 6 December 2026; this is not a new execution.
[Open the numbered experiment report](../../experiments/0059-p5-experiment-count.md).
<!-- /research-factory:report-numbering -->

Status: **completed and independently verified; no incremental terminal KG
benefit over paired EI was observed in these cases**.

This review reads all saved complete histories, records and count curves. It
does not refit a GP/PCA, rerun policies, change the count-twenty endpoint or
introduce an isolated-next-action performance metric. No economic advantage or
characterization-price investigation is part of this study.

## Execution and independent certificate

Locust job **182649** completed 0:0 in 6:20. Worker elapsed time was **375.84
seconds**, with **140,164 KiB** peak resident memory. All **299** final source,
input, output and resource checks passed.

The reviewer executed the **frozen** independent trajectory verifier, after
confirming its hash equals the current reviewed file. It passed all **70
complete episodes, 1,400 counted replay synthesis/property observations and
980 adaptive decisions**, without GP/PCA refitting. Structured arms supplied
1,120 characterization observations only with their selected counted
experiments. Each KG episode contained thirteen actual-state KG selections and
one integrated paired-EI boundary at experiment twenty.

The certificate checks target-free pool/start/shuffle construction, full
twenty-experiment ledgers, source/encoder algebra, all-candidate acquisition
tables, selected argmax/ties, posterior-state chains, matched initial models,
confirmed endpoints, separate recommendations and all count-curve points. It
does not independently refit the model or re-integrate KG. Certificate:
`trajectory_audit.json`; frozen verifier SHA-256:
`ac021cee3c8e1e885d7259504036a9575adf7d49c71ad8c3d5e470dd6bdb5ff9`.

## Primary count-twenty findings

Negative regret differences favor the first policy. Synthetic values below
average starts within each dataset, then give equal weight to the three
source-conditioned seed means. Percentages are **percentage points of pool
target range**, not relative percentage changes in regret.

| Family | Intact paired EI minus composition | Intact paired KG minus paired EI | Intact paired KG minus shuffled KG | Intact paired EI minus shuffled EI |
|---|---:|---:|---:|---:|
| Clean/nonleading synthetic | -0.764 pp | 0.000 pp | -0.764 pp | 0.000 pp |
| Leading-signal synthetic | -2.039 pp | 0.000 pp | -1.423 pp | 0.000 pp |
| Measured FeCoNi | +0.239 pp | 0.000 pp | 0.000 pp | 0.000 pp |

Intact KG and intact paired EI have **identical terminal regret in all fourteen
dataset/start cases**. Their full synthesis orders nevertheless differ in all
fourteen, and their complete best-observed count curves differ in six. Thus
the terminal ties are not accidental policy duplication. They show no observed
increment at the registered endpoint, not statistical equivalence of policies.
The full curves remain secondary trajectory evidence; no favorable earlier
checkpoint is substituted for count twenty.

The synthetic advantage over composition is concentrated in **seed 61002,
start 1**, for both target conditions. Those two conditions share composition
and hidden components and are not independent replications. All other
synthetic starts tie at the finite-pool optimum. Shuffled paired EI reaches the
same terminal outcome as intact paired EI everywhere. Consequently these
paired-versus-composition gains do not establish that intact physical
structure/property alignment caused the benefit. Intact KG beats shuffled KG
in the same two synthetic cases, but does not improve on paired EI, even its
shuffled control, at count twenty.

Measured mean confirmed regret is **0.021 mT for composition EI** and **0.042
mT for every structured arm**. Composition finds the pool optimum in start 0;
each structured policy misses by 0.042 mT. In start 1 all policies miss by
0.042 mT. This is one adverse structured-policy case and one tie, not measured
benefit. Its physical practical importance is not established by this replay.

## Initialization, ceiling and scope

None of the **fourteen unique dataset/start initial sets** contains its pool
optimum. Every zero-regret terminal result was acquired after initialization.
Nonetheless **57 of 70 episodes** end at the pool optimum, including all intact
structured synthetic episodes. The larger pool provides some discrimination
but many terminal comparisons remain ceiling-limited. Preserve those ties;
they are not proof of equivalence or a reason to change the horizon after
observing outcomes.

The primary domain contains 177 target-free rows. The measured pool maximum is
10.056 mT, still 0.878 mT below the full 921-row archive maximum. A pool-optimal
result is not a full-archive optimum. The two initial sets overlap in two of
six observations; all synthetic seeds and measured replays share the FeCoNi
source. Native mT and synthetic units are not pooled, and no independent
physical-population confidence intervals are supported.

## Numerical KG context

| Pairing | KG episodes / decisions | All estimated gains exactly zero | Exact leading-score ties | First 64/128-fantasy agreement |
|---|---:|---:|---:|---:|
| Intact | 14 / 182 | 24 | 24 | 13/14 |
| Shuffled | 14 / 182 | 5 | 5 | 11/14 |

Across 364 KG selections, 29 have all estimated gains exactly zero and 29 have
a leading-score tie. The registered lowest-row tie rule is preserved. Exact
zero in finite-fantasy calculations does not establish zero true information
value. The independent larger-fantasy first ranking agrees in **24/28** episodes;
it does not certify all later rankings and was never used to replace an action.
These are numerical diagnostics, not additional optimizer-performance endpoints
or post-hoc gates. The experiment-twenty EI boundary is separate from the
thirteen KG calculations and remains included in the same twenty experiments.

## Qualified conclusion

The study successfully evaluated complete repeated optimizers under matched
synthesis/property counts and operational intact-spectrum availability. It
found a limited synthetic paired-policy advantage over composition, without
specific intact-pairing attribution for paired EI; no additional terminal KG
advantage; and no measured structural-policy benefit on these two starts.

This does not establish that characterization or KG is generally unhelpful.
The frozen two-PC encoder, six-point empirical fitting, conditional model,
finite fantasies and shared source are specific limitations. Clean versus
leading-signal also changes target dimensionality and component placement
together, so it cannot isolate either mechanism. The artificial shuffled
channel is a placebo world, not physical access to unsynthesized materials.

All old and new endpoints, source artifacts and cases remain unchanged. No
new block, economic study, model redesign, metric change or automatic retry
is authorized by this review.
