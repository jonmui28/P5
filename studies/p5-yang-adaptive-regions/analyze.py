"""Independently audit both phases of the frozen E133 adaptive replay."""

import argparse
from hashlib import file_digest
import json
from math import erfc, sqrt
from pathlib import Path

import numpy as np


RECIPE = "recipe"
PROPERTY = "property_regions"
INTACT = "structure_regions"
ROTATED = "rotated_structure_regions"
COMPARATORS = (RECIPE, PROPERTY, ROTATED)
ENDPOINTS = ("early", "final")
EPS = 1e-10


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    with path.open("rb") as source:
        return file_digest(source, "sha256").hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def write(path, result):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def distances(x):
    return np.linalg.norm(x[:, None, :] - x[None, :, :], axis=2)


def registered_panels(x, source):
    distance = distances(x)
    n = len(x)
    count = source["counts"]["start"]
    occupied = set()

    def extend(seeds):
        sites = list(map(int, seeds))
        for _ in range(count - len(sites)):
            gap = distance[:, sites].min(axis=1)
            gap[sites] = -np.inf
            sites.append(int(gap.argmax()))
        return sites

    def append_panel(seed, needed):
        panel = []
        rng = np.random.default_rng(seed)
        for _ in range(10_000):
            sites = extend(rng.choice(n, size=2, replace=False))
            key = tuple(sorted(sites))
            if key not in occupied:
                panel.append(sites)
                occupied.add(key)
            if len(panel) == needed:
                return panel
        raise ValueError("Could not rebuild distinct registered initial recipes.")

    prior = source["qualification"]
    for anchor in np.random.default_rng(prior["seed"]).choice(n, size=prior["starts"], replace=False):
        occupied.add(tuple(sorted(extend([anchor]))))
    e129 = len(occupied)
    check(e129 == prior["distinct_starts"], "The E129 excluded memberships differ from registration.")
    e131 = source["prior_experiment"]
    append_panel(e131["seed"], e131["starts"])
    first = source["screen_starts"]
    panel = append_panel(source["seed"], first + source["campaign_starts"])
    return panel[:first], panel[first:], {
        "e129": e129, "e131": e131["starts"], "screen_total": e129 + e131["starts"],
        "campaign_total": e129 + e131["starts"] + first,
    }


def geometry(x, radii, graph):
    rb = np.array([radii[element] for element in ("Ca", "Sr", "Ba", "Ge", "Sn", "Pb")])
    rx = np.array([radii[element] for element in ("Cl", "Br", "I")])
    b, h = x[:, 5:11], x[:, 11:]
    mean_b = b @ rb
    mean_h = h @ rx
    std_b = np.linalg.norm(np.sqrt(b) * (rb - mean_b[:, None]), axis=1)
    std_h = np.linalg.norm(np.sqrt(h) * (rx - mean_h[:, None]), axis=1)
    prior = 2 * (mean_b + mean_h)
    normalized_prior = (mean_b + mean_h - rb.min() - rx.min()) / (np.ptp(rb) + np.ptp(rx))
    features = np.column_stack((x, 0.5 * (mean_b - rb.min()) / np.ptp(rb), std_b / np.ptp(rb),
                                0.5 * (mean_h - rx.min()) / np.ptp(rx), std_h / np.ptp(rx),
                                0.5 * normalized_prior))
    distance = distances(features)
    n = len(x)
    neighbors = np.asarray([
        sorted((j for j in range(n) if j != i), key=lambda j: (np.round(distance[i, j], 12), j))[:graph["neighbors"]]
        for i in range(n)
    ])
    bandwidth = np.median(distance[np.arange(n), neighbors[:, -1]])
    edges = np.zeros((n, n), dtype=bool)
    edges[np.arange(n)[:, None], neighbors] = True
    weights = np.where(edges | edges.T, np.exp(-0.5 * (distance / bandwidth) ** 2), 0)
    walk = weights / weights.sum(axis=1)[:, None]
    # Evaluate the convergent Markov walk series independently of the worker's matrix solve.
    diffusion = np.zeros((n, n))
    discount = graph["discount"]
    power = walk.copy()
    weight = 1 - discount
    while weight > 1e-17:
        diffusion += weight * power
        power = power @ walk
        weight *= discount
    median_distance = np.median(distance[distance > 1e-8])
    bases = []
    for scale in (0.5, 1.5):
        ratio = sqrt(5) * distance / (scale * median_distance)
        bases.append((1 + ratio + ratio**2 / 3) * np.exp(-ratio))
    return prior, diffusion, bases


