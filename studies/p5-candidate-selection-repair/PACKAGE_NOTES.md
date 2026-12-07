# Experiment 65: complete evidence delivery

Start with FINDINGS.md, VALIDATION_FINDINGS.md and POST_RUN_REVIEW.md.
Each numbered component is an independent standard ZIP. Extract ALL components
into the same empty directory to recover the complete study. The repeated
DELIVERY_MANIFEST.json is byte-identical in every part and maps every original
relative path to its component, byte count and SHA256. No concatenation utility
or specialized split-archive software is needed.

frozen_diagnostic/, frozen_validation/ and frozen_science/ contain the exact reviewed payloads when
the corresponding stage was prepared. diagnostic_result/, validation_result/ and science_result/
contain complete collected artifacts for stages that ran. Remote wrapper ZIP
bytes remain retained separately in the working repository; the components
preserve their extracted members and exact file hashes. No scientific field is
regenerated for delivery.

All collected Locust output members are included. The timing-profile alias
inventory preserves each original logical path and its exact canonical bytes;
episode histories resolve complete decisions from canonical commitment JSONL.
reporting_source/ preserves the pre-run reporting helper. Retained
hypothetical audit coverage is explicitly limited in the independent certificates.
Only saved algorithmic fantasy streams are replayed for audit, never new
scientific ground-truth draws or fits.

Each component is capped below95MiB for ordinary GitHub storage. Artifacts and
their receipt must be verified on GitHub after publication before calling them
remote backups. No automatic additional job or altered statistical gate follows.
