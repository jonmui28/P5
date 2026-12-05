# P5 Locust program history

## Current evaluation policy — researcher correction 2026-12-05

Follow [p5-evaluation-policy.md](p5-evaluation-policy.md) for future designs.
Stop using a single additional measurement or frozen-posterior one-step gain
as an optimization-performance metric or advancement gate. Primary evaluation
is complete closed-loop optimization with terminal confirmed best-observed
regret at matched synthesis/property experiment counts, accompanied by
experiment-count trajectories. Characterization is comparatively cheap;
economic break-even, characterization-price sweeps and scan spending allocation
are no longer research objectives. One-step acquisition theory does not substitute for that
evaluation. Preserve historical diagnostic records and failed gates unchanged.
The policy correction itself provides no new experiment budget or restart authorization.

## Verified duplicate-output cleanup 2026-12-05

The researcher authorized deleting backed-up duplicates to free Locust HOME
space. After exact local ZIP CRC/content checks, matching remote ZIP SHA256
checks, matching unpacked-file hashes and terminal Slurm receipts, 5443
unpacked `stage/output/` files were removed from six completed studies:
experiment-count, information-location, realistic-synthetic, repeated-KG,
representation-diagnostic and structure-conditions. Only explicitly listed,
verified regular files and subsequently empty child directories were removed.
No jobs were active. Every remote `result.zip` and local result/data/report
copy remains. Source code, environments and historical frozen records remain.

The removed files occupied253.711MiB; current verified HOME quota headroom is
420.699MiB (previously160.105MiB), passing the unmodified384MiB guard. Exact
receipts, hashes and quota evidence are in
`tmp/p5-storage-cleanup-20261205`. The remote receipt is
`/home/jonmui28/research-factory-workers/p5-cleanup-20261205.json`.

The six remote unpacked output directories are now archival, not populated
data locations. If future work needs an old pinned source path, restore the
specific archived member from its retained verified `result.zip` or stage it
in approved compute scratch before use. Missing unpacked files are deliberate
cleanup, not lost results or grounds for scientific reruns. Existing manifests,
grants, outcomes and source hashes are not reset by cleanup. No scientific job
was started. GitHub P5 main was inspected and contains earlier code/reports,
not these latest raw archives; retention relied on verified local and retained
remote archives, not an assumed GitHub raw-data backup.

## Bounded policy-planning comparison stopped at preflight 2026-12-05

The researcher accepted the proposed final policy comparison: EI and
full-remaining-horizon EI-base rollout, each with and without Near structure,
on the unchanged information-location generator. The new study is
`tmp/p5-policy-planning`; its `AUTHORIZATION.md` defines one scientific Locust
block after independent review (maximum three passes), not another ten-start
grant or a historical-program restart. New seed namespaces preserve the same
702 candidates, Gaussian law, A+1/B0 means, mirrored initialization and twenty
total synthesis/property experiments. Structural observations follow selection.

Predeclare delta=0.05 native GP-property regret units and require worthwhile
gains of structured rollout over both composition rollout and structured EI.
Resolve 64 then 32 independent libraries using fabricated complete-cohort
accuracy/resource evidence only. Stop before scientific submission if credible
planning through experiment twenty cannot fit one CPU, 2048MiB, 45Slurm minutes
and 2400worker seconds. No shorter-horizon, easier-generator or low-fidelity
replacement is authorized. A submitted or uncertain start consumes the block;
no automatic enlargement or repeat follows an unresolved outcome.

Review a separate 128MiB HOME storage profile: raw outputs in private
compute-node scratch with at least1GiB free, returned ZIP at most64MiB, plus
16MiB code,8MiB logs and40MiB reserve. Preserve historical artifacts and guards.
No economics, isolated-step performance metric, physical assays or publication.

The fixed numerical precision screen stopped at its first fabricated state:
composition after six observations, with fourteen hypothetical experiments
remaining. The 24-action/64-fantasy planner selected candidate374; independent
512-fantasy full-domain nomination selected105. Separate4096-fantasy validation
gave mean reference-minus-production terminal return0.0071996654 and
antithetic-pair SE0.0087136865. The simultaneous one-sided upper bound0.0280772172
exceeded the prospectively fixed0.01 tolerance. The point estimate was below
the tolerance; failure means insufficient certified precision, not demonstrated
policy harm. The other five states remain unrun.