def labels(values):
    return (1 + np.sign(values - np.median(values))) / 2


def region_probabilities(diffusion, paid, data, shrinkage):
    weights = diffusion[:, paid]
    probability = (shrinkage / 2 + weights @ labels(data)) / (shrinkage + weights.sum(axis=1))
    for index, site in enumerate(paid):
        left = np.arange(len(paid)) != index
        weight = weights[site, left]
        probability[site] = (shrinkage / 2 + weight @ labels(data[left])) / (shrinkage + weight.sum())
    return probability


def expected_improvement(covariance, paid, hidden, standardized):
    gram = covariance[np.ix_(paid, paid)] + 0.10 * np.eye(len(paid))
    cross = covariance[np.ix_(paid, hidden)]
    coefficient = np.linalg.solve(gram, standardized)
    contrast = cross.T @ coefficient - standardized.max()
    variance = covariance.diagonal()[hidden] - np.sum(cross * np.linalg.solve(gram, cross), axis=0)
    sd = np.sqrt(np.maximum(variance, 1e-12))
    z = contrast / sd
    cdf = np.fromiter((erfc(-value / sqrt(2)) / 2 for value in z), float, count=len(z))
    ei = contrast * cdf + sd * np.exp(-0.5 * z**2) / sqrt(2 * np.pi)
    evidence = -(np.linalg.slogdet(gram)[1] + standardized @ coefficient) / 2
    return ei, evidence


