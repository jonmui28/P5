"""Finite-library optimization replay for the registered P5 policy."""

import argparse
import hashlib
import json
import os
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist

from optimizer import _nearest_pairs, choose, diagnostic


N_START = 12
LIMIT = 40
EARLY = slice(12, 20)
N_MAPS = 4


def validate(x, blocks, y, spectra, ids):
    n = len(y)
    if n < LIMIT or x.ndim != 2 or spectra.ndim != 2:
        raise ValueError("Require at least 40 labeled sites with two-dimensional features and spectra.")
    if y.shape != (n,) or blocks.shape != (n,) or ids.shape != (n,):
        raise ValueError("Expected one aligned target, block and unique ID per site.")
    if x.shape[0] != n or spectra.shape[0] != n or len(np.unique(ids)) != n:
        raise ValueError("Recipes, spectra and IDs must share one-to-one alignment.")
    if not all(np.isfinite(a).all() for a in (x, y, spectra)):
        raise ValueError("Require finite candidate recipes, targets and XRD.")
    if np.any(np.abs(spectra).sum(axis=1) <= 0):
        raise ValueError("Require positive absolute XRD area per row.")
    if len(np.unique(blocks)) == 2:
        raise ValueError("Register a single deposition policy test or at least three diagnostic blocks.")
    if np.any(np.unique(blocks, return_counts=True)[1] < 4):
        raise ValueError("Require at least four physically eligible sites per block.")


def normalize(x):
    span = np.ptp(x, axis=0)
    return (x - x.min(axis=0)) / np.where(span > 0, span, 1.0)


def initial_sites(distance, blocks, seed):
    """Sample three blocks and four dispersed sites per block, without outcomes."""
    rng = np.random.default_rng(seed)
    selected = []
    available = np.unique(blocks)
    use_blocks = 1 if len(available) == 1 else 3
    for block in rng.choice(available, size=use_blocks, replace=False):
        sites = np.flatnonzero(blocks == block)
        chosen = [int(rng.choice(sites))]
        while len(chosen) < N_START // use_blocks:
            utility = distance[np.ix_(sites, chosen)].min(axis=1)
            utility[np.isin(sites, chosen)] = -np.inf
            chosen.append(int(sites[utility.argmax()]))
        selected.extend(chosen)
    return np.asarray(selected, dtype=int)


def donor_maps(distance, blocks):
    """Generate frozen within-deposition derangements using public recipe distances."""
    mappings = []
    rng = np.random.default_rng(113041)
    sites = np.arange(len(blocks))
    for _ in range(N_MAPS):
        donor = np.full(len(blocks), -1, dtype=int)
        for block in np.unique(blocks):
            group = sites[blocks == block]
            local = distance[np.ix_(group, group)]
            positive = local[local > 0]
            unit = np.median(positive) if len(positive) else 1.0
            comparable = local + rng.uniform(0, 0.12 * unit, size=local.shape)
            for previous in mappings:
                used = np.equal(group[None, :], previous[group, None])
                if len(group) > N_MAPS:
                    comparable[used] = np.inf
                else:
                    comparable[used] += 0.10 * unit
            np.fill_diagonal(comparable, np.inf)
            rows, columns = linear_sum_assignment(comparable)
            donor[group[rows]] = group[columns]
        if np.any(donor == sites) or not np.array_equal(np.sort(donor), sites):
            raise RuntimeError("Invalid spectral control permutation.")
        if not np.array_equal(blocks[donor], blocks):
            raise RuntimeError("Spectral control crossed a deposition boundary.")
        if any(np.array_equal(donor, prior) for prior in mappings):
            raise RuntimeError("Could not register four distinct locality-matched controls.")
        mappings.append(donor)
    return mappings


def trajectory(x, blocks, y, spectra, initial, mode, donor=None):
    """Commit the candidate index before the evaluator reveals either modality."""
    n = len(y)
    observed = []
    measured_y = []
    acquired_xrd = []
    sources = []
    for step in range(LIMIT):
        if step < N_START:
            candidate = int(initial[step])
        else:
            previous_xrd = np.asarray(acquired_xrd) if mode == "structure" else None
            candidate = int(choose(
                x, blocks, np.asarray(observed), np.asarray(measured_y), previous_xrd, mode
            ))
        if candidate in observed or not 0 <= candidate < n:
            raise RuntimeError(f"Invalid or repeated commitment at observation {step + 1}.")
        observed.append(candidate)
        measured_y.append(float(y[candidate]))
        if mode == "structure":
            source = int(donor[candidate]) if donor is not None else candidate
            sources.append(source)
            acquired_xrd.append(spectra[source].copy())
    return {
        "sites": observed,
        "spectrum_sites": sources,
        "running_best": np.maximum.accumulate(measured_y).tolist(),
        "regret": (float(np.max(y)) - np.maximum.accumulate(measured_y)).tolist(),
    }


