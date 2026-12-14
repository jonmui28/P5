"""Register and replay a measured P5 campaign using only counted observations."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist

from model import choose, diagnostic, prepare_geometry


N_START = 12
LIMIT = 40
STARTS = 12
ARMS = (
    ("recipe", "recipe", None),
    ("simple", "simple", None),
    ("pima", "pima", None),
    ("simple_map1", "simple", 114401),
    ("simple_map2", "simple", 114402),
    ("pima_map1", "pima", 114401),
    ("pima_map2", "pima", 114402),
)


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def public_inputs(path):
    with np.load(path, allow_pickle=False) as archive:
        x = np.asarray(archive["x"], dtype=float)
        blocks = archive["blocks"]
        theta = np.asarray(archive["theta"], dtype=float)
        ids = archive["ids"]
    if x.ndim != 2 or len(x) < LIMIT or not np.isfinite(x).all():
        raise ValueError("Require finite public features and at least 40 eligible observations.")
    if ids.shape != (len(x),) or blocks.shape != ids.shape or len(np.unique(ids)) != len(x):
        raise ValueError("Require one unique specimen ID and one physical group per row.")
    if theta.ndim != 1 or len(theta) < 20 or not np.isfinite(theta).all() or np.any(np.diff(theta) <= 0):
        raise ValueError("Require a finite, increasing external diffraction grid.")
    return x, blocks, theta, ids


def public_templates(path, theta):
    with np.load(path, allow_pickle=False) as archive:
        templates = np.asarray(archive["templates"], dtype=float)
        source_theta = archive["theta"]
        names = archive["phase_names"].tolist()
    if not np.array_equal(theta, source_theta) or templates.shape != (len(names), len(theta)):
        raise ValueError("The templates do not use the archive instrument grid.")
    if len(names) not in (2, 3) or not np.isfinite(templates).all() or np.any(templates < 0):
        raise ValueError("Expected two or three fixed nonnegative phase profiles.")
    if np.any(templates.sum(axis=1) <= 0):
        raise ValueError("Each phase profile must have nonzero support on the registered grid.")
    return templates, names


def start_sites(x, blocks):
    distance = cdist(x, x)
    _, inverse, counts = np.unique(x, axis=0, return_inverse=True, return_counts=True)
    repeat_groups = [np.flatnonzero(inverse == group) for group in np.flatnonzero(counts > 1)]
    repeat_groups = [group for group in repeat_groups if len(np.unique(blocks[group])) > 1]
    used = set()
    result = []
    for seed in range(114101, 115101):
        rng = np.random.default_rng(seed)
        picked = []
        # Include two documented independent recipes in the initial batch when
        # possible. These are counted rows, as are the remaining space-filling sites.
        if len(repeat_groups) >= 2:
            first = int(rng.integers(len(repeat_groups)))
            anchor = repeat_groups[first][0]
            other = [g for i, g in enumerate(repeat_groups) if i != first]
            second = max(other, key=lambda group: distance[anchor, group[0]])
            for group in (repeat_groups[first], second):
                for block in rng.choice(np.unique(blocks[group]), size=2, replace=False):
                    picked.append(int(rng.choice(group[blocks[group] == block])))
        else:
            picked.append(int(rng.integers(len(x))))
        while len(picked) < N_START:
            residual = distance[:, picked].min(axis=1)
            residual[picked] = -np.inf
            picked.append(int(residual.argmax()))
        key = tuple(sorted(picked))
        if key not in used:
            used.add(key)
            result.append({"seed": seed, "sites": picked})
        if len(result) == STARTS:
            break
    if len(result) != STARTS:
        raise ValueError("Could not register 12 distinct geometry-only starts.")
    return result, len(repeat_groups)


def register(args):
    x, blocks, theta, ids = public_inputs(args.input)
    _, phase_names = public_templates(args.templates, theta)
    starts, repeats = start_sites(x, blocks)
    copy = {
        "case": args.name, "scope": args.scope, "direction": args.direction, "units": args.units,
        "practical_reference": args.margin, "input_sha256": sha256(args.input),
        "evaluator_sha256": sha256(args.evaluation),
        "template_sha256": sha256(args.templates), "replay_sha256": sha256(Path(__file__)),
        "model_sha256": sha256(Path(__file__).with_name("model.py")),
        "phase_names": phase_names, "candidate_count": len(x), "site_ids": ids.tolist(),
        "physical_group_count": int(len(np.unique(blocks))), "independent_same_recipe_groups": repeats,
        "chemistry_columns": args.chemistry, "starts": starts, "arms": [list(arm) for arm in ARMS],
        "counts": {"initial": N_START, "total": LIMIT, "early_inclusive": [13, 20]},
    }
    with args.register.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(copy, stream, indent=2, allow_nan=False)


def map_paid(observed, x, blocks, seed):
    """Return geometry-local donors drawn exclusively from the paid tape."""
    positions = np.arange(len(observed))
    permutation = positions.copy()
    rng = np.random.default_rng(seed)
    for block in np.unique(blocks[observed]):
        group = positions[blocks[observed] == block]
        if len(group) < 2:
            continue
        recipes = x[observed[group]]
        distance = cdist(recipes, recipes)
        spread = float(np.median(distance[distance > 0])) if np.any(distance > 0) else 1.0
        cost = distance + spread * rng.uniform(0, 0.12, size=distance.shape)
        np.fill_diagonal(cost, np.inf)
        targets, donors = linear_sum_assignment(cost)
        permutation[group[targets]] = group[donors]
    return permutation


def check_registration(registration, args):
    paths = {"input_sha256": args.input, "evaluator_sha256": args.evaluation, "template_sha256": args.templates,
             "replay_sha256": Path(__file__), "model_sha256": Path(__file__).with_name("model.py")}
    for key, path in paths.items():
        if registration[key] != sha256(path):
            raise ValueError(f"Registration digest mismatch for {path.name}.")
    if registration["arms"] != [list(arm) for arm in ARMS]:
        raise ValueError("Registered policies do not match the worker.")


def trajectory(mode, seed, geometry, initial, x, blocks, objective, spectra):
    observed = []
    values = []
    paid_scans = []
    tape = []
    for step in range(LIMIT):
        if step < N_START:
            candidate = int(initial[step])
        else:
            history = np.asarray(observed)
            scan_input = None
            if mode != "recipe":
                permutation = map_paid(history, x, blocks, seed) if seed is not None else np.arange(step)
                scan_input = np.asarray(paid_scans)[permutation]
                tape.append(history[permutation].tolist())
            candidate = int(choose(geometry, history, np.asarray(values), scan_input, mode))
        if candidate in observed or not 0 <= candidate < len(x):
            raise ValueError("Optimizer returned an ineligible or already acquired selection.")
        observed.append(candidate)
        values.append(float(objective[candidate]))
        if mode != "recipe":
            paid_scans.append(spectra[candidate].copy())
    return {
        "sites": observed, "model_spectrum_tapes": tape,
        "confirmed_regret": (float(np.max(objective)) - np.maximum.accumulate(values)).tolist(),
    }


def run(args):
    registration = json.loads(args.register.read_text(encoding="utf-8"))
    check_registration(registration, args)
    x, blocks, theta, ids = public_inputs(args.input)
    templates, _ = public_templates(args.templates, theta)
    with np.load(args.evaluation, allow_pickle=False) as archive:
        if not np.array_equal(ids, archive["ids"]):
            raise ValueError("Public geometry and evaluator are differently indexed.")
        y = np.asarray(archive["y"], dtype=float)
        spectra = np.asarray(archive["spectra"], dtype=float)
    if y.shape != (len(x),) or not np.isfinite(y).all():
        raise ValueError("Require one finite target per eligible site.")
    if spectra.shape != (len(x), len(theta)) or not np.isfinite(spectra).all():
        raise ValueError("Require finite, aligned scan counts for each eligible site.")
    if np.any(np.max(np.abs(spectra), axis=1) <= 0):
        raise ValueError("Expected nonempty diffraction scans.")
    if registration["site_ids"] != ids.tolist():
        raise ValueError("Site identity differs from the registered geometry.")
    objective = y if registration["direction"] == "maximize" else -y
    output = {"registration_sha256": sha256(args.register), "case": registration["case"], "starts": []}
    select = range(len(registration["starts"]))
    if args.worker_index is not None:
        select = [args.worker_index]
    geometry = prepare_geometry(x, None, templates, theta)
    diagnostic_geometry = None
    if registration["independent_same_recipe_groups"] >= 2:
        columns = registration["chemistry_columns"]
        diagnostic_geometry = prepare_geometry(
            x, blocks, templates, theta, chemistry_columns=tuple(columns) if columns else None
        )
    for index in select:
        start = registration["starts"][index]
        initial = np.asarray(start["sites"])
        if diagnostic_geometry is None:
            d = {"status": "unavailable", "reason": "No verified independent same-recipe repeats."}
        else:
            d = diagnostic(diagnostic_geometry, initial, objective[initial], spectra[initial])
        arms = {}
        for arm, mode, seed in ARMS:
            arms[arm] = trajectory(mode, seed, geometry, initial, x, blocks, objective, spectra)
        output["starts"].append({"index": index, "seed": start["seed"], "diagnostic": d, "arms": arms})
        print(f"{registration['case']}: start {index + 1} of {STARTS} complete", flush=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.output.with_suffix(".partial")
    temporary.write_text(json.dumps(output, allow_nan=False), encoding="utf-8", newline="\n")
    temporary.replace(args.output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("register", "run"):
        cmd = sub.add_parser(name)
        cmd.add_argument("input", type=Path)
        cmd.add_argument("evaluation", type=Path)
        cmd.add_argument("templates", type=Path)
        cmd.add_argument("register", type=Path)
        if name == "register":
            cmd.add_argument("--name", required=True)
            cmd.add_argument("--scope", choices=["measured-case", "development", "fabricated"], required=True)
            cmd.add_argument("--direction", choices=["maximize", "minimize"], required=True)
            cmd.add_argument("--units", required=True)
            cmd.add_argument("--margin", type=float)
            cmd.add_argument("--chemistry", nargs="+", type=int)
        else:
            cmd.add_argument("output", type=Path)
            cmd.add_argument("--worker-index", type=int)
    args = parser.parse_args()
    if args.command == "register":
        register(args)
    else:
        run(args)


if __name__ == "__main__":
    main()