The independent audit verified all5125120 saved hypothetical experiment-path
entries/terminal returns, candidate scores/argmaxes, source/plan pins and the
uncertainty calculation. It independently reconstructed208 EI choices with
full-block conditioning; it did not claim millions of independent GP solves.
All46 correctness/guard tests and21 additional evidence checks passed.
The precision screen itself failed. Runtime340.65seconds,peak319225856bytes.

No scientific fields, full-cohort resource rehearsal, scientific worker or
Locust job followed; formal scientific review passes remain0. The procedure
closed at its registered stop without changing settings or restarting. This
adds no optimizer-efficacy result or information-theoretic ceiling and leaves
previous scientific conclusions unchanged. See the study's `FINDINGS.md`,
`PREFLIGHT_REVIEW.md`, `DESIGN_INTERPRETATION.md` and `accuracy_audit.json`.
Verified evidence bundle: `output/p5-policy-planning-preflight-v1.zip`,
6002497bytes,49files,SHA256
`736e630d9643d6673a2772b2962d6b9fd676731cffe225aba6c088c6c8bae87b`.
No automatic tolerance relaxation, larger integration run, retry or follow-on.

## Information-location study completed 2026-12-05

The researcher requested the majority-recommended information-location test.
One new bounded Locust block in `tmp/p5-information-location` compared
composition EI and joint EI with characterization informative in the
prior-promising region, the other region, or neither. The two symmetric
independent candidate regions share the same local covariance models; known
prior means A+1/B0 are fixed before drawing fields. Every arm sees the same
realized property landscape, with characterization revealed after selecting
each synthesis/property experiment. Primary: terminal confirmed simple regret
at twenty experiments including six mirrored initial observations.

The two primary contrasts are promising-region information versus composition
and versus other-region information. Both are required to support the claimed
location-specific mean optimization gain. Equal structural marginal laws and
initial global information do not imply equal information after paths diverge.
All cases with an optimum outside the prior-promising region remain included.
The null channel is an implementation control, not another efficacy endpoint.

Follow its `AUTHORIZATION.md`, reviewed design and guarded build state. The
702-candidate cohort and independent-library/start counts are resolved only
from fabricated complete-cohort resource evidence, with a new source-free
storage profile requiring measured output plus returned-archive bounds. Old
data and quota defaults are preserved. One CPU/2048MiB/45minutes/2400worker
seconds, three review passes and one scientific submission maximum; no
automatic replacement, historical reset, economic study or physical assays.

Locust job 182768 completed successfully: 702 candidates, 64 independent
generated libraries, one fixed mirrored initialization and 256 complete
twenty-experiment episodes. Formal independent review passed on iteration one.
All 39 tests, 1049 source/artifact/resource/scheduler checks and the frozen
independent source/trajectory/statistical audit passed. The audit reconstructed
3584 adaptive decisions, 5120 property receipts and 3840 structural receipts.

Mean terminal regret was 0.400133 for composition EI, 0.316901 for Near and
0.353921 for Far. Both registered approximate simultaneous 95% intervals
include zero: Near minus composition -0.083232 [-0.251728,+0.065145];
Near minus Far -0.037020 [-0.228244,+0.156236]. The favorable mean trend does
not establish a location-specific optimization advantage or a sufficient
dataset condition. Initial global variance reduction matched at 3.617% for
Near and Far; later adaptive information collection was not held equal.
Null reproduced composition's full trajectories exactly. All ten libraries
with their actual optimum in B were retained (54 optima were in A).

This known-prior, noiseless scalar mechanism study does not establish transfer
to measured spectra. The single authorized block is consumed; no active job
or automatic follow-up remains. See `FINDINGS.md`, `POST_RUN_REVIEW.md`,
`DESIGN_INTERPRETATION.md` and `trajectory_audit.json` in the study folder.
The verified deliverable is `output/p5-information-location-v1.zip`:
32116864 bytes, 1110 files, SHA256
`afac928b6b117f9df8809864ce7fd78c0af01ff110d0268094f0c446f9cd32c4`.
All 25 reviewed-file bindings and ZIP CRC checks passed.

## Controlled structural-information conditions study completed 2026-12-05

