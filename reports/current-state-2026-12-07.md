# P5 current state — 7 December 2026

P5 aims to identify when acquired structural characterization improves property
optimization, and ideally why. Experiment 66 is complete and independently
audited. Its result narrows one proposed mechanism; no general dataset-selection
criterion or reliable measured-material transfer has been established.

## Latest scientific result

Experiment 66 evaluated 256 independent synthetic libraries, with four matched
policies per library: 1,024 complete episodes of exactly 20 synthesis/property
measurements, including the same six initial locations. Structure was revealed
only after the material was selected. Libraries, rather than the four correlated
episodes within each library, are the independent inference units.

| Policy | Mean terminal confirmed regret |
|---|---:|
| Property-only mixture EI | 0.122650 |
| Shared-pattern mixture EI | 0.117283 |
| Independent-source null EI | 0.122650 |
| Known-pattern oracle EI, diagnostic | 0.115542 |

The registered shared-minus-property-only difference was **-0.005367**, with an
approximate paired whole-library bootstrap 95% interval of
**[-0.029920, +0.018591]**. Lower regret is better. The interval includes zero,
leaving smaller benefits and harms unresolved, but lies entirely above -0.05:
the predefined 0.05-unit worthwhile improvement is excluded by this analysis.
This is not exact equivalence or a universal impossibility result. The margin
is in native synthetic units and has no established laboratory calibration.

## What the model actually learned

Each library was generated using one of two preset Matérn 5/2 length scales,
0.12 or 0.45, with equal prior probabilities. These represent shorter-range
and longer-range variation over composition space, not two crystal structures.
The optimizer knew both candidate kernels and learned which better explained
its acquired observations. Mean, variance, observation noise and the candidate
length scales were fixed; no continuous hyperparameter optimization occurred.

Every property measurement updated predictions within both component GPs and
the probabilities assigned to the two patterns. In the structural arm, acquired
structure also updated those pattern probabilities. Predictions and EI accounted
for both possibilities; EI was the posterior-weighted sum of component EIs.

Property and structure fields were independent conditional on their shared
pattern. Consequently, source information could affect property inference only
through pattern learning. Fixed-index scalar property/source pairs were
marginally independent; spatial vectors carried the shared-pattern information.
This is a designed statistical mechanism, not a discovered physical causal law.

## Information, decisions and terminal performance

At the common six-point initial design, structure reduced mean pattern entropy
from 0.631167 to 0.560276 nats. By measurement 20, property-only entropy was
already about 0.0000543 nats; shared-source entropy was about 0.00000000178.
Property observations largely catching up is a plausible explanation for the
small terminal effect. These descriptive diagnostics do not isolate causation,
and later adaptive histories differ between policies.

Shared source changed the full ordered selection sequence in 181/256 libraries.
Among those changed sequences, 158 tied terminal regret, 14 improved and nine
worsened. All initial and terminal ceiling cases were retained. Exact complete
trajectory identity held for the independent-source null and property-only
policies, not for the shared-source policy. Known-pattern EI is an oracle
diagnostic, not an upper bound on full-budget optimization performance.

The evidence therefore shows that earlier parameter learning and different
choices need not deliver the predefined worthwhile terminal gain under this
model, policy and budget. A shared latent parameter and an informative source
have not been established as sufficient conditions for useful optimization.

## MAP fitting and the remaining gap

Continuous MAP fitting can estimate length scales and other GP hyperparameters.
E66 deliberately used exact inference over two possibilities to expose one
information pathway. It did not compare continuous property-only MAP fitting
with joint property-and-structure MAP fitting, or establish that either is
better or worse than its mixture method. A joint continuous model would need a
justified specification of which parameters are shared between property and
structure. Earlier finite-model MAP controls, such as those in Experiments 30
and 31, selected one model and should be distinguished from continuous GP
hyperparameter optimization.

The agents discussed a possible 2×2 mechanism diagnostic: continue or freeze
property-driven pattern-probability updates after the initial six observations,
crossed with using or ignoring acquired structure. All property observations
would still condition the component GPs. That deliberately non-Bayesian
inference ablation has **not been implemented or run**. A favorable result
could support catch-up as a contributor in this construction; it could not
establish a naturally occurring dataset condition or a practical advantage over
a competent optimizer. A precise small interaction and an imprecise result
would have different interpretations. No follow-up has been authorized.

## Evidence and execution status

- [Numbered Experiment 66 report and figure](../experiments/0066-p5-shared-pattern-learning.md).
- [Continuation and original resource nonpass](../studies/p5-shared-pattern-learning/CONTINUATION_FINDINGS.md).
- [Independent final review](../studies/p5-shared-pattern-learning/POST_RUN_REVIEW.md).
- [Scientific/report consistency bindings](../studies/p5-shared-pattern-learning/POST_RUN_REVIEW_BINDINGS.json).
- [Closed study and remaining authority](../studies/p5-shared-pattern-learning/CLOSURE.json).
- [All numbered experiments 1–66](../experiments/INDEX.md).
- [Archive inventory](../artifacts/manifest.json) and [GitHub verification](../artifacts/github-backup-verification.json).

All three authorized E66 jobs completed once, within the amended aggregate
180-Slurm-minute/9,600-worker-second ceiling. The original resource-only nonpass
and separate delivery amendment remain preserved. No replacement, retuning,
additional cohort or follow-up is running under this cycle. All 29 result
archives, including the eight final E66 parts, were published and byte-verified
against GitHub Git objects. Historical reports, frozen code and results remain
unchanged by this overview update.
