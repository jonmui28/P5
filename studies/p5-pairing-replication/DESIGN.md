# Experiment 77 design

## Question

Does the conclusion from Experiment 76 depend on which composition-local shuffle was used? Compare correct XRD pairing against composition-only expected improvement (EI) and the average of eight fixed composition-local assignments. The Fe–Co–V property tables recovered from the legacy public deposit lack verified raw diffraction and physical site joins. Apply the prespecified Sm–Fe–V fallback and preserve the source-qualification decision.

## Data and information available to each arm

Use the exact measured E76 snapshot for the SmFeV_3378 annealed wafer. The pool contains 221 sites with composition, native diffraction and pulsed-MOKE external coercivity in A/m. Use the same 32 initial site sets from E76 to isolate sensitivity to the shuffle controls. Each arm receives six identical initial materials per start and selects fourteen more with EI. Composition defines the query-time candidate input. The PCA1 policy can access only the readings of sites committed to its own history, after committing those selections. Composition EI has no spectrum input. The same raw-PCA1 LMC, loading selection, model settings and adaptive optimizer from E76 are used throughout the structural arms.

The eight shuffle maps permute raw scans one-to-one within a single composition-only partition, without any fixed points. The maximum leaf size is eight. Each map and leaf have a separate PCG64 stream seeded by the first eight bytes of the registered SHA-256 namespace, interpreted little endian. Use the same maps for all 32 starts. The source, engineering checks and preregistration record the start and shuffle seeds, partition tie rules, accepted draw limit and hashes. Keep every fixed map and start. The private target and spectrum arrays remain outside the public archive.

## Outcome and decision

The sole BO performance metric is confirmed simple regret at the end of 20 property measurements. Compute both within-start differences, intact minus composition EI and intact minus mean terminal regret across the eight shuffle maps. Average each contrast over all 32 starts. The registered descriptive criterion requires both mean differences to be strictly negative. Report the eight individual maps and paired outcome counts, and the start with the largest absolute contribution to each contrast. Use all starts to calculate the primary means. Full trajectories and internal fit evidence support independent replay verification. No predictive score for the next query or shorter-budget criterion is part of the scientific comparison.

Within-wafer starts and maps are dependent. A local reassignment can preserve broad composition-associated XRD. Interpret the registered contrasts as controlled sensitivity to assignment on one wafer. Investigate and disclose any drift from E76’s composition or intact path before drawing a comparison to its earlier result. The audit plan defines numerical tolerances and separates decision and array provenance from the terminal results.

## Execution and reporting

Use one reviewed Locust job, eight CPUs, 16 GiB and 45 minutes, with guarded private scratch, a content-addressed input snapshot and exact source and result inventories. Verify transport, full policy replay and both contrast calculations before publication. A later physical wafer would be a separate experiment and would require a newly approved plan.

[Source qualification](SOURCE_QUALIFICATION.md) · [Independent audit plan](AUDIT_PLAN.md)