def choose(arm, geometry_data, paid, hidden, values, markers, graph):
    prior, diffusion, bases = geometry_data
    standardized = (values - values.mean()) / max(values.std(), 1e-9)
    recipes = [expected_improvement(covariance, paid, hidden, standardized) for covariance in bases]
    evidence = np.asarray([pair[1] for pair in recipes])
    weights = np.exp(evidence - evidence.max())
    weights /= weights.sum()
    if arm == RECIPE:
        return weights @ np.asarray([pair[0] for pair in recipes]), None, None
    data = standardized if arm == PROPERTY else markers.copy()
    if arm == ROTATED:
        order = np.lexsort((paid, np.round(prior[paid], 12)))
        data[order] = data[np.roll(order, len(order) // 2)]
    probability = region_probabilities(diffusion, paid, data, graph["neutral_mass"])
    z = 2 * probability - 1
    term = graph["region_variance"] * np.outer(z, z)
    alternatives = [expected_improvement(covariance + term, paid, hidden, standardized)[0] for covariance in bases]
    return weights @ np.asarray(alternatives), probability[hidden], labels(data)


def verify_decision(site, hidden, scores):
    position = np.searchsorted(hidden, site)
    check(position < len(hidden) and hidden[position] == site, "An acquisition does not belong to the unmeasured set.")
    check(scores.max() - scores[position] <= 1e-12, "A recorded acquisition is not the independent EI maximizer.")
    return bool(site == hidden[np.argmax(scores)])


def audit_path(path, expected_start, arm, graph, target, markers, counts, model, steps=None):
    sites = np.asarray(path["sites"])
    total, initial = counts["total"], counts["start"]
    check(sites.dtype.kind in "iu" and sites.shape == (total,), "Incorrect site dtype or trajectory length.")
    check(len(set(sites.tolist())) == total and np.all((0 <= sites) & (sites < len(target))), "Repeated or invalid recipe in a path.")
    np.testing.assert_array_equal(sites[:initial], expected_start)
    np.testing.assert_array_equal(path["assays_pp"], target[sites])
    regret = target.max() - np.maximum.accumulate(target[sites])
    np.testing.assert_allclose(path["regret_pp"], regret, atol=EPS, rtol=0)
    if steps is not None:
        check(len(steps) == total - initial, "Missing same-history pairing decisions.")
    exact_choices = 0
    for count in range(initial, total):
        paid = np.sort(sites[:count])
        hidden = np.setdiff1d(np.arange(len(target)), paid)
        measured_marker = markers[paid] if arm in (INTACT, ROTATED) else None
        actual, actual_map, actual_labels = choose(arm, model, paid, hidden, target[paid], measured_marker, graph)
        exact_choices += verify_decision(sites[count], hidden, actual)
        if steps is None:
            continue
        trial = steps[count - initial]
        check(trial["count"] == count and trial["intact_site"] == sites[count], "Telemetry does not match the intact paid path.")
        np.testing.assert_array_equal(trial["paid"], sites[:count])
        alternate, rotated_map, rotated_labels = choose(ROTATED, model, paid, hidden, target[paid], measured_marker, graph)
        verify_decision(trial["rotated_site"], hidden, alternate)
        check(trial["choice_changed"] is (trial["intact_site"] != trial["rotated_site"]), "Pairing choice-change flag conflicts with its decisions.")
        np.testing.assert_allclose(
            [trial["label_moved_fraction"], trial["mean_probability_shift"]],
            [np.mean(actual_labels != rotated_labels), np.mean(np.abs(actual_map - rotated_map))], atol=1e-12, rtol=0,
        )
    return regret, exact_choices


def endpoint_values(regret, spec):
    start, stop = spec["counts"]["early"]
    return {"early": regret[:, start - 1:stop].mean(axis=1), "final": regret[:, -1]}


def report_policy(curves, values, margin, early_end):
    return {
        "early": float(values["early"].mean()), "final": float(values["final"].mean()),
        "early_at_or_above_margin": int(np.sum(values["early"] >= margin)),
        "optimum_by_20": int(np.sum(curves[:, early_end - 1] == 0)),
        "optimum_by_40": int(np.sum(curves[:, -1] == 0)),
        "mean_curves_pp": curves.mean(axis=0).tolist(),
    }


def verify_source(base, spec):
    dataset = base / "development.npz"
    source = base / "e132_registration.json"
    receipt = read(base / "input_receipt.json")
    bindings = {
        "registration_sha256": digest(base / "registration.json"),
        "dataset_sha256": digest(dataset),
        "worker_sha256": digest(base / "worker.py"),
    }
    check(bindings["dataset_sha256"] == spec["dataset_sha256"] == receipt["development_sha256"], "E132 evaluator tape hash mismatch.")
    check(bindings["worker_sha256"] == spec["frozen_worker_sha256"], "Unreviewed worker bytes.")
    check(digest(source) == spec["source_registration_sha256"] == receipt["registration_sha256"], "E132 registration hash mismatch.")
    check(receipt["workbook_sha256"] == spec["publisher_workbook_sha256"] and
          receipt["parent_development_sha256"] == spec["e129_development_sha256"], "E129/author provenance pins differ.")
    parent = read(source)
    for key in ("counts", "seed", "qualification", "prior_experiment", "ionic_radius_angstrom", "arms", "graph"):
        check(spec[key] == parent[key], f"E133 changed frozen source setting {key}.")
    return dataset, parent, bindings


def audit_trials(raw, mode, bindings, starts, excluded, model, dataset, spec):
    for key, value in bindings.items():
        check(raw[key] == value, f"Invalid {mode} result binding for {key}.")
    x, target, markers = dataset
    check(raw["experiment"] == 133 and raw["mode"] == mode and raw["development_rows"] == len(x), "Incorrect result identity.")
    check(raw["optimum_pp"] == target.max(), "Reported archive optimum differs from the source tape.")
    check(raw["excluded_start_counts"] == excluded, "Incorrect archived exclusion counts.")
    check([trial["paid"] for trial in raw["trials"]] == starts, f"{mode} used the wrong frozen E132 panel.")
    arms = (RECIPE, PROPERTY) if mode == "headroom" else spec["arms"]
    curves = {arm: [] for arm in arms}
    steps = []
    exact, decisions = 0, 0
    for trial in raw["trials"]:
        check(set(trial["arms"]) == set(arms), f"Incorrect policy list in the {mode} result.")
        telemetry = trial["rotation"] if mode == "campaign" else None
        if telemetry is not None:
            steps.append(telemetry)
        for arm in arms:
            measured, count = audit_path(trial["arms"][arm], trial["paid"], arm, spec["graph"], target, markers,
                                         spec["counts"], model, steps=telemetry if arm == INTACT else None)
            curves[arm].append(measured)
            exact += count
            decisions += spec["counts"]["total"] - spec["counts"]["start"]
    return {arm: np.stack(values) for arm, values in curves.items()}, steps, exact, decisions


def verify_headroom(base, spec, bindings, panel, excluded, model, dataset):
    raw_path = base / "headroom.json"
    raw = read(raw_path)
    curves, _, exact, choices = audit_trials(raw, "headroom", bindings, panel, excluded, model, dataset, spec)
    values = {arm: endpoint_values(curves[arm], spec) for arm in curves}
    early = {arm: float(value["early"].mean()) for arm, value in values.items()}
    margin = spec["headroom_margin_pp"]
    check(set(raw["baseline_early_regret_pp"]) == set(early), "The two headroom arms differ from registration.")
    for arm, regret in early.items():
        check(np.isclose(raw["baseline_early_regret_pp"][arm], regret, atol=EPS, rtol=0), "Reported headroom differs from paid path.")
    return {
        "experiment": 133, **bindings, "headroom_sha256": digest(raw_path),
        "continues": all(regret >= margin for regret in early.values()), "baseline_early_regret_pp": early,
        "headroom_margin_pp": margin, "verified_starts": len(panel), "verified_trajectories": 2 * len(panel),
        "exact_ei_decisions": exact, "audited_ei_decisions": choices,
        "policy_means": {arm: report_policy(curves[arm], values[arm], margin, spec["counts"]["early"][1]) for arm in curves},
    }


def paired_intervals(values, n, inference):
    rng = np.random.default_rng(inference["seed"])
    indices = rng.integers(n, size=(inference["draws"], n))
    tail = inference["familywise_alpha"] / (2 * len(COMPARATORS) * len(ENDPOINTS))
    result = {}
    for arm in COMPARATORS:
        for endpoint in ENDPOINTS:
            gain = values[arm][endpoint] - values[INTACT][endpoint]
            interval = np.quantile(gain[indices].mean(axis=1), [tail, 1 - tail])
            result[f"{arm}/{endpoint}"] = {
                "gain": float(gain.mean()), "simultaneous_interval": interval.tolist(),
                "wins_ties_losses": [int(np.sum(gain > EPS)), int(np.sum(np.abs(gain) <= EPS)), int(np.sum(gain < -EPS))],
            }
    return result


def campaign_result(base, spec, bindings, panel, excluded, model, dataset, headroom):
    gate_path = base / "headroom_gate.json"
    check(read(gate_path) == headroom and headroom["continues"], "Campaign must have a passing exact source-matched headroom gate.")
    raw_path = base / "campaign.json"
    raw = read(raw_path)
    check(raw["headroom_sha256"] == headroom["headroom_sha256"] and raw["headroom_gate_sha256"] == digest(gate_path),
          "Campaign replay points to a different gate or headroom receipt.")
    curves, steps, exact, choices = audit_trials(raw, "campaign", bindings, panel, excluded, model, dataset, spec)
    values = {arm: endpoint_values(curves[arm], spec) for arm in curves}
    rule = spec["pairing_adequacy"]
    active_steps = [sum(record["label_moved_fraction"] >= rule["min_label_moved_fraction"] and
                       record["mean_probability_shift"] >= rule["min_probability_shift"] for record in start) for start in steps]
    active_starts = sum(count >= rule["min_steps"] for count in active_steps)
    control = {
        "adequate": active_starts >= rule["min_starts"], "active_starts": active_starts,
        "active_steps": sum(active_steps), "checks": sum(map(len, steps)), "activity_by_start": active_steps,
        "changes": sum(record["choice_changed"] for start in steps for record in start),
        "mean_label_moved_fraction": float(np.mean([record["label_moved_fraction"] for start in steps for record in start])),
        "mean_probability_shift": float(np.mean([record["mean_probability_shift"] for start in steps for record in start])),
    }
    inference = spec["campaign_inference"]
    contrasts = paired_intervals(values, len(panel), inference)
    margin = inference["early_practical_gain_pp"]
    terminal_harm = inference["terminal_harm_margin_pp"]
    decisions = {
        "practical_vs_recipe": contrasts[f"{RECIPE}/early"]["gain"] >= margin,
        "practical_vs_property_regions": contrasts[f"{PROPERTY}/early"]["gain"] >= margin,
        "early_lower_bounds_positive": all(contrasts[f"{arm}/early"]["simultaneous_interval"][0] > 0 for arm in COMPARATORS),
        "terminal_noninferior": all(contrasts[f"{arm}/final"]["simultaneous_interval"][0] > -terminal_harm for arm in (RECIPE, PROPERTY)),
        "pairing_adequate": control["adequate"],
    }
    return {
        "experiment": 133, **bindings, "headroom_sha256": headroom["headroom_sha256"],
        "headroom_gate_sha256": digest(gate_path), "campaign_sha256": digest(raw_path),
        "verified_starts": len(panel), "verified_trajectories": len(panel) * len(curves),
        "verified_assays": len(panel) * len(curves) * spec["counts"]["total"],
        "exact_ei_decisions": exact, "audited_ei_decisions": choices,
        "policy_means": {arm: report_policy(curves[arm], values[arm], margin, spec["counts"]["early"][1]) for arm in curves},
        "contrasts": contrasts, "pairing": control, "decision_components": decisions,
        "practical_campaign_gain": all(decisions.values()),
        "scope": "Matched starts within the same 76-recipe calculated Yang development bank.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("phase", choices=("headroom", "campaign"))
    args = parser.parse_args()
    base = args.base
    spec = read(base / "registration.json")
    path, prior, bindings = verify_source(base, spec)
    with np.load(path, allow_pickle=False) as bank:
        x, target = (bank[key] for key in ("x", "y"))
        dc = bank["observed_dc"] if args.phase == "campaign" else None
    check(x.shape == (76, 14) and target.shape == (76,) and np.isfinite(x).all() and np.isfinite(target).all()
          and np.all(x >= 0), "Invalid frozen Yang composition or target arrays.")
    if dc is not None:
        check(dc.shape == (76, 5) and np.isfinite(dc).all() and np.all(dc >= 0), "Invalid frozen cubicity array.")
    dataset = (x, target, dc.mean(axis=1) if dc is not None else None)
    first, second, excluded = registered_panels(x, prior)
    model = geometry(x, spec["ionic_radius_angstrom"], spec["graph"])
    headroom = verify_headroom(base, spec, bindings, first, excluded, model, dataset)
    if args.phase == "headroom":
        write(base / "headroom_gate.json", headroom)
        print(f"Verified two nonstructural arms. E133 continuation gate is {headroom['continues']}.")
    else:
        result = campaign_result(base, spec, bindings, second, excluded, model, dataset, headroom)
        write(base / "summary.json", result)
        print(f"Verified {result['verified_trajectories']} reserved adaptive trajectories and all pairing checks.")


if __name__ == "__main__":
    main()
