"""Verify the complete GPSS replay and calculate the registered endpoints."""

import argparse
import json
from itertools import combinations
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from replay import ARMS, LIMIT, N_START, public_inputs, sha256


def audit(results, release):
    path = release / "registration.json"
    receipt = json.loads(path.read_text(encoding="utf-8"))
    digest = sha256(path)
    x, blocks, _, ids = public_inputs(release / "public.npz")
    evaluator_path = release / "evaluator.npz"
    if sha256(evaluator_path) != receipt["evaluator_sha256"]:
        raise ValueError("Evaluator digest differs from registration.")
    with np.load(evaluator_path, allow_pickle=False) as sealed:
        if not np.array_equal(ids, sealed["ids"]):
            raise ValueError("Evaluator identity mismatch.")
        y = np.asarray(sealed["y"], dtype=float)
    if receipt["direction"] == "minimize":
        y = -y
    optimum = float(np.max(y))
    expected = [item[0] for item in ARMS]
    rows = []
    donor_counts = {arm: [] for arm in expected if "_map" in arm}
    for i, initial in enumerate(receipt["starts"]):
        raw = json.loads((results / f"start-{i}.json").read_text(encoding="utf-8"))
        if raw["registration_sha256"] != digest or len(raw["starts"]) != 1:
            raise ValueError("Missing registration binding or replay shard.")
        row = raw["starts"][0]
        if row["index"] != i or row["seed"] != initial["seed"] or list(row["arms"]) != expected:
            raise ValueError("Unexpected start receipt or policy sequence.")
        if row["diagnostic"]["status"] != "unavailable":
            raise ValueError("GPSS cannot support the registered repeat diagnostic.")
        for name, arm in row["arms"].items():
            sites = arm["sites"]
            if len(sites) != LIMIT or len(set(sites)) != LIMIT or sites[:N_START] != initial["sites"]:
                raise ValueError("A trajectory violated its registered commitments.")
            if any(not 0 <= j < len(y) for j in sites):
                raise ValueError("Observed site is outside its registered cohort.")
            np.testing.assert_allclose(arm["confirmed_regret"], optimum - np.maximum.accumulate(y[sites]),
                                       atol=1e-12, rtol=0)
            scans = arm["model_spectrum_tapes"]
            if len(scans) != (0 if name == "recipe" else LIMIT - N_START):
                raise ValueError("Wrong number of spectral access receipts.")
            for count, tape in enumerate(scans, start=N_START):
                paid = sites[:count]
                if sorted(tape) != sorted(paid):
                    raise ValueError("An acquisition used an uncharged scan.")
                if "_map" not in name and tape != paid:
                    raise ValueError("A correctly paired policy received a mispaired scan.")
                if "_map" in name:
                    matched = np.asarray(tape)
                    site = np.asarray(paid)
                    if not np.array_equal(blocks[matched], blocks[site]):
                        raise ValueError("Spectral mapping crossed a preparation group.")
                    if len(np.unique(blocks)) == 1 and np.any(matched == site):
                        raise ValueError("A single-context spectral mapping has fixed points.")
                    donor_counts[name].append(float(np.mean(matched != site)))
        if len(np.unique([arm["confirmed_regret"][:N_START] for arm in row["arms"].values()], axis=0)) != 1:
            raise ValueError("Policies did not share the initial confirmed outcomes.")
        rows.append(row)
    if len(list(results.glob("*.json"))) != len(rows):
        raise ValueError("Unexpected number of result shards.")
    return receipt, rows, {name: float(np.mean(counts)) for name, counts in donor_counts.items()}


