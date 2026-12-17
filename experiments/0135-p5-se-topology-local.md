# Experiment 135: Does topology help local search on selenium oxides?

- Experiment number: **135**
- Experiment key: `study:p5-se-topology-local`
- Status: `science_complete`
- [Original report](../studies/p5-se-topology-local/FINDINGS.md)
- Original report SHA-256: `a3a5d6f2be19b1c7aab1cdc88a3c5ee97f1f31ff99ff5c782fe88dfa72ac2b3f`

The Se⁴⁺ cohort let the E134 topology policy act in a sequential replay. It activated on **229 of 336** local decisions and changed **142 of 336** choices relative to the matched recipe-only allocator on the same histories. The composition baselines left too little regret for the registered 20 meV/atom test. A separately reviewed descriptive replay on the original reserved starts found small and uncertain regret differences.

## Registered qualification

The two composition controls left too little regret to test the preregistered 20 meV/atom practical gain. On the 24 qualification starts, mean regret over assays 13–20 was 2.149 meV/atom for global expected improvement and 2.631 meV/atom for the matched recipe-local policy. At assay 40, the corresponding means were 0.723 and 0.822 meV/atom. Both policies had the archive optimum among the shared initial observations on 12 of the 24 starts. Every trajectory ended within 2.372 meV/atom of the archive optimum. The confirmatory campaign gate stayed closed. [Original qualification receipt](https://github.com/jonmui28/P5/blob/main/studies/p5-se-topology-local/headroom_gate.json)

## Design

Experiment 135 reruns the exact Experiment 134 local-search policies on the 136-recipe public Se⁴⁺ cohort documented in the structural-support census. Each recipe has two distinct equimolar B-site elements, one with nominal Se⁴⁺. The A site contains one element per recipe and varies across recipes. The source couples signed decomposition enthalpy with a same-relaxation label for retained or lost corner-sharing perovskite connectivity. Every policy uses the same public composition and tolerance features and targets lower decomposition enthalpy. A structural policy can use a recipe's connectivity only after selecting it. This is a calculated benchmark within the same publication as E134. [Dataset paper](https://doi.org/10.1038/s41597-023-02127-w) · [Prior support census](https://github.com/jonmui28/P5/blob/main/studies/p5-se-topology-local/SUPPORT_CENSUS.md)

The global recipe policy and matched local recipe policy establish baseline headroom from the first 24 geometry-defined starts. The reserved panel uses 24 other starts, with 12 counted starting observations and at most 40 total assays. The intact and rotated policies use exactly the same property model and expected improvement as the recipe controls. They differ only in how they shortlist candidates within fixed composition-distance pairs on 14 scheduled local assays. The primary endpoint is mean confirmed simple regret over assays 13–20. Assay 40 captures final regret.

## Separate adaptive activation replay

After qualification, a reviewed addendum froze a descriptive replay of the unchanged four policies, exact 24 unused starts and original assay cap. It verified the closed original gate before allowing topology to enter the diagnostic. The original protocol, headroom and decision files remain reproducible. [Activation registration](https://github.com/jonmui28/P5/blob/main/studies/p5-se-topology-local/activation_registration.json) · [Independent approval](https://github.com/jonmui28/P5/blob/main/studies/p5-se-topology-local/ACTIVATION_PLAN_REVIEW.md)

The exact archive has 116 retained networks and 20 losses. On the intact trajectories, 259 of 336 local decisions had at least two paid, nonincumbent examples of each state. The remaining 77 fell back for insufficient counts. A further 30 fell back because the probability of matching the incumbent varied too little across candidates. The policy activated on at least one local decision in 20 of 24 starts.

Through assay 20, the intact policy activated on 57 of 96 local decisions in 16 of 24 starts and changed 30 choices relative to recipe-only allocation on identical histories. At the first local assay, 16 of 24 starts met the count condition, 13 activated and 3 changed the recipe-only choice. Rotation changed 151 choices across all local decisions, but exceeded both perturbation thresholds on only 34 of 336 decisions. Only one start cleared the registered five-decision control threshold, compared with 18 required for attribution. [Activation and rotation summary](https://github.com/jonmui28/P5/blob/main/studies/p5-se-topology-local/activation_summary.json)

| Policy | Mean confirmed regret, assays 13–20 (meV/atom) | Mean confirmed regret, assay 40 (meV/atom) |
| --- | ---: | ---: |
| Global composition EI | 3.374 | 0.743 |
| Composition local allocation | 4.799 | 0.800 |
| Topology local allocation | 3.615 | 0.722 |
| Rotated topology local allocation | 3.637 | 0.743 |

Over assays 13–20, the intact policy gained 1.184 meV/atom over the matched local composition control with a descriptive simultaneous interval of [−0.089, +4.826]. It gained −0.240 [−1.125, +0.386] against global composition and +0.022 [0, +0.089] against rotation. The early intact-versus-local contrast had one win, 22 ties and one loss. Terminal gains over the comparators ranged from 0.021 to 0.078 meV/atom and all adjusted intervals included zero. All intervals resample whole paired starts and adjust over the six contrasts. This case shows the labels can affect adaptive selection with adequate paid examples. It leaves practical and correctly paired topology-specific optimization benefits unestablished.

## Execution and reproduction

Locust reset SSH before login. The reviewed qualification and descriptive replay ran locally. The evidence archive includes the exact public source projection, prepared bank, registrations, analysis and replay code and raw evidence. Independent reconstruction reproduced all 4,032 adaptive selections, state-dependent decisions and regret on both stages. [Independent audit](https://github.com/jonmui28/P5/blob/main/studies/p5-se-topology-local/POST_RUN_REVIEW.md)

```sh
python prepare.py . assemble
python worker.py . headroom headroom.json
python analyze.py . headroom
python activation_replay.py .
```
