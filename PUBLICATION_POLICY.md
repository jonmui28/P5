# Publication after every P5 experiment

The researcher requested automatic GitHub updates after every experiment on
7 December 2026. This policy applies to completed, failed and stopped outcomes;
it grants no additional scientific starts and does not reopen Experiments 1–66.

The shared factory publisher commits the numbered report, report indexes and
latest-publication pointer, pushes to `jonmui28/P5` branch `main`, and verifies
that the remote ref equals the publication commit. `experiment-tracking.toml`
declares the destination and the exact standing overview/metadata file list.
The original `research-factory.toml` and historical frozen inputs are preserved.

For custom Locust studies, complete collection, independent scientific and
delivery audits, result analysis and final reporting before closing the study.
Update the README, current evidence/direction, agent guidance, history and
current-state summary to agree with the audited results. Keep original frozen
protocols and failed gates intact. Refresh artifact size/SHA256 manifests.

Use the existing experiment number and stable report key. A custom coordinator
must finish with the shared publication command, listing its exact additional
reviewed output files (repeat `--include` for every new figure, readable source
snapshot, final report, manifest or archive component):

```powershell
research-factory experiment sync --project-dir path/to/P5 --key study:your-study --include studies/your-study/FINDINGS.md --include studies/your-study/results.png
```

The standing configured overview list is included automatically. Additional
files require explicit declarations; directory scans, report links and artifact
manifest entries do not themselves authorize uploading files. Local Markdown
dependencies that are new or changed must be included, so a published report
cannot silently reference missing or stale figures. Add any newly dated current
state summary to the explicit list. Preserve full evidence in appropriately
sized, independently checked archive components. Binary publication objects
must retain their bytes; Git filters cannot substitute pointers unnoticed.

A local publication receipt under `runs/_publication/` records the exact file
list, checksums, commit, destination branch and verified remote commit. Until
verification passes, publication is pending and new factory measurements are
blocked. An issue-stage failure uses `experiment publish`; a file-stage failure
uses `experiment sync --key <existing-key>`. Retry publication without repeating
science, consuming another start, changing the experiment number or overriding
review/budget gates. Notify the researcher if publication stops the workflow.

Normal publication does not stage unrelated work, push unrelated unpublished
commits, guess a destination branch, merge divergent history or force-push.
An explicit `experiment report --local-only` is for draft preparation; it does
not satisfy the final publication requirement.

## Keep the planning history current

Refresh the factory history packet after writing a numbered report and before custom study synchronization. Refresh it again before automated planning if any numbered or historical report changed. The packet includes all numbered reports with status and a source excerpt, alongside the project history. The factory passes both the standing objective and this evidence to its project roles. [Full-history review instructions](agent_instructions.md#check-the-full-experiment-record-before-proposing-a-test)

```powershell
python scripts/refresh_research_evidence.py
python scripts/refresh_research_evidence.py --check
```