def summarize(receipt, rows, donor_counts):
    curves = {arm: np.asarray([r["arms"][arm]["confirmed_regret"] for r in rows]) for arm, _, _ in ARMS}
    paths = {arm: np.asarray([r["arms"][arm]["sites"] for r in rows]) for arm, _, _ in ARMS}
    maps = {arm: np.mean([curves[f"{arm}_map1"], curves[f"{arm}_map2"]], axis=0)
            for arm in ("simple", "pima")}
    gains = {
        "pima_over_recipe": curves["recipe"] - curves["pima"],
        "pima_over_simple": curves["simple"] - curves["pima"],
        "pima_over_mean_maps": maps["pima"] - curves["pima"],
        "pima_over_map1": curves["pima_map1"] - curves["pima"],
        "pima_over_map2": curves["pima_map2"] - curves["pima"],
        "simple_over_recipe": curves["recipe"] - curves["simple"],
        "simple_over_mean_maps": maps["simple"] - curves["simple"],
        "simple_over_map1": curves["simple_map1"] - curves["simple"],
        "simple_over_map2": curves["simple_map2"] - curves["simple"],
    }
    starts = len(rows)
    bootstrap = np.random.default_rng(114113).integers(0, starts, size=(10000, starts))
    windows = {"terminal_40": lambda a: a[:, 39], "early_13_to_20": lambda a: a[:, 12:20].mean(axis=1)}
    endpoints = {}
    for label, measure in windows.items():
        hit = 39 if label == "terminal_40" else 19
        endpoints[label] = {
            "mean_regret": {k: float(measure(v).mean()) for k, v in curves.items()},
            "optimum_hits_by_window_end": {k: int(np.sum(v[:, hit] <= 1e-12)) for k, v in curves.items()},
            "gain": {k: {"mean": float(measure(v).mean()),
                         "paired_start_ci95": np.quantile(measure(v)[bootstrap].mean(axis=1), [0.025, 0.975]).tolist()}
                     for k, v in gains.items()},
        }
    differing = {f"{a}_vs_{b}": int(np.any(paths[a] != paths[b], axis=1).sum())
                 for a, b in combinations(("recipe", "simple", "pima"), 2)}
    matched_overlaps = {}
    for policy in ("simple", "pima"):
        fractions = []
        for row in rows:
            a = row["arms"][f"{policy}_map1"]
            b = row["arms"][f"{policy}_map2"]
            fractions.append(float(np.mean(np.asarray(a["model_spectrum_tapes"][0]) ==
                                           np.asarray(b["model_spectrum_tapes"][0]))))
        matched_overlaps[policy] = {"starts_with_identical_mappings": sum(f == 1 for f in fractions),
                                    "average_initial_donor_overlap": float(np.mean(fractions))}
    return {
        "case": receipt["case"], "scope": receipt["scope"], "units": receipt["units"],
        "practical_reference": receipt["practical_reference"], "candidate_count": receipt["candidate_count"],
        "starts": starts, "paths": starts * len(ARMS), "observations": starts * len(ARMS) * LIMIT,
        "adaptive_observations": starts * len(ARMS) * (LIMIT - N_START),
        "differing_paths": differing, "donor_remapped_fraction": donor_counts,
        "initial_map_overlap": matched_overlaps, "repeat_based_condition": "unavailable",
        "endpoints": endpoints,
    }, curves, maps


def figure(summary, curves, maps, output):
    fig, ax = plt.subplots(figsize=(8.4, 4.4), layout="constrained")
    x = np.arange(N_START, LIMIT + 1)
    styles = (("recipe", "#315879", "-", "Recipe only"), ("simple", "#047e76", "-", "Simple phase"),
              ("pima", "#aa4d26", "-", "Joint PIMA"), ("simple", "#047e76", "--", "Simple phase, mapped"),
              ("pima", "#aa4d26", "--", "Joint PIMA, mapped"))
    for arm, color, style, label in styles:
        tape = maps[arm] if style == "--" else curves[arm]
        ax.plot(x, tape.mean(axis=0)[N_START-1:], color=color, linestyle=style, label=label)
    ax.axvspan(13, 20, color="#e5eaf1", alpha=0.6)
    ax.set(title="GPSS measured development replay",
           xlabel="Counted measurements, including the 12 unordered initial samples",
           ylabel=f"Mean confirmed regret ({summary['units']})", xlim=(12, 40),
           xticks=[12, 16, 20, 25, 30, 35, 40])
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False, fontsize=8)
    fig.savefig(output / "campaign_regret.png", dpi=170)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("release", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    summary, curves, maps = summarize(*audit(args.results, args.release))
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n")
    figure(summary, curves, maps, args.output)
    print(f"Verified {summary['paths']} trajectories and {summary['observations']} observations.")


if __name__ == "__main__":
    main()
