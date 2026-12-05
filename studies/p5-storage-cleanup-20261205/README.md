# Verified cleanup of duplicate Locust outputs

On2026-12-05 the researcher asked to remove backed-up files to create space. This cleanup removed only exact unpacked duplicates from completed jobs, preserving a verified remote ZIP and verified local ZIP for every file.

- Removed5443 regular files from six completed P5 runs, occupying253.711MiB, plus empty child directories.
- Current measured HOME quota headroom:420.699MiB; previously measured160.105MiB. The unchanged384MiB guard now passes.
- All six retained remote result.zip files match the local result.zip SHA256 values. Local ZIP CRC and every candidate content hash were verified before remote deletion. All remote unpacked-file hashes were checked before any deletion and rechecked at apply. Retained remote archives were hashed again afterward.
- Every selected Slurm job was COMPLETED0:0 and no user jobs were active. No scientific experiment was started.
- Source code, environments, input staging outside these exact output members, logs, frozen protocols, local extracted results and local delivery bundles were preserved.

## GitHub backup finding

The checked P5 main tree, SHAfe8df0b5f2432c85a5c4bc8167bdcc7020e2464c, contains earlier code and reports rather than these latest raw result archives. Recent factory tmp/output artifacts are locally untracked. This cleanup did not rely on an assumed GitHub copy and did not publish new data. The actual retained backups are the exact local and remote result.zip files listed in cleanup_receipt.json.

## Restore on demand

Each deleted file's original relative path, bytes and SHA256 are listed in local_backup_verification.json. Each study's retained remote archive and original output root are in cleanup_receipt.json. Restore only needed members named output/... from that archive into the study's stage/ directory, checking their saved SHA256; alternatively extract into approved compute-node scratch and bind the staged paths before a new job. No field generation, fit or scientific rerun is needed to recover these files.

Old remote paths under stage/output are now deliberately empty. Future jobs that use the realistic-synthetic dataset or diagnostic artifacts must stage the needed archived members before their input-pin preflight. Do not edit old frozen manifests to hide the change or rerun completed scientific experiments to recreate outputs.

## Evidence

local_backup_verification.json: full per-file path/size/hash inventory and local archive verification.
remote_verification.json: read-only exact remote candidate and retained-archive verification.
cleanup_receipt.json: applied cleanup, completed-job receipts and retained archive hashes.
post_cleanup_verification.json: empty unpacked outputs and all retained archives present.
quota_after.json: fresh per-user hard-quota evidence.
summary.json: compact final outcome.
remote_cleanup.py: one-use verified cleanup implementation; apply_attempt.json prevents automatic replay.

The same applied receipt is retained remotely at /home/jonmui28/research-factory-workers/p5-cleanup-20261205.json. No archive was deleted or relocated.
