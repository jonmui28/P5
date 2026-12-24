"""Compare the three E217 no-penalty arms with the original E216 matched campaigns."""

from hashlib import file_digest, sha256
from zipfile import ZipFile
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np


ROOT = Path(__file__).resolve().parent
OBJECTIVES = {
    "kerr": ("Kerr rotation", "mrad"),
    "coercivity": ("Coercivity", "mT"),
    "photocurrent": ("Photocurrent", "µA"),
}
LOCAL = ("structure", "geometry", "reassigned")
CURRENT = ("structure", "composition", "geometry", "reassigned")
CONTROLS = (*CURRENT[1:], "penalized_structure")
POLICIES = (*CURRENT, *("penalized_" + policy for policy in LOCAL))
PREVIOUS = ROOT.parents[2] / "Agentic-Research-Workspace/P5/artifacts/p5-experiment-0216-p5-local-xrd-contrasts.zip"
PRIOR = "studies/p5-local-xrd-contrasts/"
COUNTS = np.arange(6, 41)
SLOTS = np.arange(7, 41)
WINDOWS = {"7_to_9": (7, 9), "10_to_20": (10, 20), "13_to_20": (13, 20), "21_to_40": (21, 40), "7_to_40": (7, 40)}
ENDPOINTS = {"mean_10_to_20": (10, 20), "mean_13_to_20": (13, 20), "mean_40": (40, 40)}
SEED = 21701
DRAWS = 50_000
FAMILY = len(OBJECTIVES) * len(CONTROLS) * len(ENDPOINTS)
TAIL = 0.05 / (2 * FAMILY)


def sha(path):
    with path.open("rb") as handle:
        return file_digest(handle, "sha256").hexdigest()


def load_results(previous):
    path = ROOT / "registration.json"
    registration = json.loads(path.read_text(encoding="utf-8"))
    registration_digest = sha(path)
    assert all(sha(ROOT / name) == value for name, value in registration["file_sha256"].items())
    groups = {key: [] for key in OBJECTIVES}
    hashes = {}
    assert sha(previous) == registration["e216_sha256"]
    with ZipFile(previous) as source:
        sealed = json.loads(source.read(PRIOR + "campaign-summary.json"))
        assert sealed["registration_sha256"] == registration["e216_registration_sha256"]
        previous_rows = {}
        for name, expected in sealed["trace_hashes"].items():
            raw = source.read(PRIOR + "results/" + name)
            assert sha256(raw).hexdigest() == expected
            previous_rows[name] = json.loads(raw)
    assert len(previous_rows) == 72
    for panel in registration["panels"]:
        output = ROOT / "results" / f"panel-{panel['id']:02d}.json"
        assert output.name not in hashes
        hashes[output.name] = sha(output)
        row = json.loads(output.read_text(encoding="utf-8"))
        original = previous_rows[output.name]
        assert all(row[k] == original[k] for k in ("id", "condition", "world", "cluster", "family", "start", "budget",
                                                    "minimum", "maximum", "composition"))
        for arm in LOCAL:
            row["penalized_" + arm] = original[arm]
        assert all(row[key] == panel[key] for key in ("id", "cluster", "condition", "start", "budget", "world", "family"))
        assert row["registration_sha256"] == registration_digest
        assert len(row["start"]) == 6 and row["budget"] == 40
        assert np.isfinite([row["maximum"], row["minimum"]]).all() and row["maximum"] > row["minimum"]
        for policy in POLICIES:
            run = row[policy]
            assert len(run["paid"]) == len(set(run["paid"])) == len(run["observed"]) == 40
            assert run["paid"][:6] == row["start"]
            values = np.asarray(run["observed"])
            assert np.isfinite(values).all() and row["minimum"] <= values.min() <= values.max() <= row["maximum"]
            assert [step["count"] for step in run["steps"]] == list(range(6, 40))
            assert [step["choice"] for step in run["steps"]] == run["paid"][6:]
        groups[row["condition"]].append(row)
    assert len(hashes) == 72
    for rows in groups.values():
        rows.sort(key=lambda row: row["cluster"])
        assert [row["cluster"] for row in rows] == list(range(24))
        assert len({row["maximum"] for row in rows}) == len({row["minimum"] for row in rows}) == 1
    assert [row["start"] for row in groups["kerr"]] == [row["start"] for row in groups["coercivity"]]
    return groups, hashes, registration_digest, registration["e216_sha256"]


