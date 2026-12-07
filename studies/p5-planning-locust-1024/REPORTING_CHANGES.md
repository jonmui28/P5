# Experiment 64: post-run reporting-only changes

The working `report_saved.py` was updated after job 184079 completed and its collected artifact/source/scheduler checks and frozen independent audit became available. Root authorized the reporting-only change to provide a numerical-gate figure and the saved candidate-coverage explanation. No numerical validation, fake cohort or scientific episode was rerun.

The exact pre-run reporting helper is preserved at `reporting_source/report_saved_before_numerical_plot.py`, SHA-256 **0415f8ef0f37a42a1566b5210038cf1915eb77a990b0962453bf38cfb5f87412**. The final working reporting helper has SHA-256 **6d960aa96a5c3b0cb21615ae9ed5d3c086bae7c636057163d7cf81a9af5b9e2f**. The helper is outside the seven scientific runtime files; those seven still match the approved resource proof. The pre-run DESIGN and SCIENTIFIC_SPEC bytes remain unchanged, with hashes **c9cb942a9532203b62c68a287e02529bed3b4591df67f3b62765c5f99ebc5691** and **89f53d56f0d9bd432b5390f5f635e3abfe9b97cf21924bcb3e03b0e90e48c32a** respectively. Their historical helper pin is not rewritten.

The reporting changes are limited to:

- Displaying saved first-certification/final-nonpass means and adjusted upper bounds for the five recorded contexts, plus the failed context's three registered validation prefixes, in `validation_results.png`.
- Reading saved production/reference candidate IDs and shortlist membership. Reference 416 is absent from the production shortlist; the report explicitly avoids attributing the failure solely to coverage, sampling or structural information.
- Including the actual failed-context details, passed target resource admission, recorded/unrecorded context counts and explicit no-science status in FINDINGS and public_summary.
- Labeling a numerical nonpass as a completed bounded stop, rather than leaving final stop prose described as an interim scientific result.

The helper uses saved JSON statistics and nominees only for this outcome. It performs no GP draw, model fit, new bootstrap, new confidence-bound calculation, optimizer action or best-of-shortlist counterfactual. The figure is numerical fidelity evidence, not optimization-performance curves or a replacement scientific endpoint. It was rendered only after the independent audit reported verified integrity and the registered numerical nonpass. Visual inspection found the labels, tolerance and saved values legible without clipping.

The original validation and scientific gates, storage limits, frozen sources, jobs and historical outcomes are unchanged. No full fake-cohort rehearsal or scientific comparison was launched, and no automatic follow-on is authorized by this reporting change.
