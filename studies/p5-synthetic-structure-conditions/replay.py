"""Run registered matched synthetic families without exposing unpaid structure."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

from model import acquisition, diagnostic, prepare_geometry


HERE = Path(__file__).resolve().parent
N_START = 12
LIMIT = 40
EARLY = (13, 20)
FAMILIES = 64
HOLDOUT_FIRST = 32
FAMILY_SEED = 117101
GEOMETRY_SEED = 117201
MAP_SEED = 117401
MAP_JITTER = 0.12
CELLS = tuple((f"s{s}_t{t}", (s, t)) for s in (0, 1) for t in (0, 1))
ARMS = (
    ("recipe", "none"),
    ("structure", "observed"),
    ("structure_independent", "independent"),
    ("structure_local_map", "mapped"),
)


def _module():
    import generator
    return generator


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _sha_array(values):
    return hashlib.sha256(np.ascontiguousarray(values, dtype="<f8").tobytes()).hexdigest()


def _start_sets(hops):
    """Common six dispersed one-hop pairs. Use composition only."""
    neighbor = hops == 1
    previous = set()
    starts = []
    for seed in range(GEOMETRY_SEED, GEOMETRY_SEED + 1000):
        rng = np.random.default_rng(seed)
        chosen = []
        for _ in range(6):
            remaining = np.ones(len(hops), dtype=bool)
            remaining[chosen] = False
            eligible = np.flatnonzero(remaining & (neighbor @ remaining))
            if not len(eligible):
                break
            if chosen:
                spread = hops[eligible][:, chosen].min(axis=1)
                eligible = eligible[spread == spread.max()]
            anchor = int(rng.choice(eligible))
            partner = int(rng.choice(np.flatnonzero(neighbor[anchor] & remaining)))
            chosen.extend((anchor, partner))
        signature = tuple(sorted(chosen))
        if len(chosen) == N_START and signature not in previous:
            fi = len(starts)
            starts.append({"family_index": fi, "seed": FAMILY_SEED + fi,
                           "geometry_seed": seed, "start_sites": chosen,
                           "split": "development" if fi < HOLDOUT_FIRST else "held_out"})
            previous.add(signature)
        if len(starts) == FAMILIES:
            return starts
    raise ValueError("Expected 64 distinct public-only initial sets of six close pairs.")


def _geometry(source):
    geometry = prepare_geometry(source.public_geometry())
    if (geometry.x.shape != (496, 3) or len(np.unique(geometry.x, axis=0)) != 496
            or np.count_nonzero(geometry.hops == 1) != 2 * 1395):
        raise ValueError("Registration requires the verified public 496-point ternary lattice.")
    return geometry


def _source_files(source):
    generator_file = Path(source.__file__).resolve()
    files = [Path(__file__).resolve(), HERE / "model.py", generator_file]
    inputs = getattr(source, "INPUT_FILES", ())
    if not inputs and (generator_file.parent / "calibration.json").exists():
        inputs = ("calibration.json",)
    files.extend((generator_file.parent / item).resolve() for item in inputs)
    if len({file.name for file in files}) != len(files):
        raise ValueError("Each registered source file must have its own stable basename.")
    return files


def _registration(source, geometry):
    return {
        "case": "synthetic-conditions-relevance-transport",
        "scope": "controlled_synthetic_mechanism_only",
        "geometry": "496 public W–Re–Os nominal composition recipes",
        "geometry_sha256": _sha_array(geometry.x),
        "source_sha256": {file.name: sha256(file) for file in _source_files(source)},
        "cells": {key: list(factors) for key, factors in CELLS},
        "arms": {name: kind for name, kind in ARMS},
        "counts": {"initial": N_START, "total": LIMIT, "early_inclusive": list(EARLY)},
        "independent_family_count": FAMILIES,
        "held_out_first_zero_based_index": HOLDOUT_FIRST,
        "regret_units": "raw synthetic log10(S/cm); normalize downstream by family objective SD",
        "initial_rule": "Frozen: both observed signal classes and positive hidden-structure property contrast MAE gain",
        "diagnostic": "Six leave-one-pair-out fits inside the 12 counted specimens, no selected-test signal used for forecast",
        "alignment_control": "independent phase stream primary; chemistry-local paid map is sensitivity",
        "local_map": {"seed": MAP_SEED, "jitter_fraction": MAP_JITTER, "order": "canonical public index"},
        "tape_serialization": "compact UTF-8 JSON arrays [paid_count,source_kind,donor_sites,codes], LF per adaptive step",
        "families": _start_sets(geometry.hops),
    }


def register(args):
    source = _module()
    frozen = _registration(source, _geometry(source))
    with args.registration.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(frozen, stream, indent=2, allow_nan=False)
        stream.write("\n")


def paid_local_map(geometry, paid):
    order = np.argsort(paid)
    canonical = paid[order]
    distance = geometry.distance[np.ix_(canonical, canonical)]
    rng = np.random.default_rng(MAP_SEED)
    median = float(np.median(distance[distance > 0]))
    cost = distance + MAP_JITTER * median * rng.random(distance.shape)
    np.fill_diagonal(cost, np.inf)
    recipients, donors = linear_sum_assignment(cost)
    if len(recipients) != len(paid) or np.any(recipients == donors):
        raise ValueError("Paid local map was not a complete derangement.")
    result = np.empty(len(paid), dtype=int)
    result[order[recipients]] = order[donors]
    return result


def _one_tape_record(step, kind, donor_ids, codes):
    record = [step, kind, donor_ids.tolist(), codes.tolist()]
    return (json.dumps(record, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def trajectory(geometry, initial, objective, signal, null_signal, kind):
    observed, target, phase = [], [], []
    selected_ei, map_quality = [], []
    tape = hashlib.sha256()
    for count in range(LIMIT):
        if count < N_START:
            selected = int(initial[count])
        else:
            paid = np.asarray(observed, dtype=int)
            codes = None
            mode = "recipe"
            if kind != "none":
                mode = "structure"
                donor = paid_local_map(geometry, paid) if kind == "mapped" else np.arange(count)
                codes = np.asarray(phase, dtype=int)[donor]
                tape.update(_one_tape_record(count, kind, paid[donor], codes))
                if kind == "mapped":
                    changed = int(np.count_nonzero(codes != phase))
                    mean_dist = float(np.mean(geometry.distance[paid, paid[donor]]))
                    map_quality.append({"paid": count, "phase_changed": changed, "mean_hellinger_distance": mean_dist})
            candidates, scores = acquisition(geometry, paid, np.asarray(target), codes, mode)
            choice = int(np.argmax(scores))
            selected = int(candidates[choice])
            selected_ei.append(float(scores[choice]))
        if selected in observed or not 0 <= selected < len(geometry.x):
            raise ValueError("Action returned an ineligible or already acquired recipe.")
        observed.append(selected)
        # The policy gets no full objective/structure arrays. Commit the
        # index above, then bring a single new observation onto its tape.
        target.append(float(objective[selected]))
        if kind != "none":
            phase.append(int((null_signal if kind == "independent" else signal)[selected]))

    output = {"sites": observed, "selected_ei": selected_ei,
              "confirmed_regret": (float(np.max(objective)) - np.maximum.accumulate(target)).tolist(),
              "tape_sha256": tape.hexdigest()}
    if map_quality:
        output["map_quality"] = {
            "prefixes": map_quality,
            "mean_effective_changed_fraction": float(np.mean([m["phase_changed"] / m["paid"] for m in map_quality])),
        }
    return output


def _unseal(source, seed, factors, geometry):
    # Called only by the evaluator after registration validation.
    data = source.world(seed, factors)
    y, signal, null_signal = (np.asarray(data[key]) for key in ("y", "signal", "null_signal"))
    if not np.array_equal(data["x"], geometry.x) or y.shape != (len(geometry.x),) or not np.isfinite(y).all():
        raise ValueError("World altered public geometry or supplied invalid synthetic property data.")
    for codes in (signal, null_signal):
        if (codes.shape != y.shape or codes.dtype.kind not in "biu"
                or np.any(codes < 0) or np.any(codes > 1)):
            raise ValueError("Require one classified binary measured signal per feasible recipe.")
    manifest = data["world_manifest"]
    true_sd = float(np.std(y, ddof=0))
    if true_sd <= 0 or not np.isclose(manifest["objective_sd"], true_sd, rtol=1e-12, atol=1e-15):
        raise ValueError("Manifest target-SD does not match the unsealed synthetic property array.")
    return y, signal, null_signal, manifest


def evaluate_family(source, geometry, registration):
    cells = {}
    reference_objective = None
    for key, factors in CELLS:
        objective, signal, null_signal, manifest = _unseal(source, registration["seed"], factors, geometry)
        if reference_objective is None:
            reference_objective = objective.copy()
        if not np.array_equal(reference_objective, objective):
            raise ValueError("One synthetic family must have the exact same target landscape in all cells.")
        initial = registration["start_sites"]
        audit = diagnostic(geometry, initial, objective[initial], signal[initial])
        arms = {name: trajectory(geometry, initial, objective, signal, null_signal, kind)
                for name, kind in ARMS}
        cells[key] = {"arms": arms, "diagnostic": audit, "world_manifest": manifest,
                      "objective_sha256": _sha_array(objective)}
    return {**registration, "cells": cells}


def run(args):
    source = _module()
    geometry = _geometry(source)
    frozen = json.loads(args.registration.read_text(encoding="utf-8"))
    if frozen != _registration(source, geometry):
        raise ValueError("Frozen registration does not bind this worker and public geometry.")
    first = args.first_family
    count = FAMILIES - first if args.family_count is None else args.family_count
    if first < 0 or count < 1 or first + count > FAMILIES:
        raise ValueError("Requested shard is outside the registered family range.")
    families = []
    for definition in frozen["families"][first:first+count]:
        families.append(evaluate_family(source, geometry, definition))
        print(f"family {definition['family_index'] + 1} of {FAMILIES} completed", flush=True)
    result = {"case": frozen["case"], "registration_sha256": sha256(args.registration), "families": families}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temp = args.output.with_suffix(".partial")
    temp.write_text(json.dumps(result, allow_nan=False), encoding="utf-8", newline="\n")
    temp.replace(args.output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    for name in ("register", "run"):
        command = subparsers.add_parser(name)
        command.add_argument("registration", type=Path)
        if name == "run":
            command.add_argument("output", type=Path)
            command.add_argument("--first-family", type=int, default=0)
            command.add_argument("--family-count", type=int)
    args = parser.parse_args()
    register(args) if args.command == "register" else run(args)


if __name__ == "__main__":
    main()