The researcher requested the majority-recommended controlled study to identify
conditions under which structure is useful. The bounded block in
`tmp/p5-structure-conditions` completed as Locust job 182736 (0:0, 20 seconds):
351 candidates, 32 independent generated GP libraries, two fixed starts and
768 complete twenty-experiment episodes. Independent formal review passed on
iteration one. All 33 tests, 2617 artifact/source/resource/Slurm checks and the
frozen independent audit of 15360 property receipts, 7680 structural receipts
and 10752 adaptive decisions passed. Previous grants and outcomes are preserved.

Keep the property field fixed across structural-coupling conditions within
each covariance regime. Compare EI policies sharing the same correct property
prior. Include a genuine information-null and a correlated-but-redundant
co-located proportional-kernel control. Characterization becomes available
only after choosing the synthesis/property experiment. Primary evaluation is
terminal confirmed finite-pool regret after twenty experiments including six
initial observations, with complete count curves. This is a scalar mechanism
benchmark, not calibrated experimental spectra or universal real-data conditions.

The redundant controls reproduce exact full EI trajectories, despite possible
same-point correlation of 1/sqrt(2). Distinct component scales add conditional
predictive information: initial mean variance reductions average 2.323% and
14.768% at rho 0.5 and 1. Neither registered count-20 optimization contrast
establishes benefit: joint-minus-composition regret is +0.015247
[-0.058228,+0.092127] and -0.010869 [-0.103643,+0.070587], respectively, with
approximate simultaneous 95% whole-library bootstrap intervals. Correlation
is insufficient; additional predictive information alone does not establish
finite-budget EI improvement. No universal real-dataset condition is inferred.

All scientific field generation and episodes ran on Locust; local checks and
resource rehearsals used separate fabricated namespaces. The single start is
consumed and no job remains active. No economics, isolated-step performance
gate, automatic retry/replacement, historical reset, physical assay or
publication follows. See `FINDINGS.md`, `POST_RUN_REVIEW.md` and
`trajectory_audit.json` in the new study folder for full conditions and limits.

## Count-matched comparison completed 2026-12-05

The researcher requested "Continue experiments please" under that corrected
priority. The new bounded comparison in `tmp/p5-experiment-count` completed as
Locust job 182649: 70 complete episodes on a 177-candidate target-free pool,
two starts, seven datasets and five arms. Each policy uses exactly 20
synthesis/property experiments including six initial experiments, revealing
characterization only after committing the selected experiment. The KG policy
has thirteen repeated paired-KG choices and one terminal EI boundary within
the same twenty experiments. No economic sweep or standalone scan is used.

Independent review passed on formal iteration one. Thirty fabricated tests,
the complete resource rehearsal, all 299 final source/artifact/resource/Slurm
checks and the independent 70-trajectory/1400-observation audit passed.
Intact paired EI and KG attain all twelve synthetic pool optima, versus ten
for composition EI; shuffled paired EI also attains all twelve, preventing
specific attribution to intact spectral association. Measured mean regret is
0.021 mT for composition and 0.042 mT for every structured arm. KG and intact
paired EI have identical terminal outcomes in all fourteen cases; this is not
policy equivalence. Most endpoints remain ceiling-limited. See its `FINDINGS.md`
and `POST_RUN_REVIEW.md` for qualifications and complete curves.

The single new scientific start is consumed, with no active study job. This
does not reopen an old grant or authorize automatic follow-on/replacement jobs.

## Completed scope: spectral-model and measurement-policy replication, Experiments 46–55

The ten-start grant is complete and exhausted: nine studies completed with
factory analyses, and E48 remains a preserved consumed quota failure. There
are zero starts remaining, no active program jobs and no controller locks.
All nine completed observation audits, scientific/source pins, Slurm outcomes
and authorized resource limits passed the terminal checks. No Experiment 56
or automatic replacement is authorized by this grant.

Final findings: `P5/reports/p5-spectral-replication-ten-v1-findings.md`.
Terminal certificate: `P5/reports/p5-spectral-replication-ten-v1-closeout.json`.
Paired EI replicated synthetic benefit but did not improve mean outcomes on
the three reused measured pools. The tested one-action KG controller did not
establish the registered meaningful increment. E55 favored EI over greedy
posterior-mean selection in both model families; pairing remained slightly
worse at either criterion. Preserve the dependent-archive and controller-scope
limits below. The following text records the completed authorization.

