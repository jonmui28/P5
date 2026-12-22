# Experiment 210: Can acquired XRD choose productive parent pairs for composition recombination?

- Experiment number: **210**
- Experiment key: `study:p5-xrd-parent-recombination`
- Status: `science_complete`
- [Original report](../studies/p5-xrd-parent-recombination/FINDINGS.md)
- Original report SHA-256: `c95bf914b20bf37c19493726bb435fb22216731f7ddf2a8b8d7077eb37e22d78`


Experiment 210 did not improve composition optimization with acquired XRD. On the 98-formula public calculated JARVIS archive, XRD-guided recombination had 151.93 meV/atom of mean regret over evaluations 13–20 versus 100.38 for composition EI and 117.44 for the same recombination rule driven by nominal chemistry. The adjusted interval versus composition EI confirmed higher regret, and all four composition-only comparisons excluded a 20 meV/atom early gain. Reassigning paid diffraction changed at least one early choice on 39/48 starts, so the structural input could affect selection. Its early regret contrast with live reassignment was unresolved. The two calculated archives support an inference about this mechanism and search policy, with no physical measurements.

## What changed during optimization

At eight preset decisions, the policy considered up to three pairs among its six best acquired recipes. For a pair such as AXO₃ and BYO₃, the policy looked up available AYO₃ and BXO₃ using only nominal formulas. The intact arm preferred the pair with the closest acquired diffraction fingerprints, then selected its top cross under the composition-only forest. The nominal arm used composition distance in the same parent selection. The unrestricted arm selected the best forest-ranked cross across those same pairs. The reassigned arm ran a separate trajectory with locally permuted spectra within its own paid history. Outside scheduled decisions, or when there were fewer than two available crosses, these arms used the global forest. The GP and forest baselines used only composition and acquired targets.

The public tapes contain OptB88vdW formation energies and rounded DiffractGPT Cu Kα peak lists verified by E118. Each replay seeks the archive minimum, using 12 common, unordered starting recipes and 28 sequential choices. The two strata share a source and were analyzed separately. In the primary stratum, all 16 separate development starting panels had an early decision with different eligible choices depending on the chosen parent pair. The strongest development control had 87.33 meV/atom of early regret. In the second stratum the strongest development control had 5.13 meV/atom of early regret. Neither had headroom for a 20 meV/atom gain at count 40 against composition EI. [Design](../studies/p5-xrd-parent-recombination/DESIGN.md) · [Qualification](../studies/p5-xrd-parent-recombination/qualification.json) · [Parent source](0118-p5-jarvis-formation-energy-xrd.md)

## Confirmed campaign regret

![Post-initialization mean regret of the six policies in both JARVIS strata](../studies/p5-xrd-parent-recombination/regret_curves.png)

Lower regret is better. All values are in meV/atom.

| Policy | 98 formulas, mean 13–20 | 98 formulas, at 40 | 75 formulas, mean 13–20 | 75 formulas, at 40 |
| --- | ---: | ---: | ---: | ---: |
| Composition EI | 100.38 | 0.00 | 16.74 | 0.00 |
| Composition forest | 111.79 | 7.91 | 45.58 | 0.00 |
| Nominal recombination | 117.44 | 6.85 | 40.72 | 0.00 |
| Unrestricted recombination | 131.03 | 7.38 | 40.07 | 0.00 |
| Reassigned XRD recombination | 158.16 | 6.85 | 37.43 | 0.00 |
| Intact XRD recombination | 151.93 | 7.38 | 53.80 | 0.00 |

The primary early comparator-minus-intact gains are below. Positive gains favor intact diffraction. Intervals use 30,000 matched-start bootstrap resamples and a Bonferroni simultaneous 95% family across 20 comparisons.

| Primary early comparator | Mean gain | Adjusted interval | Wins / ties / losses |
| --- | ---: | ---: | ---: |
| Composition EI | −51.54 | [−104.97, −2.01] | 6 / 7 / 35 |
| Composition forest | −40.13 | [−95.91, +3.63] | 12 / 11 / 25 |
| Nominal recombination | −34.49 | [−82.14, +5.43] | 8 / 22 / 18 |
| Unrestricted recombination | −20.89 | [−61.52, +15.85] | 9 / 25 / 14 |
| Reassigned XRD recombination | +6.23 | [−34.56, +48.13] | 15 / 22 / 11 |

Intact recombination was worse than composition-only EI early in both groups by adjusted intervals. In the primary archive, composition EI reached the archived optimum on all 48 starts by evaluation 40. Intact XRD reached it on 34. Mean terminal regret was 7.38 meV/atom higher under intact XRD than under composition EI, with an adjusted interval of [3.16, 12.66] for the added regret. Every policy reached the archived optimum on all 48 starts in the 75-formula archive by evaluation 40.

## What the experiment resolves

On identical intact early histories in the primary archive, 112 of 192 scheduled slots had different choices available from different parent pairs. Reassignment changed 66 choices across 39 of 48 starts, meeting the registered early activity threshold. The corresponding 75-formula values were 101 competitive slots, 58 changed choices and 35 of 48 active starts, one start short of the threshold. The full-campaign reassignment activity threshold was unmet in both strata. The matched live comparisons cannot establish that correctly paired XRD outperformed reassignment.

For this policy, meaningful ability to change choices did not translate into faster optimization. The results show that preferring the closest acquired spectra among a few successful parent pairs did not beat ordinary composition EI. The nominal and unrestricted recombination arms also had higher early mean regret than EI in both strata. That leaves multiple explanations for the observed loss, including the scheduled restriction to crossed offspring and the choice of similarity rule. It does not establish how other uses of structural information will perform.

The independent reconstruction verified 576 matched trajectories, 23,040 counted selections, 16,128 adaptive decisions and 768 shadow decisions. All 2,688 composition EI choices also matched the original E118 unrounded score rule. The matched starts quantify variation within the two fixed calculated archives. They do not provide independent materials-source replication or experimental validation. [Audit](../studies/p5-xrd-parent-recombination/audit.json) · [Numerical results](../studies/p5-xrd-parent-recombination/summary.json) · [Paired contrasts](../studies/p5-xrd-parent-recombination/contrasts.csv) · [Factory analysis](../studies/p5-xrd-parent-recombination/factory-analysis.json) · [Reproduction](../studies/p5-xrd-parent-recombination/REPRODUCE.md)