def regret(rows, policy):
    observations = np.array([row[policy]["observed"] for row in rows])
    return rows[0]["maximum"] - np.maximum.accumulate(observations, axis=1)[:, 5:]


def endpoints(curves):
    return {key: curves[:, (COUNTS >= first) & (COUNTS <= last)].mean(axis=1)
            for key, (first, last) in ENDPOINTS.items()}


def contrast(delta, draws):
    samples = delta[draws].mean(axis=1)
    return {
        "mean": float(delta.mean()),
        "simultaneous_95_percent_interval": np.quantile(samples, [TAIL, 1 - TAIL]).tolist(),
        "wins_ties_losses": [int((delta > 0).sum()), int((delta == 0).sum()), int((delta < 0).sum())],
    }


def describe_policy(rows, policy, curves):
    steps = [row[policy]["steps"] for row in rows]
    variance = np.array([[step["variance"] for step in path] for path in steps])
    assert np.isfinite(variance).all() and np.all(variance >= 0)
    active = variance > 0
    counts = np.array([[step["pair_count"] for step in path] for path in steps])
    assert np.all(counts >= 0)
    windows = {}
    for label, (first, last) in WINDOWS.items():
        selected = active[:, (SLOTS >= first) & (SLOTS <= last)]
        windows[label] = {"positive_variance": int(selected.sum()), "decisions": int(selected.size)}
    return {
        "mean_regret": curves.mean(axis=0).tolist(),
        **{name: float(measure.mean()) for name, measure in endpoints(curves).items()},
        "exact_optimum_by_count": (curves == 0).sum(axis=0).tolist(),
        "exact_optimum_by_20": int((curves[:, COUNTS == 20] == 0).sum()),
        "exact_optimum_by_40": int((curves[:, -1] == 0).sum()),
        "diagnostics": {
            "positive_variance_decisions": int(active.sum()),
            "adaptive_decisions": int(active.size),
            "variance_frequency": {str(strength): int((variance == strength).sum()) for strength in np.unique(variance)},
            "mean_variance": float(variance.mean()),
            "mean_pair_count": float(counts.mean()),
            "n_starts_ever_positive": int(active.any(axis=1).sum()),
            "mean_active_fraction": float(active.mean()),
            "n_positive_by_next_recipe_count": active.sum(axis=0).tolist(),
            "decision_windows": windows,
        },
    }


def decision_counts(steps):
    return {
        "decisions": len(steps),
        "positive_variance": sum(step["variance"] > 0 for step in steps),
        "changed_same_history_choices": {
            arm: sum(step["same_choices"][arm] != step["choice"] for step in steps) for arm in CURRENT[1:]
        },
        "same_history_choice_differs_from_both_local_controls": sum(
            all(step["same_choices"][arm] != step["choice"] for arm in ("geometry", "reassigned")) for step in steps
        ),
    }


