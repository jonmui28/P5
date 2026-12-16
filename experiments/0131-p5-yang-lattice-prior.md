# Experiment 131: Physics prior and acquired lattice in Yang composition search

- Experiment number: **131**
- Experiment key: `study:p5-yang-lattice-prior`
- Status: `science_complete`
- [Original report](../studies/p5-yang-lattice-prior/FINDINGS.md)
- Original report SHA-256: `07ff0d1a8c073869f15d644ae01c2617ab05dc21c2b954f32ac8b77be143ca62`

Adding selected lattice measurements to the ionic-radius prior did not yield a practically useful early optimization gain on the Yang archive. The combined policy improved mean early regret by 0.076 efficiency points versus composition alone, with a simultaneous interval of −0.043 to +0.323 points. The registered gain of 2 points was outside that interval. The composition baseline had 3.747 points of early regret, so this result came from a window with room to improve.

## Yang campaign replay

The experiment used the 76 pure-Cs recipes with calculated lattice constants and PBE spectroscopic limited maximum efficiency (SLME) at 5 µm. All five policies shared the same radius-aware composition features, expected-improvement property GP, 12 counted initial recipes and 40-assay ceiling. The 24 initial sets were shared across policies and excluded all 21 unique Experiment 129 initial sets. The structural policies saw acquired lattice lengths only at counted recipes. [Yang data descriptor](https://doi.org/10.1039/D3DD00015J) · [Experiment 129](https://github.com/jonmui28/P5/blob/main/experiments/0129-p5-physics-prior-qualification.md)

| Policy | Mean regret over assays 13–20 (SLME points) | Mean regret at assay 40 | Optimum found by assay 20 |
| --- | ---: | ---: | ---: |
| Composition | 3.747 | 0 | 3/24 |
| Frozen lattice prior | 3.558 | 0 | 7/24 |
| Acquired lattice alone | 3.760 | 0 | 3/24 |
| Prior plus acquired lattice | 3.672 | 0 | 5/24 |
| Prior plus rotated lattice residuals | 3.691 | 0 | 4/24 |

The frozen prior produced the lowest observed early mean. The registered inference tested the combination against four alternatives. Positive gains favor the combination. Reported intervals are simultaneous 95% paired bootstrap intervals across the eight contrasts. All 24 starts in every policy had reached the archive optimum by assay 40.

| Comparator | Early gain (SLME points) | Simultaneous interval |
| --- | ---: | ---: |
| Composition | +0.076 | [−0.043, +0.323] |
| Frozen lattice prior | −0.113 | [−0.458, +0.233] |
| Acquired lattice alone | +0.088 | [−0.007, +0.303] |
| Prior plus rotated lattice residuals | +0.020 | [−0.211, +0.275] |

The rotation qualified as an active control in all 24 starts and changed 505 of the 672 candidate choices reevaluated on identical paid histories. Correctly paired lattice readings influenced selection, while the resulting mean regret differed by only 0.020 points from the rotated policy. Experiment 129’s improvement in lattice prediction therefore did not carry over to an improvement of the registered size in recipe selection under this model and budget.

## Precomputed Homm mechanism check

The companion used 325 nominal CsSn(Cl, Br, I)₃ recipes, each with two already generated Pnma starting configurations and published single-point DFT energies. It held out both configurations of each test composition. Using 12 observed cells, the radius prior lowered mean held-out lattice error from **0.00549 to 0.00257 Å** and improved the forecast on all 24 starts. The mean absolute lattice difference between same-composition configurations was **0.00210 Å**. The authors used Vegard-type interpolation to construct the nominal starting cells, which gives a smooth size prior a favorable geometry-forecast setting. [Source data](https://zenodo.org/records/14056015) · [Homm methods](https://doi.org/10.1103/PhysRevMaterials.9.053802)

Within a nominal recipe, the difference in squared deviation from the ideal lattice size had a cosine association of **−0.006** with the energy difference, with a simultaneous 95% interval of **[−0.141, +0.140]**. The signed lattice difference gave an association of **+0.005** with interval **[−0.137, +0.136]**. The adjusted paired permutation p-value was 1.0 for each. The same-recipe comparison cancels elemental energy offsets. Cell shape, ion arrangements and atomic positions were perturbed together. The results concern those archived perturbations and their calculated energies, a separate target from Yang SLME.

Taken together, these cases show why accurate structure prediction alone is an incomplete test. A lattice prior can transfer reliably to held-out compositions while supplying little information about the target differences needed for search. The replay covers one calculated Yang bank and a scalar lattice readout. Evidence for full-pattern XRD, other structure descriptors, and an experimental dataset rule remains open.

## Execution and reproduction

Both analyses ran locally because Locust reset the SSH connection before login. No cluster job was submitted. The independent audit found that floating-point roundoff could reverse the order of mathematically equal lattice priors in the rotated control. We made the tie rule explicit by rounding the sort key to 12 decimal places and reran the study. All non-rotated paths, registered endpoint values and intervals matched the original run. The rotation changed 505 same-history choices with the correction, compared with 504 originally. The archive preserves both versions.

The artifact contains the registrations, prepared Yang bank, replay code, paths and independent audit. The archived bank rebuilt byte-for-byte from the two pinned public Yang tables. To rerun the campaign, use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3 from the extracted study directory. The Homm script fetches and verifies both public source files if they are absent from `synthetic-source/`. [Pinned Yang files](https://github.com/yjq829/perovskite_dataset/tree/b84ed4decff4dda40f7e8eea46988824a62cd67a) · [Published Homm archive](https://zenodo.org/records/14056015)

```sh
python worker.py . preflight preflight.json
python worker.py . 0 campaign.json
python analyze.py .
python synthetic.py --preflight
python synthetic.py --run --base .
```
