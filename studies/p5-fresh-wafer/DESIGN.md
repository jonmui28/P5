# Experiment 72 design

## Question and measured cohort

Test whether diagnostics calculated from six initially paired property and XRD observations predict the gain from acquired XRD at the end of a matched twenty-measurement optimization. The target is the recorded direct optical Tauc gap in eV, maximized on each wafer. The HTEM candidate cohort uses fresh Co–Ni–Zn–O film depositions with valid same-specimen composition, XRD and direct gap records. Previously analyzed library IDs 6658, 6701 and 7269, their physical deposition aliases and shared specimen identities are excluded. Freeze eligibility, physical deposition and campaign identities, ordered records, exact source hashes and the private input snapshot before inspecting replay results.

The intake looks at source availability, specimen joins and measurement validity. It uses no optimization outcome, target rank, empirical headroom or optical-gap summary to choose wafers. Of 32 previously untested catalog candidates, 31 passed and contribute 44 specimens each. Wafer 6967 has one specimen with a missing direct optical gap. The private input is 3,829,566 bytes with SHA-256 `16785183691324ec17476e307ed2f47386451672f7730fac63fb51c41c1d6dae`. The input receipts record every eligible library and both metadata and source hashes. All 1,364 retained spectra use the same 661-point two-theta grid from 19 to 52 degrees.

Treat shared deposition campaigns, tool, chemistry and provider as scope limitations. Report the condition and mean terminal comparisons descriptively by calendar-year cohort. There are 18 wafers from 2010 and 13 from 2012. Deposition temperature and year covary in the archive, so the year breakdown does not isolate a process effect.

## Matched replay

Each physical wafer has eight seeded, geometry-only initial schedules. Each schedule begins with the same six distinct specimens in all three arms, followed by fourteen adaptive selections. Each arm receives its own selected specimen's property and the permitted source only after commitment. The arms are composition-only EI, intact acquired-XRD EI and acquired-XRD EI using a fixed composition-local spectral reassignment. The shuffled source preserves the spectral multiset within each composition leaf and serves as a local pairing control. Do not reveal a candidate's spectrum before choosing it. Do not use the archive optimum or all-pool property distribution for a decision or diagnostic. Keep all scheduled starts and ceiling cases.

Reuse the exact Experiment 71 replay model and optimization logic, including its fixed property prior, acquired-only intensity normalization and PCA, fold-refitted selection of cross-output loading, analytic property EI, ordering and ties. Select candidates on composition coordinates using the same rules across arms. Derive registered regret after the complete 20-measurement budget. Report the full trajectories as context. The two end-of-budget differences subtract composition-only or local-shuffle regret from intact regret. Negative differences favor intact spectra.

## Initial diagnostics

Compute both diagnostics from the six initially acquired intact pairs and public candidate compositions. Freeze their scores before any adaptive selection. Do not let either score change the policies, candidate eligibility or outcome analysis rules.

- Estimate added predictive information by the mean difference in native-unit held-out property log predictive density for intact XRD and composition. Each of six outer folds removes that specimen’s property and spectrum. Fit the same models to the other five observations, including an inner fold-refitted choice of loading for the intact arm. Marginalize the unavailable outer-held-out source. Positive values favor the intact model's out-of-sample property density.
- Estimate optimization headroom from the composition-only joint posterior of the unmeasured pool after the initial six properties. Use 4,096 registered standard-normal vectors to estimate the expected positive gap between the posterior pool maximum and the measured incumbent, in eV. This estimates remaining opportunity across the whole pool. The fourteen adaptive choices determine how much of that opportunity a particular policy finds.

Use the prospectively designated start zero on each wafer for the principal condition test so its descriptors come from one initial six-measurement history. Retain the seven other starts to show stability, variance within wafers and ceiling frequencies. They do not increase the number of independent physical wafers.

## Condition and terminal comparison

The proposed condition requires strictly positive incremental log predictive density and composition-only headroom strictly above 0.05 eV. Classify equality outside the condition. Use one start-zero record per independent physical deposition for all three primary comparisons:

1. Mean intact-minus-composition regret among condition-positive wafers, against −0.05 eV.
2. Mean intact-minus-local-shuffle regret among condition-positive wafers, against zero.
3. Mean intact-minus-composition regret on condition-positive wafers minus its mean on condition-negative wafers, against zero.

For inference require at least 24 independent physical depositions overall, with at least eight in each condition category. If these floors fail, run the same eligible measured comparisons and report descriptive contrasts wherever defined. Above the floors, bootstrap 20,000 whole depositions within each condition category using common condition-positive draws for all three contrasts and independent condition-negative draws. Use linear quantiles 1/120 and 119/120 as approximate simultaneous intervals. Support requires the upper limit to fall strictly below its threshold for all three comparisons. The inference floor is a design choice and neither guarantees precision nor removes campaign dependence.

Fix seed masters 202612117201 for starts, 202612117202 for reassignment, 202612117203 for headroom and 202612117204 for inference. Derive PCG64 streams from the first eight SHA-256 bytes of UTF-8 `E72|master|a|b|purpose` interpreted as a little-endian unsigned integer. Use wafer ID and start index for `starts`, wafer ID and composition leaf index for `derangement`, wafer ID and zero for `headroom`, and the two zero indices for `primary_bootstrap`. Within the last stream draw condition-positive indices first and condition-negative indices second in ascending wafer order. Preserve fixed Gaussian witness rows, seeds, producer-side tape commitments and density comparisons. The verifier checks regenerated witness values within one adjacent float64 value across hosts, regenerates the full draws and reconstructs headroom and its Monte Carlo standard error under the preregistered numerical tolerance.

## Execution and evidence

Use one approved Locust allocation with eight CPUs, 16 GiB, a 45-minute scheduler limit, a 2,400-second worker limit, at most 12 GiB of aggregate worker RSS, 128 MiB of expanded evidence and a 64 MiB returned ZIP. The input requires 192 MiB below the Locust HOME soft quota, a successful write probe and 4 GiB of private compute scratch. Admit the fixed cohort with an output-size proof and fabricated-input timing check before accessing replay outcomes. Bind the protocol, source, transport, input hash and resource profile in independent review. Preserve the actual scheduler, transport and endpoint receipts.

Independently reconstruct the six-observation diagnostics, observation legality, hashes, policy histories and complete outcomes from the exact run evidence and verified private snapshot. Return only approved derived evidence and replay commitments. A numbered report includes the full comparison, scope and adverse or inconclusive results, and the P5 publication is verified after the sole allocation.
