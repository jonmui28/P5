# Dataset construction request — 2026-12-04

Researcher request in this chat: “can you tell the agents to make a synthetic
dataset that better mirrors experimental data?”

Scope: design, independent review, implementation, fabricated-fixture checks,
and one bounded Locust dataset-construction/description job. Produce a fixed-seed
semisynthetic dataset based on the existing Fe–Co–Ni composition/spectrum archive.
Do not use measured target labels to build synthetic targets. Preserve all
diagnostics, including mismatches to held-out measured spectral morphology.

The job limit is one submitted dataset-build job, with one CPU, 2048 MB memory,
45-minute Slurm limit, 2400-second worker timeout, and no automatic retry.
Require at least 384 MiB verified home-quota headroom before submission.

This is a new dataset-construction task. It does not reopen any exhausted P5
experiment ledger, authorize a BO comparison, or authorize Experiment 56.
No physical measurements, new external datasets, messages to others, or
publication are included. Existing frozen experiments remain untouched.

Agent roles: realistic_synthetic_design (design), realistic_synthetic_builder
(implementation), realistic_synthetic_review (independent review). The root
agent freezes the reviewed inputs and handles the single Locust job.

Execution must wait for an approved review bound to the exact scientific
source/configuration hashes. Archive-derived calibration and generation run on
Locust; local numerical tests use fabricated fixtures only. SSH access failures
do not consume the job cap unless submission occurs or its outcome is uncertain.
