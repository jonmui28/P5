# P5 eight-slot XRD acquisition program

P5 has completed two of its ten follow-up experiments. This prospective
program covers the remaining eight slots. It studies how to learn an XRD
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

The first candidate unlocks the other seven. The factory uses its result
to prioritize each further reviewed comparison. The researcher reviews
at the eight-start cap or when the agents need a decision outside scope.
Use the original P4 generator and common archive, pinned by SHA-256.

## Run locally

The program manifest points to generated, machine-local bundles under
runs. To generate them in a fresh P5 checkout that has the archived P4
inputs and factory program support with candidate prerequisites, run the
following from P5.

~~~powershell
python experiments/p5_stage_structure_program.py --p4 ../P4 --review programs/p5-structure-eight-review.json
research-factory program status --project-dir . --program programs/p5-structure-eight-v1.json
~~~

In an interactive terminal, review the candidate catalog and confirm
with y once for the program.

~~~powershell
research-factory program approve --project-dir . --program programs/p5-structure-eight-v1.json
research-factory program run --project-dir . --program programs/p5-structure-eight-v1.json
~~~

The approved program tracks local artifacts and MLflow runs. Completed
results can then be reviewed for publication to the standalone P5
GitHub repository.
