"""Independent post-run audit of E142’s two new paid-history controls."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

from frozen_independent_audit import Public, check, laplace, max_policy, need, rank, read, recipe_fit, sha


ORIGINAL = ("recipe_ei", "nominal_phase", "measured_phase", "swapped_phase")
ADDED = ("masked_vec", "active_swap_phase")


def minimum_reassignment(model, paid, labels):
    classes = sorted([sorted(paid[labels == 0].tolist()), sorted(paid[labels == 1].tolist())],
                     key=lambda rows: (len(rows), rows))
    smaller, bigger = classes
    n = len(smaller) + len(bigger)
    overlap = [min(2 * k, n - 2 * k) for k in range(len(smaller) + 1)]
    k = overlap.index(max(overlap))
    if not k:
        return labels.copy(), [], overlap[0]
    real_money = np.round(model.distance[np.ix_(smaller, bigger)], 12)
    # Zero dummy costs require all available dummies to be used, with exactly k real moves.
    everything = np.column_stack((real_money, np.zeros((len(smaller), len(smaller)-k))))
    row, column = linear_sum_assignment(everything)
    accepted = [(smaller[r], bigger[c]) for r, c in zip(row, column) if c < len(bigger)]
    output = labels.copy()
    lookup = {int(value): i for i, value in enumerate(paid)}
    for a, b in accepted:
        output[lookup[a]], output[lookup[b]] = labels[lookup[b]], labels[lookup[a]]
    need(len(accepted) == k and np.array_equal(np.sort(labels), np.sort(output))
         and np.array_equal(labels < 0, output < 0), "reassignment cardinality or inventory differs")
    return output, accepted, overlap[k]


def masked_nominal(model, paid, labels):
    return np.where(labels < 0, -1, model.vector[paid] >= np.median(model.vector)).astype(int)


def scores(model, paid, observed, labels, config):
    position = np.argsort(paid)
    confirm = observed[position]
    y = (confirm-confirm.mean()) / max(confirm.std(), 1e-9)
    query = np.setdiff1d(np.arange(len(model.x)), paid)
    kernels = tuple(model.kernels(paid[position], query))
    mean, improvement, weights = recipe_fit(kernels, y)
    top = rank(query, improvement)[:8]

    def fit(marker):
        marker = marker[position]
        available = marker >= 0
        n = int(available.sum())
        if not n:
            return mean, improvement
        ratios = n / (n + config["phase"]["blend_count"])
        policy = []
        for body, test in kernels:
            k = body[np.ix_(available, available)]
            c = test[available]
            estimates = [laplace(k, c, y[available], marker[available] == target) for target in (0, 1)]
            policy.append(max_policy(*estimates, y.max()))
        predicted, expected = zip(*policy)
        return (1-ratios)*mean + ratios*(weights @ predicted), (1-ratios)*improvement + ratios*(weights @ expected)

    return query, top, fit


def exact_history_report(model, raw, previous, starts, config, y, labels):
    need(raw["mode"] == "campaign" and len(starts) == len(raw["trials"]) == len(previous["trials"]),
         "wrong raw or inherited reserved panel sizes")
    need(len(y) == raw["development_rows"] and float(y.max()) == raw["optimum"], "wrong inherited archive optimum")
    need(raw["replayed_parent_trajectory_count"] == len(starts)*len(ORIGINAL), "wrong inherited replay count")
    arms = (*ORIGINAL, *ADDED)
    first, stop = config["counts"]["start"], config["counts"]["total"]
    result = {arm: [] for arm in arms}
    pairing = []
    for index, (record, sealed, start) in enumerate(zip(raw["trials"], previous["trials"], starts), 1):
        need(start == record["paid"] == sealed["paid"] and set(record["arms"]) == set(arms),
             f"changed initial tape or arm set on start {index}")
        for arm in ORIGINAL:
            need(record["arms"][arm] == sealed["arms"][arm], f"{arm} changed frozen parent path")
        for arm in arms:
            profile = record["arms"][arm]
            paid = np.asarray(profile["sites"])
            reward = y[paid]
            need(paid[:first].tolist() == start and len(np.unique(paid)) == len(paid) == stop
                 and paid.min() >= 0 and paid.max() < len(y), f"invalid {arm} paid IDs")
            regret = y.max() - np.maximum.accumulate(reward)
            need(np.array_equal(reward, profile["assays"]) and np.array_equal(regret, profile["regret"]),
                 f"{arm} path contains nonconfirmed outcomes")
            result[arm].append(regret)
            if arm in ADDED:
                for count in range(first, stop):
                    tape = paid[:count]
                    marker = labels[tape]
                    if arm == ADDED[0]:
                        alternate = masked_nominal(model, tape, marker)
                    else:
                        alternate, _, _ = minimum_reassignment(model, tape, marker)
                    query, _, fit = scores(model, tape, reward[:count], marker, config)
                    selected = int(query[rank(query, fit(alternate)[1])[0]])
                    need(selected == paid[count], f"{arm}, start {index}, assay {count+1} candidate differs")
        rows = []
        need(len(record["pairing"]) == len(sealed["pairing"]) == stop-first, "wrong diagnostic history length")
        for count, row, historical in zip(range(first, stop), record["pairing"], sealed["pairing"]):
            tape = np.asarray(record["arms"]["measured_phase"]["sites"][:count])
            acquired = labels[tape]
            summary = {key: row[key] for key in ("paid", "count", "paid_labels", "intact_site",
                                                 "nominal_site", "recipe_site", "recognized_count",
                                                 "bcc_count", "fcc_count", "phase_weight")}
            check(summary, {key: historical[key] for key in summary}, "inherited same-history diagnostic")
            need(row["prior_swap_site"] == historical["rotated_site"] and row["prior_swaps"] == historical["swaps"],
                 "old comparison control changed on measured history")
            check(row["prior_mean_absolute_mean_shift"], historical["mean_absolute_mean_shift"], "old mean shift")
            check(row["prior_mean_absolute_ei_shift"], historical["mean_absolute_ei_shift"], "old EI shift")
            need(row["paid"] == tape.tolist() and row["paid_labels"] == acquired.tolist(), "diagnostic used wrong paid tape")
            alternative, pairs, quotient = minimum_reassignment(model, tape, acquired)
            matched_nominal = masked_nominal(model, tape, acquired)
            need([tuple(swap["sites"]) for swap in row["swaps"]] == pairs
                 and row["swapped_labels"] == alternative.tolist() and row["masked_vec_labels"] == matched_nominal.tolist(),
                 "matched labels differ from minimum-distance optimum")
            check(row["effective_label_movement_count"], quotient, "maximum phase-name-invariant disagreement")
            check(row["label_movement_count"], 2*len(pairs), "raw Hamming count")
            known = int(sum(acquired >= 0))
            check(row["effective_label_movement_fraction"], quotient / known if known else 0., "phase-name quotient fraction")
            for saved, (a, b) in zip(row["swaps"], pairs):
                check(saved, {"sites": [a,b], "shared_elements": int(model.shared[a,b]),
                              "same_chemistry": model.support[a] == model.support[b],
                              "nominal_distance": model.distance[a,b], "label_change": 1}, "paid swap edge")
            query, top, fit = scores(model, tape, y[tape], acquired, config)
            intact, control, masked = [fit(marker) for marker in (acquired, alternative, matched_nominal)]
            look = {"intact_site": int(query[rank(query, intact[1])[0]]),
                    "rotated_site": int(query[rank(query, control[1])[0]]),
                    "masked_vec_site": int(query[rank(query, masked[1])[0]]),
                    "mean_absolute_mean_shift": float(np.abs(intact[0][top]-control[0][top]).mean()),
                    "mean_absolute_ei_shift": float(np.abs(intact[1][top]-control[1][top]).mean()),
                    "masked_vec_mean_absolute_mean_shift": float(np.abs(intact[0][top]-masked[0][top]).mean()),
                    "masked_vec_mean_absolute_ei_shift": float(np.abs(intact[1][top]-masked[1][top]).mean())}
            check(look, {name: row[name] for name in look}, f"same-history E142 decisions on start {index}, count {count}")
            rows.append(row)
        pairing.append(rows)
    return {arm: np.asarray(curve) for arm, curve in result.items()}, pairing


def paired_results(curves, config):
    low, high = config["counts"]["early"]
    endpoints = {}
    for arm, values in curves.items():
        endpoints[arm] = {"early": values[:, low-1:high].mean(axis=1), "final": values[:, -1]}
    comparators = [arm for arm in curves if arm != "measured_phase"]
    inference = config["inference"]
    n = len(curves["measured_phase"])
    draws = np.random.default_rng(inference["bootstrap_seed"]).integers(n, size=(inference["bootstrap_draws"], n))
    cutoff = inference["familywise_alpha"] / (2*2*len(comparators))
    estimates = {}
    for arm in comparators:
        estimates[arm] = {}
        for name in ("early", "final"):
            gain = endpoints[arm][name] - endpoints["measured_phase"][name]
            lower, upper = np.quantile(gain[draws].mean(axis=1), [cutoff, 1-cutoff])
            estimates[arm][name] = {"mean_gain": float(gain.mean()), "lower": float(lower), "upper": float(upper),
                                    "wins": int(sum(gain > 0)), "ties": int(sum(gain == 0)), "losses": int(sum(gain < 0))}
    return {arm: {name: float(values.mean()) for name, values in columns.items()}
            for arm, columns in endpoints.items()}, estimates


def confirm_assessment(official, curves, trails, estimates, endpoints, config, common, cap):
    require_regret = {}
    for arm, both in endpoints.items():
        final = curves[arm][:, -1]
        require_regret[arm] = {**both, "final_exact": int(sum(final == 0)), "final_within20": int(sum(final <= 20)),
                               "final_over100": int(sum(final > 100)), "final_worst": float(final.max())}
    check(require_regret, official["regret"], "confirmed regret and final target performance")
    for arm, result in estimates.items():
        for endpoint, data in result.items():
            saved = official["paired_gains"][arm][endpoint]
            check(data["mean_gain"], saved["mean"], f"{arm} {endpoint} paired mean")
            check([data["lower"], data["upper"]], saved["adjusted_interval"], f"{arm} {endpoint} adjusted interval")

    spec = config["pairing"]

    def activation(row):
        return (len(row["swaps"]) >= spec["min_swaps"] and row["effective_label_movement_count"] >= spec["min_effective_labels"]
                and row["effective_label_movement_fraction"] >= spec["min_effective_fraction"]
                and (row["mean_absolute_ei_shift"] >= spec["min_mean_ei_shift"] or row["rotated_site"] != row["intact_site"]))

    def report(rule):
        counts = [sum(rule(row) for row in start) for start in trails]
        return {"per_start": counts, "adequate_steps": sum(counts),
                "adequate_starts": sum(count >= spec["min_active_steps"] for count in counts)}

    def legacy(row, prefix):
        if prefix:
            return len(row["prior_swaps"]) >= 2 and (row["prior_mean_absolute_mean_shift"] >= .01
                                                       or row["prior_swap_site"] != row["intact_site"])
        return len(row["swaps"]) >= 2 and (row["mean_absolute_mean_shift"] >= .01
                                             or row["rotated_site"] != row["intact_site"])

    control = report(activation)
    control["adequate"] = control["adequate_starts"] >= spec["min_active_starts"]
    rows = [row for start in trails for row in start]
    all_pairs = [edge for row in rows for edge in row["swaps"]]
    pairing = {"active": control, "active_under_legacy_criterion": report(lambda row: legacy(row, False)),
               "prior_under_legacy_criterion": report(lambda row: legacy(row, True)),
               "active_choice_changes": sum(row["rotated_site"] != row["intact_site"] for row in rows),
               "masked_choice_changes": sum(row["masked_vec_site"] != row["intact_site"] for row in rows),
               "active_edges": len(all_pairs), "active_edges_outside_prior_locality": sum(
                   not edge["same_chemistry"] and (edge["shared_elements"] < 2 or edge["nominal_distance"] > cap)
                   for edge in all_pairs),
               "mean_active_edge_distance": float(np.mean([edge["nominal_distance"] for edge in all_pairs])) if all_pairs else 0.}
    check(pairing, official["adequacy"], "active and historical control adequacy")

    results = {}
    for endpoint, companion in (("final", "early"), ("early", "final")):
        practical = all(estimates[arm][endpoint]["mean_gain"] >= config["inference"]["practical_gain_mev_atom"]
                        and estimates[arm][endpoint]["lower"] > 0 for arm in ORIGINAL[:2])
        companion_safe = min(estimates[arm][companion]["lower"] for arm in ORIGINAL[:2]) >= -config["inference"]["companion_harm_margin_mev_atom"]
        direct = all(estimates[arm][endpoint]["lower"] > 0 for arm in ADDED)
        results[endpoint] = {"baselines_practical": practical, "companion_harm_safeguard": companion_safe,
                             "identity_controls_positive": direct,
                             "identity_attribution": endpoint in common and practical and companion_safe and direct and control["adequate"]}
    check(results, official["decision"], "registered attribution and companion-harm rule")
    return pairing, results


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("base", type=Path)
    args = cli.parse_args()
    base = args.base
    config = read(base / "registration.json")
    original = read(base / "e141_registration.json")
    need(sha(base / "frozen_independent_audit.py") == "66d5795d94c009d5bf4c86350bcd209dd0f3770f5264da5eb8bc20c556e0b777",
         "independent E141 numerics differ from sealed prior audit")
    for key, name in {"parent_worker_sha256": "frozen_worker.py", "parent_registration_sha256": "e141_registration.json",
                      "parent_headroom_sha256": "e141_headroom.json", "parent_headroom_gate_sha256": "e141_headroom_gate.json",
                      "parent_campaign_sha256": "e141_campaign.json", "nominal_inputs_sha256": "nominal.npz",
                      "dataset_sha256": "development.npz"}.items():
        need(config[key] == sha(base / name), f"changed inherited E141 artifact {name}")
    past = read(base / "e141_campaign.json")
    old_head = read(base / "e141_headroom.json")
    exact_old_gate = read(base / "e141_headroom_gate.json")
    first, last = config["counts"]["early"]
    old_means = {}
    for arm in ORIGINAL[:2]:
        arr = np.array([entry["arms"][arm]["regret"] for entry in old_head["trials"]])
        old_means[arm] = {"early": float(arr[:, first-1:last].mean()), "final": float(arr[:, -1].mean())}
    check(old_means, exact_old_gate["baseline_regret"], "published independently verified E141 gate")
    qualified = [key for key in original["headroom_endpoints"] if min(arm[key] for arm in old_means.values()) >= original["headroom_margin"]]
    need(bool(qualified) and qualified == exact_old_gate["qualifying_endpoints"], "inherited baseline gate does not pass")
    nominal = base / "nominal.npz"
    with np.load(nominal, allow_pickle=False) as public, np.load(base / "development.npz", allow_pickle=False) as tape:
        need(set(tape.files) == {"x", "composition", "vec", "y", "structure"}, "additional E142 data available")
        fields = ("x", "composition", "vec")
        need(all(np.array_equal(public[key], tape[key]) for key in fields), "public features differ from evaluated tape")
        model = Public(*(public[key] for key in fields))
        y, labels = tape["y"], tape["structure"]
    schedule = model.starts(original)
    need(hashlib.sha256(json.dumps(schedule, separators=(",", ":")).encode()).hexdigest() == config["panels_sha256"],
         "independent inherited panel differs")
    run_file = base / "campaign.json"
    raw = read(run_file)
    checks = {"experiment": 142, "registration_sha256": sha(base / "registration.json"), "worker_sha256": sha(base / "worker.py"),
              "plan_review_sha256": sha(base / "PLAN_REVIEW.md"), "dataset_sha256": config["dataset_sha256"],
              "parent_campaign_sha256": config["parent_campaign_sha256"]}
    need(all(raw[key] == value for key, value in checks.items()), "E142 exact worker/campaign binding differs")
    arrays, diagnostics = exact_history_report(model, raw, past, schedule[original["starts"]:], config, y, labels)
    endpoints, gains = paired_results(arrays, config)
    pairing, decision = confirm_assessment(read(base / "assessment.json"), arrays, diagnostics, gains, endpoints,
                                           config, qualified, model.cap)
    meaningful = [row for start in diagnostics for row in start]
    active = [row for row in meaningful if row["intact_site"] != row["rotated_site"]]
    masked = [row for row in meaningful if row["intact_site"] != row["masked_vec_site"]]
    swaps = [edge for row in meaningful for edge in row["swaps"]]
    count_legacy_edges = sum(edge["same_chemistry"] or (edge["shared_elements"] >= 2 and edge["nominal_distance"] <= model.cap)
                             for edge in swaps)
    summary = {"binding": checks, "campaign_sha256": sha(run_file), "parent_gate_qualifying_endpoints": qualified,
               "inherited_confirmed_paths": original["starts"] * len(ORIGINAL), "independently_reconstructed_new_paths": original["starts"] * len(ADDED),
               "same_history_checks": len(meaningful), "changed_active_choices": len(active), "changed_masked_choices": len(masked),
               "strong_reassignment_edges": len(swaps), "strong_edges_outside_E141_rule": len(swaps)-count_legacy_edges,
               "endpoint_regret": endpoints, "paired_gains_10_family": gains, "adequacy": pairing, "decision": decision}
    (base / "independent_campaign_audit.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print("independent_campaign_audit.json")


if __name__ == "__main__":
    main()
