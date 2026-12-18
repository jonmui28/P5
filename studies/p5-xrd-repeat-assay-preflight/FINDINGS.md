# XRD-guided repeat-versus-explore preflight

The repeat-allocation optimizer and counted-assay evaluator passed all 11 local software checks. The controlled campaign remains unrun. P5’s existing calculated archives lack independent property repeats tied to the same specimen and its structure. An efficacy run needs an eligible archived repeat tape or an explicitly scoped simulation that imposes repeated-assay noise on existing outcomes.

## Implementation checks

The [optimizer](repeat_kg.py) fits a Gaussian process with independent observation noise and permits multiple paid observations at one specimen. It compares repeating a paid specimen with visiting an unassayed recipe using expected improvement in the recommendation’s posterior mean. A first assay adds its specimen to the set of eligible recommendations. Score calculations and deterministic ties match independent numerical references. Structural noise overrides can be used only at paid specimens. [Optimizer tests](test_repeat_kg.py)

The [assay evaluator](assay_protocol.py) exposes one reading at a time. A repeat consumes one counted assay, returns the next archived reading of the same specimen, and does not reacquire XRD. Both policies receive the same reading for the same specimen and repeat ordinal. Recommendation regret uses an independent reference target, so one unusually high noisy reading cannot improve the evaluation by itself. [Evaluator tests](test_assay_protocol.py)

Run the fabricated-only checks in NumPy and SciPy with `python -B -m unittest discover -v` from this directory. The checks verify software behavior. They do not estimate scientific efficacy.

## Source evidence and next comparison

The raw [GPSS sweep audit](GPSS_SWEEP_AUDIT.json) verified every impedance file against its pinned public Git blob for all 167 already-used 400 °C specimens. Each file had one process and a single monotonic sweep with 60 unique frequencies. These frequency points are within a sweep and do not supply separately repeated conductivity measurements. The [audit script](audit_gpss_sweeps.py) accepts a P5 checkout path and uses the published source receipt. [Existing GPSS data provenance](https://github.com/jonmui28/P5/blob/main/studies/p5-gpss-long-horizon-xrd-replay/DATA_PROVENANCE.md)

The [source readiness review](SOURCE_READINESS.md) records the other existing archives and the fixed-Synthetic-D alternative. In that alternative the archived target and spectrum of every specimen stay unchanged. The only new outcomes would be synthetic repeated property readings drawn from a prespecified model. A noise-linked condition and a matched null condition would test whether correctly paired diffraction helps allocate repeats over a flexibly noise-aware property-only optimizer. Each policy counts twelve shared initial assays and proceeds to forty. Confirmed recommendation regret at forty is the primary endpoint. [Independent plan review](PLAN_REVIEW.md)
