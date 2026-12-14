"""Audit matched paths and summarize the measured replay at the registered endpoints."""

import argparse
import hashlib
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ARMS = ("recipe", "recipe_blocked", "structure", "donor_1", "donor_2", "donor_3", "donor_4")
FRESH = {"au_ir_rh", "ir_pd_pt_rh_ru"}


def audit(tape, registration):
    if len(tape["paths"]) != len(registration["starts"]):
        raise ValueError("Replay did not complete the registered starts.")
    for path, start in zip(tape["paths"], registration["starts"], strict=True):
        if path["seed"] != start["seed"] or tuple(path["arms"]) != ARMS:
            raise ValueError("Replay did not preserve the registered seeds and arms.")
        for name, arm in path["arms"].items():
            sequence = arm["sites"]
            regret = np.asarray(arm["regret"])
            if (len(sequence) != 40 or len(set(sequence)) != 40 or sequence[:12] != start["sites"]
                    or any(not 0 <= site < registration["n_candidates"] for site in sequence)):
                raise ValueError("A campaign has a missing, repeated or unregistered observation.")
            if (regret.shape != (40,) or not np.isfinite(regret).all()
                    or np.any(regret < 0) or np.any(np.diff(regret) > 1e-12)):
                raise ValueError("Invalid regret trajectory.")
            sources = arm["spectrum_sites"]
            if name.startswith("recipe"):
                expected = []
            elif name == "structure":
                expected = sequence
            else:
                donor = int(name.split("_")[1]) - 1
                expected = [registration["maps"][donor][site] for site in sequence]
            if sources != expected:
                raise ValueError("A policy used spectra outside its registration.")
        initial_regrets = {tuple(arm["regret"][:12]) for arm in path["arms"].values()}
        if len(initial_regrets) != 1:
            raise ValueError("Policies did not begin from the same confirmed objective tape.")


def describe(values, indices):
    return {"mean": float(values.mean()), "paired_start_interval": np.quantile(
        values[indices].mean(axis=1), [0.025, 0.975]).tolist()}


def analyze(tape):
    arms = {name: np.array([p["arms"][name]["regret"] for p in tape["paths"]]) for name in ARMS}
    indices = np.random.default_rng(113102).integers(0, len(tape["paths"]), (4000, len(tape["paths"])))
    donors = np.mean([arms[name] for name in ARMS if name.startswith("donor_")], axis=0)
    w = {"terminal_40": lambda r: r[:, 39], "early_13_to_20": lambda r: r[:, 12:20].mean(axis=1)}
    summary = {}
    scores = np.array([np.nan if p["diagnostic"] is None else p["diagnostic"] for p in tape["paths"]])
    gains = {"over_recipe": arms["recipe"] - arms["structure"],
             "over_blocked_recipe": arms["recipe_blocked"] - arms["structure"],
             "over_mean_donor": donors - arms["structure"]}
    for name, endpoint in w.items():
        summary[name] = {
            "gain": {baseline: describe(endpoint(g), indices) for baseline, g in gains.items()},
            "mean_regret": {arm: float(endpoint(r).mean()) for arm, r in arms.items()},
            "exact_optimum_hits": {arm: int(np.sum(r[:, 39 if name == "terminal_40" else 19] <= 1e-12))
                                   for arm, r in arms.items()},
            "diagnostic_groups": {},
        }
        for label, mask in (("positive", scores > 0), ("nonpositive", scores <= 0), ("unavailable", ~np.isfinite(scores))):
            item = {"count": int(mask.sum())}
            if np.any(mask):
                item.update({k: float(endpoint(g)[mask].mean()) for k, g in gains.items()})
            summary[name]["diagnostic_groups"][label] = item
    return summary, arms, donors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("registrations", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    files = sorted(args.results.glob("*.json"), key=lambda p: (p.stem not in FRESH, p.name))
    if not files:
        raise ValueError("No completed replays found.")
    if {f.name for f in files} != {f.name for f in args.registrations.glob("*.json")}:
        raise ValueError("Result and registration campaign sets do not match.")
    args.output.mkdir(parents=True, exist_ok=True)
    fig, panels = plt.subplots(len(files), figsize=(8, 2.6 * len(files)), squeeze=False)
    result = {}
    for file, [ax] in zip(files, panels, strict=True):
        tape = json.loads(file.read_text(encoding="utf-8"))
        receipt_bytes = (args.registrations / file.name).read_bytes()
        if tape["registration_sha256"] != hashlib.sha256(receipt_bytes).hexdigest():
            raise ValueError("Result is bound to a different registration.")
        registered = json.loads(receipt_bytes)
        audit(tape, registered)
        result[tape["campaign"]], arms, donors = analyze(tape)
        steps = np.arange(12, 41)
        for arm, color, label in (("recipe", "#205375", "Inputs only"), ("structure", "#007f67", "Acquired XRD"),
                                  ("recipe_blocked", "#5e7f9a", "Inputs only, independent depositions")):
            ax.plot(steps, arms[arm].mean(axis=0)[11:], color=color, label=label)
        ax.plot(steps, donors.mean(axis=0)[11:], color="#a14530", linestyle="--", label="Matched XRD maps")
        ax.axvspan(13, 20, color="#dfebf3", alpha=0.45)
        ax.set(xlim=(12, 40), xticks=[12, 16, 20, 25, 30, 35, 40], ylabel=f'Regret ({tape["units"]})',
               title=tape["campaign"])
        ax.grid(axis="y", alpha=0.2)
    panels[0, 0].legend(loc="upper right", fontsize=8, frameon=False)
    panels[-1, 0].set_xlabel("Confirmed measurements, including 12 unordered initial measurements")
    fig.tight_layout()
    fig.savefig(args.output / "campaign_regret.png", dpi=180)
    (args.output / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")


if __name__ == "__main__":
    main()
