# Experiment 210 Locust reproduction

Slurm job **195361** completed with exit code `0:0` in **32 seconds** on six allocated CPUs. The job ran the frozen Experiment 210 implementation from the published archive and used the exact E118 source tapes, registration, reserved panels, controls, and qualification. The independent numerical audit passed on Locust and matched the local audit, including all 576 campaigns and 23,040 counted evaluations. The worker ran Python 3.11.18, NumPy 2.4.6 and SciPy 1.17.1.

## Optimization result

The primary mean confirmed regret over evaluations 13–20 reproduced exactly. All primary early paired contrasts and adjusted intervals were identical. Values below are in meV/atom.

| Primary early policy | Local | Locust |
| --- | ---: | ---: |
| Composition EI | 100.38 | 100.38 |
| Composition forest | 111.79 | 111.79 |
| Nominal recombination | 117.44 | 117.44 |
| Unrestricted recombination | 131.03 | 131.03 |
| Reassigned XRD recombination | 158.16 | 158.16 |
| Intact XRD recombination | 151.93 | 151.93 |

On Locust, the primary cohort's intact XRD policy reached the optimum in 35/48 starts by evaluation 40 and had 6.85 meV/atom mean residual regret. Composition EI reached the optimum in all 48 starts. The adjusted interval for the excess terminal regret of intact XRD was [2.64, 12.13] meV/atom. Every arm reached the optimum on all 48 starts of the 75-formula cohort. The registered practical-benefit decision remained unmet at every cohort and endpoint. The evidence still favors composition EI over this XRD-guided recombination policy.

## Differences between runs

574 of 576 full selected-recipe trajectories and 763 of 768 shadow choices matched. The 98-formula intact path with zero-based panel 38 first differed at selection 17, when the two implementations ranked global-forest candidates differently on the same paid history. That decision used the global fallback because the common parent shortlist offered one cross. The differing trajectory changed one terminal optimum hit and reduced mean terminal regret by 0.53 meV/atom. The 75-formula reassigned path with panel 25 first differed at selection 18, also in the global forest, outside a scheduled recombination decision. Its early mean changed by 0.04 meV/atom when averaged over all starts. Both differences were within the original design and were retained. The exact numerical cause of the forest ranking differences was outside this check.

[Original numbered report](../../experiments/0210-p5-xrd-parent-recombination.md) · [Locust results and comparison archive](../../artifacts/p5-experiment-0210-p5-xrd-parent-recombination-locust.zip)
