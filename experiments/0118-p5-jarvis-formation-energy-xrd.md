# Experiment 118: Archived diffraction in nominal ABO₃ formation-energy optimization

- Experiment number: **118**
- Experiment key: `study:p5-jarvis-formation-energy-xrd`
- Status: `science_complete`
- [Original report](../studies/p5-jarvis-formation-energy-xrd/FINDINGS.md)
- Original report SHA-256: `98fcc1345a89f08cd5e162fa9eb3e42ed61107267d7309a3d76499c51ed44507`


Across two precomputed JARVIS chemistry strata, adding archived diffraction peaks changed early mean regret by **−0.000528 eV/atom** relative to composition only, with simultaneous 95% interval **[−0.004957, +0.003901]**. Positive gain favors correctly paired peaks. Every policy reached the archive minimum on all 12 starts in each stratum by observation 40. The first-12 diagnostic found higher formation-energy contrast errors with structural features, including when a held-out specimen's own peaks were supplied. [Numerical results](../studies/p5-jarvis-formation-energy-xrd/summary.json)

## Registered comparison

The two formula pools comprised 98 alkali or alkaline-earth plus transition-metal oxides and 75 lanthanide plus transition-metal oxides. The objective was the minimum published OptB88vdW formation energy per atom within each pool. The policy selected nominal formulas. A candidate's archived target and diffraction peaks entered its policy's history after selection. The input gate retained public peak lists, unique reduced formulas and archived atomic records that passed the fixed agreement check. [Data intake](../studies/p5-jarvis-formation-energy-xrd/DATA_INTAKE.md) · [Archive qualification](../studies/p5-public-archive-benchmark-audit/JARVIS_QUALIFICATION.md)

Each stratum used 12 matched starting sets, each with 12 counted selections. Four arms per start ran to 40 choices, for **96 completed trajectories**. The composition GP used symmetric descriptors of the unordered nonoxygen pair. The structure arm added a kernel computed from published peak lists in its paid history. Two control arms reassigned paid peak lists through chemistry-local derangements. The frozen registration measured directional differences in confirmed regret. [Registration](../studies/p5-jarvis-formation-energy-xrd/registration.json) · [Independent plan review](../studies/p5-jarvis-formation-energy-xrd/PLAN_REVIEW.md)

## Campaign performance

![Mean confirmed regret by chemistry stratum from the 12 counted starting observations through observation 40](../studies/p5-jarvis-formation-energy-xrd/campaign_regret.png)

| Chemistry stratum | Mean regret 13–20, composition | Mean regret 13–20, intact peaks | Mean regret 13–20, local maps 1 / 2 | Composition optimum by 20 |
| --- | ---: | ---: | ---: | ---: |
| Alkali or alkaline-earth + transition metal | 0.07948 | 0.08094 | 0.08004 / 0.08020 | 8/12 |
| Lanthanide + transition metal | 0.002094 | 0.001689 | 0.001829 / 0.001829 | 12/12 |

Regret is in eV/atom. Early direct gain was −0.00146 eV/atom in the first stratum and +0.000405 in the second. All four arms achieved zero regret at 40 on all 24 matched starts. Composition only had very little early regret in the lanthanide stratum, while the first stratum retained early headroom and showed no advantage from intact peaks.

| Pooled comparison | Gain over observations 13–20, eV/atom | Gain at 40, eV/atom |
| --- | ---: | ---: |
| Correctly paired peaks over composition only | −0.000528 [−0.004957, +0.003901] | 0.000000 [−0.004429, +0.004429] |
| Correctly paired peaks over the mean of local maps | −0.000341 [−0.004770, +0.004088] | 0.000000 [−0.004429, +0.004429] |

Intervals use 10,000 paired bootstrap draws with equal stratum weighting. The max-absolute construction uses a common width for all four contrasts, including the terminal contrasts with zero observed variance. The paired start variation is conditional on these two archive pools. The experiment registered a directional comparison.

## Structural information on the first 12 selections

| Chemistry stratum | Hidden peak forecast error gain | Formation-energy contrast MAE gain with own peaks, eV/atom | Formation-energy contrast MAE gain with peaks hidden, eV/atom |
| --- | ---: | ---: | ---: |
| Alkali or alkaline-earth + transition metal | +0.00648 | −0.03146 | −0.00389 |
| Lanthanide + transition metal | +0.00085 | −0.03579 | −0.02700 |

Each start withheld the same six composition-neighbor pairs in turn. The hidden-peak forecast showed a small mean reduction in fingerprint squared error. That gain did not carry through to lower formation-energy contrast error. Supplying the pairs' own peaks also increased contrast error on average in both strata. This points to limited incremental property information for the tested peak representation and model as well as weak useful transfer under the tested starting design. The comparison uses the archived target and this policy's features, which delimit the inference.

All registered initial and adaptive local maps passed the displacement check. Both seeds produced exactly the same permutations for all 24 common starting sets. The mapped trajectories diverged later on every start. Their exact donor tapes were identical at 29 of 336 adaptive decisions in the first stratum and 21 of 336 in the second, including the first decision after each common start. The two maps establish effective displacement, with shared initial assignments. [Spectra-only preflight](../studies/p5-jarvis-formation-energy-xrd/preflight.json) · [Independent result review](../studies/p5-jarvis-formation-energy-xrd/POST_RUN_REVIEW.md)

## Evidence and scope

Locust job `192555` completed with exit `0:0`. All 24 shards matched the cluster checksums. Independent regret reconstruction used the native targets and selected indices and preserved the progress axis from observation 12. Local and cluster summaries agreed numerically. The supplied data define a finite archive search with nominal oxide stoichiometry. Laboratory synthesis, common initial prototype, and experimental transfer remain outside the verified dataset scope. [Scheduler record](../studies/p5-jarvis-formation-energy-xrd/scheduler.json) · [Full evidence archive](../artifacts/p5-experiment-0118-p5-jarvis-formation-energy-xrd.zip)
