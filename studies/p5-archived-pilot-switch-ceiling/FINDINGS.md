Against all four controls simultaneously, an ideal switch after the 12-assay pilot could reach a 20 meV/atom mean regret gain in 4 of 42 early cases and 11 of 42 terminal cases. All of those cases were in the AFLOW source family. The relaxed ceilings in the other 38 early and 31 terminal cases fell below 20. Requiring adequate structural reassignment on every activated start left 4 early and 9 terminal opportunities, all in AFLOW. [Exact opportunity bounds](campaign.json) · [Independent verification](POST_RUN_REVIEW.md)

| Hindsight comparison | Assays 13–20, feasible 20 meV/atom gain | Assay 40, feasible 20 meV/atom gain |
| --- | ---: | ---: |
| Matched property-only policy alone | 7 of 42 | 13 of 42 |
| Matched property, standard EI, nominal and reassigned structure simultaneously | 4 of 42 | 11 of 42 |
| Same four controls with adequate reassignment required on activated starts | 4 of 42 | 9 of 42 |

The strongest controlled terminal opportunity was E162's AFLOW forest, at 140.17 meV/atom under the worst of the four controls. It used hindsight to select 31 of 48 starts. The same forest on E164's fresh starts on that archive yielded a feasible gain of 61.04 and a relaxed ceiling of 67.43 meV/atom. These examples require observing the actual future paths to choose the favorable starts. [Experiment 162](https://github.com/jonmui28/P5/blob/main/experiments/0162-p5-structure-supervised-forest.md) · [Experiment 164](https://github.com/jonmui28/P5/blob/main/experiments/0164-p5-forest-fresh-start-transfer.md)

## What the bound tests

The study uses the same 42 calculated cases and five source lineages as Experiment 167. For each endpoint separately, a binary choice on each recorded starting history either activates the compared continuations or gives every arm the same observed composition EI fallback. The same activation is applied to all controls and both windows during that solve. The objective maximizes the smallest mean gain among the controls and permits at most 20 meV/atom of mean harm per control in the companion window. The lower bound is an actual feasible binary activation pattern. The upper bound allows fractional activation and is optimistic. The pairing sensitivity forces fallback on inadequately perturbed starts while keeping every original start in the denominator. Bank-wide adequacy is also reported. [Registration](registration.json) · [Analysis code](benchmark_ceiling.py) · [Experiment 167](https://github.com/jonmui28/P5/blob/main/experiments/0167-p5-archived-structure-attribution.md)

The ceilings concern a one-time switch between saved continuations on these exact starts. A prospective rule would have access to the paid pilot alone. This investigation reused the published P5 sources and produced no fresh optimization trajectories. [Locust receipt](execution_receipt.json)
