# Experiment 114 supplement — What could the counted starting scans tell PIMA?

The GPSS audit found two distinct limitations. E114's fixed templates supplied weak phase evidence on most counted scans. The GPSS authors' richer phase refinements improved retrospective conductivity estimates when a specimen's own scan was available. Forecasting those phase values from its recipe removed that improvement.

## Template coverage on the counted scans

We checked the exact 37 physical lots shared across the 12 registered initial sets. Their 144 appearances across starts include 107 repeats of those same lots. The GPSS authors published a manual refinement for each lot. This audit matched the pinned source listings, recorded their phase labels, space groups and fit residuals, and normalized scale terms within each listing. The authors used composition-specific phase searches, and their post-campaign manual refinements are a separate analysis of the same diffraction scans. They can miss overlapping phases or overfit preferred orientation. The relative weights refer to the fitted phases and provide no independent phase ground truth or absolute mass balance. [GPSS phase methods](https://arxiv.org/html/2604.11957v1#S4.SS3) · [Pinned source](https://github.com/CederGroupHub/alab_gpss_public/tree/1be61e7751553d6725d9bd1825dabf7ced186101/data)

- **24 of 37 lots** had at least one listed phase outside E114's chloride-spinel and LiCl families. In **10 of 37**, omitted families made up more than half the relative fitted weight. For the 13 lots whose listed phases fell entirely within the two families, profile agreement still had a median of **0.118**, compared with **0.057** when omitted families were present. The family match is generous because the E114 spinel template represents a single prototype across differing compositions.
- On **29 of 37 scans**, E114's spectral likelihood favored the highest-scoring phase mixture by at most 2× over the lowest-scoring mixture. The median ratio was **1.054×**. The E114 flat-prior spinel score and the authors' listed spinel-family fraction had a Spearman correlation of **−0.052** across the counted sites.

These findings identify a representation limitation. Missing phase families are one plausible source of mismatch. The low agreement even on family-covered specimens leaves differences in peak positions, intensities, and background as plausible contributors.

## Recipe-neighborhood conductivity check

The registered audit held out four counted sites at a time in each 12-site start, with folds fixed by public recipe geometry and exact nominal-composition groups kept together. The property model fit the other eight sites using the frozen E114 kernels and mixture weights. For an unmeasured recipe, the structure branch forecast its phase from recipe and training scans. The own-scan diagnostic then updated only that specimen's phase distribution with its observed scan while leaving the property fit unchanged. We scored absolute prediction error in log10(S/cm) and report equal-weight means over the 12 starts. Predictions in this table are diagnostics from a single reused archive.

| Phase evidence | Recipe only | Structure forecast from recipe, test XRD withheld | Structure updated using test site's own XRD |
| --- | ---: | ---: | ---: |
| E114 fitted template profiles | 1.059 | 1.070 | 1.071 |
| GPSS authors' manual refinement sensitivity | 1.059 | 1.076 | 0.918 |

With E114's profile evidence, revealing the own scan barely changed error. The sensitivity used the authors' relative spinel-family fractions for the same paid lots, with a fixed 0.20 phase-fraction likelihood width. Revealing the withheld specimen's own refined phase fraction lowered conductivity error relative to recipe-only in all 12 overlapping starts. When that phase had to be predicted from recipe, the error reduction disappeared. The recipe-to-phase forecast also had slightly higher phase-fraction error than using the training fold's mean fraction, **0.393 versus 0.382**. These scores describe neighborhoods held out within the GPSS archive. They leave independent batch transfer unresolved.

![Held-out conductivity prediction errors](counted_start_audit.png)

## Implication for P5

Better phase information can help explain the conductivity of a specimen that has already been made. In this audit, the eight fitting samples per fold and the E114 recipe-to-phase model supplied little evidence that a new candidate's phase could be predicted well enough to improve conductivity prediction before synthesis. Both decoder fidelity and recipe-to-phase transfer warrant attention, with results limited to this counted-start design and this archive.

The audit used only the already-counted E114 starting observations. A measured follow-up can test phase transfer with counted independent repeats and deliberate settings on both sides of a phase boundary. Established optimization benefit still requires matched full measured campaigns.

Independent review recomputed the 37 scan evidence scores, phase-family coverage, the exact 36 held-out folds, and the reported prediction contrasts. To rerun, stage the original checksum-pinned E114 public and evaluator inputs, model, registration, and template array together. The original worker names the published `diffraction_templates.npz` array `templates.npz`. The diagnostic scripts use those inputs alongside the frozen fold plan and sealed analysis inputs.

[Frozen audit plan](AUDIT_PLAN.md) · [Phase coverage results](coverage_summary.json) · [Prediction diagnostics](transfer_summary.json) · [Experiment 114](../../../experiments/0114-p5-phase-informed-pima-campaign.md)