def mechanism(rows, source="structure"):
    effects = {}
    # The maximum here partitions archived decisions for mechanism reporting only.
    traces = [(step, best_so_far < row["maximum"]) for row in rows
              for step, best_so_far in zip(row[source]["steps"], np.maximum.accumulate(row[source]["observed"])[5:-1], strict=True)]
    for label, (first, last) in WINDOWS.items():
        window = [(step, eligible) for step, eligible in traces if first <= step["count"] + 1 <= last]
        steps = [step for step, eligible in window]
        assert len(steps) == len(rows) * (last - first + 1)
        perturbations = np.array([step["sham_gram_change"] for step in steps])
        geometry = np.array([step["geometry_gram_change"] for step in steps])
        distances = np.array([step["sham_mean_distance"] for step in steps])
        assert np.isfinite([perturbations, geometry, distances]).all()
        active = np.array([step["variance"] > 0 for step in steps])
        distinct = active & (perturbations > 1e-10) & (geometry > 1e-10)
        effects[label] = {
            **decision_counts(steps),
            "pre_optimum": decision_counts([s for s, eligible in window if eligible]),
            "at_least_two_edges": sum(step["pair_count"] >= 2 for step in steps),
            "distinct_sham_gram_above_1e_minus_10": int((perturbations > 1e-10).sum()),
            "distinct_geometry_gram_above_1e_minus_10": int((geometry > 1e-10).sum()),
            "active_and_distinct_both_controls": int(distinct.sum()),
            "active_and_distinct_from_geometry": int((active & (geometry > 1e-10)).sum()),
            "active_and_distinct_from_reassigned": int((active & (perturbations > 1e-10)).sum()),
            "mean_sham_gram_change": float(perturbations.mean()),
            "mean_geometry_gram_change": float(geometry.mean()),
            "mean_number_sham_rows_moved": float(np.mean([s["sham_moved"] for s in steps])),
            "mean_sham_distance": float(distances.mean()),
        }
    divergence = {}
    for other in (CONTROLS if source == "structure" else ("composition", "penalized_geometry", "penalized_reassigned")):
        first_difference = []
        for row in rows:
            different = np.flatnonzero(np.array(row[source]["paid"]) != np.array(row[other]["paid"]))
            first_difference.append(int(different[0] + 1) if different.size else None)
        divergence[other] = {
            "different_prefixes_by_count": [sum(t is not None and t <= c for t in first_difference) for c in COUNTS.tolist()],
            "different_by_20": sum(t is not None and t <= 20 for t in first_difference),
            "different_by_40": sum(t is not None for t in first_difference),
            "first_different_recipe_count": first_difference,
        }
    return {"same_history_windows": effects, "paired_trajectory_divergence": divergence}


def compare_paths(rows, arm, curves, metrics):
    old = "penalized_" + arm
    first_changes = []
    unmatched_sets = []
    for row in rows:
        changed = np.flatnonzero(np.asarray(row[arm]["paid"]) != np.asarray(row[old]["paid"]))
        first_changes.append(int(changed[0] + 1) if changed.size else None)
        unmatched_sets.append(len(set(row[arm]["paid"]) - set(row[old]["paid"])))
    changes = {"different_by_20": sum(i is not None and i <= 20 for i in first_changes),
               "different_by_40": sum(i is not None for i in first_changes),
               "distinct_final_recipe_sets": sum(size > 0 for size in unmatched_sets),
               "n_new_recipe_ids_by_40": unmatched_sets,
               "first_different_recipe_count": first_changes,
               "mean_gain_by_count": (curves[old] - curves[arm]).mean(axis=0).tolist()}
    for key in ENDPOINTS:
        delta = metrics[old][key] - metrics[arm][key]
        changes[key] = {"mean": float(delta.mean()),
                        "wins_ties_losses": [int((delta > 0).sum()), int((delta == 0).sum()), int((delta < 0).sum())]}
    return changes


