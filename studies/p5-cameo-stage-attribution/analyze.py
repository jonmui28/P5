"""Analyze E218's matched adaptive paths, the paid stage switch and XRD reassignment."""

import argparse
import csv
from hashlib import file_digest
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np
from scipy.io import loadmat


ROOT = Path(__file__).resolve().parent
OBJECTIVES = {
    "kerr": ("Kerr rotation", "mrad"),
    "coercivity": ("Coercivity", "mT"),
    "photocurrent": ("Photocurrent", "µA"),
}
POLICIES = {
    "ei": "Composition EI",
    "prefix_ei": "Mapping then EI",
    "cameo": "Full CAMEO",
    "reassigned": "CAMEO with reassigned XRD",
}
ENDPOINTS = {"mean_40": (40, 40), "mean_10_to_20": (10, 20), "mean_13_to_20": (13, 20)}
COMPARISONS = (
    ("ei", "prefix_ei", "Mapping allocation"),
    ("prefix_ei", "cameo", "Regional search"),
    ("reassigned", "cameo", "Correct XRD pairing"),
    ("ei", "cameo", "Overall gain"),
)
COUNTS = np.arange(6, 41)
N_STARTS = 24
SEED = 21801
DRAWS = 50_000
FAMILY = len(OBJECTIVES) * len(COMPARISONS) * len(ENDPOINTS)
TAIL = .05 / (2 * FAMILY)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def evaluate(row, policy, targets):
    path = row[policy]
    ids = np.asarray(path["paid"], dtype=int)
    assert path.get("status", "complete") == "complete", (row["id"], policy, path.get("failure_message"))
    assert len(ids) == len(set(ids)) == 40 and ids[:6].tolist() == row["start"]
    assert np.all((ids >= 1) & (ids <= len(targets)))
    outcomes = targets[ids - 1]
    np.testing.assert_allclose(np.asarray(path["observed"]), outcomes, rtol=1e-12, atol=1e-12)
    return targets.max() - np.maximum.accumulate(outcomes)[5:]


