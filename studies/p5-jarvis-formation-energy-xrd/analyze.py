"""Independently check E118 paths and summarize the frozen contrasts."""

from argparse import ArgumentParser
from hashlib import file_digest
import json
from pathlib import Path

import numpy as np


STRATA = ("alkaline_transition", "lanthanide_transition")
ARMS = ("recipe", "structure", "structure_map1", "structure_map2")
CONTRASTS = ("direct_early", "direct_final", "pairing_early", "pairing_final")
DIAGNOSTICS = ("hidden_fingerprint_gain", "hidden_structure_contrast_mae_gain", "own_scan_contrast_mae_gain")


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_trajectory(arm, name, native, ids, start):
    sites = np.asarray(arm["sites"], dtype=int)
    if len(sites) != 40 or len(set(sites)) != 40 or sites.min() < 0 or sites.max() >= len(ids):
        raise ValueError(f"Invalid trajectory in {name}.")
    if not np.array_equal(sites[:12], start) or arm["site_ids"] != ids[sites].tolist():
        raise ValueError(f"Changed starting set or candidate labels in {name}.")
    if len(arm["selected_ei"]) != 28 or not np.isfinite(arm["selected_ei"]).all():
        raise ValueError(f"Expected 28 finite acquisition scores in {name}.")
    regret = np.minimum.accumulate(native[sites]) - native.min()
    np.testing.assert_allclose(arm["confirmed_regret"], regret, atol=1e-12, rtol=0)
    tapes = arm["model_peak_tapes"]
    if name == "recipe" and tapes:
        raise ValueError("The composition-only arm contains diffraction inputs.")
    if name != "recipe" and len(tapes) != 28:
        raise ValueError(f"Expected a diffraction tape for every adaptive step in {name}.")
    for observed, tape in enumerate(tapes, start=12):
        paid = sites[:observed].tolist()
        if sorted(tape) != sorted(paid):
            raise ValueError(f"Diffraction tape includes an unpaid readout in {name}.")
        if name == "structure" and tape != paid:
            raise ValueError("The correctly paired diffraction tape contains a displaced readout.")
        if name.startswith("structure_map") and any(a == b for a, b in zip(tape, paid, strict=True)):
            raise ValueError(f"A pairing control contains an undisplaced readout in {name}.")
    return regret


def collect(root):
    reg_path = root / "registration.json"
    preflight_path = root / "preflight.json"
    receipt = read_json(reg_path)
    preflight = read_json(preflight_path)
    regs = digest(reg_path), digest(preflight_path)
    for name in ("public.npz", "evaluator.npz"):
        if digest(root / name) != receipt["source_sha256"][name]:
            raise ValueError(f"Source checksum changed for {name}.")
    if preflight["registration_sha256"] != regs[0]:
        raise ValueError("Structural preflight belongs to a different registration.")
    with np.load(root / "public.npz", allow_pickle=False) as public:
        ids, strata = public["ids"], public["stratum"]
    with np.load(root / "evaluator.npz", allow_pickle=False) as evaluator:
        if not np.array_equal(evaluator["ids"], ids):
            raise ValueError("Evaluator IDs differ from the public table.")
        native = evaluator["y"]

    paths = root / "results"
    manifest = dict((name, checksum) for checksum, name in (
        line.split() for line in (paths / "sha256.txt").read_text(encoding="utf-8").splitlines()
    ))
    expected_paths = {f"results/{name}-start-{i}.json" for name in STRATA for i in range(12)}
    if set(manifest) != expected_paths or len(list(paths.glob("*-start-*.json"))) != len(expected_paths):
        raise ValueError("Expected exactly 24 checksummed result shards.")

    grouped = {}
    for stratum in STRATA:
        pool = strata == stratum
        members = []
        for i, start in enumerate(receipt["strata"][stratum]["starts"]):
            rel = f"results/{stratum}-start-{i}.json"
            shard = read_json(root / rel)
            if digest(root / rel) != manifest[rel]:
                raise ValueError(f"Result checksum changed for {rel}.")
            if (shard["registration_sha256"], shard["preflight_sha256"]) != regs:
                raise ValueError(f"Changed source binding for {rel}.")
            if (shard["stratum"], shard["start_index"], shard["seed"]) != (stratum, i, start["seed"]):
                raise ValueError(f"Inconsistent start identity in {rel}.")
            if set(shard["arms"]) != set(ARMS) or not np.isclose(shard["native_optimum"], native[pool].min(), rtol=0, atol=1e-12):
                raise ValueError(f"Inconsistent arm or minimization orientation in {rel}.")
            curves = {name: check_trajectory(shard["arms"][name], name, native[pool], ids[pool], start["sites"]) for name in ARMS}
            members.append((curves, shard))
        if len(members) != 12:
            raise ValueError("Expected 12 start sets per chemistry stratum.")
        grouped[stratum] = members
    return grouped, preflight, regs, manifest


