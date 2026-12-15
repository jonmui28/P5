"""Replay licensed public JARVIS formation energies with delayed peak visibility."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist

from model import acquisition, centered_profile_kernel, diagnostic, fingerprint, prepare_geometry


HERE = Path(__file__).resolve().parent
N_START = 12
STARTS = 12
TOTAL = 40
EARLY = (13, 20)
STRATA = {"alkaline_transition": 98, "lanthanide_transition": 75}
QUALIFIED_INPUT_SHA = {
    "public.npz": "1de636d1207d27509b42cb8bbcd472a532833b2d1dd17ae7ff3a821593c4aeda",
    "evaluator.npz": "884cbb7d7169cb6e54b12849a21d1bc8cd6ac0708f58e9fa65be54c7c36afd12",
}
ARMS = (
    ("recipe", "recipe", None),
    ("structure", "structure", None),
    ("structure_map1", "structure", 118401),
    ("structure_map2", "structure", 118402),
)
LOCAL_JITTER = 0.12
MIN_DISPLACEMENT_RATIO = 0.25
MIN_OFFDIAGONAL_CHANGE = 0.10
MIN_ADEQUATE_STARTS = 9
START_SEED = 118101


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path, payload, *, new=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps(payload, allow_nan=False, separators=(",", ":")) + "\n"
    if new:
        with path.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
    else:
        temporary = path.with_suffix(".partial")
        temporary.write_text(body, encoding="utf-8", newline="\n")
        temporary.replace(path)


def public_inputs(path, *, fabricated=False):
    with np.load(path, allow_pickle=False) as public:
        ids, pair, x, strata = (public[name] for name in ("ids", "pair", "x", "stratum"))
    if (ids.ndim != 1 or ids.dtype.kind not in "US" or len(np.unique(ids)) != len(ids)
            or pair.shape != (len(ids), 2) or pair.dtype.kind not in "iu"
            or np.any(pair < 1) or np.any(pair > 118) or np.any(pair == 8) or np.any(pair[:,0] == pair[:,1])
            or x.shape != (len(ids), 118) or not np.isfinite(x).all()
            or strata.shape != ids.shape or set(strata.tolist()) != set(STRATA)):
        raise ValueError("Unexpected or inconsistent public nominal recipe schema.")
    expected = np.zeros_like(x, dtype=float)
    expected[:, 7] = 0.6
    expected[np.arange(len(ids))[:, None], pair - 1] = 0.2
    if not np.allclose(expected, x, rtol=0, atol=1e-8) or len(np.unique(np.sort(pair, axis=1), axis=0)) != len(ids):
        raise ValueError("Public elemental fractions must align exactly to one distinct ABO3 formula per candidate.")
    pools = {}
    for name, count in STRATA.items():
        mask = np.flatnonzero(strata == name)
        if (not fabricated and len(mask) != count) or len(mask) < TOTAL:
            raise ValueError(f"{name} does not match registered cohort capacity.")
        pools[name] = (mask, ids[mask], prepare_geometry(pair[mask]))
    return ids, pools


def _initial_sets(geometry, seed_offset):
    """Six composition-local pairs with dispersed anchors, before outcomes."""
    distances = geometry.distances
    candidates = np.arange(len(distances))
    unique = set()
    starts = []
    for seed in range(START_SEED + seed_offset, START_SEED + seed_offset + 1000):
        rng = np.random.default_rng(seed)
        chosen = []
        for _ in range(6):
            left = np.setdiff1d(candidates, chosen, assume_unique=True)
            anchor = int(left[np.argmax(distances[np.ix_(left, chosen)].min(axis=1))]) if chosen else int(rng.choice(left))
            left = left[left != anchor]
            partner = int(left[np.argmin(distances[anchor, left])])
            chosen.extend((anchor, partner))
        signature = tuple(sorted(chosen))
        if signature not in unique:
            starts.append({"seed": seed, "sites": chosen})
            unique.add(signature)
        if len(starts) == STARTS:
            return starts
    raise ValueError("Failed to register twelve unique geometry-only initial sets.")


def _source_hashes(public, evaluator):
    return {"public.npz": sha256(public), "evaluator.npz": sha256(evaluator),
            "model.py": sha256(HERE / "model.py"), "replay.py": sha256(HERE / "replay.py")}


def registration(public, evaluator, *, fabricated=False):
    hashes = _source_hashes(public, evaluator)
    if not fabricated and any(hashes[name] != pin for name, pin in QUALIFIED_INPUT_SHA.items()):
        raise ValueError("Expected the release inputs pinned by the independent archive qualification.")
    _, pools = public_inputs(public, fabricated=fabricated)
    cohort = {}
    for index, (name, (rows, ids, geom)) in enumerate(pools.items()):
        starts = _initial_sets(geom, 1000*index)
        for start in starts:
            start["site_ids"] = ids[start["sites"]].tolist()
        cohort[name] = {"source_rows": rows.tolist(), "ids": ids.tolist(), "starts": starts}
    return {
        "case": "jarvis-abo3-formation-energy-paid-diffraction",
        "scope": "fabricated" if fabricated else "one_public_precomputed_source",
        "source_sha256": hashes,
        "property": "published OptB88vdW formation_energy_peratom",
        "direction": "minimize",
        "units": "eV/atom",
        "counts": {"initial": N_START, "total": TOTAL, "early_inclusive": list(EARLY), "matched_starts_per_stratum": STARTS},
        "strata": cohort,
        "arms": [list(item) for item in ARMS],
        "qualification": {
            "required_capacity": TOTAL,
            "moved_recipients": "complete paid-only derangement",
            "maximum_excess_mean_distance": "0.12 times the first-12 or current paid median nominal distance",
            "minimum_displacement_relative_to_paid_pair_median": MIN_DISPLACEMENT_RATIO,
            "minimum_relative_off_diagonal_matrix_change": MIN_OFFDIAGONAL_CHANGE,
            "minimum_jointly_adequate_starts_per_stratum": MIN_ADEQUATE_STARTS,
            "scope": "spectra-only checks of both maps on the registered common starts",
            "failure": "pairing interpretation indeterminate",
        },
        "confirmatory": {
            "primary": "confirmed simple regret of native formation energy at 40",
            "early": "mean confirmed simple regret at 13 through 20",
            "paired_gains": ["recipe minus structure regret", "mean mapped minus structure regret"],
            "practical_margin_eV_per_atom": None,
        },
        "diagnostic": "leave each of six counted near-composition pairs out in turn; blind to both held-out peaks for the forecast",
        "context": {
            "data": "https://doi.org/10.6084/m9.figshare.6815699.v11",
            "peaks": "https://huggingface.co/datasets/knc6/diffractgpt_dft/tree/68aaa60d8c363e2d33912ee7d19845cd50d76d50",
            "raw": "One matched archived structure per nominal formula. No shared initial prototype asserted.",
        },
    }


def _checked(args):
    record = load_json(args.registration)
    fabricated = record.get("scope") == "fabricated"
    if record != registration(args.public, args.evaluator, fabricated=fabricated):
        raise ValueError("Registration changed or does not match the pinned source arrays and code.")
    ids, pools = public_inputs(args.public, fabricated=fabricated)
    return record, ids, pools


def paid_map(geometry, paid, seed):
    order = np.argsort(paid)
    canonical = np.asarray(paid)[order]
    distance = geometry.distances[np.ix_(canonical, canonical)]
    spread = float(np.median(distance[distance > 0]))
    cost = distance + LOCAL_JITTER * spread * np.random.default_rng(seed).random(distance.shape)
    np.fill_diagonal(cost, np.inf)
    left, right = linear_sum_assignment(cost)
    mapping = np.empty(len(paid), dtype=int)
    mapping[order[left]] = order[right]
    if len(left) != len(paid) or np.any(mapping == np.arange(len(paid))):
        raise ValueError("Expected a complete derangement of current paid spectra.")
    return mapping


def _map_cost(geometry, paid, donor):
    distance = geometry.distances[np.ix_(paid, paid)]
    cost = distance.copy()
    np.fill_diagonal(cost, np.inf)
    i, j = linear_sum_assignment(cost)
    bound = LOCAL_JITTER * float(np.median(distance[distance > 0]))
    assigned = float(distance[np.arange(len(paid)), donor].mean())
    best = float(distance[i, j].mean())
    return assigned, best, bound


def _map_quality(geometry, paid, donor, profiles):
    assigned, best, bound = _map_cost(geometry, paid, donor)
    if assigned - best > bound + 1e-9:
        raise ValueError("A paid map exceeded its chemistry-distance bound.")
    distances = cdist(profiles, profiles) / np.sqrt(2)
    above = distances[np.triu_indices(len(profiles), 1)]
    usual = float(np.median(above))
    displacement = float(np.median(distances[np.arange(len(paid)), donor]))
    ratio = displacement / usual if usual > 1e-12 else 0.0
    before = centered_profile_kernel(profiles)
    mapped = before[np.ix_(donor, donor)]
    off = np.triu_indices(len(profiles), 1)
    norm = float(np.linalg.norm(before[off]))
    change = float(np.linalg.norm((before - mapped)[off]) / norm) if norm > 1e-12 else 0.0
    return {
        "paid": len(paid), "mean_nominal_distance": assigned, "optimal_mean_nominal_distance": best,
        "max_allowed_excess_nominal_distance": bound, "median_fingerprint_displacement": displacement,
        "median_any_pair_fingerprint_distance": usual, "fingerprint_displacement_ratio": ratio,
        "relative_off_diagonal_kernel_change": change,
        "adequate": bool(ratio >= MIN_DISPLACEMENT_RATIO and change >= MIN_OFFDIAGONAL_CHANGE),
    }


def preflight(args):
    reg, ids, pools = _checked(args)
    with np.load(args.evaluator, allow_pickle=False) as sealed:
        if not np.array_equal(sealed["ids"], ids):
            raise ValueError("Evaluator ordering differs from the public source.")
        spectra = sealed["peaks"]
    if spectra.shape != (len(ids), 20, 2):
        raise ValueError("Unexpected precomputed peak tape dimensions.")
    by_stratum = {}
    for name, (rows, _, geo) in pools.items():
        results = []
        for start in reg["strata"][name]["starts"]:
            paid = np.asarray(start["sites"])
            profiles = fingerprint(spectra[rows[paid]])
            maps = {}
            for arm, _, seed in ARMS:
                if seed is not None:
                    donor = paid_map(geo, paid, seed)
                    maps[arm] = {"donors": paid[donor].tolist(), **_map_quality(geo, paid, donor, profiles)}
            both = [np.asarray(value["donors"]) for value in maps.values()]
            results.append({"seed": start["seed"], "maps": maps,
                            "donor_agreement_fraction": float(np.mean(both[0] == both[1]))})
        adequate = sum(all(item["adequate"] for item in r["maps"].values()) for r in results)
        by_stratum[name] = {"starts": results, "jointly_adequate_starts": adequate,
                            "pairing_control_supported": adequate >= MIN_ADEQUATE_STARTS}
    report = {"registration_sha256": sha256(args.registration), "source_sha256": reg["source_sha256"],
              "scope": "identity and paid-start peak arrays only", "strata": by_stratum}
    _write_json(args.output, report, new=True)


def trajectory(geometry, start, ids, objective, spectra, mode, seed, cache):
    observed, y, peaks = [], [], []
    tapes, ei, quality = [], [], []
    for count in range(TOTAL):
        if count < N_START:
            selected = int(start[count])
        else:
            paid = np.asarray(observed, dtype=int)
            selected_peaks = None
            if mode == "structure":
                donor = np.arange(count) if seed is None else paid_map(geometry, paid, seed)
                raw = np.asarray(peaks)
                selected_peaks = raw[donor]
                tapes.append(paid[donor].tolist())
                if seed is not None:
                    quality.append(_map_quality(geometry, paid, donor, fingerprint(raw)))
            available, scores = acquisition(geometry, paid, np.asarray(y), selected_peaks, mode, cache=cache)
            best = int(np.argmax(scores))
            selected = int(available[best])
            ei.append(float(scores[best]))
        if not 0 <= selected < len(ids) or selected in observed:
            raise ValueError("An unregistered or already-counted candidate was selected.")
        observed.append(selected)
        # Only the committed specimen's archived result enters this history.
        y.append(float(objective[selected]))
        if mode == "structure":
            peaks.append(spectra[selected].copy())

    result = {"sites": observed, "site_ids": ids[observed].tolist(), "selected_ei": ei,
              "model_peak_tapes": tapes,
              "confirmed_regret": (float(objective.max()) - np.maximum.accumulate(y)).tolist()}
    if quality:
        result["map_quality"] = quality
    return result


def run(args):
    reg, ids, pools = _checked(args)
    audit = load_json(args.preflight)
    if (audit.get("registration_sha256") != sha256(args.registration)
            or audit.get("source_sha256") != reg["source_sha256"]
            or set(audit.get("strata", {})) != set(STRATA)):
        raise ValueError("Missing pre-outcome structure check for the frozen cohort.")
    if not 0 <= args.start_index < STARTS:
        raise ValueError("Start index outside the registered cohort.")
    rows, cohort_ids, geometry = pools[args.stratum]
    start = reg["strata"][args.stratum]["starts"][args.start_index]
    with np.load(args.evaluator, allow_pickle=False) as sealed:
        if not np.array_equal(sealed["ids"], ids):
            raise ValueError("Evaluator ordering differs from the public source.")
        native = sealed["y"][rows].astype(float)
        spectra = sealed["peaks"][rows]
    if native.shape != (len(rows),) or not np.isfinite(native).all():
        raise ValueError("Expected finite native OptB88vdW formation energies.")
    if spectra.shape != (len(rows), 20, 2):
        raise ValueError("Unexpected precomputed peak tape dimensions.")
    objective, cache = -native, {}
    initial = start["sites"]
    diagnostic_result = diagnostic(geometry, initial, objective[initial], spectra[initial], cache)
    arms = {
        name: trajectory(geometry, initial, cohort_ids, objective, spectra, mode, seed, cache)
        for name, mode, seed in ARMS
    }
    report = {
        "case": reg["case"], "registration_sha256": sha256(args.registration),
        "preflight_sha256": sha256(args.preflight), "stratum": args.stratum, "start_index": args.start_index,
        "seed": start["seed"], "native_optimum": float(native.min()), "diagnostic": diagnostic_result,
        "arms": arms,
    }
    _write_json(args.output, report)
    print(f"{args.stratum} start {args.start_index + 1} of {STARTS} completed", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("register", "preflight", "run"):
        command = sub.add_parser(name)
        command.add_argument("public", type=Path)
        command.add_argument("evaluator", type=Path)
        command.add_argument("registration", type=Path)
        if name == "register":
            command.add_argument("--fabricated", action="store_true")
        if name == "run":
            command.add_argument("preflight", type=Path)
        if name != "register":
            command.add_argument("output", type=Path)
        if name == "run":
            command.add_argument("--stratum", required=True, choices=STRATA)
            command.add_argument("--start-index", type=int, required=True)
    args = parser.parse_args()
    if args.command == "register":
        _write_json(args.registration, registration(args.public, args.evaluator, fabricated=args.fabricated), new=True)
    elif args.command == "preflight":
        preflight(args)
    else:
        run(args)


if __name__ == "__main__":
    main()
