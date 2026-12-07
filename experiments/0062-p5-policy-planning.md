# Experiment 62: Initial planning preflight

- Experiment number: **62**
- Experiment key: `study:p5-policy-planning`
- Status: `preflight_stopped_accuracy`

Numbering provenance: retrospective report label assigned 6 December 2026 after Experiment 55. No new run was performed.

Original publication record: `studies/p5-policy-planning/FINDINGS.md`.

Original record SHA-256: `8adcdfcf37979392842d9b69c9056ab55c5cb39d5d53420977840c9b46ff13b2`.

This record is a build/diagnostic/preflight or a scientific study as stated below; a number does not imply a completed optimizer-efficacy experiment.




The proposed scientific comparison was **not launched**. The implemented
full-remaining-horizon EI rollout failed its prospectively fixed numerical
precision screen at the first fabricated state. Following the authorized
stopping rule, preparation stopped without a scientific field draw, Locust
submission, full-cohort rehearsal or optimizer-efficacy result. Five remaining
screen states were left unrun. The failure is preserved without changing the
integration count, candidate shortlist, tolerance or state schedule.

## Intended comparison

The planned four arms were composition EI, structured Near EI, composition
rollout and structured Near rollout. They would share the unchanged
702-candidate information-location generator, known A+1/B0 mean, component
kernels, six mirrored initial experiments and twenty total synthesis/property
experiments. Structure would arrive only after selecting the material.

The planned scientific threshold was delta=0.05 native GP-property units of
terminal regret. Both registered comparisons would need to establish a
worthwhile improvement: structured rollout versus composition rollout and
versus structured EI. This threshold is not a physical-material calibration.
There are **no new estimates of those scientific contrasts**.

## What was implemented and checked

The planner evaluates a fixed 24-action shortlist using 64 antithetic Gaussian
fantasies. Each hypothetical continuation uses legitimate EI over all 702
candidates through experiment twenty. It conditions on available observations,
simulates only hypothetical future observations, and never accesses an actual
unselected candidate's target or structure. The same conditional worlds pair
alternative first actions. The numerical approximation has no exact
policy-improvement guarantee.

Independent correctness checks compare the Matheron conditional simulation and
rank-one/rank-two updates with full-block Gaussian calculations, including
complete EI paths at horizons one, five and fourteen. Other checks cover
immutability, chunking, B-region coverage, hidden-value invariance and the
scientific namespace guard. Passing these mathematical tests does not certify
Monte Carlo precision or optimization benefit.

The prospective screen was fixed in `NUMERICAL_SCREEN.json` before results:
composition and Near models at counts six, twelve and eighteen in the first
registered fabricated library. Production uses 64 fantasies; an independent
512-fantasy reference nominates an action from every unobserved candidate;
another independent 4096-fantasy sample validates reference minus production
terminal return. Uncertainty uses 2048 independent antithetic-pair averages and
a one-sided Student-t limit adjusted for all six planned states. The fixed
allowed upper bound is **0.010**. This numerical tolerance is distinct from the
planned scientific effect threshold of 0.050.

## Recorded stopping result

The first state was the composition model after the six initial experiments,
with fourteen hypothetical experiments remaining. Production selected candidate
374; the full-domain reference nominated candidate 105.

| Independent validation quantity | Value |
|---|---:|
| Mean reference minus production terminal return | 0.0071996654 |
| Standard error across antithetic-pair averages | 0.0087136865 |
| Adjusted one-sided upper uncertainty bound | 0.0280772172 |
| Maximum allowed upper bound | 0.0100000000 |

The upper bound exceeded the fixed tolerance. **The planner's numerical
fidelity could not be certified.** The estimated gap itself was below 0.010;
this result does not demonstrate that the true approximation loss exceeds
0.010 or that the chosen action is harmful.

The screen used 340.65 seconds and peaked at 319225856 bytes RSS on one-thread
BLAS. Five compressed numerical artifacts totaling 6173873 bytes retain the
fabricated fields, prior, all production/reference paths and validation returns.
All six recorded source hashes match before, after and current files. No
scientific full-cohort runtime or storage claim follows from this partial test.

The independent closure audit verified all 5125120 saved hypothetical
experiment-path entries and their terminal returns using committed fantasy
replay. It checked every saved candidate mean and both selected argmaxes, and
recomputed the antithetic-pair uncertainty bound. It independently reconstructed
208 selected EI decisions with full-block Gaussian conditioning; it did not
claim full-block re-solving of every hypothetical decision. The audit confirmed
the failed gate and zero scientific starts.

The final combined suite passed **46 correctness/guard tests and 21 additional
source, construction and evidence checks**. These pass results concern code and
audit integrity; the separate numerical precision screen failed as reported.

## What this means for the project

This outcome adds a computational limitation, not an optimization-efficacy
finding. It leaves the previous scientific conclusions unchanged: correlation
can be redundant, additional predictive information can exist, and a reliable
terminal optimization gain remains unestablished in the controlled studies.

The reference nomination is itself approximate, and the screen covers only
predeclared fabricated EI contexts. It supplies neither a bound on the best
possible planner nor a bound on full-episode policy regret. Failure in the
composition state says nothing about the value of structural information.

More accurate integration might change feasibility, but that was not tested
after the stopping result. No automatic increase in computation, new toy
generator, relaxed tolerance, replacement experiment or follow-on scientific
job follows. The bounded preparation is closed at the numerical gate.

Evidence: `AUTHORIZATION.md`, `DESIGN.md`, `SCIENTIFIC_SPEC.json`,
`NUMERICAL_SCREEN.json`, `accuracy_result.json`, `accuracy_output/`,
`test_review_result.json`, `accuracy_audit.json`, the final test receipt and independent preflight
review. The prepared dispatch infrastructure is not approved for execution.
