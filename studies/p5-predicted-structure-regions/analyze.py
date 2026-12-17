"""Verify E132 predictions, calculate the frozen gates, and summarize a qualified campaign."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist


RECIPE = "recipe"
PROPERTY = "property_regions"
STRUCTURE = "structure_regions"
ROTATED = "rotated_structure_regions"
COMPARATORS = (RECIPE, PROPERTY, ROTATED)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, result):
    path.write_text(json.dumps(result, allow_nan=False, indent=2) + "\n", encoding="utf-8")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def result_binding(base, spec, phase):
    output = base / f"{phase}.json"
    record = read(output)
    dataset = base / "development.npz"
    hashes = {"registration_sha256": digest(base / "registration.json"), "dataset_sha256": digest(dataset)}
    check(record["experiment"] == spec["experiment"] and record["mode"] == phase, "Unexpected experiment or phase.")
    for key, expected in hashes.items():
        check(record[key] == expected, f"Unexpected {phase} binding for {key}.")
    with np.load(dataset, allow_pickle=False) as bank:
        outcome, x, dc, prior = (bank[name] for name in ("y", "x", "observed_dc", "prior_a"))
    check(len(outcome) == 76 and dc.shape == (76, 5), "Expected 76 archived Yang recipes with five deviations each.")
    return record, outcome, x, dc.mean(axis=1), prior, hashes


def registered_panels(x, spec):
    distance = cdist(x, x)
    count = spec["counts"]["start"]

    def fill(anchors):
        sites = list(map(int, anchors))
        while len(sites) < count:
            available = np.full(len(x), True)
            available[sites] = False
            separation = distance[:, sites].min(axis=1)
            separation[~available] = -np.inf
            sites.append(int(separation.argmax()))
        return sites

    old = spec["qualification"]
    anchors = np.random.default_rng(old["seed"]).choice(len(x), old["starts"], replace=False)
    seen = {tuple(sorted(fill([site]))) for site in anchors}
    check(len(seen) == old["distinct_starts"], "Unexpected prior qualification panel.")

    def additional(seed, size):
        rng = np.random.default_rng(seed)
        panel = []
        for _ in range(10_000):
            sites = fill(rng.choice(len(x), 2, replace=False))
            key = tuple(sorted(sites))
            if key not in seen:
                seen.add(key)
                panel.append(sites)
            if len(panel) == size:
                return panel
        raise ValueError("Could not reconstruct the registered starting design.")

    prior = spec["prior_experiment"]
    additional(prior["seed"], prior["starts"])
    n = spec["screen_starts"]
    current = additional(spec["seed"], n + spec["campaign_starts"])
    return current[:n], current[n:]


def paired_results(gains, inference):
    arrays = {key: np.asarray(values) for key, values in gains.items()}
    n = len(next(iter(arrays.values())))
    bootstrap = np.random.default_rng(inference["seed"]).integers(n, size=(inference["draws"], n))
    tail = inference["familywise_alpha"] / (2 * len(gains))
    return {key: {"gain": float(values.mean()), "simultaneous_interval":
                  np.quantile(values[bootstrap].mean(axis=1), (tail, 1 - tail)).tolist()}
            for key, values in arrays.items()}


def verify_rank(arm, hidden, y, n_positive, shortlist_size):
    ranked = np.asarray(arm["ranking"], dtype=int)
    check(np.array_equal(np.sort(ranked), hidden), "A screen ranking omits or duplicates an unmeasured recipe.")
    actual = hidden[np.lexsort((hidden, -y[hidden]))[:n_positive]]
    relevant = np.isin(ranked, actual)
    precision_curve = np.cumsum(relevant) / np.arange(1, len(ranked) + 1)
    average_precision = float(np.mean(precision_curve[relevant]))
    top = ranked[:shortlist_size]
    check(np.array_equal(top, arm["shortlist"]), "The logged shortlist differs from the full ranking.")
    best = float(y[top].max())
    hidden_regret = float(y[hidden].max()) - best
    precision_at_8 = float(relevant[:shortlist_size].mean())
    check(np.allclose((arm["average_precision"], arm["precision_at_8"], arm["best_at_8_pp"], arm["hidden_regret_at_8_pp"]),
                      (average_precision, precision_at_8, best, hidden_regret), atol=1e-12, rtol=0),
          "Screen metrics disagree with archived truth and ranks.")
    return {"average_precision": average_precision, "precision_at_8": precision_at_8,
            "best_at_8_pp": best, "hidden_pool_regret_at_8_pp": hidden_regret}


def verify_map(trial, paid, hidden, dc, prior):
    maps = trial["region_probabilities"]
    check(np.array_equal(maps["sites"], hidden), "Structure predictions do not align with the hidden recipe IDs.")
    intact, rotated = (np.asarray(maps[arm]) for arm in ("intact", "rotated"))
    for probability in (intact, rotated):
        check(probability.shape == hidden.shape and np.all((probability >= 0) & (probability <= 1)),
              "Invalid probabilities in the deformation map.")
    paid = np.sort(paid)
    threshold = float(np.median(dc[paid]))
    actual = 0.5 + 0.5 * np.sign(dc[hidden] - threshold)
    brier = {"intact": float(np.mean((intact - actual) ** 2)),
             "rotated": float(np.mean((rotated - actual) ** 2)), "neutral": float(np.mean((0.5 - actual) ** 2))}
    for key, value in brier.items():
        check(np.isclose(value, trial["deformation_brier"][key], rtol=0, atol=1e-12), "Reported deformation Brier score is inconsistent.")
    order = np.lexsort((paid, np.round(prior[paid], 12)))
    marker = dc[paid]
    moved = float(np.mean(np.sign(marker[order] - threshold) != np.sign(marker[np.roll(order, len(order) // 2)] - threshold)))
    shift = float(np.mean(np.abs(intact - rotated)))
    supplied = trial["rotation"]
    check(np.allclose((moved, shift), (supplied["label_moved_fraction"], supplied["mean_probability_shift"]),
                      rtol=0, atol=1e-12), "Rotation activity differs from source labels or reported map probabilities.")
    return moved, shift, brier


def analyze_screen(base, spec):
    record, y, x, dc, prior, hashes = result_binding(base, spec, "screen")
    rule = spec["screen_inference"]
    n = spec["screen_starts"]
    check(len(record["trials"]) == n, "Incomplete screen.")
    names = spec["arms"]
    metrics = {name: [] for name in names}
    expected, _ = registered_panels(x, spec)
    check([trial["paid"] for trial in record["trials"]] == expected, "Screen starts do not match the frozen draw.")
    seen, rotation, brier, replacements = set(), [], [], []
    for trial in record["trials"]:
        paid = tuple(sorted(trial["paid"]))
        check(len(paid) == len(set(paid)) == spec["counts"]["start"], "Invalid counted starting set.")
        check(paid not in seen and all(0 <= site < len(y) for site in paid), "Invalid or reused starting set.")
        seen.add(paid)
        hidden = np.setdiff1d(np.arange(len(y)), paid, assume_unique=True)
        check(set(trial["arms"]) == set(names), "Unexpected screen policy set.")
        for name in names:
            metrics[name].append(verify_rank(trial["arms"][name], hidden, y, spec["screen"]["positives"],
                                             spec["screen"]["shortlist"]))
        a = set(trial["arms"][STRUCTURE]["shortlist"])
        b = set(trial["arms"][ROTATED]["shortlist"])
        replaced = len(a - b)
        check(replaced == trial["rotation"]["shortlist_replaced_count"], "Incorrect rotated shortlist overlap.")
        replacements.append(replaced)
        moved, shift, map_result = verify_map(trial, paid, hidden, dc, prior)
        rotation.append((moved, shift))
        brier.append(map_result)

    means = {name: {key: float(np.mean([row[key] for row in rows])) for key in rows[0]}
             for name, rows in metrics.items()}
    aps = {name: np.array([row["average_precision"] for row in rows]) for name, rows in metrics.items()}
    contrasts = paired_results({name: aps[STRUCTURE] - aps[name] for name in COMPARATORS}, rule)
    active = sum(moved >= rule["active_pairing_paid_fraction"] and shift >= rule["active_pairing_map_mean_delta"]
                 for moved, shift in rotation)
    decision = {"practical_vs_recipe": contrasts[RECIPE]["gain"] >= rule["practical_ap_gain"],
                "practical_vs_property_regions": contrasts[PROPERTY]["gain"] >= rule["practical_ap_gain"],
                "positive_adjusted_vs_all": all(result["simultaneous_interval"][0] > 0 for result in contrasts.values()),
                "active_pairing": active >= rule["active_pairing_starts"]}
    result = {"experiment": spec["experiment"], **hashes, "screen_sha256": digest(base / "screen.json"),
              "continues": all(decision.values()), "decision_components": decision,
              "verified_starts": len(seen), "verified_rankings": n * len(names),
              "policy_means": means, "contrasts": contrasts,
              "deformation_brier": {key: float(np.mean([row[key] for row in brier])) for key in brier[0]},
              "rotation": {"active_starts": active, "mean_paid_label_fraction_changed": float(np.mean(np.asarray(rotation)[:, 0])),
                           "mean_probability_shift": float(np.mean(np.asarray(rotation)[:, 1])),
                           "shortlist_candidates_changed": sum(replacements),
                           "shortlist_candidates_total": n * spec["screen"]["shortlist"]}}
    write(base / "gate.json", result)
    return result


def analyze_campaign(base, spec):
    record, y, x, _, _, hashes = result_binding(base, spec, "campaign")
    screen = read(base / "screen.json")
    gate = read(base / "gate.json")
    check(gate["continues"] and gate["screen_sha256"] == digest(base / "screen.json")
          and all(gate[key] == value for key, value in hashes.items()), "Campaign has no qualifying gate.")
    check(record["gate_sha256"] == digest(base / "gate.json"), "Wrong campaign gate checksum.")
    first, total = spec["counts"]["start"], spec["counts"]["total"]
    early_low, early_high = spec["counts"]["early"]
    names = spec["arms"]
    earlier = {tuple(sorted(trial["paid"])) for trial in screen["trials"]}
    scores = {name: {"early": [], "final": []} for name in names}
    check(len(record["trials"]) == spec["campaign_starts"], "Incomplete confirmatory campaign.")
    _, expected = registered_panels(x, spec)
    check([trial["paid"] for trial in record["trials"]] == expected, "Campaign starts do not match the frozen draw.")
    for trial in record["trials"]:
        paid = tuple(sorted(trial["paid"]))
        check(len(paid) == len(set(paid)) == first and paid not in earlier, "Campaign repeated a previous initial set.")
        earlier.add(paid)
        check(set(trial["arms"]) == set(names), "Unexpected campaign policy set.")
        for name, path in trial["arms"].items():
            sites = path["sites"]
            check(tuple(sorted(sites[:first])) == paid and len(sites) == len(set(sites)) == total,
                  "A campaign history violates the common start or measurement cap.")
            check(all(0 <= site < len(y) for site in sites), "Invalid campaign recipe ID.")
            tape = y[sites]
            check(np.array_equal(tape, path["assays_pp"]), "Campaign assay differs from the published target tape.")
            regret = y.max() - np.maximum.accumulate(tape)
            check(np.allclose(regret, path["regret_pp"], atol=1e-10, rtol=0), "Incorrect campaign regret path.")
            scores[name]["early"].append(float(regret[early_low - 1:early_high].mean()))
            scores[name]["final"].append(float(regret[-1]))

    infer = spec["campaign_inference"]
    gains = {f"{name}/{endpoint}": np.asarray(scores[name][endpoint]) - np.asarray(scores[STRUCTURE][endpoint])
             for name in COMPARATORS for endpoint in ("early", "final")}
    contrasts = paired_results(gains, infer)
    practical = (RECIPE, PROPERTY)
    success = (all(contrasts[f"{name}/early"]["gain"] >= infer["early_practical_gain_pp"] for name in practical)
               and all(contrasts[f"{name}/early"]["simultaneous_interval"][0] > 0 for name in COMPARATORS)
               and all(contrasts[f"{name}/final"]["simultaneous_interval"][0] > -infer["terminal_harm_margin_pp"]
                       for name in practical))
    result = {"experiment": spec["experiment"], **hashes, "campaign_sha256": digest(base / "campaign.json"),
              "practical_campaign_gain": success, "contrasts": contrasts,
              "policy_means": {name: {key: float(np.mean(values)) for key, values in endpoints.items()}
                               for name, endpoints in scores.items()}}
    write(base / "campaign_summary.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("phase", choices=("screen", "campaign"))
    args = parser.parse_args()
    spec = read(args.base / "registration.json")
    result = analyze_screen(args.base, spec) if args.phase == "screen" else analyze_campaign(args.base, spec)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
