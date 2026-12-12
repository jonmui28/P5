# Experiment 78: acquired-XRD pairing on HTEM 10793

This is one fresh recorded-optical-gap case with a fixed policy carried forward from the magnetic case. It does not pool eV with coercivity, claim a universal structure rule, or turn repeated starts and donor assignments into independent material libraries. Execution requires separate exact review and coordinator verification that Experiment 77 was independently audited and its GitHub publication was independently verified. Local preparation is not a scientific start.

## Input and physical meaning

Use the complete, fixed canonical HTEM library 10793, deposition key HTEMC/1: 177 uniquely joined source sites, three XRF composition fractions in Zn/Sn/Ti order and 721 native XRD channels. The private snapshot is 304,270 bytes with SHA-256 `968c4ac94e1e46ce852f1172b83e560eba8de037f5128fe14326ce33588e88a9`. Its original integer sample IDs and ordered integer site codes are retained. Site code is not a Cartesian coordinate. No XY geometry is invented.

The target is exactly the recorded HTEM API `opt_direct_bandgap`, maximized in eV. It is a derived optical scalar. Neither the backend estimator/version nor a particular Tauc extraction algorithm has been established for these API values. The article's absorption-threshold gap is a different quantity and will not replace the selected endpoint. Deposition method, substrate, temperature and verified deposition date are unknown/null; `sample_date` is not relabeled as deposition date. HTEM identifiers distinguish this admitted case from prior NREL IDs, but an unavailable crosswalk to physical libraries in the interlaboratory paper prevents stronger provenance or independence claims.

Before any optimization, source-only canonicalization stably sorted each angle together with its own intensity. Nine originally unordered spectra then share exactly the complete increasing 721-angle grid. All 177 sites are retained. There is no interpolation, clipping, invented channel, source replacement or target-based exclusion. The original response and earlier raw-order QA remain provenance. The worker verifies exact snapshot SHA and bytes before decoding and does not select between original and canonical pools using outcomes.

## Frozen model and availability

The original E71 `lmc_model.py`, `synthetic_bridge.py` import dependency and `e71_runner.py` policy remain byte-identical. Each scalar-source model uses acquired-row L1 normalization, acquired-only PCA1, fold-specific target/source scaling and the same fixed LMC/loading grid. Internal LOO omits both property and XRD from preprocessing and fitting. The composition-only marginal prior and EI are identical to the zero-source-loading branch. The fixed working model is empirical and its conditional uncertainty is not certified physical assay uncertainty.

Every policy receives public composition and its own previously selected observations only. Each material is committed before its property and permitted source row are revealed. Unselected spectra are neither preprocessed nor supplied to candidate prediction; unknown candidate source is integrated through the same model. Donor identity is evaluator provenance and is not a predictor input. No representation, kernel, fitting schedule, acquisition, threshold or diagnostic is selected using E78 results. No peaks or next-query predictive diagnostics are included.

## Ten arms, starts and controls

The ordered arms are composition EI, intact raw-PCA1 EI and local-map 0 through 7. Each of 32 fresh target-blind schedules selects the first six rows of a PCG64 permutation of the 177 candidates. The seed is the first eight little-endian bytes of SHA-256 UTF-8 `E78|202612117801|10793|case|starts`, for case 0 through 31. All ten arms share that ordered initialization within a case and then make fourteen adaptive selections, for twenty distinct property measurements. No early stopping or extra closing assay is permitted.

Build one composition-only partition recursively: select the coordinate with largest range (lowest coordinate on exact ties), sort by that coordinate then stable row ID, halve and recurse until leaves have at most eight sites. Eight independent map streams use `E78|202612117802|10793|map|leaf|derangement`, again SHA-256 first eight bytes little-endian to PCG64. Accept the first within-leaf permutation without fixed points, within 1,000 attempts. The same eight maps remain fixed across all starts, including any duplicate global maps. No spectrum, target or optimizer result chooses a donor, leaf, seed or replacement. Local shuffling preserves neighborhood-associated source information and is not a universal no-information null.

## Sole efficacy endpoint and fixed aggregation

The only BO performance endpoint is confirmed simple regret after all twenty measurements: the recorded full-pool maximum minus the best recorded queried target. The full pool is evaluated only after legal policy histories are sealed. Retain every case, adverse outcome, ceiling and control. Full count-indexed traces exist for auditing, not a shorter-budget efficacy claim.

For every start first average the eight fixed-map terminal regrets. Then average each of the following paired differences over all 32 starts:

- A: intact minus composition terminal regret, strictly below zero eV;
- B: intact minus the eight-map average terminal regret, strictly below zero eV.

Both are required for the registered descriptive conjunction. There is no practical physical-effect margin, confidence interval, p-value, independent-start inference or population assurance. Report each map and every start, not the best map. All ten absolute terminal means and optimum counts remain visible. This tests this fixed pipeline on one recorded optical-gap library; it does not validate a general condition across materials campaigns.

For both contrasts report all per-start differences, mean absolute difference, absolute-contribution shares and largest share. Retain all 32 leave-one-start-out means and their range as sensitivity only. Zero total absolute difference has null shares and no largest-contributor claim. No leave-one-out subset replaces the registered all-start mean, and no trimming or robust substitute rescues a failed criterion. These are fixed-initialization contribution descriptions, not population uncertainty or physical causal influence.

## Evidence and resource admission

Return selected row/site IDs, exact property/source/state/decision receipts, permitted derived fit/LOO witnesses, dense-forecast host commitments and full terminal/audit trajectories. Raw target and spectral arrays, fitted target origins/scales and PCA origins/bases remain private. An independent external-data replay verifies every fit, eligible EI choice, receipt and terminal aggregation. Producing-host hashes of absent floating arrays are commitments; numerical independent replay does not falsely claim their cross-platform byte reconstruction.

One reviewed allocation has 8 CPUs, 16 GiB and a 45-minute scheduler limit, with a 2,400-second worker bound, 128 MiB raw output and 64 MiB returned ZIP. Prospective source-only admission uses literal compact evidence counts and an explicitly conservative historical timing extrapolation under the unchanged model, plus wholly fabricated small-pool tests. It is not a native E78 efficacy screen or a guaranteed runtime. No real E78 fitting, outcome analysis, allocation or publication is authorized by this design file alone.
