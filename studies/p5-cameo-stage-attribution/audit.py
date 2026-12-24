"""Independent E218 paired-history, archive and regret comparison checks."""

import argparse
import csv
from hashlib import file_digest, sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.io import loadmat
from scipy.spatial.distance import cdist
from scipy.spatial import Voronoi
from scipy.sparse.csgraph import connected_components


HERE = Path(__file__).resolve().parent
E215 = HERE.parents[2] / "Agentic-Research-Workspace/P5/artifacts/p5-experiment-0215-p5-cameo-experimental-boundaries.zip"
E215_DIGEST = "ad2aa7bae82df54942e084d0052ae27f87c0a7a9be379788162de25999664222"
UPSTREAM = HERE.parent / "p5-cameo-upstream"
ROOT = "studies/p5-cameo-experimental-boundaries/"
FAMILIES = ("feconi-measured", "bicuv-measured")
TARGETS = ("kerr", "coercivity", "photocurrent")
ARMS = ("ei", "prefix_ei", "cameo", "reassigned")
CONTRASTS = (("ei", "prefix_ei"), ("prefix_ei", "cameo"), ("reassigned", "cameo"), ("ei", "cameo"))
WINDOWS = {"mean_10_to_20": (10, 20), "mean_13_to_20": (13, 20), "mean_40": (40, 40)}


