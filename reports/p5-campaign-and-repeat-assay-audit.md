# P5 campaign evidence audit and repeat-assay qualification

This is an audit of completed P5 work through Experiment 128 and a source qualification for a proposed observation-reliability study. It uses recorded campaigns and public data descriptions. It does not consume a new optimization experiment.

## Campaign evidence

P5 has observed worthwhile paired gains in individual measured archive replays and replicated gains on independently generated synthetic libraries. The archive does not establish a repeatable practical measured gain from correctly paired XRD over a strong recipe policy on independent preparations. This conclusion separates the effect within a measured candidate bank from replication of that effect in another eligible preparation. Different goals, endpoints, units, and assigned methods are kept in their original study context.

The strongest older measured opportunities include the following. Gains are comparator regret minus intact XRD regret, so positive values favor XRD.

| Recorded comparison | Gain versus composition | Gain versus disrupted XRD | Scope |
| --- | ---: | ---: | --- |
| E83 Ba–Cu–S A at 20 | +0.07728 eV | +0.00849 eV | Both directions and original thresholds survived each start omission. Pool A mixed deposition temperatures and included all three Ba wafers used in E125–127. Disjoint pool B had too little baseline regret to test the direct margin. |
| E89 Co–Sn–Ta A pooled at 20 | +0.59450 eV | +0.16356 eV | Strong within the archived pool. E91 tested the same surface with other starts. The pooled direct gain fell to +0.18825 eV and the pairing gain reversed to −0.07658 eV. |
| E99 Zn–Sn–N C always-use raw XRD at 20 | +0.08825 eV | +0.04725 eV | The direct effect survived start omission and the pairing direction survived start and map omissions. This is one reused HTEM task. |
| E102 Zn–Sn–N D residual XRD at 20 | +0.06225 eV | +0.05137 eV | The direct gain dropped to +0.01086 eV with a single start omitted. E103 had zero registered effects across four disjoint tasks, three of which were limited by baseline headroom. |

[Experiment 83](../experiments/0083-p5-bacus-cross-process-search.md) · [Experiment 89](../experiments/0089-p5-cosnta-context-transfer.md) · [Experiment 91](../experiments/0091-p5-cosnta-measured-partial-pooling.md) · [Experiment 99](../experiments/0099-p5-measured-six-pair-xrd-use.md) · [Experiment 102](../experiments/0102-p5-composition-residual-xrd.md) · [Experiment 103](../experiments/0103-p5-residual-xrd-heldout-transfer.md)

The recent raw-path check covers E125–127, two measured archives, and all 960 matched-policy campaign paths in that subset. The contextual composition EI paths reproduce exactly across all three experiments, including the selected indices. Thus the three uses of XRD are different tests on the same physical banks and matched starts. The independent trajectory audit also matched those exact Ba–Cu–S control paths to E121 and E123, and those Cr–Mn–O control paths to E123. E109 and E112 reused identical recipe paths on all 48 historical starts. With lower regret better:

| Case | Recipe EI mean regret, 13–20 | Recipe EI mean regret, 40 | What the ceiling means |
| --- | ---: | ---: | --- |
| Cr–Mn–O at 700 °C | 0.19328 eV | 0.07221 eV | The 0.05 eV mean gain was possible, and none of these XRD methods established it. |
| Ba–Cu–S at 300 °C | 0.22676 eV | 0.04833 eV | Early improvement was testable. At 40, even reaching the archive optimum in all starts would fail the 0.05 eV mean margin. |

E126's Cr XRD tilt had 0.00838 eV mean terminal gain over contextual EI and higher regret than its matched recipe-only tilt. E127's Ba XRD Thompson policy had 0.02738 eV mean terminal gain over the matched Thompson baseline, with an adjusted interval spanning zero, while contextual EI gave lower absolute terminal regret. E127's acquired pairing changed 27–33% of EI choices on the same measured histories. Effect on selection is real in those replay rules. Reliable effect on regret remains unestablished. [Raw headroom check](p5-method-audit/recent-headroom.tsv) · [E126](../experiments/0126-p5-xrd-upper-tail-ei.md) · [E127](../experiments/0127-p5-soft-xrd-covariance.md)

Terminal saturation explains some inconclusive searches, while others have clear room to improve. E108 fixed-horizon GPSS had mean recipe-only regret of 0.28608 at 20, 0.01300 at 40, and 0.00102 at 60 in log10 S/cm. The registered practical margin was 0.10, and both intact XRD policies had higher mean regret at the viable 20-assay endpoint. The 40- and 60-assay endpoints serve as ceiling checks. E115 later measured a favorable early mean with whole-pattern XRD, but the 0.03582 log10 S/cm gain fell below its 0.10 margin and every arm reached the optimum by 40. [E108](../experiments/0108-p5-gpss-long-horizon-xrd-replay.md) · [E115](../experiments/0115-p5-gpss-400c-whole-pattern.md)