def summarize(previous):
    groups, hashes, registration_digest, previous_digest = load_results(previous)
    bootstrap = np.random.default_rng(SEED).integers(0, 24, size=(DRAWS, 24))
    pooled = [row for rows in groups.values() for row in rows]
    summary = {
        "e216_sha256": previous_digest,
        "trace_hashes": hashes, "registration_sha256": registration_digest,
        "recipe_counts": COUNTS.tolist(), "adaptive_recipe_counts": SLOTS.tolist(),
        "uncertainty": {
            "seed": SEED, "bootstrap_draws": DRAWS, "simultaneous_contrasts": FAMILY,
            "quantiles": [TAIL, 1 - TAIL],
            "method": "Paired percentile bootstrap, Bonferroni adjustment, identical resampled start indices across objectives.",
            "gain_direction": "Comparator regret minus E217 paired-XRD regret. Positive favors E217 paired XRD.",
            "scope": "Intervals describe starting-panel uncertainty within each fixed archive.",
        },
        "experimental_objectives": {},
        "pooled_same_history_windows": mechanism(pooled)["same_history_windows"],
        "pooled_penalized_same_history_windows": mechanism(pooled, "penalized_structure")["same_history_windows"],
    }
    records = []
    for key, rows in groups.items():
        curves = {mode: regret(rows, mode) for mode in POLICIES}
        metrics = {mode: endpoints(c) for mode, c in curves.items()}
        gains = {other: {k: metrics[other][k] - metrics["structure"][k] for k in ENDPOINTS} for other in CONTROLS}
        summaries = {mode: describe_policy(rows, mode, curves[mode]) for mode in POLICIES}
        contrasts = {other + "_minus_structure": {k: contrast(gains[other][k], bootstrap) for k in ENDPOINTS}
                     for other in CONTROLS}
        summary["experimental_objectives"][key] = {
            "title": OBJECTIVES[key][0], "unit": OBJECTIVES[key][1], "n": len(rows),
            "maximum": rows[0]["maximum"], "minimum": rows[0]["minimum"],
            "policies": summaries,
            "contrasts": contrasts,
            "all_four_lower_bounds_positive": {
                endpoint: all(test[endpoint]["simultaneous_95_percent_interval"][0] > 0 for test in contrasts.values())
                for endpoint in ENDPOINTS
            },
            "all_three_lower_bounds_positive": {
                endpoint: all(contrasts[mode + "_minus_structure"][endpoint]["simultaneous_95_percent_interval"][0] > 0
                              for mode in CURRENT[1:])
                for endpoint in ENDPOINTS
            },
            "mechanism": mechanism(rows),
            "penalized_mechanism": mechanism(rows, "penalized_structure"),
            "descriptive_removal_effects": {name: compare_paths(rows, name, curves, metrics) for name in LOCAL},
        }
        for i, row in enumerate(rows):
            fields = {"objective": key, "unit": OBJECTIVES[key][1], "cluster": row["cluster"], "panel": row["id"]}
            for mode in POLICIES:
                for endpoint, values in metrics[mode].items():
                    fields[f"{mode}_{endpoint}"] = float(values[i])
                fields[f"{mode}_exact_optimum_by_20"] = int(curves[mode][i, 20-6] == 0)
                fields[f"{mode}_exact_optimum_by_40"] = int(curves[mode][i, -1] == 0)
                fields[f"{mode}_activated_decisions"] = sum(s["variance"] > 0 for s in row[mode]["steps"])
            for control in CONTROLS:
                for endpoint, values in gains[control].items():
                    fields[f"{control}_minus_structure_{endpoint}"] = float(values[i])
            for arm in ("geometry", "reassigned"):
                for endpoint in ENDPOINTS:
                    fields[f"penalized_{arm}_minus_{arm}_{endpoint}"] = float(
                        metrics["penalized_" + arm][endpoint][i] - metrics[arm][endpoint][i]
                    )
            records.append(fields)
    with (ROOT / "paired.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    (ROOT / "campaign-summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return summary


def render(summary):
    plt.rcParams.update({"font.size": 10, "axes.spines.right": False, "axes.spines.top": False,
                         "axes.spines.left": False, "axes.labelcolor": "#324158", "axes.titlecolor": "#1a2739",
                         "text.color": "#1a2739", "xtick.color": "#40506b", "ytick.color": "#40506b"})
    colors = {"structure": "#006f66", "composition": "#c14a14", "geometry": "#4654a3",
              "reassigned": "#8b567e", "penalized_structure": "#5b687a"}
    labels = {"structure": "Paired XRD (E217)", "composition": "Composition GP-EI", "geometry": "Local geometry",
              "reassigned": "Reassigned XRD", "penalized_structure": "Penalized XRD (E216)"}
    styles = {"structure": "solid", "composition": (0, (6, 3)), "geometry": (0, (4, 2, 1, 2)),
              "reassigned": (0, (1, 2)), "penalized_structure": (0, (6, 2, 1, 2, 1, 2))}
    figure, axes = plt.subplots(2, 3, figsize=(14, 9.5), gridspec_kw={"height_ratios": [1, 1.18]})
    figure.subplots_adjust(left=.123, right=.975, bottom=.12, top=.827, wspace=.275, hspace=.48)
    figure.text(.025, .959, "Does removing the extra penalty help paired XRD find better recipes?", size=17, weight="bold", va="top")
    figure.text(.025, .912, "Mean regret over 24 matched starts per target. Lower is better. The shaded band covers measurements 10–20.", size=11)
    for j, (key, (title, unit)) in enumerate(OBJECTIVES.items()):
        entry = summary["experimental_objectives"][key]
        ax = axes[0, j]
        ax.axvspan(10, 20, color="#e8edf5", alpha=.75)
        for policy in ("structure", *CONTROLS):
            ax.plot(COUNTS, entry["policies"][policy]["mean_regret"], color=colors[policy], label=labels[policy],
                    linestyle=styles[policy], linewidth=2.6 if policy == "structure" else 1.75)
        ax.set(xlim=(6, 40), ylim=(0, None), xlabel="Total measurements", ylabel=f"Mean regret ({unit})")
        ax.set_title(title, loc="left", weight="bold", pad=8, fontsize=12)
        ax.set_xticks([6, 10, 20, 30, 40])
        ax.grid(axis="y", color="#d9e2eb", linewidth=.65)
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", length=0)
        axis = axes[1, j]
        axis.axvline(0, color="#36485f", linewidth=1, zorder=1)
        axis.axhspan(3.5, 7.5, color="#e8edf5", alpha=.75)
        for endpoint_index, endpoint in enumerate(ENDPOINTS):
            for index, other in enumerate(CONTROLS):
                result = entry["contrasts"][other + "_minus_structure"][endpoint]
                avg = result["mean"]
                lo, hi = result["simultaneous_95_percent_interval"]
                position = 11 - 4 * endpoint_index - index
                axis.hlines(position, lo, hi, color=colors[other], linewidth=1.9, zorder=2)
                axis.scatter(avg, position, color=colors[other], s=33, edgecolors="white", linewidth=.65, zorder=3)
        axis.set_ylim(-.5, 11.5)
        row_labels = [f"{window} · {arm}" for window in ("10–20", "13–20", "40")
                      for arm in ("EI", "geometry", "reassigned", "E216 XRD")]
        axis.set_yticks(range(11, -1, -1), row_labels if j == 0 else [""] * 12)
        axis.set_xlabel(f"Regret reduction with E217 XRD ({unit})")
        axis.xaxis.set_major_locator(MaxNLocator(nbins=5))
        axis.grid(axis="x", color="#e1e6ed", linewidth=.6)
        axis.tick_params(axis="y", length=0, pad=8)
        axis.set_axisbelow(True)
    handles, legend = axes[0, 0].get_legend_handles_labels()
    figure.legend(handles, legend, loc="upper left", bbox_to_anchor=(.018, .896), frameon=False, ncol=5, handlelength=3)
    figure.text(.025, .485, "Paired gains over the three controls and the original XRD policy", size=12, weight="bold")
    figure.text(.025, .035, "Positive values favor E217 paired XRD. Intervals use 50,000 paired bootstrap draws with a 95% familywise target across 36 comparisons.", size=10, color="#48596a")
    figure.savefig(ROOT / "regret.png", dpi=210, facecolor="white")
    plt.close(figure)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous", type=Path, default=PREVIOUS)
    render(summarize(parser.parse_args().previous))
