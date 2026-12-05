"""Summarize the eight completed P5 Phase 1 factory replay blocks."""
from collections import defaultdict
from itertools import combinations
import json
from statistics import mean, median

from sklearn.metrics import adjusted_rand_score

if __package__:
    from .p5_phase1_structure import CHARTER, CHECKPOINTS, MAP_IDS, METHODS, ROOT, SEEDS, STRATA, write_json
else:
    from p5_phase1_structure import CHARTER, CHECKPOINTS, MAP_IDS, METHODS, ROOT, SEEDS, STRATA, write_json

EFFECTS = ("nrmse", "geometry", "composition_geometry")


def read_blocks(root):
    events = [json.loads(line) for line in (root / "events.jsonl").read_text(encoding="utf-8").splitlines()]
    done = [event["step"] for event in events if event["type"] == "completed"]
    if done != list(range(1, 9)):
        raise ValueError("The fixed-schedule campaign must complete all eight blocks before scoring.")
    blocks = []
    for step in done:
        path = root / "steps" / f"{step:04d}" / "response.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        info = data["block"]
        expected = [info["block"] == step - 1, info["map"] == MAP_IDS[(step - 1) // 2],
                    info["history"] == (step - 1) % 2, data["measurement_id"] == f"{CHARTER}:{step}"]
        if not all(expected):
            raise ValueError(f"Incorrect response identity in {path}.")
        scheduled = {(n, method, seed) for n in CHECKPOINTS for method in METHODS
                     for seed in ((None,) if method == "pca" else SEEDS)}
        observed = {(row["checkpoint"], row["method"], row["seed"]) for row in data["fits"]}
        if observed != scheduled or len(data["fits"]) != len(scheduled):
            raise ValueError(f"Missing or duplicated fit in {path}.")
        blocks.append(data)
    return blocks


def complete_mean(values):
    return mean(values) if all(v is not None for v in values) else None


def map_metrics(blocks):
    averages = defaultdict(dict)
    raw = []
    for block in blocks:
        for record in block["fits"]:
            for view in ("query", "paired") if record["checkpoint"] == 40 else ("query",):
                for stratum in STRATA:
                    scores = record.get(view, {}).get(stratum, {}) if "fit_error" not in record else {}
                    raw.append(dict(map=block["block"]["map"], history=block["block"]["history"],
                                    checkpoint=record["checkpoint"], method=record["method"],
                                    seed=record["seed"], view=view, stratum=stratum, **scores))
        for n in CHECKPOINTS:
            for stratum in STRATA:
                raw.append(dict(map=block["block"]["map"], history=block["block"]["history"],
                                checkpoint=n, method="training_mean", seed=None, view="query",
                                stratum=stratum, **block["mean_spectrum"][str(n)][stratum]))
    by_history = defaultdict(list)
    for row in raw:
        key = tuple(row[field] for field in ("map", "checkpoint", "method", "view", "stratum", "history"))
        by_history[key].append(row)
    by_map = defaultdict(list)
    for key, rows in by_history.items():
        by_map[key[:-1]].append({metric: complete_mean([row.get(metric) for row in rows]) for metric in EFFECTS})
    for key, scores in by_map.items():
        averages[key[0]][key[1:]] = {metric: complete_mean([row[metric] for row in scores]) for metric in EFFECTS}
    return averages, raw


def cluster_evidence(blocks):
    pairs = [[row for row in block["fits"] if row["method"] == "pima_k3" and row["checkpoint"] == 40]
             for block in blocks]
    if any("query" not in row or "fit_error" in row for history in pairs for row in history):
        return None
    labels = [[row["query"]["labels"] for row in history] for history in pairs]
    within = [float(adjusted_rand_score(a, b)) for history in labels for a, b in combinations(history, 2)]
    across = [float(adjusted_rand_score(a, b)) for a, b in zip(*labels)]
    all_rows = [row["query"]["all"] for history in pairs for row in history]
    if any(row["external_ari"] is None for row in all_rows):
        return None
    return {
        "within_history_ari": within,
        "across_history_ari": across,
        "external_ari": [row["external_ari"] for row in all_rows],
        "cluster_counts": [row["cluster_counts"] for row in all_rows],
        "phase_counts": [row["phase_counts"] for row in all_rows],
        "coexistence": [row["query"]["coexistence"] for history in pairs for row in history],
    }


def gate_votes(maps, blocks):
    values = {}
    for map_id, scores in maps.items():
        def metric(method, stratum, metric_name, view="query"):
            return scores[(40, method, view, stratum)][metric_name]

        def compare(a, b, field, strata, test):
            pairs = [(metric(a, s, field), metric(b, s, field)) for s in strata]
            return None if any(v is None for p in pairs for v in p) else all(test(i, j) for i, j in pairs)

        def met(*results):
            return None if any(v is None for v in results) else all(results)

        def guard(a, b, strata=STRATA):
            return compare(a, b, "geometry", strata, lambda i, j: i >= j - 0.03)

        def spectral_win(a, b):
            return met(compare(a, b, "nrmse", ("all",), lambda i, j: i <= 0.90 * j),
                       compare(a, b, "nrmse", ("coexistence",), lambda i, j: i <= 1.05 * j))

        def within_five(a, b):
            return compare(a, b, "nrmse", STRATA, lambda i, j: i <= 1.05 * j)

        k3_comparators = ("pca", "pima_k1")
        clustering = cluster_evidence([b for b in blocks if b["block"]["map"] == map_id])
        stable_clusters = None
        if clustering is not None:
            stable_clusters = (
                median(clustering["within_history_ari"]) >= 0.70
                and median(clustering["across_history_ari"]) >= 0.70
                and min(clustering["external_ari"]) >= 0.50
                and all(min(counts) >= 3 for counts in clustering["cluster_counts"] + clustering["phase_counts"])
            )
        linear_geometry = [metric("pca", stratum, "geometry") for stratum in STRATA]
        composition_geometry = metric("pca", "all", "composition_geometry")
        k1_geometry = metric("pima_k1", "all", "geometry")
        geometry_gain = None if None in (k1_geometry, linear_geometry[0], composition_geometry) else (
            k1_geometry >= max(linear_geometry[0], composition_geometry) + 0.05
        )
        values[map_id] = {
            "k3_prediction": met(*(met(spectral_win("pima_k3", b), guard("pima_k3", b)) for b in k3_comparators)),
            "k3_clustering": met(stable_clusters, *(met(within_five("pima_k3", b), guard("pima_k3", b))
                                                    for b in k3_comparators)),
            "k1_prediction": met(spectral_win("pima_k1", "pca"), guard("pima_k1", "pca")),
            "k1_geometry": met(geometry_gain, within_five("pima_k1", "pca"),
                               guard("pima_k1", "pca", ("coexistence",))),
            "harder_benchmark": met(spectral_win("pca", "training_mean"), None if None in linear_geometry else (
                linear_geometry[0] >= 0.90 and linear_geometry[1] >= 0.80
            )),
            "cluster_evidence": clustering,
        }
    return values


def point(value):
    return f"{value:.4f}" if value is not None else "unscorable"


def summarize():
    root = ROOT / "runs" / "_campaigns" / CHARTER
    blocks = read_blocks(root)
    metrics, raw = map_metrics(blocks)
    votes = gate_votes(metrics, blocks)
    gates = {}
    for gate in next(iter(votes.values())):
        if gate == "cluster_evidence":
            continue
        row = [value[gate] for value in votes.values()]
        count, scorable = row.count(True), len(row) - row.count(None)
        gates[gate] = {"passing": count, "scorable": scorable,
                       "status": "pass" if count >= 3 else "inconclusive" if scorable < 3 else "miss"}
    recommendation = ("PIMA with three mixture components" if any(gates[k]["status"] == "pass"
                      for k in ("k3_prediction", "k3_clustering")) else
                      "PIMA with one Gaussian" if any(gates[k]["status"] == "pass"
                      for k in ("k1_prediction", "k1_geometry")) else "PCA plus ridge as the reference")
    details = []
    diagnostics = []
    for map_id, scores in metrics.items():
        for (n, method, view, stratum), result in scores.items():
            pca = scores.get((n, "pca", view, stratum))
            pca_gap = None if not pca or None in (pca["nrmse"], result["nrmse"]) else pca["nrmse"] - result["nrmse"]
            details.append(dict(map=map_id, checkpoint=n, method=method, view=view, stratum=stratum,
                                pca_minus_method_nrmse=pca_gap, **result))
            if n == 40 and view == "paired":
                query = scores[(n, method, "query", stratum)]
                shape = None if None in (query["geometry"], result["geometry"]) else result["geometry"] - query["geometry"]
                spectra = None if query["nrmse"] in (None, 0) or result["nrmse"] is None else (
                    1 - result["nrmse"] / query["nrmse"]
                )
                diagnostics.append(dict(map=map_id, method=method, stratum=stratum, paired_geometry_gain=shape,
                                        geometry_flag=None if shape is None else shape >= 0.10,
                                        paired_nrmse_relative_improvement=spectra,
                                        nrmse_flag=None if spectra is None else spectra >= 0.10))
    output = root / "phase1_summary"
    output.mkdir(exist_ok=True)
    write_json(output / "summary.json", dict(recommendation=recommendation, gates=gates, votes=votes,
                                              map_metrics=details, paired_view=diagnostics, fit_metrics=raw))
    lines = ["# P5 Phase 1 results", "", f"Follow-up recommendation: **{recommendation}**.", "",
             "Held-out composition-only XRD NRMSE, averaged equally across four maps.", "",
             "| Pairs | PCA plus ridge | PIMA K=1 | PIMA K=3 |", "| ---: | ---: | ---: | ---: |"]
    for n in CHECKPOINTS:
        values = [point(complete_mean([m[(n, method, "query", "all")]["nrmse"] for m in metrics.values()]))
                  for method in METHODS]
        lines.append(f"| {n} | " + " | ".join(values) + " |")
    lines += ["", "## Map votes", "", "| Gate | Passing | Scorable | Status |", "| --- | ---: | ---: | --- |"]
    for key, gate in gates.items():
        lines.append(f"| {key.replace('_', ' ')} | {gate['passing']} | {gate['scorable']} | {gate['status']} |")
    lines += ["", "See summary.json for paired comparisons, seed and history scores, and paired-view diagnostics."]
    (output / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(output / "summary.md")


if __name__ == "__main__":
    summarize()
