# Experiment 125: Frozen property-free PIMA latent optimization

- Experiment number: **125**
- Experiment key: `study:p5-frozen-property-free-pima`
- Status: `science_complete`
- [Original report](../studies/p5-frozen-property-free-pima/FINDINGS.md)
- Original report SHA-256: `139f1d58bf89b0eb422eae84b5455351c7ab8287db9a8fa732f99c453e735657`


Both measured libraries missed the registered improvement criterion at measurements 13–20 and at measurement 40. Correct XRD pairing had a detectable effect on campaign performance in the archived synthetic libraries. In those libraries, a simpler PCA embedding had the lowest mean regret at both endpoints.

## Design

P5 trained the same two-dimensional, K=1 PIMA-style representation used in its Phase 1 work on 12 starting composition–XRD pairs per campaign. The data-driven encoder and decoder learned by reconstructing composition and spectra and then distilling a composition-only encoder. Property values were excluded from both stages. PIMA and the representation controls each encoded the full bank using composition, and their coordinates stayed fixed through measurement 40. The property GP started with the 12 counted property assays and updated after every selected assay. Expected improvement selected from the known recipes in the bank using their fixed coordinates. The campaign performed a finite-bank search, so every selection had a realizable recipe in the archive.

The six arms were plain composition, composition with a fixed across-wafer covariance factor, a composition autoencoder, a PCA spectral embedding predicted from composition by ridge regression, intact PIMA, and PIMA trained with XRD reassigned within each wafer among the 12 paid records. The property learner and selection rule were otherwise shared. The measured Cr–Mn–O and Ba–Cu–S cases each supplied 132 archived sites, with 24 matched starting sets per case and two-dimensional composition variation at fixed processing temperature. The measured campaign uses pre-mapped compositions. Synthetic D adds eight archived libraries with 177 sites and four starts per library. One synthetic library had the same unordered 12-site starting set twice among the four registered trials. It remains in the analysis with its own registered seed. Synthetic resampling uses the eight libraries as the independent units.

## Campaign performance

Confirmed simple regret is the archived optimum minus the best assay observed. Early regret is the average over measurements 13–20. Every cell shows mean early and terminal regret, respectively. The measured cases use eV. Synthetic D uses fractions of each library's target range.

| Policy | Cr–Mn–O at 700 °C | Ba–Cu–S at 300 °C | Synthetic D |
| --- | ---: | ---: | ---: |
| Plain composition | 0.191 / 0.144 | 0.270 / 0.092 | 0.392 / 0.059 |
| Composition with wafer context | 0.193 / 0.072 | 0.227 / 0.048 | 0.392 / 0.059 |
| Composition autoencoder | 0.197 / 0.158 | 0.317 / 0.102 | 0.384 / 0.054 |
| PCA spectral embedding | 0.191 / 0.062 | 0.273 / 0.112 | 0.265 / 0.004 |
| Frozen PIMA | 0.186 / 0.105 | 0.367 / 0.121 | 0.314 / 0.032 |
| Rotated-pair PIMA | 0.193 / 0.124 | 0.321 / 0.112 | 0.433 / 0.184 |

Gain is the comparator's regret minus intact PIMA's regret. Intervals are the registered paired-bootstrap, familywise 95% intervals across all 30 contrasts.

- **Cr–Mn–O.** PIMA's gain versus plain composition was 0.0047 eV early [−0.0154, 0.0336] and 0.0382 eV at 40 [−0.0340, 0.1146]. Its gain at 40 versus wafer-context composition was −0.0332 eV [−0.1036, 0.0383]. PIMA found the optimum in 11/24 starts by measurement 40, compared with 7/24 for plain composition, 14/24 with wafer context, and 16/24 for PCA. At 40 PIMA beat the composition autoencoder by 0.0527 eV [0.0083, 0.1087]. Its interval versus rotated PIMA crossed zero.
- **Ba–Cu–S.** PIMA raised early regret versus plain composition by 0.0969 eV [0.0295, 0.1838] and versus wafer-context composition by 0.1402 eV [0.0619, 0.2280]. Relative to wafer-context composition, the excess at 40 was 0.0731 eV [0.0246, 0.1215]. PIMA and plain composition each found the optimum in 5/24 starts by 40. The wafer-context comparison found it in 14/24.
- **Synthetic D.** PIMA reduced regret relative to rotated PIMA by 0.1188 of the target range early [0.0376, 0.1959] and by 0.1514 at 40 [0.0627, 0.2539]. The intervals for PIMA's mean advantage versus composition included zero at both endpoints. The PCA arm reached the optimum in 31/32 replays by 40, compared with 28/32 for PIMA and 25/32 for composition.

The reassignment control met its geometry requirements in 24/24 Cr–Mn–O and 20/24 Ba–Cu–S starts, exceeding the required 18 in each. Reassignment changed the next choice on 498/672 Cr–Mn–O and 502/672 Ba–Cu–S steps when fed the same intact-PIMA assay history. These counts diagnose policy sensitivity. Confirmed campaign regret determines performance. All paid latent coordinate matrices had rank two. In Cr–Mn–O, the 6.1% pool collision fraction was common to all four learned representations and came from repeated composition coordinates across distinct sites.

Ba–Cu–S's wafer-context baseline had 0.0483 eV of terminal regret, leaving less headroom than the registered 0.05 eV decision threshold. The early comparison had ample headroom, and the terminal interval still placed PIMA behind the wafer-context baseline. In Cr–Mn–O that baseline had 0.0722 eV of terminal regret, leaving room to meet the threshold.

## Interpretation

The two measured replays give no reason to replace composition with this frozen PIMA latent by default. Both controls demonstrate that the starting XRD can alter candidate geometry and sample selection. Synthetic D also shows that correctly paired spectra can lower campaign regret relative to disrupted pairing. The measured runs show that substantial changes to the search geometry can occur without a dependable gain. Spectral reconstruction by itself supplies no test that the induced geometry groups recipes by the target property near the optimum. That is a possible explanation for the outcome. Experiment 125 evaluates the campaign consequences of the geometry and leaves its local property alignment unmeasured.

The result concerns property-free, two-dimensional encoders frozen after 12 spectra and the specified GP policy. It comes from finite archived pools with pre-mapped compositions. Additional XRD collected during a campaign, adaptive encoder updates, and continuous latent search with a decoder for proposing unseen recipes are outside this test.

All 12 Locust shards completed successfully under Slurm job 192650 on December 16, 2026. The artifact archive includes the worker, input assembly, local analysis, raw shard results, preflight and scheduler receipts. The registration, full adjusted intervals and complete confirmed-regret curves accompany this report.
