"""Replay paid-state local allocation with a common recipe-only property GP."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.linalg import cholesky, solve_triangular
from scipy.spatial.distance import cdist, pdist
from scipy.special import ndtr, softmax


ARMS = ("global_ei", "recipe_local", "structure_local", "rotated_local")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


class Geometry:
    def __init__(self, features):
        x = np.asarray(features, dtype=float)
        if x.ndim != 2 or not np.isfinite(x).all() or len(np.unique(x, axis=0)) != len(x):
            raise ValueError("expected unique public finite recipe feature vectors")
        self.x = x
        self.median = float(np.median(pdist(x)))
        if not np.isfinite(self.median) or self.median <= 0:
            raise ValueError("public recipe geometry has no positive pair-distance scale")

    def distances(self, r, q):
        return cdist(self.x[r], self.x[q])


def panels(geometry, seed, count, first):
    rng = np.random.default_rng(seed)
    all_sites = np.arange(len(geometry.x))
    distance_cache = {}

    def distances(site):
        if site not in distance_cache:
            distance_cache[site] = geometry.distances([site], all_sites)[0]
        return distance_cache[site]

    unique = set()
    result = []
    for _ in range(10_000):
        chosen = list(map(int, rng.choice(all_sites, size=2, replace=False)))
        clearance = np.minimum(distances(chosen[0]), distances(chosen[1]))
        while len(chosen) < first:
            clearance[chosen] = -np.inf
            site = int(np.argmax(np.round(clearance, decimals=12)))
            chosen.append(site)
            clearance = np.minimum(clearance, distances(site))

        membership = tuple(sorted(chosen))
        if membership not in unique:
            unique.add(membership)
            result.append(chosen)
        if len(result) == 2 * count:
            return result[:count], result[count:]
    raise ValueError("public geometry could not supply the registered distinct panels")


def recipe_ei(geometry, paid, observed, candidates):
    """Two Matérn models as in E131/E132, with no structure argument."""
    y = (observed - observed.mean()) / max(observed.std(), 1e-9)
    d_paid = geometry.distances(paid, paid)
    d_query = geometry.distances(paid, candidates)
    improvements, log_weights = [], []
    for multiple in (0.5, 1.5):
        scale = np.sqrt(5) / (multiple * geometry.median)
        within, cross = scale * d_paid, scale * d_query
        k_paid = (1 + within + within ** 2 / 3) * np.exp(-within)
        k_cross = (1 + cross + cross ** 2 / 3) * np.exp(-cross)
        lower = cholesky(k_paid + 0.1 * np.eye(len(paid)), lower=True, check_finite=False)
        weights = solve_triangular(lower, y, lower=True, check_finite=False)
        prediction = solve_triangular(lower, k_cross, lower=True, check_finite=False)
        mean_gain = prediction.T @ weights - y.max()
        sd = np.sqrt(np.maximum(1 - np.sum(prediction ** 2, axis=0), 1e-12))
        z = mean_gain / sd
        ei = mean_gain * ndtr(z) + sd * np.exp(-0.5 * z ** 2) / np.sqrt(2 * np.pi)
        improvements.append(ei)
        log_weights.append(-np.log(lower.diagonal()).sum() - 0.5 * (weights @ weights))
    return softmax(log_weights) @ improvements


def score_choice(candidates, scores):
    order = np.lexsort((candidates, -scores))
    return int(candidates[order[0]])


def local_pairs(geometry, candidates, anchor, stratum, spec):
    distances = geometry.distances([anchor], candidates)[0]
    nearest = candidates[np.lexsort((candidates, np.round(distances, 12)))]
    width = 2 * spec["pairs_per_stratum"]
    return nearest[stratum * width:(stratum + 1) * width].reshape(-1, 2)


def rotate_labels(geometry, paid, labels, anchor):
    """Preserve the measured incumbent's state while moving other paired labels."""
    movable = np.flatnonzero(paid != anchor)
    distances = geometry.distances([anchor], paid[movable])[0]
    ordered = movable[np.lexsort((paid[movable], np.round(distances, 12)))]
    rotated = labels.copy()
    rotated[ordered] = labels[np.roll(ordered, len(ordered) // 2)]
    return rotated


def state_probabilities(geometry, paid, labels, anchor, candidates, spec):
    same = labels == labels[paid == anchor][0]
    nonanchor = same[paid != anchor]
    support = min(int(nonanchor.sum()), int((~nonanchor).sum())) >= spec["min_count"]
    if not support:
        return np.full(len(candidates), same.mean()), False

    distances = geometry.distances(candidates, paid)
    nearest = np.argsort(np.round(distances, 12), axis=1, kind="stable")[:, :spec["neighbors"]]
    bandwidth = spec["bandwidth_multiplier"] * geometry.median
    weights = np.exp(-0.5 * (np.take_along_axis(distances, nearest, axis=1) / bandwidth) ** 2)
    eta = spec["prevalence_pseudocount"]
    p = (eta * same.mean() + np.sum(weights * same[nearest], axis=1)) / (eta + weights.sum(axis=1))
    return p, bool(np.ptp(p) >= spec["min_probability_spread"])


def structural_shortlist(geometry, paid, labels, anchor, pairs, spec):
    p, active = state_probabilities(geometry, paid, labels, anchor, pairs.ravel(), spec)
    probabilities = p.reshape(pairs.shape)
    use_farther = (probabilities[:, 1] > probabilities[:, 0]) & active
    shortlist = pairs[np.arange(len(pairs)), use_farther.astype(int)]
    return shortlist, probabilities, active


def decide(arm, geometry, paid, observed, labels, settings, audit=False):
    """Choose only from public recipes plus the supplied paid assay/state vectors."""
    paid, observed = np.asarray(paid, dtype=int), np.asarray(observed, dtype=float)
    if paid.ndim != 1 or observed.shape != paid.shape or len(np.unique(paid)) != len(paid):
        raise ValueError("observed property must align with the paid IDs")
    uses_structure = arm in ARMS[2:]
    if (uses_structure and np.shape(labels) != paid.shape) or (not uses_structure and labels is not None):
        raise ValueError("structure policies may receive only paid labels")
    order = np.argsort(paid)
    original_paid = paid
    paid, observed = paid[order], observed[order]
    candidates = np.setdiff1d(np.arange(len(geometry.x)), paid, assume_unique=True)
    scores = recipe_ei(geometry, paid, observed, candidates)
    next_assay = len(paid) + 1
    step = next_assay - settings["counts"]["start"]
    if arm == "global_ei" or step % 2:
        return score_choice(candidates, scores), None

    spec = settings["allocation"]
    anchor = int(paid[np.argmax(observed)])
    stratum = (step // 2 - 1) % spec["strata"]
    pairs = local_pairs(geometry, candidates, anchor, stratum, spec)
    recipe_shortlist = pairs[:, 0]
    if arm == "recipe_local":
        return score_choice(recipe_shortlist, scores[np.searchsorted(candidates, recipe_shortlist)]), None

    labels = np.asarray(labels)[order]
    if arm == "rotated_local":
        labels = rotate_labels(geometry, paid, labels, anchor)
    shortlist, p, active = structural_shortlist(geometry, paid, labels, anchor, pairs, spec)
    choice = score_choice(shortlist, scores[np.searchsorted(candidates, shortlist)])
    if not audit or arm != "structure_local":
        return choice, None

    shuffled = rotate_labels(geometry, paid, labels, anchor)
    counter, rotated_p, rotated_active = structural_shortlist(geometry, paid, shuffled, anchor, pairs, spec)
    rotated_choice = score_choice(counter, scores[np.searchsorted(candidates, counter)])
    recipe_choice = score_choice(recipe_shortlist, scores[np.searchsorted(candidates, recipe_shortlist)])
    moved = float(np.mean(shuffled[paid != anchor] != labels[paid != anchor]))
    return choice, {"count": len(paid), "anchor": anchor, "paid": original_paid.tolist(),
                    "stratum": stratum, "pairs": pairs.tolist(),
                    "shortlists": dict(recipe=recipe_shortlist.tolist(), intact=shortlist.tolist(),
                                       rotated=counter.tolist()),
                    "choice": dict(recipe=recipe_choice, intact=choice, rotated=rotated_choice),
                    "active": dict(intact=active, rotated=rotated_active), "label_moved_fraction": moved,
                    "mean_probability_shift": float(np.mean(np.abs(p - rotated_p))),
                    "choice_changed": choice != rotated_choice}


def replay(arm, geometry, start, truth, structure, settings):
    sites = list(start)
    observed = [float(truth[site]) for site in sites]
    pairing = []
    while len(sites) < settings["counts"]["total"]:
        acquired = structure[sites] if arm in ARMS[2:] else None
        site, diagnostic = decide(arm, geometry, sites, observed, acquired, settings, audit=True)
        sites.append(site)
        observed.append(float(truth[site]))
        if diagnostic is not None:
            pairing.append(diagnostic)
    regret = truth.max() - np.maximum.accumulate(observed)
    return {"sites": sites, "assays": observed, "regret": regret.tolist()}, pairing


def headroom_means(trials, settings, optimum):
    low, high = settings["counts"]["early"]
    totals = {arm: [] for arm in ARMS[:2]}
    for trial in trials:
        if set(trial["arms"]) != set(ARMS[:2]):
            raise ValueError("headroom must contain both and only the registered nonstructural arms")
        for arm in ARMS[:2]:
            path = trial["arms"][arm]
            sites, y = path["sites"], np.asarray(path["assays"], dtype=float)
            if (len(sites) != settings["counts"]["total"] or len(set(sites)) != len(sites)
                    or sites[:len(trial["paid"])] != trial["paid"] or y.shape != (len(sites),)
                    or not np.isfinite(y).all() or y.max() > optimum):
                raise ValueError("invalid baseline confirmation path")
            regrets = optimum - np.maximum.accumulate(y)
            if not np.array_equal(regrets, path["regret"]):
                raise ValueError("baseline regret does not match its confirmed assay history")
            totals[arm].append((float(regrets[low - 1:high].mean()), float(regrets[-1])))
    return {arm: dict(zip(("early", "final"), np.asarray(values).mean(axis=0).tolist()))
            for arm, values in totals.items()}


def qualifying_endpoints(means, margin):
    limits = margin if isinstance(margin, dict) else {"early": margin, "final": margin}
    return [endpoint for endpoint in ("early", "final")
            if all(row[endpoint] >= limits[endpoint] for row in means.values())]


def verify_headroom(base, binding, settings):
    raw_path, gate_path = base / "headroom.json", base / "headroom_gate.json"
    raw, gate = read_json(raw_path), read_json(gate_path)
    raw_hash = digest(raw_path)
    if (gate.get("continues") is not True or raw.get("mode") != "headroom"
            or gate.get("headroom_sha256") != raw_hash
            or any(obj.get(key) != value for obj in (raw, gate) for key, value in binding.items())
            or len(raw["trials"]) != settings["starts"]):
        raise ValueError("campaign requires the matching audited headroom receipt")

    means = headroom_means(raw["trials"], settings, raw["optimum"])
    for arm, values in means.items():
        for endpoint, mean in values.items():
            if not all(np.isclose(mean, record["baseline_regret"][arm][endpoint], atol=1e-12, rtol=0)
                       for record in (raw, gate)):
                raise ValueError("headroom receipt means disagree with the confirmed baseline paths")
    if not qualifying_endpoints(means, settings["headroom_margin"]):
        raise ValueError("neither registered endpoint has headroom against both baselines")
    return {"headroom_sha256": raw_hash, "headroom_gate_sha256": digest(gate_path)}


def run(x, y, structure, settings, mode):
    geometry = Geometry(x)
    truth = np.asarray(y, dtype=float)
    n = len(geometry.x)
    count = settings["counts"]
    spec = settings["allocation"]
    needed = count["total"] - 1 + 2 * spec["strata"] * spec["pairs_per_stratum"]
    if truth.shape != (n,) or not np.isfinite(truth).all() or n < needed:
        raise ValueError("insufficient complete recipe and target support for the registered local slots")
    first, last = count["early"]
    if not 2 <= count["start"] < first <= last <= count["total"]:
        raise ValueError("campaign and endpoint counts do not align")

    holdout, campaign = panels(geometry, settings["seed"], settings["starts"], count["start"])
    if mode == "headroom":
        if structure is not None:
            raise ValueError("headroom forbids recorded structure")
        starts, arms = holdout, ARMS[:2]
    elif mode == "campaign":
        structure = np.asarray(structure)
        if structure.shape != (n,) or not np.isin(structure, [0, 1]).all():
            raise ValueError("the qualified archive must contain one binary state per row")
        starts, arms = campaign, ARMS
    else:
        raise ValueError("unrecognized replay stage")

    trials = []
    for start in starts:
        trial = {"paid": start, "arms": {}}
        for arm in arms:
            marker = structure if arm in ARMS[2:] else None
            path, pairing = replay(arm, geometry, start, truth, marker, settings)
            trial["arms"][arm] = path
            if arm == "structure_local":
                trial["pairing"] = pairing
        trials.append(trial)

    optimum = float(truth.max())
    result = {"experiment": settings["experiment"], "mode": mode, "development_rows": n,
              "optimum": optimum, "trials": trials}
    if mode == "headroom":
        result["baseline_regret"] = headroom_means(trials, settings, optimum)
    return result


def archive_inputs(path, mode):
    with np.load(path, allow_pickle=False) as bank:
        x, y = bank["x"], bank["y"]
        structure = bank["structure"] if mode == "campaign" else None
    return x, y, structure


def preflight():
    rng = np.random.default_rng(134)
    settings = {"experiment": 134, "counts": {"start": 6, "early": [7, 9], "total": 10},
                "seed": 1184, "starts": 3, "headroom_margin": 0,
                "allocation": {"strata": 3, "pairs_per_stratum": 4, "neighbors": 4,"min_count": 2,
                               "bandwidth_multiplier": 0.5, "prevalence_pseudocount": 0.5,
                               "min_probability_spread": 0.05}}
    x = rng.normal(size=(40, 3))
    y = rng.normal(size=len(x))
    labels = (x[:, 0] > 0).astype(int)
    headroom = run(x, y, None, settings, "headroom")
    campaign = run(x, y, labels, settings, "campaign")
    constant = run(x, y, np.zeros_like(labels), settings, "campaign")
    assert all(trial["arms"]["recipe_local"] == trial["arms"]["structure_local"] ==
               trial["arms"]["rotated_local"] for trial in constant["trials"])

    all_sets = [tuple(sorted(trial["paid"])) for trial in headroom["trials"] + campaign["trials"]]
    assert len(all_sets) == len(set(all_sets)) == 2 * settings["starts"]
    geometry = Geometry(x)
    for trial in campaign["trials"]:
        path = trial["arms"]["structure_local"]["sites"]
        assert len(path) == len(np.unique(path)) == settings["counts"]["total"]
        for audit in trial["pairing"]:
            paid = audit["paid"]
            hidden = np.setdiff1d(np.arange(len(x)), paid)
            y_change, label_change = y.copy(), labels.copy()
            y_change[hidden], label_change[hidden] = 1e10, 1 - labels[hidden]
            alternative, alternative_audit = decide("structure_local", geometry, paid, y_change[paid],
                                                    label_change[paid], settings, audit=True)
            assert alternative == path[audit["count"]] and alternative_audit == audit
            for shortlist in audit["shortlists"].values():
                assert all(site in pair for site, pair in zip(shortlist, audit["pairs"]))
            assert audit["choice"]["intact"] == path[audit["count"]]

    original = np.array([0, 1, 1, 0, 1, 0])
    rotated = rotate_labels(geometry, np.arange(6), original, 0)
    assert rotated[0] == original[0] and sorted(rotated) == sorted(original)
    cross = {"global_ei": {"early": 3, "final": 0}, "recipe_local": {"early": 0, "final": 3}}
    assert qualifying_endpoints(cross, 2) == []
    return {"fabricated_only": True, "constant_state_exact_recipe_local_parity": True,
            "identical_stratum_pairs": True, "unmeasured_outcome_and_state_mutation_invariant": True,
            "disjoint_start_panels": True, "incumbent_state_preserved_by_rotation": True,
            "common_endpoint_headroom_required": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("mode", choices=("preflight", "headroom", "campaign"))
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.mode == "preflight":
        result = preflight()
    else:
        reg_path = args.base / "registration.json"
        settings = read_json(reg_path)
        receipt = read_json(args.base / "input_receipt.json")
        archive = args.base / "development.npz"
        dataset_hash = digest(archive)
        if receipt["source_sha256"] != settings["source_sha256"] or receipt["development_sha256"] != dataset_hash:
            raise ValueError("the input receipt does not bind the registered source and prepared dataset")
        binding = {"experiment": settings["experiment"], "registration_sha256": digest(reg_path),
                   "dataset_sha256": dataset_hash, "worker_sha256": digest(Path(__file__))}
        gate = verify_headroom(args.base, binding, settings) if args.mode == "campaign" else {}
        x, y, structure = archive_inputs(archive, args.mode)
        result = run(x, y, structure, settings, args.mode)
        result.update(binding)
        result.update(gate)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
