"""Registered campaign replay on E114's fixed-400 °C GPSS subset."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

from model import acquisition, comp_distance, prepare_geometry, transfer_diagnostic


N_START = 12
STARTS = 12
LIMIT = 40
EARLY = (13, 20)
TEMPERATURE = 400.0
PRACTICAL_REFERENCE = 0.10
START_SEED = 115101
MAP_JITTER = 0.12
ARMS = (
    ("recipe", "recipe", None),
    ("whole_pattern", "whole_pattern", None),
    ("whole_pattern_map1", "whole_pattern", 115401),
    ("whole_pattern_map2", "whole_pattern", 115402),
)
SOURCE_SHA = {
    "public.npz": "e28b6d6a3e25cf5bf6443f0bdbb4ca5cd0c17c0f79ea722b1ad675832a17d0d0",
    "evaluator.npz": "e736147331e52282faf8011bc1806ab06490951acd1cb216f9cae0ccb67404cb",
}
SOURCE_ROWS_SHA = "287562bc161869f6373c3e30f314a6e654276f2d57a4426d8ed246e781767b61"
SOURCE_LOT_IDS_SHA = "e57bc80d2fe40702797d84aebf55d845babef4726791be477bb9013ba0f97ade"
HERE = Path(__file__).resolve().parent


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _json_digest(values):
    return hashlib.sha256(json.dumps(values, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def public_inputs(path, *, fabricated=False):
    """Return composition, fixed 2theta axis, cohort IDs and pinned source rows."""
    with np.load(path, allow_pickle=False) as archive:
        recipes, source_ids, theta = (archive[field] for field in ("x", "ids", "theta"))
    if (recipes.ndim != 2 or recipes.shape[1] != 22 or len(source_ids) != len(recipes)
            or source_ids.ndim != 1 or source_ids.dtype.kind not in "iu"
            or not np.isfinite(recipes).all() or len(np.unique(source_ids)) != len(source_ids)):
        raise ValueError("Expected pinned nominal recipe fields and unique source lot IDs.")
    temperature = recipes[:, -1] * 300.0 + 200.0
    source_rows = np.flatnonzero(np.isclose(temperature, TEMPERATURE, atol=1e-9, rtol=0.0))
    x = recipes[source_rows, :-1].astype(float, copy=False)
    ids = source_ids[source_rows]
    if len(x) < LIMIT or len(np.unique(x, axis=0)) != len(x):
        raise ValueError("The fixed-temperature cohort must supply distinct nominal compositions.")
    if not fabricated:
        if len(x) != 167 or len(theta) != 8282:
            raise ValueError("The measured fixed-temperature cohort changed size or angle grid.")
        rows_hash = hashlib.sha256(source_rows.astype("<i8").tobytes()).hexdigest()
        if rows_hash != SOURCE_ROWS_SHA or _json_digest(ids.tolist()) != SOURCE_LOT_IDS_SHA:
            raise ValueError("The independently reviewed 400 °C cohort identity does not match.")
    return x, theta, ids, source_rows, source_ids


def start_sites(distance):
    """Choose common unordered 12-site starts using public geometry only."""
    used = set()
    starts = []
    for seed in range(START_SEED, START_SEED + 1000):
        rng = np.random.default_rng(seed)
        chosen = [int(rng.integers(len(distance)))]
        while len(chosen) < N_START:
            nearest = distance[:, chosen].min(axis=1)
            nearest[chosen] = -np.inf
            chosen.append(int(np.argmax(nearest)))
        signature = tuple(sorted(chosen))
        if signature not in used:
            starts.append({"seed": seed, "sites": chosen})
            used.add(signature)
        if len(starts) == STARTS:
            return starts
    raise ValueError("Public geometry did not produce 12 distinct start sets.")


def paid_map(distance, paid, seed):
    """Minimize chemistry distance among only paid scans, forbidding self-donors."""
    donor_distance = distance[np.ix_(paid, paid)]
    nonzero = donor_distance[donor_distance > 0.0]
    spread = float(np.median(nonzero)) if len(nonzero) else 1.0
    rng = np.random.default_rng(seed)
    cost = donor_distance + spread * rng.uniform(0.0, MAP_JITTER, donor_distance.shape)
    np.fill_diagonal(cost, np.inf)
    rows, donor = linear_sum_assignment(cost)
    if len(rows) != len(paid) or np.any(donor == rows):
        raise ValueError("The paid tape did not allow a complete derangement.")
    result = np.empty(len(paid), dtype=int)
    result[rows] = donor
    return result


def _source_hashes(public, evaluator):
    return {"public.npz": sha256(public), "evaluator.npz": sha256(evaluator),
            "replay.py": sha256(HERE / "replay.py"), "model.py": sha256(HERE / "model.py")}


def _public_registration(public, evaluator, *, fabricated):
    hashes = _source_hashes(public, evaluator)
    if not fabricated and any(hashes[key] != value for key, value in SOURCE_SHA.items()):
        raise ValueError("Measured replay requires the exact already-sealed E114 source bytes.")
    x, _, ids, cohort, _ = public_inputs(public, fabricated=fabricated)
    distance = comp_distance(x)
    starts = start_sites(distance)
    for start in starts:
        start["site_ids"] = ids[start["sites"]].tolist()
    initial_use = Counter(site for start in starts for site in start["sites"])
    return {
        "case": "gpss-400c-composition-whole-pattern",
        "scope": "fabricated" if fabricated else "single_archive_development",
        "direction": "maximize",
        "units": "log10(S/cm)",
        "practical_reference": PRACTICAL_REFERENCE,
        "source": "GPSS corrected room-temperature ionic conductivity, same-lot XRD",
        "source_publication": "https://arxiv.org/html/2604.11957v1",
        "source_release": "https://zenodo.org/records/19396297",
        "source_sha256": hashes,
        "public_feature": "nominal elemental fractions only; 400 C fixed before launch",
        "cohort_temperature_celsius": TEMPERATURE,
        "cohort_count": len(ids),
        "cohort_source_rows": cohort.tolist(),
        "site_ids": ids.tolist(),
        "arms": [list(arm) for arm in ARMS],
        "counts": {"initial": N_START, "total": LIMIT, "early_inclusive": list(EARLY)},
        "starts": starts,
        "n_unique_start_sites": len(initial_use),
        "map_rule": "paid-prefix Hellinger Hungarian derangement plus fixed-seed jitter",
        "diagnostic": "three geometry-held-out folds on counted 12 only; no property, no adaptive action",
    }


def register(args):
    content = _public_registration(args.input, args.evaluation, fabricated=args.fabricated)
    with args.register.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(content, stream, indent=2, allow_nan=False)
        stream.write("\n")


def trajectory(mode, seed, geometry, initial, ids, objective, spectra):
    observed, values, acquired = [], [], []
    scan_tape, selected_ei = [], []
    for step in range(LIMIT):
        if step < N_START:
            selected = int(initial[step])
        else:
            paid = np.asarray(observed, dtype=int)
            scans = None
            if mode == "whole_pattern":
                donor = paid_map(geometry.distances, paid, seed) if seed is not None else np.arange(step)
                scans = np.asarray(acquired)[donor]
                scan_tape.append(paid[donor].tolist())
            query, scores = acquisition(geometry, paid, np.asarray(values), scans, mode)
            choice = int(np.argmax(scores))
            selected = int(query[choice])
            selected_ei.append(float(scores[choice]))
        if selected in observed or not 0 <= selected < len(ids):
            raise ValueError("A policy tried to commit an ineligible or previously counted site.")
        observed.append(selected)
        # Only after the selected site is on the paid tape do we reveal either outcome.
        values.append(float(objective[selected]))
        if mode == "whole_pattern":
            acquired.append(spectra[selected].copy())
    return {
        "sites": observed,
        "site_ids": ids[observed].tolist(),
        "model_spectrum_tapes": scan_tape,
        "model_spectrum_lot_tapes": [ids[scan].tolist() for scan in scan_tape],
        "selected_ei": selected_ei,
        "confirmed_regret": (float(np.max(objective)) - np.maximum.accumulate(values)).tolist(),
    }


def run(args):
    registration = json.loads(args.register.read_text(encoding="utf-8"))
    fabricated = registration.get("scope") == "fabricated"
    expected = _public_registration(args.input, args.evaluation, fabricated=fabricated)
    if registration != expected:
        raise ValueError("The registration differs from the pinned source, code or public cohort.")
    x, theta, ids, source_rows, source_ids = public_inputs(args.input, fabricated=fabricated)
    indices = range(STARTS) if args.worker_index is None else [args.worker_index]
    if any(index < 0 or index >= STARTS for index in indices):
        raise ValueError("Worker index is outside the registered starts.")
    with np.load(args.evaluation, allow_pickle=False) as sealed:
        if not np.array_equal(sealed["ids"], source_ids) or not np.array_equal(sealed["angle"], theta):
            raise ValueError("The evaluator's ordering or angles differ from the public source.")
        objective = np.asarray(sealed["y"][source_rows], dtype=float)
        spectra = sealed["spectra"][source_rows]
    if objective.shape != (len(ids),) or not np.isfinite(objective).all():
        raise ValueError("Expected one finite conductivity per selected lot.")
    if (spectra.shape != (len(ids), len(theta)) or not np.isfinite(spectra).all()
            or np.any(np.max(np.abs(spectra), axis=1) <= 0)):
        raise ValueError("Expected aligned nonempty spectra for the fixed-temperature cohort.")
    geometry = prepare_geometry(x, theta)
    records = []
    for index in indices:
        start = registration["starts"][index]
        initial = start["sites"]
        diagnostic = transfer_diagnostic(geometry, initial, spectra[initial])
        arms = {arm: trajectory(mode, seed, geometry, initial, ids, objective, spectra)
                for arm, mode, seed in ARMS}
        records.append({"index": index, "seed": start["seed"], "diagnostic": diagnostic, "arms": arms})
        print(f"{registration['case']}: start {index + 1} of {STARTS} complete", flush=True)
    output = {"registration_sha256": sha256(args.register), "case": registration["case"], "starts": records}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temp = args.output.with_suffix(".partial")
    temp.write_text(json.dumps(output, allow_nan=False), encoding="utf-8", newline="\n")
    temp.replace(args.output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("register", "run"):
        command = sub.add_parser(name)
        command.add_argument("input", type=Path)
        command.add_argument("evaluation", type=Path)
        command.add_argument("register", type=Path)
        if name == "register":
            command.add_argument("--fabricated", action="store_true")
        else:
            command.add_argument("output", type=Path)
            command.add_argument("--worker-index", type=int)
    args = parser.parse_args()
    register(args) if args.command == "register" else run(args)


if __name__ == "__main__":
    main()
