# Experiment 67 shared staging amendment

The approved launch attempted to create its home staging directory. Locust
returned a disk quota error at the first command. The reviewed shell joins the
creation, upload and `sbatch` steps with `&&`, so this error prevented an
allocation. The original unresolved submission and quota receipts are retained.
The reconciliation checks that the run directory is absent and that neither
Slurm accounting nor the queue records a matching job since the attempt.

Place the same frozen code-only ZIP in one private directory on Locust's
`/shared_data0` NFS filesystem. The new staging path is derived from the original
freeze digest. A probe verifies the mount, usable capacity, ownership and mode
0700. The run keeps `umask 077`, uses node-private compute scratch and writes
the same bounded output archive with the existing reviewed code. The home
quota receipt remains recorded. All experiment outcomes and their publication
still use the same audit and GitHub workflow.

The one successful or uncertain allocation limit remains in force. The input
archive, scientific design, allocation resources, seed streams, sample sizes,
stop rules and analysis are unchanged. The accession can proceed only after
the independent reviewer binds this reconciliation and an immediate repeat of
the scheduler and shared-storage checks succeeds.
