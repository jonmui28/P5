# Experiment 115: Whole-pattern XRD in GPSS composition optimization at 400 °C

- Experiment number: **115**
- Experiment key: `study:p5-gpss-400c-whole-pattern`
- Status: `science_complete`
- [Original report](../studies/p5-gpss-400c-whole-pattern/FINDINGS.md)
- Original report SHA-256: `c7dc051c10de1e93296c02780a1a2d7feaf6853f52d2c33c68371b3c25d55ce3`


Whole-pattern XRD lowered mean confirmed regret over observations 13–20 from **0.16504 to 0.12922 log₁₀(S/cm)**. The estimated direct gain was **0.03582**, below the registered practical benchmark of 0.10. Every policy found the archive optimum on every start by observation 40.

## Results

| Policy | Mean regret over 13–20 | Mean regret at 40 | Exact optimum by 20 | Exact optimum by 40 |
| --- | ---: | ---: | ---: | ---: |
| Composition only | 0.16504 | 0.00000 | 11/12 | 12/12 |
| Whole-pattern XRD | 0.12922 | 0.00000 | 10/12 | 12/12 |
| Whole-pattern XRD, local map 1 | 0.16498 | 0.00000 | 9/12 | 12/12 |
| Whole-pattern XRD, local map 2 | 0.18803 | 0.00000 | 10/12 | 12/12 |

| Intact XRD gain over | Mean over 13–20 | Simultaneous 95% interval | Gain at 40 |
| --- | ---: | ---: | ---: |
| Composition only | +0.03582 | [−0.01139, +0.08924] | 0.00000 |
| Mean of two local maps | +0.04729 | [−0.00317, +0.09933] | 0.00000 |

Positive gain means lower regret with intact XRD. Both terminal intervals were [0, 0]. The registered joint criterion was excluded at both endpoints. Over the early window, the upper bound on direct gain was below 0.10 and the pairing-specific interval included zero. Mean regret was lower with XRD from observations 13 through 18. At observation 20, all 12 composition-only and all 12 intact-XRD paths were within 0.10 of the archive maximum, with composition only having found the exact maximum one more time. The uncertainty intervals resample matched starts on this archive.

![Mean confirmed regret on matched GPSS starts](../studies/p5-gpss-400c-whole-pattern/campaign_regret.png)

## What the structural diagnostic showed

Composition-based transfer of whole diffraction fingerprints reduced mean squared held-out feature error from 0.08609 to 0.08424, a **2.15%** improvement over a training-fold mean. It improved 35 of the 36 folds across the counted starts. This modest improvement describes fingerprint predictability. The experiment leaves open whether it captured a conductivity-relevant structural transition. Existing validated author phase annotations covered 12 of the 167 fixed-temperature lots and just two of 361 top-three-neighbor edges. Neither edge shared the same exact elemental support. This was insufficient to identify a local phase boundary or test repeat-to-repeat structural reproducibility.

## Design and scope

The replay maximized corrected room-temperature ionic conductivity over 167 distinct nominal compositions with a 400 °C firing setpoint. Each path began with the same 12 counted and unordered lots within its matched start. The candidate input was nominal composition under a common documented synthesis and assay route. A policy acquired a specimen's property and, where applicable, its diffraction pattern after selecting the recipe. The shared composition model used expected improvement. The XRD arm added a covariance based on whole-pattern fingerprints from already selected lots. Each map reassigned paid spectra within its own path, minimizing displacement in composition space with a fixed random perturbation. By the median decision, mean donor distance was 0.206 and 0.204 on the Hellinger scale for the two maps. At the shared starts, 56.9% of donor assignments agreed between maps on average. All 12 intact-XRD paths diverged from their composition-only counterpart.

Experiment 115 is a development replay using the same archived study as Experiments 108 and 114. With the firing setpoint fixed, it shows the size and duration of the measured advantage for this whole-pattern policy and composition domain. An independent archive is required to establish when a laboratory should use structure. [GPSS provenance](https://github.com/jonmui28/P5/blob/main/studies/p5-gpss-long-horizon-xrd-replay/DATA_PROVENANCE.md) · [Source methods](https://arxiv.org/html/2604.11957v1#S4)

Locust job 192421 completed with exit code 0. The first submission was rejected at the scheduler before a job ID was assigned. The accepted submission used the prior P5 account and QoS with the same pinned bundle. All 12 returned shards passed checksum checks. [Analysis plan](../studies/p5-gpss-400c-whole-pattern/ANALYSIS_PLAN.md) · [Numerical results](../studies/p5-gpss-400c-whole-pattern/summary.json) · [Independent review](../studies/p5-gpss-400c-whole-pattern/POST_RUN_REVIEW.md) · [Evidence archive](../artifacts/p5-experiment-0115-p5-gpss-400c-whole-pattern.zip)
