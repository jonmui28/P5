# P5 eight-slot XRD acquisition program

P5 has completed two of its ten follow-up experiments. This prospective
program sets a ceiling of eight new starts. Each experiment receives its
own approval after scientific review. It studies how to learn an XRD
surface with fewer simulated observations. The [accepted factory review](p5-structure-eight-review.json)
records the comparisons, margins and stopping rules.

| Candidate | Question |
| --- | --- |
| 1. Acquisition policies | Does integrated posterior variance reduction (ALC) outperform maximin and random selection across the XRD learning curve? |
| 2. Integration | Does ALC improve forecasts compared with selecting the largest marginal variance? |
| 3. Starting geometry | Does the ranking change between clustered and spread-out starting compositions? |
| 4. Surface sharpness | Does a sharper phase mixture change the acquisition advantage? |
| 5. Noise | How does deterministic measurement noise affect policy rankings? |
| 6. Kernel updates | Does training-only retuning change policy rankings compared with a frozen start fit? |
| 7. Gradient weighting | Does emphasizing predicted steep spectral regions improve whole-surface forecasting? |
| 8. Candidate availability | Does the acquisition advantage survive a restricted pool? |

Each comparison uses 24 independently seeded softened Synthetic D maps,
three matched starts per map and 35 held-out compositions. The primary
metric integrates held-out XRD error across 4, 8, 12, 16 and 24 observations.
A separate paired endpoint measures earlier attainment of a fixed error
threshold. Both forecasts and trajectories are committed before scoring.
The program uses simulations and carries forward the earlier decisions
on peak shifting and PIMA. The unstarted standalone Experiment 03 charter
is outside this program and the two routes share the same overall cap.

The first candidate is Experiment 03. Its verified results unlock the other
options for evidence-based planning. Before each run, the analyst reviews the
available evidence, the proposer selects a comparison, the designer writes the
plan, and the reviewer checks it. A request for revisions returns to the
proposer and designer, with up to three total planning passes. The factory
pauses for researcher feedback if review remains unresolved.

A passing review opens a separate Codex confirmation for that experiment.
The approval binds the chosen worker and proposal. The factory runs one
comparison, analyzes it, and proposes a new comparison before asking again.
Work stops at the overall ten-experiment budget or an evidence-based stop
decision. Use the original P4 generator and common archive, pinned by SHA-256.

## Work from Codex

With the local P5 MCP server enabled, ask Codex to plan and run the next
P5 experiment. Review the proposed comparison and confirm its Codex form.
At a planning checkpoint, give feedback in Codex for another planning cycle.

The manifest points to generated local replay bundles. In a fresh checkout,
an operator can stage these using the archived P4 fixture and the factory
with experiment-level approval support.

~~~text
python experiments/p5_stage_structure_program.py --p4 ../P4 --review programs/p5-structure-eight-review.json
~~~

Each approved experiment records local artifacts and MLflow runs. Completed
results can then be reviewed for publication to the standalone P5
GitHub repository.