On 2026-12-03 the researcher authorized a NEW budget of ten experiments:
"tell the agents to do this please, with a budget of 10 experiments".
The aggregate ledger is `P5/programs/p5-spectral-replication-ten-v1-authorization.json`;
the plan is `P5/programs/p5-spectral-replication-ten-v1-plan.md` and the factory
authoring/controller folder is `tmp/p5-spectral-replication`. All prior grants
remain exhausted. Do not restart their manifests.

Priorities: independently replicate cheap-XRD nonlinear paired EI versus
composition EI, assess null-spectrum harm, and measure meaningful KG value
against paired EI. Later designs follow the immediately preceding analysis;
the laboratory cost ratio remains uncalibrated. E46 uses 128 fresh libraries,
three arms, price 0.01, six initial pairs and total budget 10.5.

Use `stage.py` and `plan_and_run.py` from the new folder. Standing approval
applies across the sequential designer/reviewer(max3passes)/Locust/analyst loop.
Stop at ten starts, three failed review passes, scientific futility or execution
failure; failed scientific calls consume a slot without automatic replacement.
One CPU, 2048MB, 45-minute Slurm ceiling and 2400-second worker timeout.
No physical measurements or publication. Monitor through completion or stop in
this chat. The connector is unavailable; use the working explicit CLI manifests.

Synthetic replications use independent library seeds and their registered
interval families. Measured-domain replays instead use dependent starting cases
on a reused archive: keep native units, explicit source-row identities and
descriptive statistics, with no transferred synthetic adoption margins or
independent-library intervals. FeCoNi coercivity and Kerr share one material
pool even though their objective files differ.

E48 remains a consumed failed start caused by HOME quota exhaustion. Its whole
working directory is preserved. After verified reversible scratch cleanup and
an explicit infrastructure clearance, E49 received a separate design/review and
reused the entire E48 cohort without redrawing or pooling partial trajectories.
This documented manual clearance does not authorize automatic retries. Read the
aggregate ledger and current findings before selecting any next experiment.

## Completed scope: nonlinear auxiliary-information follow-up, Experiments 36–45

All ten authorized starts completed and received factory analyses on 2026-12-03.
The aggregate ledger is `complete`, with zero starts remaining. All ten Slurm
jobs completed with exit code 0:0; no program jobs or controller locks remain.
The sequence evaluated 12,256 simulated paths across 296 fresh library
registrations. Fifty implementation checks passed and all artifact pins verified.

Concise findings: `P5/reports/p5-nonlinear-kg-ten-v1-findings.md`.
Full audit: `P5/reports/p5-nonlinear-kg-ten-v1.md` and `.json`.
Verification: `P5/reports/p5-nonlinear-kg-ten-v1-verification.json`.
E45 found native benefit over composition EI at XRD cost 0.01, but no established
advantage over paired EI and insufficient null-harm assurance. XRD cost 0.25
did not establish native benefit and showed null harm. The full repeated-KG
rollout remains stopped. No Experiment 46 or historical restart is authorized
by this exhausted grant. The following procedures document the completed scope.

On 2026-12-03 the researcher authorized a NEW maximum of ten experiments:
"with a budget of 10 experiments, have the factory do this". This refers to
diagnosing nonlinear XRD information, building a joint model that integrates
missing spectra, auditing actual assay updates, and then a gated matched-cost
optional-assay BO comparison. The aggregate grant is
`P5/programs/p5-nonlinear-kg-ten-v1-authorization.json`; do not reuse prior grants.
The direction and limits are in `tmp/p5-nonlinear-kg/PROGRAM.md`, also copied to
`P5/programs/p5-nonlinear-kg-ten-v1-plan.md`. The running report is
`P5/reports/p5-nonlinear-kg-ten-v1.md` (and `.json`).

Use `tmp/p5-nonlinear-kg/stage.py` to stage only the next evidence-based design;
`plan_and_run.py` invokes the factory designer/reviewer (maximum three passes)
and applies the existing standing grant through `sequence.py`. Each numerical
start must complete and receive a factory analysis before the next design.
One CPU, 2048MB, 45-minute Slurm ceiling and 2400-second worker timeout apply.
Stop at ten starts, three unsuccessful review passes, or execution failure;
failed scientific calls consume a start and have no automatic replacement.
No further researcher confirmation is required inside this scope. No physical
measurements or external publication. The MCP connection remains closed; use
the explicit CLI manifests rather than the historical connector entry point.