def summarize(grouped, preflight, regs, manifest):
    strata, samples = {}, []
    for name, members in grouped.items():
        curves = np.array([[path[arm] for arm in ARMS] for path, _ in members])
        direct = curves[:, 0] - curves[:, 1]
        local = curves[:, 2:].mean(axis=1) - curves[:, 1]
        comparisons = np.column_stack((direct[:, 12:20].mean(axis=1), direct[:, 39], local[:, 12:20].mean(axis=1), local[:, 39]))
        samples.append(comparisons)
        map_quality = {}
        for arm in ARMS[2:]:
            quality = [shard["arms"][arm]["map_quality"] for _, shard in members]
            if any(len(q) != 28 for q in quality):
                raise ValueError(f"Incomplete adaptive control-quality receipt in {arm}.")
            flags = np.array([[q["adequate"] for q in path] for path in quality])
            map_quality[arm] = {"early_adequate_fraction": flags[:, :8].mean(), "full_adequate_fraction": flags.mean()}
        common = preflight["strata"][name]["starts"]
        overlap = [np.mean(np.asarray(item["maps"][ARMS[2]]["donors"]) == item["maps"][ARMS[3]]["donors"]) for item in common]
        diagnostics = {field: [shard["diagnostic"][field] for _, shard in members] for field in DIAGNOSTICS}
        strata[name] = {
            "arm_means": {arm: {"early": curves[:, i, 12:20].mean(), "final": curves[:, i, 39].mean(),
                                "exact_at_12": int((curves[:, i, 11] <= 1e-10).sum()),
                                "exact_at_20": int((curves[:, i, 19] <= 1e-10).sum()),
                                "exact_at_40": int((curves[:, i, 39] <= 1e-10).sum()),
                                "mean_curve": curves[:, i].mean(axis=0).tolist()} for i, arm in enumerate(ARMS)},
            "mean_gains": dict(zip(CONTRASTS, comparisons.mean(axis=0), strict=True)),
            "jointly_adequate_initial_maps": preflight["strata"][name]["jointly_adequate_starts"],
            "initial_donor_overlap": float(np.mean(overlap)),
            "adaptive_map_adequacy": map_quality,
            "first_12_diagnostics": {field: {"mean": float(np.mean(values)), "positive": int(np.sum(np.array(values) > 0))}
                                     for field, values in diagnostics.items()},
        }

    observed = np.stack([x.mean(axis=0) for x in samples]).mean(axis=0)
    rng = np.random.default_rng(1182026)
    resampled = np.stack([x[rng.integers(len(x), size=(10000, len(x)))].mean(axis=1) for x in samples]).mean(axis=0)
    half_width = float(np.quantile(np.max(np.abs(resampled - observed), axis=1), 0.95))
    return {
        "campaign_paths": 96, "registration_sha256": regs[0], "preflight_sha256": regs[1],
        "bootstrap": {"draws": 10000, "seed": 1182026, "scope": "start resampling within each fixed stratum, with all arms kept paired and strata equally weighted",
                      "simultaneous_95_percent_common_half_width_ev_per_atom": half_width},
        "pooled_gains": {label: {"mean": v, "interval": [v - half_width, v + half_width]}
                         for label, v in zip(CONTRASTS, observed, strict=True)},
        "strata": strata, "result_sha256": manifest,
    }


def plot_result(summary, output):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = {"alkaline_transition": "Alkali or alkaline-earth + transition metal",
             "lanthanide_transition": "Lanthanide + transition metal"}
    labels = ("Composition only", "Correctly paired peaks", "Local map 1", "Local map 2")
    colors = ("#30343b", "#007c78", "#cc7b38", "#9873a2")
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), constrained_layout=True, sharey=True)
    for axis, stratum in zip(axes, STRATA, strict=True):
        group = summary["strata"][stratum]
        axis.axvspan(13, 20, color="#dddfe2", alpha=0.43)
        for arm, label, color in zip(ARMS, labels, colors, strict=True):
            style = "--" if arm.startswith("structure_map") else "-"
            axis.plot(range(12, 41), group["arm_means"][arm]["mean_curve"][11:], label=label, color=color, linestyle=style)
        axis.set_title(names[stratum])
        axis.set_xlim(12, 40)
        axis.set_xticks([12, 16, 20, 25, 30, 35, 40])
        axis.set_xlabel("Counted observations")
        axis.grid(axis="y", alpha=0.2)
    axes[0].set_ylabel("Mean confirmed regret (eV/atom)")
    axes[1].legend(frameon=False)
    fig.savefig(output, dpi=180)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("summary", type=Path)
    parser.add_argument("--figure", type=Path)
    args = parser.parse_args()
    summary = summarize(*collect(args.root))
    args.summary.write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    if args.figure:
        plot_result(summary, args.figure)


if __name__ == "__main__":
    main()
