"""Validate the sealed replay receipts and calculate the registered study metrics."""

import argparse
import hashlib
import json
from pathlib import Path
import re

import numpy as np

from metrics import ARMS, CELLS, plot, summarize


FAMILY_COUNT = 64
COHORT_SIZE = 496


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def collect(registration, results):
    registration_sha = sha256(registration)
    reg = load(registration)
    if len(reg["families"]) != FAMILY_COUNT:
        raise ValueError("Incorrect number of registered families.")
    expected = [results / f"part-{i}.json" for i in range(16)]
    if set(expected) != set(results.glob("part-*.json")):
        raise ValueError("Expected the complete set of 16 registered result shards.")
    indexed = {}
    for part, path in enumerate(expected):
        shard = load(path)
        if shard["registration_sha256"] != registration_sha or len(shard["families"]) != 4:
            raise ValueError(f"Unexpected registration or family count in {path.name}.")
        for position, family in enumerate(shard["families"], start=4 * part):
            index = family["family_index"]
            planned = reg["families"][position]
            if index != position or index in indexed or any(family[k] != v for k, v in planned.items()):
                raise ValueError(f"Result family {index} does not match its planned index, seed, or start.")
            indexed[index] = family
    if sorted(indexed) != list(range(FAMILY_COUNT)):
        raise ValueError("Result family indices differ from registration.")
    return registration_sha, {p.name: sha256(p) for p in expected}, [indexed[i] for i in range(FAMILY_COUNT)]


def scalar_means(records):
    keyset = set.intersection(*(set(record) for record in records))
    values = {}
    for key in sorted(keyset):
        data = [r[key] for r in records]
        if all(value is None or (type(value) in (int, float) and np.isfinite(value)) for value in data):
            observed = [value for value in data if value is not None]
            if observed:
                values[key] = float(np.mean(observed))
                if len(observed) != len(data):
                    values[f"{key}_defined_families"] = len(observed)
    return values


def arrays(families):
    curves = np.empty((FAMILY_COUNT, len(CELLS), len(ARMS), 40))
    scores = np.empty((FAMILY_COUNT, len(CELLS)))
    eligible = np.empty(scores.shape, dtype=bool)
    manifests = {name: [] for name in CELLS}
    diagnostics = {name: [] for name in CELLS}
    local_controls = {name: [] for name in CELLS}
    arm_differences = np.zeros((len(CELLS), len(ARMS)), dtype=int)
    seeds = set()

    for i, family in enumerate(families):
        seed = family["seed"]
        initial = family["start_sites"]
        if (seed in seeds or len(initial) != 12 or len(set(initial)) != 12
                or not all(type(x) is int and 0 <= x < COHORT_SIZE for x in initial)):
            raise ValueError(f"Family {i} has an invalid seed or shared initialization.")
        seeds.add(seed)
        cells = family["cells"]
        if set(cells) != set(CELLS):
            raise ValueError(f"Family {i} does not contain all factorial cells.")
        if len({cell["objective_sha256"] for cell in cells.values()}) != 1:
            raise ValueError(f"Family {i} did not share an exact property tape.")
        for a, b in (("s0_t0", "s1_t0"), ("s0_t1", "s1_t1")):
            if cells[a]["arms"]["structure_independent"] != cells[b]["arms"]["structure_independent"]:
                raise ValueError(f"Family {i} changed the matched null trajectory with relevance held out.")
        reference_path = cells[CELLS[0]]["arms"]["recipe"]["sites"]
        reference_curve = cells[CELLS[0]]["arms"]["recipe"]["confirmed_regret"]
        scale = cells[CELLS[0]]["world_manifest"]["objective_sd"]
        if not np.isfinite(scale) or scale <= 0:
            raise ValueError(f"Family {i} has an invalid target standard deviation.")
        for j, cell_name in enumerate(CELLS):
            cell = cells[cell_name]
            if cell["world_manifest"]["objective_sd"] != scale or set(cell["arms"]) != set(ARMS):
                raise ValueError(f"Family {i}, cell {cell_name} has a different scale or arm list.")
            diag = cell["diagnostic"]
            class_count = diag["initial_observed_class_count"]
            can_activate = class_count == 2
            score = diag["hidden_structure_contrast_mae_gain"]
            if (class_count not in (1, 2) or diag["diagnostic_eligible"] != can_activate
                    or diag["diagnostic_positive"] != (can_activate and score > 0)):
                raise ValueError(f"Family {i}, cell {cell_name} disagrees with the frozen rule.")
            diagnostic_row = dict(diag)
            for key in ("hidden_structure_contrast_mae_gain", "own_readout_contrast_mae_gain"):
                diagnostic_row[key] /= scale
            scores[i, j] = score / scale
            eligible[i, j] = can_activate
            manifests[cell_name].append(cell["world_manifest"])
            diagnostics[cell_name].append(diagnostic_row)
            local_controls[cell_name].append(cell["arms"]["structure_local_map"]["map_quality"])
            for k, arm_name in enumerate(ARMS):
                arm = cell["arms"][arm_name]
                path = arm["sites"]
                regret = np.asarray(arm["confirmed_regret"])
                if (len(path) != 40 or len(set(path)) != 40 or path[:12] != initial
                        or not all(type(x) is int and 0 <= x < COHORT_SIZE for x in path)):
                    raise ValueError(f"Family {i}, cell {cell_name}, arm {arm_name} has invalid paid sites.")
                if (regret.shape != (40,) or np.any(np.diff(regret) > 1e-10)
                        or not np.isfinite(regret).all() or np.any(regret < -1e-10)):
                    raise ValueError(f"Family {i}, cell {cell_name}, arm {arm_name} has invalid confirmed regret.")
                ei = np.asarray(arm["selected_ei"])
                if (ei.shape != (28,) or not np.isfinite(ei).all() or np.any(ei < 0)
                        or not re.fullmatch(r"[0-9a-f]{64}", arm["tape_sha256"])):
                    raise ValueError(f"Family {i}, cell {cell_name}, arm {arm_name} has invalid model-input receipts.")
                np.testing.assert_allclose(regret[:12], reference_curve[:12], atol=1e-12, rtol=0)
                if arm_name == "recipe":
                    if path != reference_path:
                        raise ValueError(f"Family {i} changed the common composition-only path across cells.")
                    np.testing.assert_allclose(regret, reference_curve, atol=1e-12, rtol=0)
                arm_differences[j, k] += path != reference_path
                curves[i, j, k] = regret / scale

    details = {
        "mean_realized_world_characteristics": {key: scalar_means(rows) for key, rows in manifests.items()},
        "mean_initial_set_diagnostics": {key: scalar_means(rows) for key, rows in diagnostics.items()},
        "mean_local_map_quality": {key: scalar_means(rows) for key, rows in local_controls.items()},
        "paths_different_from_composition_only": {
            cell: dict(zip(ARMS, (int(v) for v in arm_differences[i]))) for i, cell in enumerate(CELLS)
        },
    }
    return curves, scores, eligible, details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("registration", "results", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    registration_sha, result_sha, families = collect(args.registration, args.results)
    curves, scores, eligible, details = arrays(families)
    summary = {
        "registration_sha256": registration_sha,
        "result_sha256": result_sha,
        "candidate_count": COHORT_SIZE,
        "campaign_paths": FAMILY_COUNT * len(CELLS) * len(ARMS),
        **details,
        **summarize(curves, scores, eligible),
    }
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    plot(curves, args.output / "campaign_regret.png")
    print(f"Summarized {summary['campaign_paths']} complete paths in {FAMILY_COUNT} independent families.")


if __name__ == "__main__":
    main()
