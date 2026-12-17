# Experiment 138 independent post-run review

## Baseline qualification on Locust

The two composition policies cleared the registered early gate. Over assays 13–20, mean regret was 146.5600 meV/atom for global recipe EI and 134.5747 for the matched neutral transfer. At assay 40 the corresponding means were 44.1059 and 37.1682. Assay 40 serves as the registered companion outcome. It was outside the practical launch gate. [Registration](registration.json) · [Audited headroom receipt](headroom_gate.json)

I independently verified the frozen nominal geometry, all 48 inherited starting tapes, the published signed formation energies by exact source ID, and all 1,344 adaptive choices in the 48 qualification trajectories returned by Locust job `192977`. The separate audit used a dense-solve Gaussian process and an independent local ridge implementation. It reproduced the receipts and regret without decoding archived bond values. [Independent baseline audit](independent_headroom_audit.json) · [Audit code](independent_audit.py) · [Locust headroom log](headroom-192977.log)

## Reserved campaign

After matching the early baseline receipt, the independent audit verified the source M1–A roles and exact published bond values for all 1,298 rows. It reconstructed all 2,688 adaptive selections across 96 paths, all 672 same-history structural and swap comparisons, and six adjusted paired regret intervals. [Independent campaign audit](independent_campaign_audit.json) · [Locust campaign log](campaign-192978.log)

| Reserved policy | Mean regret, assays 13–20 (meV/atom) | Regret at assay 40 (meV/atom) |
| --- | ---: | ---: |
| Global recipe EI | 90.4758 | 17.3730 |
| Matched neutral transfer | 68.2547 | 15.1607 |
| Intact acquired-bond-reliability transfer | 71.9661 | 14.4200 |
| Matched swapped-reliability transfer | 67.1628 | 13.6793 |

The intact intervention did not establish the registered 20 meV/atom early gain. Its paired early gains were +18.5097 meV/atom against global recipe EI, with simultaneous interval [−0.4246, +60.0821], −3.7114 against matched neutral transfer, with interval [−13.9740, 0], and −4.8033 against the swapped control, with interval [−18.3414, 0]. It tied the neutral arm and the swapped arm in 22 of 24 early comparisons and lost twice to each. Companion noninferiority at assay 40 passed. The register retains that assay for paired outcomes and companion harm because the unchanged recipe baseline left 17.3730 meV/atom on the same reserved panel. [Regret and pairing summary](summary.json)

## Reach, structural perturbation and interpretation

Every recipe in the nominal EI top eight was eligible for the directional correction at every evaluated step. The intact policy selected 607 eligible recipes in families without a paid Al reference. Swaps met the registered adequacy rule in 22 of 24 starts and 428 of 672 decisions. The intact choice differed from matched neutral transfer in 60 decisions and from swapped transfer in 63. Forty-three of its 60 choices that differed from neutral transfer selected a family without a paid Al reference. In the early window the corresponding counts were 10 changes versus neutral, 13 versus swap, and six versus neutral that selected a family without a paid Al reference. This addresses the restricted acquisition reach and weak swap response seen in E137. [Experiment 137](https://github.com/jonmui28/P5/blob/main/experiments/0137-p5-max-a-direction.md) · [Independent campaign audit](independent_campaign_audit.json)

Each intact history continued to use its six initial complete donor contrasts. The average recorded reliability was 0.4902 for smaller-A donors and 0.8883 for larger-A donors. Conditioning on the fixed signed substitutions matters here. Their radius steps were unequal in absolute magnitude, and the proposed bond-change normalization divides by the magnitude of that signed step up to a floor. The policy consequently transferred more weight toward the larger-A contrasts. This association describes the implemented reliability rule on the fixed archive. It does not identify a causal effect of substitution direction. [Independent campaign audit](independent_campaign_audit.json)

The fair comparator for future directional campaigns is the chemistry-weighted neutral transfer. Its early mean regret was about 22.22 meV/atom lower than global EI on this reserved panel. That difference describes this MAX replay. The acquired-bond weighting failed to add a measurable practical gain after the reach problem was repaired. A different structure input or mechanism is better supported for the next test than tuning this radius-normalized donor penalty on the same data.
