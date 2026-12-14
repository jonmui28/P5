# Experiment 113 — Does an acquired-XRD optimizer with uncertain coupling improve measured campaigns?

Experiment 113 completed **504 matched 40-observation trajectories** across two previously unused measured hydrogen evolution reaction (HER) archives and four historical optical-gap pools. The acquired-XRD policy showed no clear benefit on either new archive. The twelve-start ranking diagnostic was zero at every Au–Ir–Rh start and was unavailable on the single-deposition Ir–Pd–Pt–Rh–Ru archive.

## New measured results

Gain is the comparator's confirmed simple regret minus intact-XRD regret. Positive values favor acquired XRD. Brackets show paired 95% bootstrap intervals across the 12 initializations, conditional on each fixed archive.

| Archive and endpoint scale | Gain versus inputs only, observations 13–20 | Gain versus matched XRD maps, observations 13–20 | Gain versus inputs only at 40 | Gain versus matched XRD maps at 40 |
| --- | ---: | ---: | ---: | ---: |
| Au–Ir–Rh, log10 rate constant in cm/s | +0.00393 [−0.00181, +0.01240] | −0.00071 [−0.00386, +0.00238] | −0.00432 [−0.01085, 0] | −0.00390 [−0.00980, +0.00023] |
| Ir–Pd–Pt–Rh–Ru, current magnitude in A/cm² | −0.01336 [−0.03757, +0.01001] | −0.01143 [−0.02919, +0.00054] | −0.00152 [−0.00379, 0] | −0.00038 [−0.00227, +0.00114] |

On Au–Ir–Rh, the small early mean gain over inputs only disappeared against the matched spectrum controls. At 40, inputs-only EI had lower mean regret and found the archive optimum in two of 12 starts, versus one of 12 with XRD. On Ir–Pd–Pt–Rh–Ru, inputs-only EI found the archive optimum by 40 in all 12 starts, versus 10 with XRD, so inputs-only terminal regret left no room for improvement on these starts. No practical HER significance margin was established. The historical pools also showed no practical terminal advantage for intact XRD. In historical Cr–Mn–O A the independent-deposition inputs-only reference beat it by 0.144 eV at 40.

![Mean confirmed regret across the six measured pools](../studies/p5-measured-uncertain-coupling/campaign_regret.png)

## Diagnostic and study scope

The diagnostic asked whether XRD acquired on the starting depositions improved held-out deposition ranking when both the comparison deposition's XRD and properties were hidden during prediction. It returned zero change in all 36 Au–Ir–Rh folds, even though the intact XRD and matched inputs-only policies selected different trajectories in all 12 starts. Only four of 48 historical starts were positive, and none of those four had lower early or terminal regret from intact XRD against the matched inputs-only policy. Ir–Pd–Pt–Rh–Ru supplied one qualifying physical deposition, so it had no cross-deposition diagnostic. The 12-observation diagnostic rarely distinguished starts. The study leaves open which observable conditions predict a benefit across independent synthesis campaigns.

The two newly qualified studies share a laboratory. Both replays use published EDX compositions for candidate sites on pre-synthesized combinatorial libraries, and spend the budget on sequential archive-site observations. A prospective synthesis optimizer requires independent validation with genuinely available synthesis inputs. No new materials were synthesized.

## Method and execution

The structure-aware model refits residual spectral PCA on acquired scans and averages expected improvement over a fixed signed coupling grid with prior mass at zero. It uses the same property kernel as its matched nonstructural baseline. A second inputs-only model uses independent deposition kernels. Four within-deposition spectrum derangements check whether benefits depend on the correct material–spectrum pairing. The primary endpoint is regret at 40, with prespecified mean regret through observations 13–20 and complete sequential curves after the unordered 12-observation initialization.

The first Locust job, 192022, rejected signed intensities in the two new sources before either new replay ran. Recovery normalized signed scans by absolute area while preserving their signs. It left normalization unchanged for nonnegative scans. Independent review verified that all six study registrations kept the original data hashes, starts, maps and endpoints. Locust retry 192027 completed cleanly. The six returned files were checksum-verified and matched to their registrations.

- [Frozen design](../studies/p5-measured-uncertain-coupling/DESIGN.md) · [Numerical summary](../studies/p5-measured-uncertain-coupling/summary.json) · [Run and audit record](../studies/p5-measured-uncertain-coupling/AUDIT.md)
- [Au–Ir–Rh archive and methods](https://zenodo.org/records/20439519) · [Ir–Pd–Pt–Rh–Ru archive and methods](https://zenodo.org/records/17525327)
- [Historical Cr–Mn–O reference](0110-p5-htem-xrd-timing-replication.md) · [Historical Ba–Cu–S reference](0083-p5-bacus-cross-process-search.md)
