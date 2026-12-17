# Experiment 145 parent-bank audit

Experiment 145 isolates the effect of the upper-censor likelihood using existing composition replays. The same paid reward, label set, availability mask and kernel settings feed the censored and equality-only versions within each comparison. Each admitted bank supplies the four original recipe, full-VEC, masked-VEC and measured-phase trajectories on its exact 24 reserved starts. The study tests two direct censoring contrasts and eight gain-versus-baseline contrasts at each of the two registered endpoints. The 20 comparisons per bank enter one interval-adjustment family across the admitted banks.

## Experiment 142 verified

The five staged files came from the Experiment 142 archive in immutable commit `6068e2eb195ce9339d8e8d194f44c1a49286e075`. The archive SHA-256 is `4e2432090c37581ddf41a17ab1508f15d7819e289c22acdd355f00d691daf340`. Locust job `192989` completed and its raw-result hash matches the archived campaign. The constructor verified 24 complete reserved trajectories for each required historical arm and preserved the exact model settings and ordered start-panel hash. [Experiment 142 publication](https://github.com/jonmui28/P5/blob/6068e2eb195ce9339d8e8d194f44c1a49286e075/experiments/0142-p5-phase-attribution.md) · [Published artifact archive](https://github.com/jonmui28/P5/blob/6068e2eb195ce9339d8e8d194f44c1a49286e075/artifacts/p5-experiment-0142-p5-phase-attribution.zip) · [Locust execution receipt](https://github.com/jonmui28/P5/blob/6068e2eb195ce9339d8e8d194f44c1a49286e075/studies/p5-phase-attribution/execution_receipt.json)

Experiment 142 inherits Experiment 141’s baseline assessment on the same 281 compositions. Both original composition-policy baselines passed the 20 meV/atom margin at the early and terminal endpoints. Early mean regrets were 147.7078 for recipe EI and 148.3170 for full VEC. Terminal mean regrets were 37.7027 and 85.7526 meV/atom, respectively. The inherited registration, raw baseline, and gate hashes are consistent with the published Experiment 142 settings and campaign. [Original Experiment 141 gate](https://github.com/jonmui28/P5/blob/64ed6d2c569f53a00a78a2fc1981a63677296b59/studies/p5-censored-phase-ei/headroom_gate.json) · [Staged parent receipt](e142_parent_receipt.json)

| Staged filename | SHA-256 |
| --- | --- |
| `e142_nominal.npz` | `3c05938e0b499bbb8a26ee15d8cdae934248cfe65399b2020044a0558f7eef0b` |
| `e142_evaluation.npz` | `45e08ee0272103b5dba44f03a475238d12685e474cec39d848d51b9c70eeee7f` |
| `e142_settings.json` | `5620da438df240cd5ec2b9dca8ca552bd0f2e1b376535f3b9757e9d60a9f1741` |
| `e142_campaign.json` | `4820900f11150eba5357a40e6490d7f0fd1cf0c1acdfad1ae045a0fcb1eb8e7c` |
| `e142_gate.json` | `7a3fd6a473db8ffae7ce2ed44f894ebd17edd8a53daf9905e2723cd2ea52c354` |

## Additional-bank eligibility

Experiment 143 stopped after the actual headroom screen. Its reserved campaign was never run and the bank is excluded. Experiment 144 can enter after its immutable publication contains an actual passing common baseline gate and the completed reserved campaign tied to that gate. A bank that qualifies only at the early endpoint can contribute there, with its terminal results retained as a descriptive companion. A passing gate and completed campaign are validated before the constructor writes any bank files. [Parent constructor and unsigned-draft validator](register.py)

Experiment 144 passed at the early endpoint and was admitted from immutable commit `9489170b736dff06579d619f173f04f626e52d2d`. The archive SHA-256 is `56a7a7decc4fab569ef656618fe11af37351e701c06f066c45d7cb501dabfa51`. Both Locust stages are certified by the published receipts, with baseline job 192995 and reserved job 192996. The archived raw and independently recomputed early nominal baseline means differ by less than `3 × 10⁻¹⁴` meV/atom due to floating-point aggregation. The constructor checks exact archive and result hashes, compares means within the already-audited absolute numerical tolerance of `10⁻¹²` meV/atom, and requires the identical side of the threshold for each mean. The eligibility decision is unchanged. [Experiment 144 publication](https://github.com/jonmui28/P5/blob/9489170b736dff06579d619f173f04f626e52d2d/experiments/0144-p5-alloy-phase-replication.md) · [Staged parent receipt](e144_parent_receipt.json)
