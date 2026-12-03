# P5 Phase 1 — property-free Synthetic D

The factory designer and reviewer returned ready_for_review after the second pass
(design-63d2fdfdf52c46878f9acc1ed59d52be, continued from
design-54e2cfbe53b44e369bbc72cc6f0f9692). Both model role responses and the two
review iterations are recorded in the local plans/_designs directory.

## Question and budget

How much composition/XRD data do the PCA-plus-ridge baseline and the PIMA-style
models need for composition-only prediction of XRD and continuous phase
geometry? Fit two-component PCA plus RBF ridge, PIMA K=1, and PIMA K=3 at
matched checkpoints of 10, 20 and 40 observations. Use three neural seeds.
All four archived phase maps use softened fractions. There are 133 candidate
and 44 evaluator rows per map, two disjoint 40-row orders per map, 320 distinct
training spectra, and 176 distinct evaluator spectra. The fixed schedule has
eight blocks. There are 168 pipelines and up to 336 fitting stages. The ledger
objective is pipeline completion. The scientific endpoint is held-out
composition-only spectral NRMSE at 40 pairs.

Staging reuses the P4 archive manifest checks. The project stores training
composition and XRD in one file and evaluator composition, XRD, and phase
fractions in a separate file. Within each block, all fits finish before the
worker opens the evaluator file. No property array is used. Every fit and
planning setting is fixed before the first reveal.

## What decides the next study

Score NRMSE in original intensity units, normalized by the norm of the measured
spectrum array, and Spearman correlation of latent and true phase distances.
Report both on all 44 evaluator rows and on coexistence rows (largest true
phase fraction at most 0.65). The primary endpoint uses the fixed 44 rows.
At 40 pairs use the same fits to report both endpoints with measured XRD
supplied. The normalization differs from the earlier dense pilot, which used
the mean-spectrum reconstruction error as its denominator.

A map-level decision gate requires at least three passing maps. In the
clustering gate, all six K=3 partitions at 40 pairs must meet the external
ARI threshold of 0.50 and minimum three members per predicted and dominant
phase group on all 44 evaluator rows. Median within-history and matched-seed
across-history ARI must reach 0.70. Coexistence ARI is descriptive. Prediction,
geometry and harder-benchmark gates are implemented in the scorer; the
reviewed record specifies their thresholds. This is a retrospective screen
on four already inspected maps. A passing gate guides a separate follow-up.

## Local entry points

Stage the pinned fixtures once from P5 in the factory Conda environment:

    python experiments/p5_phase1_structure.py ../P4/benchmarks/synthetic-d-transfer/runs/input

Validate the charter, then record the researcher's exact charter approval:

    research-factory campaign validate --charter campaigns/p5-phase1-structure-v1.json
    research-factory campaign approve --charter campaigns/p5-phase1-structure-v1.json

The approved runner uses local MLflow on port 5002. After approval, run the
eight blocks and summarize all completed outputs:

    research-factory campaign run --charter campaigns/p5-phase1-structure-v1.json --max-steps 8
    python experiments/p5_phase1_score.py

The scorer writes phase1_summary/summary.md and summary.json alongside the
ledger. The Phase 1 charter has local authority and no GitHub publication.
