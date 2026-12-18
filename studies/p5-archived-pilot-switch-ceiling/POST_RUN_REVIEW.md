# Experiment 168 independent result review

Locust job 193223 completed with exit 0:0. Its checksum matched Slurm accounting, the exact registration, and the reviewed source bundle. I independently reconciled all 42 source cases and ordered paid histories, solved the dual for all 252 relaxed bounds, and checked all 252 feasible binary selections and their companion-window harm constraints. The maximum absolute difference between the reported primal and separate dual bounds was 2.85 × 10⁻¹⁴ meV/atom. [Execution receipt](execution_receipt.json) · [Registration](registration.json) · [Independent audit](independent_audit.json)

| Hindsight comparator | Assays 13–20 reach 20 meV/atom | Assay 40 reaches 20 meV/atom |
| --- | ---: | ---: |
| Matched property-only policy | 7/42 | 13/42 |
| Matched property, ordinary EI, nominal and reassigned controls | 4/42 | 11/42 |
| The same four controls, with adequate reassignment on activated starts | 4/42 | 9/42 |

The remaining cases in each comparison had relaxed upper bounds below 20 meV/atom. Every all-control opportunity was in AFLOW, including the strongest terminal gain of 140.17 meV/atom for the E162 forest. The fresh E164 AFLOW start case reached a feasible 61.04 meV/atom with an upper bound of 67.43. Both are tests on the same archive. Each number uses the whole registered start denominator. Separate optimal activation choices apply at the early and terminal endpoints. [Detailed bounds](campaign.json) · [Experiment 162](https://github.com/jonmui28/P5/blob/main/experiments/0162-p5-structure-supervised-forest.md) · [Experiment 164](https://github.com/jonmui28/P5/blob/main/experiments/0164-p5-forest-fresh-start-transfer.md)

These comparisons quantify opportunity among existing continuations. The feasible binary selections rely on knowing future regret. The upper bounds do not cover other methods, switching midway through an existing history, or independent materials archives. E167 found no fully attributed gain from the tested policies. E168 shows that even an ideal post-pilot choice among these paths would lack a practical all-control gain in most tested cases. [Experiment 167](https://github.com/jonmui28/P5/blob/main/experiments/0167-p5-archived-structure-attribution.md) · [Independent dual verifier](independent_e168_bounds.py)
