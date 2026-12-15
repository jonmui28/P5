"""Registered paid-only replay on the qualified W–Re–Os phase/hardness archive."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

from model import PHASE_COUNT, acquisition, prepare_geometry


N_START = 12
STARTS = 12
LIMIT = 40
EARLY = (13, 20)
START_SEED = 116101
MAP_JITTER = 0.12
PHASE_NAMES = ("HCP", "HCP+BCT", "BCT", "BCT+BCC", "BCC")
ARMS = (
    ("recipe", "recipe", None),
    ("phase", "phase", None),
    ("phase_map1", "phase", 116401),
    ("phase_map2", "phase", 116402),
)
SOURCE_SHA = {
    "public": "1041a21820e0b5e58e3369336bbd41d9515e827ec193a16da58afaf0a9a9c8b4",
    "evaluator": "5eb7b34b4606c24847b3bd043adf8328c69187dcfc639909328ec68f31ac0f51",
}
HERE = Path(__file__).resolve().parent


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def public_inputs(path, *, fabricated=False):
    with np.load(path, allow_pickle=False) as archive:
        x, ids, elements = (archive[key] for key in ("x", "ids", "elements"))
    if (elements.tolist() != ["W", "Re", "Os"] or ids.ndim != 1 or len(ids) != len(x)
            or len(np.unique(ids)) != len(ids) or len(np.unique(x, axis=0)) != len(x) or len(x) < LIMIT):
        raise ValueError("Expected an aligned W/Re/Os public ternary library with unique identifiers.")
    if not fabricated and len(x) != 496:
        raise ValueError("The published measured campaign must contain 496 distinct patches.")
    return x, ids


def start_sites(hops):
    """Use six dispersed recipe anchors, each with an unused one-hop partner."""
    neighbors = hops == 1
    used = set()
    starts = []
    for seed in range(START_SEED, START_SEED + 1000):
        rng = np.random.default_rng(seed)
        chosen = []
        for _ in range(6):
            available = np.ones(len(hops), dtype=bool)
            available[chosen] = False
            eligible = np.flatnonzero(available & (neighbors @ available))
            if not len(eligible):
                break
            if chosen:
                span = hops[eligible][:, chosen].min(axis=1)
                eligible = eligible[span == span.max()]
            anchor = int(rng.choice(eligible))
            partner = int(rng.choice(np.flatnonzero(neighbors[anchor] & available)))
            chosen.extend((anchor, partner))
        signature = tuple(sorted(chosen))
        if len(chosen) == N_START and signature not in used:
            starts.append({"seed": seed, "sites": chosen})
            used.add(signature)
        if len(starts) == STARTS:
            return starts
    raise ValueError("Public geometry did not produce 12 distinct six-pair initial sets.")


def _seeded_costs(geometry, seed):
    if seed not in geometry.map_costs:
        left, right = np.nonzero(np.triu(geometry.hops == 1, k=1))
        distance = geometry.distances[left, right]
        rng = np.random.default_rng(seed)
        weight = distance + MAP_JITTER * float(np.median(distance)) * rng.random(len(left))
        cost = np.zeros_like(geometry.distances)
        cost[left, right] = cost[right, left] = weight
        geometry.map_costs[seed] = cost
    return geometry.map_costs[seed]


def paid_map(geometry, paid, seed):
    """Maximum number of disjoint paid-only one-hop swaps, using local tie costs."""
    order = np.argsort(paid)
    canonical = np.asarray(paid)[order]
    graph = geometry.hops[np.ix_(canonical, canonical)] == 1
    left, right = np.nonzero(np.triu(graph, k=1))
    selected = np.arange(len(paid))
    if len(left):
        degrees = graph.sum(axis=1)
        forced = (degrees[left] == 1) & (degrees[right] == 1)
        selected[left[forced]] = right[forced]
        selected[right[forced]] = left[forced]
        left, right = left[~forced], right[~forced]
    if len(left):
        cost = _seeded_costs(geometry, seed)[canonical[left], canonical[right]]
        # This reward exceeds the largest possible secondary total at any
        # cardinality, so the single MIP acts lexicographically.
        reward = 1.0 + (len(paid) // 2) * float(cost.max())
        column = np.arange(len(left))
        incidence = coo_matrix((np.ones(2 * len(left)), (np.r_[left, right], np.r_[column, column])),
                               shape=(len(paid), len(left))).tocsc()
        optimum = milp(cost - reward, integrality=np.ones(len(left), dtype=int),
                       bounds=Bounds(0.0, 1.0), constraints=LinearConstraint(incidence, 0.0, 1.0),
                       options={"mip_rel_gap": 0.0})
        if not optimum.success or optimum.x is None or np.max(np.abs(optimum.x - np.rint(optimum.x))) > 1e-7:
            raise RuntimeError("Could not solve the registered paid one-hop matching exactly.")
        chosen = optimum.x > 0.5
        matched_left, matched_right = left[chosen], right[chosen]
        if len(np.unique(np.r_[matched_left, matched_right])) != 2 * len(matched_left):
            raise RuntimeError("The matched recipient list is not disjoint.")
        selected[matched_left], selected[matched_right] = matched_right, matched_left

    mapped = np.empty(len(order), dtype=int)
    mapped[order] = order[selected]
    if np.any(mapped[mapped] != np.arange(len(paid))):
        raise RuntimeError("The selected one-hop matching is not a collection of pair swaps.")
    return mapped


def _source_hashes(public, evaluator):
    return {"public": sha256(public), "evaluator": sha256(evaluator),
            "replay.py": sha256(HERE / "replay.py"), "model.py": sha256(HERE / "model.py")}


def _registration(public, evaluator, *, fabricated):
    hashes = _source_hashes(public, evaluator)
    if not fabricated and any(hashes[k] != v for k, v in SOURCE_SHA.items()):
        raise ValueError("Expected the checksum-pinned W–Re–Os intake arrays.")
    x, ids = public_inputs(public, fabricated=fabricated)
    geometry = prepare_geometry(x)
    edge_count = int((geometry.hops == 1).sum() // 2)
    if not fabricated and edge_count != 1395:
        raise ValueError("Measured one-hop graph differs from the qualified archive.")
    starts = start_sites(geometry.hops)
    for start in starts:
        start["site_ids"] = ids[start["sites"]].tolist()
        if any(np.any(paid_map(geometry, np.asarray(start["sites"]), seed) == np.arange(N_START))
               for _, _, seed in ARMS if seed is not None):
            raise ValueError("A registered common start cannot supply all six one-hop swaps.")
    return {
        "case": "wreos-25c-hv-phase-label",
        "scope": "fabricated" if fabricated else "single_independent_measured_archive",
        "source_publication": "https://doi.org/10.1038/s41467-025-67301-7",
        "source_sha256": hashes,
        "source_qualification": "W–Re–Os intake: 496 unique same-patch Figure 2a/3a joins",
        "objective": "maximize 25 °C Vickers hardness of an as-deposited library patch",
        "units": "HV",
        "phase_labels_order": list(PHASE_NAMES),
        "phase_information": "Only measured labels of a trajectory's already selected patches.",
        "candidate_count": len(ids),
        "site_ids": ids.tolist(),
        "one_hop_undirected_edges": edge_count,
        "counts": {"initial": N_START, "total": LIMIT, "early_inclusive": list(EARLY)},
        "arms": [list(arm) for arm in ARMS],
        "starts": starts,
        "map_rule": (
            "Exact maximum-cardinality disjoint paid swaps within one composition-grid hop; "
            "secondary Hellinger distance with stable seeded per-public-edge jitter; unmatched labels retained."
        ),
        "alignment_diagnostic": {
            "history": "both maps applied evaluator-side to intact paid prefixes at n=12..39",
            "per_map_minimum_median_changed": 4,
            "per_map_minimum_median_changed_per_paid": 0.15,
            "minimum_fraction_of_starts_meeting_both_maps": 0.75,
            "if_unmet": "report regret and pairing estimates but treat pairing evidence as inconclusive",
        },
        "analysis": {
            "primary_endpoint": "confirmed simple regret at evaluation 40",
            "secondary_endpoint": "mean confirmed simple regret over evaluations 13 through 20",
            "paired_raw_hv_contrasts": ["recipe minus phase", "mean mapped phase minus phase"],
            "descriptive_reference_hv": [10, 35],
            "reference_context": "Descriptive scales only; measurements can be contextualized by the ASTM E92 hardness precision study.",
            "application_practical_margin_hv": None,
            "paired_bootstrap": {"seed": 116115, "draws": 20000,
                                 "simultaneous_percentile_limits": [0.00625, 0.99375]},
            "independence": "paired starts quantify replay variation in one archive",
        },
    }


def register(args):
    content = _registration(args.input, args.evaluation, fabricated=args.fabricated)
    with args.register.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(content, stream, indent=2, allow_nan=False)
        stream.write("\n")


def _quality(geometry, paid, donor, phase):
    moved = donor != np.arange(len(paid))
    changed = phase[paid] != phase[paid[donor]]
    if np.any(changed & ~moved) or np.any(geometry.hops[paid[moved], paid[donor[moved]]] != 1):
        raise ValueError("A reported phase map violates the one-hop paid-only control.")
    pairs = {tuple(sorted((int(a), int(b)))) for a, b in zip(phase[paid[changed]], phase[paid[donor[changed]]])}
    return {"paid": len(paid), "moved": int(moved.sum()), "phase_changed": int(changed.sum()),
            "distinct_phase_transitions": len(pairs)}


def _quality_summary(rows):
    # Includes repeat use of paid labels over successive adaptive choices.
    changed = np.array([row["phase_changed"] for row in rows])
    fraction = changed / np.array([row["paid"] for row in rows])
    med_count = float(np.median(changed))
    med_fraction = float(np.median(fraction))
    return {"prefixes": rows, "median_phase_changed": med_count, "median_phase_changed_fraction": med_fraction,
            "passes_start_relevance_convention": med_count >= 4 and med_fraction >= 0.15}


def trajectory(mode, seed, geometry, initial, ids, objective, phases):
    observed, values, paid_phase = [], [], []
    tapes, ei_trace, quality = [], [], []
    for step in range(LIMIT):
        if step < N_START:
            picked = int(initial[step])
        else:
            paid = np.asarray(observed, dtype=int)
            codes = None
            if mode == "phase":
                donor = paid_map(geometry, paid, seed) if seed is not None else np.arange(step)
                codes = np.asarray(paid_phase)[donor]
                tapes.append(paid[donor].tolist())
                if seed is not None:
                    quality.append(_quality(geometry, paid, donor, phases))
            query, values_ei = acquisition(geometry, paid, np.asarray(values), codes, mode)
            best = int(np.argmax(values_ei))
            picked = int(query[best])
            ei_trace.append(float(values_ei[best]))
        if picked in observed or not 0 <= picked < len(ids):
            raise ValueError("An unregistered or already-counted selection was attempted.")
        observed.append(picked)
        # Only committed indices are used to retrieve new paid observations.
        values.append(float(objective[picked]))
        if mode == "phase":
            paid_phase.append(int(phases[picked]))

    trace = {"sites": observed, "site_ids": ids[observed].tolist(),
             "model_phase_tapes": tapes,
             "model_phase_lot_tapes": [ids[tape].tolist() for tape in tapes],
             "selected_ei": ei_trace,
             "confirmed_regret": (float(np.max(objective)) - np.maximum.accumulate(values)).tolist()}
    if quality:
        trace["realized_map_quality"] = _quality_summary(quality)
    return trace


def _same_history_quality(geometry, intact_sites, phase):
    maps = [(name, seed) for name, _, seed in ARMS if seed is not None]
    history = {name: [] for name, _ in maps}
    overlaps = []
    for count in range(N_START, LIMIT):
        paid = np.asarray(intact_sites[:count])
        donors = [paid_map(geometry, paid, seed) for _, seed in maps]
        for (name, _), donor in zip(maps, donors):
            row = _quality(geometry, paid, donor, phase)
            row["donor_sites"] = paid[donor].tolist()
            history[name].append(row)
        first, second = donors
        overlaps.append({"paid": count, "donors_differ": int(np.count_nonzero(first != second)),
                         "mapped_phase_codes_differ": int(np.count_nonzero(phase[paid[first]] != phase[paid[second]]))})
    return {name: _quality_summary(rows) for name, rows in history.items()}, overlaps


def run(args):
    registration = json.loads(args.register.read_text(encoding="utf-8"))
    fabricated = registration.get("scope") == "fabricated"
    if registration != _registration(args.input, args.evaluation, fabricated=fabricated):
        raise ValueError("Registration differs from pinned geometry, code or inputs.")
    x, ids = public_inputs(args.input, fabricated=fabricated)
    indices = range(STARTS) if args.worker_index is None else [args.worker_index]
    if any(index < 0 or index >= STARTS for index in indices):
        raise ValueError("This worker index is outside the registered starts.")
    with np.load(args.evaluation, allow_pickle=False) as sealed:
        if not np.array_equal(sealed["ids"], ids):
            raise ValueError("Evaluator identity differs from the registered public ordering.")
        phases, objective = sealed["phase"], np.asarray(sealed["y"], dtype=float)
    if (phases.shape != (len(ids),) or phases.dtype.kind not in "iu" or np.any(phases < 0)
            or np.any(phases >= PHASE_COUNT) or objective.shape != (len(ids),) or not np.isfinite(objective).all()):
        raise ValueError("Expected valid same-patch phase codes and hardness for every slot.")

    geometry = prepare_geometry(x)
    results = []
    for index in indices:
        start = registration["starts"][index]
        records = {arm: trajectory(mode, seed, geometry, start["sites"], ids, objective, phases)
                   for arm, mode, seed in ARMS}
        diagnostic, overlap = _same_history_quality(geometry, records["phase"]["sites"], phases)
        results.append({"index": index, "seed": start["seed"], "arms": records,
                        "same_intact_history_map_quality": diagnostic,
                        "same_intact_history_map_overlap": overlap})
        print(f"{registration['case']}: start {index+1} of {STARTS} complete", flush=True)

    output = {"registration_sha256": sha256(args.register), "case": registration["case"], "starts": results}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.output.with_suffix(".partial")
    temporary.write_text(json.dumps(output, allow_nan=False), encoding="utf-8", newline="\n")
    temporary.replace(args.output)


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
    if args.command == "register":
        register(args)
    else:
        run(args)


if __name__ == "__main__":
    main()