E36 found a strong native nonlinear oracle-spectrum signal. E37–E42 audited
model updates, decision value, numerical integration and model approximation.
E43–E45 tested charged conditional function-network policies, including a
matched-library price comparison in the final slot. These used one optimized
information action followed by confirmation and remaining-budget EI, rather
than a full repeated-KG campaign. Consult the completed report and ledger.
Never edit pinned experiment bundles or treat oracle access as a feasible policy.

## Completed scope: Ten sequential cost-aware KG experiments

All ten starts, Experiments26–35, completed with results analyses. The aggregate
ledger is `complete`, with zero remaining starts. No numerical controller or
Locust job from this sequence remains active. The program stopped at its cap.
Findings and the full audit are in P5/reports/p5-cost-kg-ten-v1-findings.md and
p5-cost-kg-ten-v1.md. Thirty-nine unit checks passed;10 Slurm jobs completed0:0;
14,784 BO trajectories and1,536 one-action audit branches were evaluated. All
scientific source/result pins and archived dispatch runners verified. The
coordinator's evidence-context wrapper changed between33 and34; both versions
are recorded, with scientific worker bundles preserved.

No new numerical start is authorized by this exhausted grant. The procedures
below describe the completed scope; preserve the artifacts and do not restart
historical or superseded manifests.

The researcher explicitly approved "10 sequential experiments" on 2026-12-03.
This authorizes at most ten new starts, Experiments 26–35. The persistent grant
and execution ledger is
`C:\Users\jonmu\Documents\Agentic-Research-Workspace\P5\programs\p5-cost-kg-ten-v1-authorization.json`.
Use `tmp/p5-cost-aware-kg/sequence.py` to apply that standing grant to each next
reviewed one-slot experiment. Analyze the preceding result before staging the
next design, allow at most three designer/reviewer passes, and stop at budget
exhaustion, review failure or execution failure/blocker. Do not request a new
researcher confirmation for each experiment within this grant. Do not launch
parallel scientific experiments or automatically replace failed calls.

Experiment 26 uses the previously reviewed pilot manifest described below. The
factory MCP connection is closed; its CLI is the active execution interface.
The old MCP entry-point manifest remains historical and must not be run.

## First experiment: Cost-aware KG readiness pilot

The researcher selected cost-aware knowledge gradient for investigation. The
previous ten-start authorization was exhausted by Experiments 16–25. The new
ten-start KG grant above supersedes the pilot's earlier planning-only status.
The first one-slot manifest is
`C:\Users\jonmu\Documents\Agentic-Research-Workspace\P5\programs\p5-cost-kg-pilot-v1.json`,
with per-experiment approval and at most three designer/reviewer passes. The
sequence coordinator applies the standing grant after a passing scientific
review. The proposal passed on its first design/review pass; Experiment 26 was
submitted as Locust Slurm job 180957.

The prototype and eleven passing analytical/unit fixtures are in
`tmp/p5-cost-aware-kg`. The proposed Experiment 26 is a known-joint-Gaussian
diagnostic with property, XRD and paired actions, four policies and three XRD
prices. Its 1,152 simulated trajectories form one proposed replay block; the
resource ceiling is one 45-minute Slurm job with 2048MB and a 2400-second worker
timeout. It includes charged initialization, a terminal property reserve and an
explicit EI reserve-reallocation branch for already measured recommendations.
Confirmed best-observed regret is primary; recommendation regret, mode-specific
cost allocation and numerical fallbacks are also reported. This conditional
fixed-model pilot is not PIMA and does not establish efficacy on the original
nonlinear materials benchmark. See the staged bundle's protocol for the complete
design. The approved sequence ledger governs the ten-start aggregate budget.

The MCP entry point still references the completed BO program. Use the explicit
KG manifest for its pending proposal; do not infer KG authorization from the
older standing approval.

## Completed program: Direct BO, Experiments 16–25

The researcher approved ten additional experiments to test actual property BO
outcomes. The active manifest is
`C:\Users\jonmu\Documents\Agentic-Research-Workspace\P5\programs\p5-bo-regret-ten-v1.json`.
It has ten slots, fifteen previous experiments, a total cap of twenty-five,
standing program approval and three designer/reviewer passes per experiment.
Its primary endpoint is terminal best-observed property simple regret at matched
total cost. The new rule is fixed alternating PCA-EI/ALC; this program does not
implement paired KG or PIMA. Eleven arms include composition EI/UCB, maximin,
random, same-surrogate PCA-EI/UCB, pure spectral ALC/marginal, intact hybrid,
observed-only shuffled hybrid and retained-PC-variance-matched random hybrid.