## Repeat-assay qualification

The proposed method would use already acquired diffraction to help estimate the observation noise of already observed targets. The scientific question is whether XRD improves prediction of within-specimen assay scatter beyond recipe, preparation and ordinary assay metadata. That estimand requires repeated property readings or repeated simulated acquisition realizations tied to the same material state and specimen record. Different relaxed configurations at the same nominal composition can quantify preparation or configuration variability. A full simulation needs a separate model to relate that variation to repeated assays of one specimen.

Full replay eligibility requires public previously calculated data, a fixed nominal composition domain and processing, enough selectable recipes for the registered budget, independent preparation or simulation groups for evaluation, and a reproducible same-specimen link from structural evidence to individual property replicates. Published experimental datasets supply historical and mechanism context under the standing data policy. Fit replicate scatter against condition and metadata and evaluate held-out groups before promoting any likelihood change to a campaign. During a future replay only counted acquisitions may enter a model. Keep the single-property target and comparator unchanged across observation models.

The Garel dataset supplies a useful historical mechanism reference. The audit verified that its release includes five nanoindents per named site. The earlier archive qualification verified 2,320 indents across 464 sites and 458 exact joins to author-reported XRD phase labels. It recovered no verified same-site join between native XRD and hardness with preselection nominal recipe inputs. Multiple indents can reflect spatial variability as well as instrument noise. This problem must be modeled explicitly in any future eligible data source. [Garel public release](https://zenodo.org/records/8025653) · [P5 source qualification](../studies/p5-garel-source-qualification/QUALIFICATION.md)

Two close public computational sources illustrate the data gap. The Deshmukh Fe–Ni–Co–Cr–Mn release archives three randomized atomic configurations for each of 8,007 retained compositions. The targets are computed for different configurations. An inspected example confirmed identical nominal species counts and different species arrangements. This supports a question about preparation variability. The published files do not establish repeated target readings of the same configuration or a production diffraction tape. The Sandia Materials Data Facility release couples 11,813 calculated atomic structures with diffraction and stress descriptors. Its records follow disorder and mechanical deformation within four individual elements, so they do not supply a composition campaign and same-state repeat assays. [Deshmukh data release](https://zenodo.org/records/21968506) · [Sandia data article](https://doi.org/10.1016/j.dib.2024.110689)

The Basset Ni/Ni–Fe electroplating release is a second historical experimental reference with much broader film coverage. The release describes 915 films, at least four separate preparations per bath-by-current condition, four XRD positions per film, and a nominal 8 × 8 indentation grid. Only two bath series include Fe at the same electrolyte concentration, and the additives differ. A same-film reliability calibration would require verifying that the diffraction and indentation arrays join by film ID. The release varies bath and current; it establishes no 40-choice nominal-composition domain with the rest of processing fixed. A companion release contains 9,600 labeled raw indentation curves, with derived hardness and modulus. The linkage to the XRD file set remains unverified here. The data are experimental measurements under the standing P5 data policy. [Indentation release](https://acdc.alcf.anl.gov/mdf/detail/2ebc185f-99bb-4e19-b5ca-be12974e2d2d-1.0/) · [Basset dataset](https://acdc.alcf.anl.gov/mdf/detail/accelerated_electroplating_characterization_v1.1/) · [Primary paper](https://doi.org/10.1007/s40192-023-00315-5)

## Disposition

The targeted search did not qualify a source for the reliability replay. The missing combination is independently repeated, joinable property readings of the same specimen or simulated state, a matching structural observation, and enough known nominal recipes under fixed processing. The result applies to the sources examined. A public calculated prior over likely structure, crossed with and without acquired-XRD updating, is a separate prospective branch that can be qualified on its own. This audit used existing trajectories and did not launch a new replay.

## Supporting records

- [Early evidence and audit method](p5-method-audit/early-evidence.md)
- [Experiments 70–108 and historical repeat-assay references](p5-method-audit/older-measured-review.md)
- [Experiments 109–128, including endpoint reconstruction and source lineage](p5-method-audit/e109-e128.md)
- [Computed repeat-assay source inspection and disposition](p5-method-audit/computed-source-check.md)
- [Verified headroom table](p5-method-audit/recent-headroom.tsv) and [reconstruction script](p5-method-audit/check_recent_headroom.py). The script accepts the directory containing the previously collected E125–127 directories and their sealed input bank.