def digest(path):
    with path.open("rb") as file:
        return file_digest(file, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def close(actual, reference):
    np.testing.assert_allclose(actual, reference, rtol=1e-12, atol=1e-12, equal_nan=False)


def verified_geometry(composition):
    # The public author's graph uses tern2cart on the 2nd and 3rd closed fractions.
    coordinates = np.column_stack([composition[:, 1] + .5 * composition[:, 2],
                                   np.sqrt(3) / 2 * composition[:, 2]])
    assert np.linalg.matrix_rank(coordinates - coordinates.mean(axis=0)) == 2
    distances = cdist(coordinates, coordinates)
    radii = 1.2 * np.sort(distances, axis=1)[:, 10]
    graph = np.zeros_like(distances, dtype=bool)
    # MATLAB's voronoi routine tests intersections of two cell vertex sets.
    diagram = Voronoi(coordinates)
    vertices = [set(diagram.regions[i]) for i in diagram.point_region]
    for i, j in zip(*np.triu_indices(len(coordinates), 1), strict=True):
        if len(vertices[i] & vertices[j]) == 2 and distances[i, j] <= min(radii[i], radii[j]):
            graph[i, j] = graph[j, i] = True
    assert connected_components(graph, directed=False, return_labels=False) == 1
    return int(graph.sum() // 2)


def bind_archive(source, upstream=None):
    assert digest(source) == E215_DIGEST
    roster = read(HERE / "panels.json")
    assert roster["experiment"] == 218 and roster["e215_sha256"] == E215_DIGEST
    panels, records, arrays, sources = [], [], {}, {}
    with ZipFile(source) as archive:
        assert archive.testzip() is None
        def load(name):
            return json.loads(archive.read(ROOT + name))

        author = load("direct/generated/source_receipt.json")
        assert author["release"] == roster["controller"] == "f4f1ef44a4f9dcb8fd8adba2edbcd91fd10feab3"
        assert author["sources_sha256"] == roster["upstream_hashes"]
        if upstream is not None:
            for name, stamp in author["sources_sha256"].items():
                assert digest(upstream / name) == stamp, name
        for name in ("cameo_author_settings.m", "cameo_author_loop.m"):
            assert sha256(archive.read(ROOT + "direct/generated/" + name)).hexdigest() == author["generated_sha256"][name]
        for library, prefix, n, bins, verifier, seed in (
            (FAMILIES[0], "", 921, 89, "independent-audit.json", 2026122401),
            (FAMILIES[1], "bicuv-campaign/", 288, 864, "bicuv-independent-audit.json", 2026122402),
        ):
            reg = load(prefix + "registration.json")
            parent = load(verifier)
            assert parent["status"] == "verified" and not parent["native_stops"]
            assert sha256(archive.read(ROOT + prefix + "registration.json")).hexdigest() == parent["registration_sha256"]
            for part in ("public", "evaluator"):
                filename = f"{library}-{part}.mat"
                content = archive.read(ROOT + prefix + filename)
                assert sha256(content).hexdigest() == digest(HERE / filename) == reg["file_sha256"][filename]
                assert digest(HERE / filename) == roster["file_sha256"][filename]
            public = loadmat(HERE / (library + "-public.mat"))
            evaluator = loadmat(HERE / (library + "-evaluator.mat"))
            assert {k for k in public if not k.startswith("_")} == {"composition", "spectral_axis"}
            x, axis, y, scans = public["composition"], public["spectral_axis"].ravel(), evaluator["target"], evaluator["spectra"]
            assert x.shape == (n, 3) and np.unique(x, axis=0).shape == x.shape and np.all(x >= 0)
            close(x.sum(axis=1), 1)
            assert axis.shape == (bins,) and (np.diff(axis) > 0).all()
            assert y.shape == (n, 2 if not prefix else 1) and scans.shape == (n, bins, y.shape[1])
            assert np.isfinite(y).all() and np.isfinite(scans).all() and (np.linalg.norm(scans, axis=1) > 0).all()
            if not prefix:
                np.testing.assert_array_equal(scans[:, :, 0], scans[:, :, 1])
            else:
                with np.load(BytesIO(archive.read(ROOT + "bicuv/bicuv_campaign.npz")), allow_pickle=False) as source_data:
                    assert source_data["sample_no"].tolist() == reg["sample_no"]
                    assert len(set(reg["sample_no"])) == n
                    close(source_data["composition"], x)
                    close(source_data["spectra"], scans[:, :, 0])
                    close(source_data["target"].reshape(-1), y[:, 0])
            edges = verified_geometry(x)
            assert edges == parent["native_graph_edges"]
            rng = np.random.default_rng(seed)
            starts = [sorted((rng.choice(n, size=6, replace=False) + 1).tolist()) for _ in range(24)]
            rng_seeds = rng.integers(1, 2**31 - 1, size=(24, 2))
            arrays[library] = x, y, scans
            sources[library] = {"sites": n, "connected_native_edges": edges, "spectral_bins": bins,
                                "start_seed": seed, "distinct_initial_sets": len(set(map(tuple, starts)))}
            for original in reg["panels"]:
                i = len(panels)
                filename = f"panel-{original['id']:02d}.json"
                blob = archive.read(ROOT + prefix + "results/" + filename)
                assert sha256(blob).hexdigest() == parent["trace_sha256"][filename]
                assert (HERE / "original" / f"panel-{i:02d}.json").read_bytes() == blob
                recorded = json.loads(blob)
                panel = dict(original, id=i)
                assert roster["panels"][i] == panel and panel["condition"] == TARGETS[i // 24]
                assert panel["cluster"] == i % 24 and panel["start"] == starts[i % 24]
                assert panel["cameo_seed"] == rng_seeds[i % 24, 0] and panel["budget"] == 40
                assert panel["family"] == library and panel["initial_count"] == 6
                assert recorded["native_graph_edges"] == edges
                for arm in ("cameo", "ei"):
                    validate_path(recorded[arm], panel, y[:, panel["world"]])
                switch = recorded["cameo"]["property_steps"]
                assert len(switch) == 34 and switch == sorted(switch) and any(switch)
                assert roster["source_panels"][str(i)]["prefix_count"] == 6 + switch.index(True)
                panels.append(panel)
                records.append(recorded)
    assert len(panels) == len(roster["panels"]) == 72
    assert all(records[i]["cameo"]["paid"][:6 + records[i]["cameo"]["property_steps"].index(True)] ==
               records[i+24]["cameo"]["paid"][:6 + records[i+24]["cameo"]["property_steps"].index(True)] for i in range(24))
    return panels, records, arrays, sources


def validate_path(row, panel, y):
    ids = row["paid"]
    assert len(set(ids)) == len(ids) == 40 and ids[:6] == panel["start"]
    assert all(type(name) is int and 1 <= name <= len(y) for name in ids)
    assert row["status"] == "complete" and not row["failure_id"] and not row["failure_message"]
    samples = y[np.asarray(ids) - 1]
    close(row["observed"], samples)
    return float(y.max()) - np.maximum.accumulate(samples)[5:]


def donor_map(paid, x):
    # Scan edges globally by distance, then smaller and larger site ID.
    x = x / x.sum(axis=1, keepdims=True)
    left, right = np.triu_indices(len(paid), k=1)
    differences = x[paid[left] - 1] - x[paid[right] - 1]
    distances = np.sqrt((differences ** 2).sum(axis=1))
    result = paid.copy()
    for pos in np.argsort(distances, kind="stable"):
        i, j = left[pos], right[pos]
        if result[i] == paid[i] and result[j] == paid[j]:
            result[i], result[j] = paid[j], paid[i]
    return result


def adjusted_fmi(previous, current):
    # Each previous cluster takes the most frequent current class, breaking ties
    # by smallest class. Compute pair counts without forming n by n matrices.
    width = int(max(previous.max(), current.max())) + 1
    table = np.zeros((width, width), dtype=int)
    np.add.at(table, (previous, current), 1)
    matched = table.argmax(axis=1)[previous]
    table.fill(0)
    np.add.at(table, (matched, current), 1)

    def pairs(counts):
        return int(np.sum(counts * (counts - 1)) // 2)

    return pairs(table) / np.sqrt(pairs(table.sum(axis=0)) * pairs(table.sum(axis=1)))


def same_groups(a, b):
    mapping = set(zip(a.tolist(), b.tolist(), strict=True))
    return len(set(a)) == len(mapping) == len(set(b))


def wtl(gains):
    return [int(np.sum(gains > 0)), int(np.sum(gains == 0)), int(np.sum(gains < 0))]


def verify_summary(summary, panels, curves, events, archived=False):
    assert summary["recipe_counts"] == list(range(6, 41))
    assert set(summary["experimental_objectives"]) == set(TARGETS)
    draws = np.random.default_rng(21801).integers(24, size=(50000, 24))
    q = 0.05 / 72
    assert summary["uncertainty"]["draws"] == 50000 and summary["uncertainty"]["seed"] == 21801
    close(summary["uncertainty"]["quantiles"], [q, 1 - q])
    estimates = {}
    for index, target in enumerate(TARGETS):
        block = slice(index * 24, index * 24 + 24)
        assert [p["cluster"] for p in panels[block]] == list(range(24))
        report = summary["experimental_objectives"][target]
        assert report["n"] == 24
        arms = {name: np.stack([run[name] for run in curves[block]]) for name in ARMS}
        if archived:
            sensitivity = report["archive_sensitivity"]
            original = np.stack([run["archived_native"] for run in curves[block]])
            differences = [r["archive_difference"] for r in events[block] if r["archive_difference"]]
            assert sensitivity["n_exact_paths"] == 24 - len(differences)
            assert sensitivity["n_different_paths"] == len(differences)
            assert sensitivity["n_different_final_best"] == int(np.sum(original[:, -1] != arms["cameo"][:, -1]))
            assert sensitivity["first_differences"] == differences
            arms["cameo"] = original
            report = {"contrasts": sensitivity["contrasts"],
                      "policies": dict(report["policies"], cameo=sensitivity["cameo"])}
        summaries = {}
        for name, history in arms.items():
            statistics = report["policies"][name]
            close(statistics["mean_regret"], history.mean(axis=0))
            hits = np.count_nonzero(history == 0, axis=0)
            assert statistics["exact_optimum_by_count"] == hits.tolist()
            for count in (20, 40):
                assert statistics[f"exact_optimum_by_{count}"] == hits[count - 6]
            for code, (left, right) in WINDOWS.items():
                means = history[:, left - 6:right - 5].mean(axis=1)
                summaries[name, code] = means
                close(statistics[code], means.mean())
        close(arms["ei"] - arms["cameo"],
              (arms["ei"] - arms["prefix_ei"]) + (arms["prefix_ei"] - arms["cameo"]))
        assert set(report["contrasts"]) == {a + "_minus_" + b for a, b in CONTRASTS}
        for a, b in CONTRASTS:
            label = a + "_minus_" + b
            for code in WINDOWS:
                gain = summaries[a, code] - summaries[b, code]
                bootstrap = np.take(gain, draws).sum(axis=1) / 24
                lo, hi = np.percentile(bootstrap, [q * 100, (1 - q) * 100])
                row = report["contrasts"][label][code]
                close(row["mean"], gain.mean())
                assert row["wins_ties_losses"] == wtl(gain)
                close(row["simultaneous_95_percent_interval"], [lo, hi])
                estimates[f"{target}/{label}/{code}"] = [float(gain.mean()), float(lo), float(hi)]
        if not archived:
            verify_diagnostics(report["mechanism"], events[block], arms)
    assert len(estimates) == 36
    return estimates


def verify_diagnostics(reported, events, arms):
    prefix = np.asarray([event["prefix_count"] for event in events])
    idx = (np.arange(24), prefix - 6)
    headroom = arms["cameo"][idx]
    immediate = arms["ei"][idx]
    cost = headroom - immediate
    times = np.asarray([event["difference"] for event in events])
    changed = times[times <= 40]
    expected = {
        "prefix_counts": prefix.tolist(),
        "first_property_counts": (prefix + 1).tolist(),
        "median_first_property_count": np.median(prefix + 1),
        "min_first_property_count": min(prefix + 1),
        "max_first_property_count": max(prefix + 1),
        "median_mapping_after_initialization": np.median(prefix) - 6,
        "n_positive_headroom_at_switch": sum(headroom > 0),
        "n_optimum_reached_before_switch": sum(headroom == 0),
        "mean_headroom_at_switch": headroom.mean(),
        "median_headroom_at_switch": np.median(headroom),
        "mean_ei_regret_at_matched_prefix": immediate.mean(),
        "mean_mapping_cost_at_switch": cost.mean(),
        "median_mapping_cost_at_switch": np.median(cost),
        "mean_mapping_gain_at_switch": (-cost).mean(),
        "median_mapping_gain_at_switch": np.median(-cost),
        "prefix_ei_switch_wins_ties_losses_vs_ei": wtl(-cost),
        "switch_choice_changes": sum(times == prefix + 1),
        "switch_choice_changes_with_headroom": sum((times == prefix + 1) & (headroom > 0)),
        "switch_donor_rows_moved": sum(prefix - prefix % 2),
        "switch_donor_rows_available": sum(prefix),
        "n_ever_diverged": len(changed),
        "n_unchanged_until_40": 24 - len(changed),
        "n_diverged_before_optimum": sum(t <= 40 and arms["cameo"][i, t - 7] > 0 for i, t in enumerate(times)),
        "n_first_diverged_later_than_switch": sum((times <= 40) & (times > prefix + 1)),
        "n_different_by_count": [sum(times <= t) for t in range(6, 41)],
    }
    for key in ("switch_partition_changes", "switch_candidate_set_changes", "intact_choice_eligible_in_reassigned",
                "reassigned_choice_eligible_in_intact", "n_prefix_ei_ever_diverged_from_cameo"):
        expected[key] = sum(event[key] for event in events)
    for key, value in expected.items():
        close(reported[key], value)
    median = reported["median_first_divergent_measurement_among_changed"]
    if changed.size:
        close(median, np.median(changed))
    else:
        assert median is None


def verify_paired_table(panels, curves, events):
    path = HERE / "paired.csv"
    with path.open(encoding="utf-8-sig", newline="") as stream:
        table = list(csv.DictReader(stream))
    assert len(table) == len(panels) == 72
    for panel, history, event, record in zip(panels, curves, events, table, strict=True):
        assert int(record["panel"]) == panel["id"] and int(record["cluster"]) == panel["cluster"]
        assert record["objective"] == panel["condition"]
        count = event["prefix_count"]
        headroom = history["cameo"][count - 6]
        immediate = history["ei"][count - 6]
        assert int(record["prefix_count"]) == count and int(record["first_property_count"]) == count + 1
        close(float(record["headroom_at_switch"]), headroom)
        close(float(record["ei_regret_at_matched_prefix"]), immediate)
        close(float(record["mapping_cost_at_switch"]), headroom - immediate)
        assert int(record["moved_donors_at_switch"]) == count - count % 2
        assert int(record["partition_changed_at_switch"]) == event["switch_partition_changes"]
        assert int(record["switch_candidate_set_changed"]) == event["switch_candidate_set_changes"]
        assert int(record["different_choice_at_switch"]) == (event["difference"] == count + 1)
        assert int(record["first_different_choice_count"] or 41) == event["difference"]
        assert int(record["mapping_after_initialization"]) == count - 6
        for field in ("intact_choice_eligible_in_reassigned", "reassigned_choice_eligible_in_intact"):
            assert int(record[field]) == event[field]
        assert int(record["different_switch_choice_with_headroom"]) == (event["difference"] == count + 1 and headroom > 0)
        assert int(record["diverged_before_optimum"]) == (event["difference"] <= 40 and
                                                         history["cameo"][event["difference"] - 7] > 0)
        assert int(record["first_different_choice_count_vs_prefix_ei"] or 41) == event["first_vs_delayed"]
        assert int(record["first_different_choice_count_vs_immediate_ei"] or 41) == event["first_vs_immediate"]
        archive = event["archive_difference"]
        for key, field in (("e215_first_difference_count", "count"), ("e215_first_different_id", "e215_id"),
                           ("e218_first_different_id", "e218_id")):
            assert record[key] == (str(archive[field]) if archive else "")
        for code, (a, b) in WINDOWS.items():
            means = {name: curve[a - 6:b - 5].mean() for name, curve in history.items()}
            for name, value in means.items():
                source = "e215_cameo" if name == "archived_native" else name
                close(float(record[f"{source}_{code}"]), value)
                for mark in (20, 40):
                    assert int(record[f"{source}_exact_optimum_by_{mark}"]) == (history[name][mark - 6] == 0)
            for left, right in CONTRASTS:
                close(float(record[f"{left}_minus_{right}_{code}"]), means[left] - means[right])
    return digest(path)


def check_maps(row, name, x, pivot):
    path = row[name]
    paid = path["paid"]
    groups = np.asarray(path["partitions"])
    assert groups.shape == (34, len(x)) and groups.dtype.kind in "iu"
    assert groups.min() >= 0 and groups.max() <= len(x)
    assert np.asarray(path["rng_before"]).shape == (34, 625)
    assert path["property_steps"] == [False] * pivot + [True] * (34 - pivot)
    switched = False
    for t, labels in enumerate(groups):
        committed = np.sort(paid[:t + 6])
        remaining = np.ones(len(x), dtype=bool)
        remaining[committed - 1] = False
        moved = name == "reassigned" and t >= pivot
        donors = donor_map(committed, x) if moved else committed
        assert path["donors"][t] == donors.tolist(), (row["id"], name, t, "donors")
        assert path["donor_count"][t] == int(np.count_nonzero(committed != donors))
        assert path["phase_regions"][t] == len(set(labels))
        statistic = 0. if t < 4 else adjusted_fmi(groups[t - 4], labels)
        close(path["switch_statistic"][t], statistic)
        if name == "cameo":
            switched |= t >= 5 and statistic >= .8
            assert switched == (t >= pivot)
        query = paid[t + 6]
        if t < pivot:
            assert path["phase_query"][t] == query
            assert path["property_region"][t] is None and path["selected_score"][t] is None
            assert not path["property_candidates"][t] and not path["candidate_scores"][t]
        else:
            region = path["property_region"][t]
            eligible = np.flatnonzero((labels == region) & remaining) + 1
            ids = np.atleast_1d(path["property_candidates"][t])
            scores = np.atleast_1d(path["candidate_scores"][t])
            np.testing.assert_array_equal(ids, eligible)
            assert len(eligible) == len(scores) > 0 and np.all(np.isfinite(scores))
            assert query == ids[scores.argmax()]
            close(path["selected_score"][t], max(scores))
    return groups


def verify_panel(row, panel, original, arrays, amended=False):
    x, y, scans = arrays[panel["family"]]
    assert all(row[k] == panel[k] for k in ("id", "family", "condition", "cluster", "world", "start", "budget", "cameo_seed"))
    assert row["n"] == len(x) and row["native_graph_edges"] == original["native_graph_edges"]
    assert row["matlab"] == original["matlab"] and row["mex"] == original["mex"]
    outcomes = {a: validate_path(row[a], panel, y[:, panel["world"]]) for a in ARMS}
    native, perturbed = row["cameo"], row["reassigned"]
    assert row["ei"]["paid"] == original["ei"]["paid"]
    parent = original["cameo"]
    outcomes["archived_native"] = validate_path(parent, panel, y[:, panel["world"]])
    pivot = original["cameo"]["property_steps"].index(True)
    count = 6 + pivot
    first_change = next((i for i, (a, b) in enumerate(zip(parent["paid"], native["paid"]), 1) if a != b), None)
    mismatch = None
    if first_change is not None:
        assert amended and first_change > count + 1
        mismatch = {"panel": panel["id"], "count": first_change, "e215_id": parent["paid"][first_change - 1],
                    "e218_id": native["paid"][first_change - 1]}
    assert native["property_steps"] == parent["property_steps"]
    for key in ("property_region", "phase_regions"):
        end = pivot if amended else 34
        assert native[key][:end] == parent[key][:end]
    assert count == row["prefix_count"] and count + 1 == row["first_property_count"]
    prefix = native["paid"][:count]
    for arm in ("reassigned", "prefix_ei"):
        assert row[arm]["paid"][:count] == prefix
    scores = row["prefix_ei"]["selected_score"]
    assert scores[:pivot] == [None] * pivot and len(scores) == 34
    assert all(np.isfinite(score) and score >= -1e-12 for score in scores[pivot:])
    for key in ("rng_before", "phase_query", "switch_statistic", "partitions"):
        through = pivot + int(key == "rng_before")
        assert native[key][:through] == perturbed[key][:through]
    left = check_maps(row, "cameo", x, pivot)
    right = check_maps(row, "reassigned", x, pivot)
    left_sites = set(np.atleast_1d(native["property_candidates"][pivot]))
    right_sites = set(np.atleast_1d(perturbed["property_candidates"][pivot]))
    def divergence(other):
        differing = np.flatnonzero(np.asarray(native["paid"]) != row[other]["paid"])
        return int(differing[0]) + 1 if differing.size else 41

    first = divergence("reassigned")
    event = {
        "archive_difference": mismatch,
        "prefix_count": count, "difference": first,
        "first_vs_delayed": divergence("prefix_ei"), "first_vs_immediate": divergence("ei"),
        "switch_partition_changes": not same_groups(left[pivot], right[pivot]),
        "switch_candidate_set_changes": left_sites != right_sites,
        "intact_choice_eligible_in_reassigned": native["paid"][count] in right_sites,
        "reassigned_choice_eligible_in_intact": perturbed["paid"][count] in left_sites,
        "n_prefix_ei_ever_diverged_from_cameo": divergence("prefix_ei") <= 40,
    }
    return outcomes, event


def verify_registration(upstream):
    seal = read(HERE / "registration.json")
    roster = read(HERE / "panels.json")
    for key, expected in roster.items():
        if key == "file_sha256":
            assert expected.items() <= seal[key].items()
        else:
            assert expected == seal[key]
    design = seal["protocol"]
    assert design["arms"] == list(ARMS) and design["primary_count"] == 40
    assert design["early_counts"] == [[10, 20], [13, 20]] and design["adjusted_contrasts"] == 36
    assert design["resamples"] == 50000 and design["seed"] == 21801
    assert read(HERE / "review.json")["design_sha256"] == digest(HERE / "DESIGN.md")
    assert "approved" in (HERE / "independent-review.md").read_text(encoding="utf-8").lower()
    for name, expected in seal["file_sha256"].items():
        assert digest(HERE / name) == expected, name
    if upstream:
        for name, expected in seal["upstream_hashes"].items():
            assert digest(upstream / name) == expected, name
    return digest(HERE / "registration.json")


def verify_amendment(folder):
    receipt = HERE / "registration-amendment.json"
    amendment = read(receipt)
    assert set(amendment["file_sha256"]) == {"AMENDMENT.md", "amendment-review.md", "registration.json",
                                             "resume_panel.m", "resume.py"}
    for name, expected in amendment["file_sha256"].items():
        assert digest(HERE / name) == expected, name
    for name, expected in amendment["prior_records"].items():
        assert digest(folder / name) == expected, name
    assert not list(folder.glob("*.diagnostic.json")), "Unresolved failure under amended worker."
    failed = {f.name for f in folder.glob("*.failed.json")}
    assert failed == {k for k in amendment["prior_records"] if k.endswith(".failed.json")}
    return digest(receipt), failed


def verify_attempt(file, panel, source, arrays, resumed):
    attempt = read(file)
    assert all(attempt[k] == panel[k] for k in ("id", "family", "condition", "cluster", "world", "start", "budget", "cameo_seed"))
    arm = attempt["cameo"]
    assert attempt["failed_arm"] == "cameo" and arm["failure_id"] == "E218:Replay" and arm["status"] == "native_stop"
    earlier = arm["paid"]
    truth = arrays[panel["family"]][1][:, panel["world"]]
    assert len(earlier) == len(set(earlier)) == 40 and all(1 <= i <= len(truth) for i in earlier)
    close(arm["observed"], truth[np.asarray(earlier) - 1])
    original = source["cameo"]["paid"]
    end = source["cameo"]["property_steps"].index(True) + 7
    assert earlier[:end] == original[:end]
    if resumed is None:
        return
    history = resumed["cameo"]["paid"]
    assert earlier[:end] == history[:end]
    archived_changes = np.flatnonzero(np.asarray(earlier) != original)
    resumed_changes = np.flatnonzero(np.asarray(earlier) != history)
    first = int(archived_changes[0]) if archived_changes.size else None
    next_change = int(resumed_changes[0]) if resumed_changes.size else None
    return {
        "panel": panel["id"], "file": file.name, "sha256": digest(file), "failure_message": arm["failure_message"],
        "n_different_ids_vs_resume": int(resumed_changes.size),
        "first_difference_vs_e215": None if first is None else first + 1,
        "first_difference_vs_resume": None if next_change is None else next_change + 1,
        "failed_id": None if next_change is None else earlier[next_change],
        "resume_id": None if next_change is None else history[next_change],
        "failed_id_at_e215_difference": None if first is None else earlier[first],
        "e215_id_at_original_difference": None if first is None else original[first],
    }


def run(args):
    if not __debug__:
        raise RuntimeError("Audit requires Python assertions.")
    panels, reference, arrays, sources = bind_archive(args.e215, args.upstream)
    registration = verify_registration(args.upstream)
    folder = HERE / "results"
    amendment, failures = verify_amendment(folder)
    report = {"experiment": 218, "registration_sha256": registration, "e215_sha256": E215_DIGEST,
              "sources": sources, "historical_paths_verified": 144}
    if args.preflight:
        print(json.dumps(report, indent=2))
        return
    report["amendment_sha256"] = amendment
    complete = {file.name for file in folder.glob("panel-*.json")} - failures
    required = {f"panel-{p['id']:02d}.json" for p in panels}
    assert complete <= required
    if not args.partial:
        assert complete == required, sorted(required - complete)
    traces, curves, events = {}, [], []
    diagnostics = []
    for panel, parent in zip(panels, reference, strict=True):
        name = f"panel-{panel['id']:02d}.json"
        path = folder / name
        failed = path.with_suffix(".failed.json")
        row = read(path) if name in complete else None
        if failed.name in failures:
            prior = verify_attempt(failed, panel, parent, arrays, row)
            if prior is not None:
                diagnostics.append(prior)
        if name not in complete:
            continue
        traces[name] = digest(path)
        try:
            history, event = verify_panel(row, panel, parent, arrays, amended=True)
        except Exception as problem:
            problem.add_note(name)
            raise
        curves.append(history)
        events.append(event)
    paths = len(curves) * len(ARMS)
    if args.partial:
        print(f"Verified {paths} paths from {len(curves)} currently available panels.")
        return
    assert len(curves) == 72 and paths == 288
    summary_file = HERE / "campaign-summary.json"
    report["verified_summary_sha256"] = digest(summary_file)
    summary = read(summary_file)
    assert summary["trace_hashes"] == traces and summary["registration_sha256"] == registration
    assert summary["amendment_sha256"] == amendment and summary["replay_diagnostics"] == diagnostics
    estimates = verify_summary(summary, panels, curves, events)
    sensitivity = verify_summary(summary, panels, curves, events, archived=True)
    report["verified_paired_csv_sha256"] = verify_paired_table(panels, curves, events)
    differences = [event["archive_difference"] for event in events if event["archive_difference"]]
    report.update({
        "status": "verified", "paths_verified": paths, "complete_panels": len(curves),
        "charged_recipes": 40 * paths, "initial_recipes": 6 * paths,
        "committed_adaptive_queries": 34 * paths, "native_stops": [], "replacement_starts": 0,
        "intact_replays_matched": len(curves) - len(differences), "archived_ei_matches": len(curves),
        "paid_histories_matching_through_first_property_choice": len(curves),
        "archived_path_disagreements": differences, "technical_replay_stops": diagnostics,
        "archived_sensitivity_contrasts_verified": len(sensitivity),
        "sensitivity_intervals_lower_and_upper_with_mean_first": sensitivity,
        "paired_switch_states_verified": len(curves), "donor_and_partition_checks": 68 * len(curves),
        "intact_first_property_counts": [event["prefix_count"] + 1 for event in events],
        "property_donor_permutations_checked": sum(40 - event["prefix_count"] for event in events),
        "full_partition_vectors_verified": 68 * len(curves),
        "phase_and_property_choices_checked": 68 * len(curves),
        "simultaneous_positive_intervals": [label for label, (_, lo, _) in estimates.items() if lo > 0],
        "simultaneous_negative_intervals": [label for label, (_, _, hi) in estimates.items() if hi < 0],
        "first_divergence_counts": [event["difference"] if event["difference"] <= 40 else None for event in events],
        "contrasts_verified": len(estimates), "paired_intervals_lower_and_upper_with_mean_first": estimates,
        "trace_hashes": traces, "audit_sha256": digest(HERE / "audit.py"),
    })
    destination = HERE / "independent-audit.json"
    destination.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Verified {paths} complete histories and {len(estimates)} paired contrasts. Receipt {digest(destination)}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--e215", type=Path, default=E215)
    cli.add_argument("--upstream", type=Path, default=UPSTREAM if UPSTREAM.is_dir() else None)
    modes = cli.add_mutually_exclusive_group()
    modes.add_argument("--preflight", action="store_true", help="Check frozen sources and all archived paths")
    modes.add_argument("--partial", action="store_true", help="Audit available traces without issuing a receipt")
    run(cli.parse_args())