def preflight():
    """Check sealed library and panel binding without reading adaptive E218 decisions."""
    roster = read_json(ROOT / "panels.json")
    assert len(roster["panels"]) == 72
    assert all(digest(ROOT / key) == sha for key, sha in roster["file_sha256"].items())
    for i, panel in enumerate(roster["panels"]):
        assert panel["id"] == i and panel["condition"] == tuple(OBJECTIVES)[i // 24]
        assert panel["cluster"] == i % 24 and len(set(panel["start"])) == panel["initial_count"] == 6
        assert panel["budget"] == 40 and 6 < roster["source_panels"][str(i)]["prefix_count"] < 40
    assert all(p["start"] == q["start"] for p, q in zip(roster["panels"][:24], roster["panels"][24:48]))
    assert np.array_equal(canonical([8, 7, 7, 8]), canonical([2, 3, 3, 2]))
    assert not np.array_equal(canonical([8, 7, 7, 8]), canonical([2, 2, 3, 3]))
    print("Verified 72 source bindings, switch availability and partition-label invariance.")


def canonical(labels):
    """Represent each inferred region by its first site, ignoring numeric label names."""
    labels = np.asarray(labels)
    assert labels.ndim == 1 and np.isfinite(labels).all()
    _, starts, group = np.unique(labels, return_index=True, return_inverse=True)
    return starts[group]


def first_difference(a, b):
    positions = np.flatnonzero(np.asarray(a) != np.asarray(b))
    return int(positions[0] + 1) if positions.size else None


def diagnose(row, scores):
    native, perturbed = row["cameo"], row["reassigned"]
    count = row["prefix_count"]
    assert 6 < count < 40 and row["first_property_count"] == count + 1
    index = count - 6
    assert native["property_steps"] == perturbed["property_steps"] == [False] * index + [True] * (34 - index)
    assert native["rng_before"][:index + 1] == perturbed["rng_before"][:index + 1]
    prefix = native["paid"][:count]
    assert all(row[arm]["paid"][:count] == prefix for arm in ("reassigned", "prefix_ei"))
    assert all(scores[mode][index] == scores["cameo"][index] for mode in ("prefix_ei", "reassigned"))
    original_labels = np.asarray(native["partitions"])
    perturbed_labels = np.asarray(perturbed["partitions"])
    assert original_labels.shape == perturbed_labels.shape == (34, row["n"])
    assert all(np.array_equal(canonical(x), canonical(y)) for x, y in zip(original_labels[:index], perturbed_labels[:index]))
    changed = not np.array_equal(canonical(original_labels[index]), canonical(perturbed_labels[index]))
    donors = np.asarray(perturbed["donors"][index], dtype=int)
    assert sorted(donors) == sorted(prefix)
    moved = int((donors != np.sort(prefix)).sum())
    first = first_difference(native["paid"], perturbed["paid"])
    assert first is None or first > count
    improvement_possible = scores["cameo"][index] > 0
    before = first is not None and scores["cameo"][first - 1 - 6] > 0
    first_prefix_ei = first_difference(native["paid"], row["prefix_ei"]["paid"])
    assert first_prefix_ei is None or first_prefix_ei > count
    selected = native["paid"][count]
    alternate = perturbed["paid"][count]
    candidates = np.atleast_1d(native["property_candidates"][index]).tolist()
    shuffled_candidates = np.atleast_1d(perturbed["property_candidates"][index]).tolist()
    assert selected in candidates and alternate in shuffled_candidates
    assert not set(candidates).intersection(prefix) and not set(shuffled_candidates).intersection(prefix)
    return {
        "prefix_count": count, "first_property_count": count + 1, "mapping_after_initialization": count - 6,
        "headroom_at_switch": float(scores["cameo"][index]),
        "ei_regret_at_matched_prefix": float(scores["ei"][index]),
        "mapping_cost_at_switch": float(scores["cameo"][index] - scores["ei"][index]),
        "moved_donors_at_switch": moved, "partition_changed_at_switch": int(changed),
        "different_choice_at_switch": int(first == count + 1),
        "switch_candidate_set_changed": int(set(candidates) != set(shuffled_candidates)),
        "intact_choice_eligible_in_reassigned": int(selected in shuffled_candidates),
        "reassigned_choice_eligible_in_intact": int(alternate in candidates),
        "different_switch_choice_with_headroom": int(first == count + 1 and improvement_possible),
        "first_different_choice_count": first, "diverged_before_optimum": int(before),
        "first_different_choice_count_vs_prefix_ei": first_prefix_ei,
        "first_different_choice_count_vs_immediate_ei": first_difference(row["ei"]["paid"], native["paid"]),
    }


def load_results():
    frozen = ROOT / "registration.json"
    reg = read_json(frozen)
    roster = read_json(ROOT / "panels.json")
    assert all(digest(ROOT / key) == sha for key, sha in reg["file_sha256"].items())
    assert reg["panels"] == roster["panels"]
    assert reg["protocol"]["arms"] == list(POLICIES)
    assert reg["protocol"]["seed"] == SEED and reg["protocol"]["resamples"] == DRAWS
    assert reg["protocol"]["adjusted_contrasts"] == FAMILY and reg["protocol"]["primary_count"] == 40
    assert reg["protocol"]["early_counts"] == [list(pair) for pair in ENDPOINTS.values() if pair[0] < pair[1]]
    amendment = ROOT / "registration-amendment.json"
    revision = read_json(amendment)
    results = ROOT / "results"
    assert all(digest(ROOT / name) == sha for name, sha in revision["file_sha256"].items())
    assert all(digest(results / name) == sha for name, sha in revision["prior_records"].items())
    assert not list(results.glob("*.diagnostic.json"))
    failures = {p.name for p in results.glob("*.failed.json")}
    assert failures == {name for name in revision["prior_records"] if name.endswith(".failed.json")}
    assert {p.name for p in results.glob("panel-*.json")} == failures | {f"panel-{i:02d}.json" for i in range(72)}
    diagnostics = []
    hashes = {}
    groups = {key: [] for key in OBJECTIVES}
    inputs = {}
    stops = []
    for panel in reg["panels"]:
        path = ROOT / "results" / f"panel-{panel['id']:02d}.json"
        assert path.name not in hashes
        hashes[path.name] = digest(path)
        row = read_json(path)
        assert all(row[key] == panel[key] for key in ("id", "family", "condition", "world", "cluster", "start", "budget"))
        assert row["budget"] == 40 and len(set(row["start"])) == 6
        assert row["prefix_count"] == reg["source_panels"][str(panel["id"])]["prefix_count"]
        parent = read_json(ROOT / "original" / path.name)
        assert row["cameo_seed"] == panel["cameo_seed"]
        assert row["ei"]["paid"] == parent["ei"]["paid"]
        count = row["prefix_count"]
        archived = parent["cameo"]
        assert row["cameo"]["paid"][:count + 1] == archived["paid"][:count + 1]
        assert row["cameo"]["property_steps"] == archived["property_steps"]
        row["e215_cameo"] = archived
        for policy in POLICIES:
            arm = row[policy]
            if arm.get("status", "complete") != "complete" or len(set(arm["paid"])) != 40:
                stops.append({"id": row["id"], "policy": policy, "count": len(arm["paid"]),
                              "failure": arm.get("failure_message", "incomplete or duplicate recipes")})
        if row["family"] not in inputs:
            inputs[row["family"]] = loadmat(ROOT / (row["family"] + "-evaluator.mat"))["target"]
        failed = path.with_suffix(".failed.json")
        if failed.name in failures:
            trial = read_json(failed)
            assert trial["id"] == panel["id"] and trial["failed_arm"] == "cameo"
            assert trial["cameo"]["failure_id"] == "E218:Replay"
            assert trial["cameo_seed"] == panel["cameo_seed"] and trial["start"] == row["start"]
            prior = trial["cameo"]["paid"]
            assert prior[:count + 1] == archived["paid"][:count + 1] and len(set(prior)) == len(prior) == 40
            original_first = first_difference(prior, archived["paid"])
            resumed_first = first_difference(prior, row["cameo"]["paid"])
            assert original_first is None or original_first > count + 1
            assert resumed_first is None or resumed_first > count + 1
            diagnostics.append({
                "panel": row["id"], "file": failed.name, "sha256": digest(failed),
                "failure_message": trial["cameo"]["failure_message"],
                "n_different_ids_vs_resume": sum(x != y for x, y in zip(prior, row["cameo"]["paid"])),
                "first_difference_vs_e215": original_first, "first_difference_vs_resume": resumed_first,
                "failed_id": prior[resumed_first - 1] if resumed_first else None,
                "resume_id": row["cameo"]["paid"][resumed_first - 1] if resumed_first else None,
                "failed_id_at_e215_difference": prior[original_first - 1] if original_first else None,
                "e215_id_at_original_difference": archived["paid"][original_first - 1] if original_first else None,
            })
        groups[row["condition"]].append(row)
    if stops:
        (ROOT / "incomplete.json").write_text(json.dumps(stops, indent=2) + "\n", encoding="utf-8")
        raise ValueError(f"Found incomplete histories. See incomplete.json. Stops: {len(stops)}")
    assert len(hashes) == 72
    for rows in groups.values():
        rows.sort(key=lambda row: row["cluster"])
        assert [row["cluster"] for row in rows] == list(range(N_STARTS))
    assert [r["start"] for r in groups["kerr"]] == [r["start"] for r in groups["coercivity"]]
    assert len(diagnostics) == len(failures)
    return groups, hashes, digest(frozen), inputs, digest(amendment), diagnostics


def paired_contrast(delta, paired_draws):
    lo, hi = np.quantile(delta[paired_draws].mean(axis=1), [TAIL, 1 - TAIL])
    return {
        "mean": float(delta.mean()), "simultaneous_95_percent_interval": [float(lo), float(hi)],
        "wins_ties_losses": [int((delta > 0).sum()), int((delta == 0).sum()), int((delta < 0).sum())],
    }


def describe_switch(info):
    prefix = [r["prefix_count"] for r in info]
    first = [r["first_property_count"] for r in info]
    divergence = [r["first_different_choice_count"] for r in info if r["first_different_choice_count"] is not None]
    moved = sum(r["moved_donors_at_switch"] for r in info)
    same_until_40 = len(info) - len(divergence)
    cost = np.array([r["mapping_cost_at_switch"] for r in info])
    return {
        "prefix_counts": prefix, "first_property_counts": first,
        "median_first_property_count": float(np.median(first)), "min_first_property_count": min(first),
        "max_first_property_count": max(first), "median_mapping_after_initialization": float(np.median(prefix) - 6),
        "n_positive_headroom_at_switch": sum(r["headroom_at_switch"] > 0 for r in info),
        "n_optimum_reached_before_switch": sum(r["headroom_at_switch"] == 0 for r in info),
        "mean_headroom_at_switch": float(np.mean([r["headroom_at_switch"] for r in info])),
        "median_headroom_at_switch": float(np.median([r["headroom_at_switch"] for r in info])),
        "mean_ei_regret_at_matched_prefix": float(np.mean([r["ei_regret_at_matched_prefix"] for r in info])),
        "mean_mapping_cost_at_switch": float(cost.mean()),
        "median_mapping_cost_at_switch": float(np.median(cost)),
        "mean_mapping_gain_at_switch": float(-cost.mean()),
        "median_mapping_gain_at_switch": float(-np.median(cost)),
        "prefix_ei_switch_wins_ties_losses_vs_ei": [int((cost < 0).sum()), int((cost == 0).sum()), int((cost > 0).sum())],
        "switch_partition_changes": sum(r["partition_changed_at_switch"] for r in info),
        "switch_choice_changes": sum(r["different_choice_at_switch"] for r in info),
        "switch_candidate_set_changes": sum(r["switch_candidate_set_changed"] for r in info),
        "intact_choice_eligible_in_reassigned": sum(r["intact_choice_eligible_in_reassigned"] for r in info),
        "reassigned_choice_eligible_in_intact": sum(r["reassigned_choice_eligible_in_intact"] for r in info),
        "switch_choice_changes_with_headroom": sum(r["different_switch_choice_with_headroom"] for r in info),
        "switch_donor_rows_moved": moved, "switch_donor_rows_available": sum(prefix),
        "n_ever_diverged": len(divergence), "n_unchanged_until_40": same_until_40,
        "n_diverged_before_optimum": sum(r["diverged_before_optimum"] for r in info),
        "n_first_diverged_later_than_switch": sum(r["first_different_choice_count"] is not None and
                                                r["first_different_choice_count"] > r["first_property_count"] for r in info),
        "median_first_divergent_measurement_among_changed": float(np.median(divergence)) if divergence else None,
        "n_prefix_ei_ever_diverged_from_cameo": sum(r["first_different_choice_count_vs_prefix_ei"] is not None for r in info),
        "n_different_by_count": [sum(t <= c for t in divergence) for c in COUNTS.tolist()],
    }


def archive_sensitivity(rows, curves, metrics, draws):
    """Substitute retained E215 intact trajectories in each CAMEO contrast."""
    differences = []
    for row in rows:
        prior = row["e215_cameo"]["paid"]
        replay = row["cameo"]["paid"]
        count = first_difference(prior, replay)
        if count is not None:
            assert count > row["first_property_count"]
            differences.append({"panel": row["id"], "count": count,
                                "e215_id": prior[count - 1], "e218_id": replay[count - 1]})
    reference = metrics["e215_cameo"]
    archived_curve = curves["e215_cameo"]
    replacement = {**metrics, "cameo": reference}
    return {
        "n_exact_paths": len(rows) - len(differences), "n_different_paths": len(differences),
        "n_different_final_best": int(np.count_nonzero(archived_curve[:, -1] != curves["cameo"][:, -1])),
        "first_differences": differences,
        "cameo": {"mean_regret": archived_curve.mean(axis=0).tolist(),
                  **{name: float(values.mean()) for name, values in reference.items()},
                  "exact_optimum_by_count": (archived_curve == 0).sum(axis=0).tolist(),
                  "exact_optimum_by_20": int((archived_curve[:, 20-6] == 0).sum()),
                  "exact_optimum_by_40": int((archived_curve[:, -1] == 0).sum())},
        "contrasts": {a + "_minus_" + b: {name: paired_contrast(replacement[a][name] - replacement[b][name], draws)
                                           for name in ENDPOINTS} for a, b, _ in COMPARISONS},
    }


def summarize():
    groups, hashes, registration, inputs, amendment, diagnostics = load_results()
    draws = np.random.default_rng(SEED).integers(0, N_STARTS, size=(DRAWS, N_STARTS))
    summary = {
        "experiment": 218, "registration_sha256": registration, "trace_hashes": hashes, "recipe_counts": COUNTS.tolist(),
        "amendment_sha256": amendment, "replay_diagnostics": diagnostics,
        "native_solver_note": "The native graph cut can randomize expansion order independently of the matched MATLAB state. Choice changes can include native variation. The E215 substitution is a sensitivity check on the same starts.",
        "uncertainty": {"seed": SEED, "draws": DRAWS, "paired_starts_per_objective": N_STARTS,
                        "simultaneous_contrasts": FAMILY, "quantiles": [TAIL, 1 - TAIL],
                        "method": "Matched bootstrap percentile limits, Bonferroni adjustment. Shared start-index draws across objectives.",
                        "gain_direction": "First policy regret minus second policy regret. Positive favors the second policy."},
        "experimental_objectives": {},
    }
    records = []
    for key, (label, unit) in OBJECTIVES.items():
        rows = groups[key]
        target = inputs[rows[0]["family"]][:, rows[0]["world"]]
        values = {arm: [] for arm in [*POLICIES, "e215_cameo"]}
        details = []
        for row in rows:
            assert row["n"] == len(target) and row["family"] == rows[0]["family"] and row["world"] == rows[0]["world"]
            curves = {arm: evaluate(row, arm, target) for arm in values}
            assert len(set(curve[0] for curve in curves.values())) == 1
            details.append(diagnose(row, curves))
            for arm in values:
                values[arm].append(curves[arm])
        curves = {arm: np.stack(runs) for arm, runs in values.items()}
        metrics = {arm: {name: curve[:, (COUNTS >= first) & (COUNTS <= last)].mean(axis=1)
                         for name, (first, last) in ENDPOINTS.items()} for arm, curve in curves.items()}
        gains = {a + "_minus_" + b: {endpoint: metrics[a][endpoint] - metrics[b][endpoint] for endpoint in ENDPOINTS}
                 for a, b, _ in COMPARISONS}
        for endpoint in ENDPOINTS:
            np.testing.assert_allclose(gains["ei_minus_prefix_ei"][endpoint] + gains["prefix_ei_minus_cameo"][endpoint],
                                       gains["ei_minus_cameo"][endpoint], rtol=1e-12, atol=1e-12)
        summary["experimental_objectives"][key] = {
            "title": label, "unit": unit, "n": len(rows), "minimum": float(target.min()), "maximum": float(target.max()),
            "policies": {arm: {"mean_regret": curve.mean(axis=0).tolist(),
                               **{endpoint: float(value.mean()) for endpoint, value in metrics[arm].items()},
                               "exact_optimum_by_count": (curve == 0).sum(axis=0).tolist(),
                               "exact_optimum_by_20": int((curve[:, 20-6] == 0).sum()),
                               "exact_optimum_by_40": int((curve[:, -1] == 0).sum())}
                         for arm, curve in curves.items() if arm in POLICIES},
            "contrasts": {name: {endpoint: paired_contrast(delta, draws) for endpoint, delta in estimates.items()}
                          for name, estimates in gains.items()},
            "mechanism": describe_switch(details),
            "archive_sensitivity": archive_sensitivity(rows, curves, metrics, draws),
        }
        for i, row in enumerate(rows):
            record = {"objective": key, "unit": unit, "panel": row["id"], "cluster": row["cluster"], **details[i]}
            difference = first_difference(row["e215_cameo"]["paid"], row["cameo"]["paid"])
            record["e215_first_difference_count"] = difference
            record["e215_first_different_id"] = row["e215_cameo"]["paid"][difference - 1] if difference else None
            record["e218_first_different_id"] = row["cameo"]["paid"][difference - 1] if difference else None
            for arm in values:
                record.update({f"{arm}_{endpoint}": float(value[i]) for endpoint, value in metrics[arm].items()})
                for count in (20, 40):
                    record[f"{arm}_exact_optimum_by_{count}"] = int(curves[arm][i, count - 6] == 0)
            for name, windows in gains.items():
                record.update({f"{name}_{endpoint}": float(value[i]) for endpoint, value in windows.items()})
            records.append(record)
    with (ROOT / "paired.csv").open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    (ROOT / "campaign-summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                                                encoding="utf-8")
    return summary


def render(summary):
    """Show all campaign means and the paired effect of each stage in physical units."""
    colors = ["#94501c", "#2468ad", "#067254", "#8d4e9e"]
    styles = ["-", (0, (4, 2)), "-", (0, (2, 2))]
    markers = ["o", "s", "^", "D"]
    fig, axes = plt.subplots(2, 3, figsize=(14, 8.4), gridspec_kw={"height_ratios": [1, 1.32]})
    fig.subplots_adjust(left=.155, right=.975, bottom=.115, top=.837, wspace=.29, hspace=.44)
    fig.text(.025, .961, "Does property search recover the cost of mapping?", fontsize=18, weight="bold", color="#173353")
    handles = []
    for col, objective in enumerate(summary["experimental_objectives"].values()):
        ax, paired = axes[:, col]
        for panel in (ax, paired):
            panel.spines[["top", "right", "left"]].set_visible(False)
            panel.spines["bottom"].set_color("#c1cbd2")
            panel.tick_params(length=0, pad=5, labelsize=9)
            panel.set_axisbelow(True)
        ax.set_title(objective["title"], fontweight="bold", fontsize=13, pad=8)
        ax.axvspan(10, 20, color="#f0f3f6", lw=0)
        for (mode, label), color, style in zip(POLICIES.items(), colors, styles):
            means = objective["policies"][mode]["mean_regret"]
            line, = ax.plot(COUNTS, means, lw=2.15, color=color, linestyle=style, label=label)
            if col == 0:
                handles.append(line)
        ax.set(xlim=(6, 40), ylim=(0, None), xticks=[6, 10, 15, 20, 25, 30, 35, 40],
               xlabel="Measurements including six initial recipes", ylabel=f"Mean regret ({objective['unit']})")
        ax.grid(axis="y", color="#dce4e9", lw=.7)
        paired.axvline(0, lw=1.1, color="#486078")
        paired.grid(axis="x", lw=.6, color="#e0e7ef")
        y_ticks, labels = [], []
        for i, (endpoint, window) in enumerate(ENDPOINTS.items()):
            y_start = i * 5
            caption = "At 40" if window[0] == window[1] else f"Mean at {window[0]}–{window[1]}"
            paired.text(.01, y_start - .95, caption, transform=paired.get_yaxis_transform(),
                        color="#354e69", fontsize=9, weight="bold", va="center")
            for j, (a, b, label) in enumerate(COMPARISONS):
                estimate = objective["contrasts"][a + "_minus_" + b][endpoint]
                y = y_start + j
                y_ticks.append(y)
                labels.append(label)
                low, high = estimate["simultaneous_95_percent_interval"]
                paired.hlines(y, low, high, lw=1.8, color=colors[j])
                paired.scatter(estimate["mean"], y, marker=markers[j], s=39, edgecolors="white", linewidths=.7,
                               color=colors[j], zorder=3)
        paired.set_ylim(y_ticks[-1] + .6, -1.7)
        paired.set_yticks(y_ticks, labels if col == 0 else [""] * len(labels))
        paired.xaxis.set_major_locator(MaxNLocator(5))
        paired.set_xlabel(f"Paired gain ({objective['unit']})")
    fig.legend(handles=handles, ncol=4, frameon=False, loc="upper center",
               bbox_to_anchor=(.55, .937), fontsize=10.5, handlelength=3.4)
    fig.text(.025, .043, "Lower regret is better. Positive gains favor mapping, regional search, intact XRD pairing and full CAMEO, respectively.",
             fontsize=10, color="#203d56")
    fig.text(.025, .017, "Each objective uses 24 matched starts. Bars show Bonferroni-adjusted 95% bootstrap intervals across 36 comparisons.",
             fontsize=9.5, color="#3e5871")
    fig.savefig(ROOT / "regret.png", dpi=175, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight", action="store_true", help="Check the registered source inputs only.")
    args = parser.parse_args()
    preflight()
    if not args.preflight:
        render(summarize())
        print("Wrote campaign-summary.json, paired.csv and regret.png.")