Each registered block has sixteen independent fresh libraries and three matched
starts, with 528 trajectories. The ten blocks cover native efficacy, independent
native replication, clustered starts, weak structure, IID no-information spectra,
spectral noise, sharpness, a restricted pool, short budget and extra XRD cost.
The default is bundled paired-query cost1 and budget40, initial10. Short budget
is20. The extra-cost block charges property-only arms1 and spectral arms2 per
query, including initialization. Six library-paired primary contrasts and their
adoption gates are frozen in each bundle's protocol. Both native blocks must
pass for reproducible native benefit; stress outcomes are exploratory.

All previous programs remain preserved. The configured MCP entry-point manifest
now forwards to this program. Use the current manifest with the CLI for status
and execution. Monitor through completion or a stop, and reconcile job receipts
before retrying interrupted SSH submissions. No physical measurements or external
publication are authorized.

## Completed extension: Experiments 11–15

The researcher approved five more experiments after the first Locust program
completed. The current manifest is
`C:\Users\jonmu\Documents\Agentic-Research-Workspace\P5\programs\p5-followup-five-locust-v1.json`.
It has five slots, ten previous experiments, a total cap of fifteen, standing
program approval and at most three designer/reviewer passes. The five fresh-map
comparisons cover starting coverage, sharpness, noise, observed-data kernel
retuning and candidate restrictions. They compare marginal variance, maximin,
ALC and seeded random, evaluate every integer observation count 4..40, and
preserve committed acquisition histories and paired-map inference. The first
comparison must complete before the other four are eligible; their order is
selected using the updated evidence. No new physical measurements or external
publication is authorized. The existing MCP entry-point manifest forwards to
this extension. Use its manifest in the commands below for the active run.

The earlier Experiments 03–10 completed successfully and remain preserved under
`p5-structure-locust-v1`. The following section documents that earlier restart.

## Earlier restart: Experiments 03–10

The researcher authorized this workflow in the Codex chat on 2026-12-03:
designer -> plan reviewer -> numerical execution on Locust -> results analysis ->
next design. Restart at Experiment 03 and stop by Experiment 10. The maximum is
eight replay jobs; allow at most three designer/reviewer passes per experiment.
Standing approval applies within this scope. Physical measurements and external
publication are excluded.

The active manifest is:

`C:\Users\jonmu\Documents\Agentic-Research-Workspace\P5\programs\p5-structure-locust-v1.json`

The earlier local manifest is preserved at
`P5\programs\archive\p5-structure-eight-v1.json`. Its completed local Experiment 03
and run artifacts are preserved in place. The Locust restart reuses the registered
seeds as a reproduction, not independent fresh evidence. The configured MCP
entry-point manifest `programs/p5-structure-eight-v1.json` now contains an identical
copy of the active Locust manifest, so existing P5 chat tools target this restart.
Check that their returned `program_id` is `p5-structure-locust-v1`.

Use the installed environment's command:

```powershell
$p5Factory = 'C:\Users\jonmu\miniconda3\envs\agentic-research-factory\Scripts\research-factory.exe'
$p5Root = 'C:\Users\jonmu\Documents\Agentic-Research-Workspace\P5'
$p5Manifest = "$p5Root\programs\p5-structure-locust-v1.json"
$env:RESEARCH_FACTORY_ROLE_TIMEOUT_SECONDS = '900'
& $p5Factory program status --program $p5Manifest --project-dir $p5Root
& $p5Factory program run --program $p5Manifest --project-dir $p5Root
```

Run only one controller at a time. The controller lock prevents duplicate
coordinators. Role progress and Slurm IDs are emitted to the terminal. The ledger,
proposal JSON/Markdown, and reviews live under
`P5\runs\_programs\p5-structure-locust-v1`. Each candidate has its SSH job receipt,
worker hostname and artifacts under its `runs\_campaigns` directory. Runtime
errors pause with their evidence preserved; investigate the existing job receipt
before submitting another job. Terminating the local controller does not cancel
an already submitted Slurm job: inspect the receipt and cancel that exact job
when the researcher requests a stop.

The designer/reviewer selects the next eligible comparison from the eight
implemented, registered replay candidates. A new algorithm or code change
requires staging a new version and reviewing its implementation before execution.
This loop does not synthesize arbitrary worker code.