def sha256(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def registration(input_file, name, starts, maximize, units, tolerance):
    with np.load(input_file, allow_pickle=False) as data:
        x, blocks, ids = (data[key] for key in ("x", "blocks", "ids"))
    if x.ndim != 2 or len(x) < LIMIT or blocks.shape != (len(x),) or ids.shape != blocks.shape:
        raise ValueError("Registration requires aligned public geometry for at least 40 eligible sites.")
    x = normalize(np.asarray(x, dtype=float))
    distances = cdist(x, x)
    maps = donor_maps(distances, blocks)
    unique_initial = set()
    seeds = []
    for seed in range(113101, 113101 + 100 * starts):
        initial = initial_sites(distances, blocks, seed)
        key = tuple(sorted(initial))
        if key in unique_initial:
            continue
        unique_initial.add(key)
        pair_distances = [distance for block in np.unique(blocks[initial])
                          for _, _, distance in _nearest_pairs(x, initial[blocks[initial] == block])]
        seeds.append({"seed": seed, "sites": initial.tolist(), "pair_distances": pair_distances})
        if len(seeds) == starts:
            break
    if len(seeds) != starts:
        raise RuntimeError("Not enough distinct geometry-only starts.")
    local_distance = {}
    for block in np.unique(blocks):
        members = np.flatnonzero(blocks == block)
        local_distance[str(block)] = [
            np.quantile(distances[members, m[members]], [0.5, 0.9, 1]).tolist() for m in maps
        ]
    return {
        "campaign": name, "n_candidates": len(x), "n_blocks": len(np.unique(blocks)),
        "input_sha256": sha256(input_file), "worker_sha256": sha256(Path(__file__)),
        "optimizer_sha256": sha256(Path(__file__).with_name("optimizer.py")),
        "direction": "maximize" if maximize else "minimize", "units": units,
        "diagnostic_tolerance": tolerance, "site_ids": ids.tolist(), "starts": seeds,
        "maps": [m.tolist() for m in maps], "per_block_map_distances": local_distance,
        "pairwise_map_overlap": [float(np.mean(a == b)) for i, a in enumerate(maps) for b in maps[i+1:]],
    }


def run(input_file, output_file, registered):
    if registered["input_sha256"] != sha256(input_file):
        raise ValueError("Input differs from the registered archive.")
    if registered["worker_sha256"] != sha256(Path(__file__)):
        raise ValueError("Replay worker differs from the registered worker.")
    if registered["optimizer_sha256"] != sha256(Path(__file__).with_name("optimizer.py")):
        raise ValueError("Optimizer differs from the registered optimizer.")
    with np.load(input_file, allow_pickle=False) as data:
        x, blocks, y, spectra, ids = (data[key] for key in ("x", "blocks", "y", "spectra", "ids"))
    validate(x, blocks, y, spectra, ids)
    x = normalize(np.asarray(x, dtype=float))
    y = y if registered["direction"] == "maximize" else -y
    maps = [np.asarray(m) for m in registered["maps"]]
    name = registered["campaign"]
    tape = {
        "campaign": name,
        "n_candidates": len(y),
        "n_blocks": len(np.unique(blocks)),
        "n_initial": N_START,
        "cap": LIMIT,
        "early_window": [13, 20],
        "site_ids": ids.tolist(),
        "units": registered["units"],
        "direction": registered["direction"],
        "registration_sha256": registered["registration_sha256"],
        "per_block_map_distances": registered["per_block_map_distances"],
        "paths": [],
    }
    starts = len(registered["starts"])
    for start in registered["starts"]:
        initial = np.asarray(start["sites"])
        if registered["n_blocks"] < 3:
            d, metadata = None, {"reason": "registered single-deposition policy test"}
        else:
            d, metadata = diagnostic(x, blocks, initial, y[initial], spectra[initial],
                                     property_tolerance=registered["diagnostic_tolerance"])
        arms = {"recipe": trajectory(x, blocks, y, spectra, initial, "recipe"),
                "recipe_blocked": trajectory(x, blocks, y, spectra, initial, "recipe_blocked"),
                "structure": trajectory(x, blocks, y, spectra, initial, "structure")}
        for index, donor in enumerate(maps):
            arms[f"donor_{index + 1}"] = trajectory(x, blocks, y, spectra, initial, "structure", donor)
        if registered["direction"] == "minimize":
            for arm in arms.values():
                arm["running_best"] = [-value for value in arm["running_best"]]
        tape["paths"].append({"seed": start["seed"], "diagnostic": d,
                              "diagnostic_metadata": metadata, "arms": arms})
        print(f"{name}: completed start {len(tape['paths'])} of {starts}", flush=True)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    staged = output_file.with_suffix(".partial")
    staged.write_text(json.dumps(tape, allow_nan=False, indent=2), encoding="utf-8")
    staged.replace(output_file)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    register = sub.add_parser("register")
    register.add_argument("input", type=Path)
    register.add_argument("registration", type=Path)
    register.add_argument("--name", required=True)
    register.add_argument("--starts", type=int, default=12)
    register.add_argument("--direction", choices=["maximize", "minimize"], required=True)
    register.add_argument("--units", required=True)
    register.add_argument("--tolerance", type=float, required=True)
    replay = sub.add_parser("run")
    replay.add_argument("input", type=Path)
    replay.add_argument("registration", type=Path)
    replay.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "register":
        receipt = registration(args.input, args.name, args.starts,
                               args.direction == "maximize", args.units, args.tolerance)
        with args.registration.open("x", encoding="utf-8") as out:
            json.dump(receipt, out, indent=2, allow_nan=False)
    else:
        receipt = json.loads(args.registration.read_text(encoding="utf-8"))
        receipt["registration_sha256"] = sha256(args.registration)
        run(args.input, args.output, receipt)


if __name__ == "__main__":
    main()
