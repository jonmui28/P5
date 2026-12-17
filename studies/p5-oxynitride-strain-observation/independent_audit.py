"""Independently reconstruct E139 formation-energy and acquired-lattice replays."""

import argparse
import hashlib
import json
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist, pdist
from scipy.special import ndtr


ARMS = ("recipe_ei", "nominal_strain", "measured_strain", "rotated_strain")
ENDPOINTS = ("early", "final")


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    with path.open("rb") as data:
        return hashlib.file_digest(data, "sha256").hexdigest()


def require(valid, reason):
    if not valid:
        raise ValueError(reason)


def compare(first, second, context):
    if isinstance(first, dict):
        require(first.keys() == second.keys(), f"different {context} fields")
        for name in first:
            compare(first[name], second[name], f"{context} {name}")
    elif isinstance(first, list):
        require(len(first) == len(second), f"different {context} length")
        for i, (a, b) in enumerate(zip(first, second)):
            compare(a, b, f"{context} {i}")
    elif isinstance(first, (float, np.floating)):
        require(np.isclose(first, second, atol=2e-12, rtol=1e-13), f"{context}: {first} != {second}")
    else:
        require(first == second, f"{context}: {first} != {second}")


class Nominal:
    def __init__(self, features, a_element, bonds):
        self.distance = cdist(features, features)
        self.median = float(np.median(pdist(features)))
        self.role_a = np.asarray(a_element)
        self.slope = np.array([2**-0.5, 2**-0.5, 0.5, 0.5])
        self.multiplicity = np.array([8, 4, 4, 2], dtype=float) / 18.0
        self.curvature = 5.0 / 12.0
        self.optimal_parameter = np.sum(self.multiplicity * self.slope * bonds, axis=1) / self.curvature
        self.q0 = np.sum(self.multiplicity * (self.slope * self.optimal_parameter[:, None] - bonds)**2, axis=1)
        self.reference_bonds = bonds

    def schedule(self, settings):
        rng = np.random.default_rng(settings["seed"])
        memberships, starts = set(), []
        for _ in range(10_000):
            paid, remaining = [], set(range(len(self.q0)))
            while len(paid) < settings["counts"]["start"]:
                groups = {}
                for index in sorted(remaining):
                    groups.setdefault(self.role_a[index], []).append(index)
                eligible = sorted(index for rows in groups.values() if len(rows) >= 2 for index in rows)
                if not eligible:
                    break
                if not paid:
                    leader = int(rng.choice(eligible))
                else:
                    leader = min(eligible, key=lambda row: (-np.round(self.distance[row, paid].min(), 12), row))
                peers = [row for row in groups[self.role_a[leader]] if row != leader]
                partner = min(peers, key=lambda row: (np.round(self.distance[leader, row], 12), row))
                paid.extend([leader, partner])
                remaining.difference_update({leader, partner})
            identity = frozenset(paid)
            if len(paid) == settings["counts"]["start"] and identity not in memberships:
                memberships.add(identity)
                starts.append(paid)
            if len(starts) == 2 * settings["starts"]:
                return starts
        raise ValueError("failed to reconstruct the required distinct initial tapes")

    def exchange(self, paid, excess):
        pairs = [(i, i + 1) for i in range(0, 12, 2)]
        compatible = [(round(self.distance[paid[i], paid[j]], 12), int(paid[i]), int(paid[j]), i, j)
                      for i, j in combinations(range(12, len(paid)), 2) if self.role_a[paid[i]] == self.role_a[paid[j]]]
        moved = set()
        for _, _, _, i, j in sorted(compatible):
            if i not in moved and j not in moved:
                pairs.append((i, j))
                moved.update((i, j))
        shifted = excess.copy()
        description = []
        for i, j in pairs:
            left, right = int(paid[i]), int(paid[j])
            require(self.role_a[left] == self.role_a[right], "paired strain donors use differing nominal A roles")
            shifted[i], shifted[j] = excess[j], excess[i]
            description.append({"sites": [left, right], "same_a": True, "nominal_distance": self.distance[left, right],
                                "reference_distance_change": abs(self.optimal_parameter[left] - self.optimal_parameter[right]),
                                "nominal_mismatch_change": abs(self.q0[left] - self.q0[right]),
                                "excess_change": abs(excess[i] - excess[j])})
        require(np.array_equal(np.sort(shifted), np.sort(excess)) and (shifted >= 0).all(), "excess distribution changed")
        return shifted, description


def solve_gp(geometry, paid, query):
    train = geometry.distance[np.ix_(paid, paid)]
    transfer = geometry.distance[np.ix_(paid, query)]
    prepared = []
    for multiplier in (0.5, 1.5):
        denominator = multiplier * geometry.median / np.sqrt(5.0)
        a, b = train / denominator, transfer / denominator
        within = (1 + a + (a**2)/3) * np.exp(-a)
        cross = (1 + b + (b**2)/3) * np.exp(-b)
        within.flat[::len(paid) + 1] += 0.1
        sign, logdet = np.linalg.slogdet(within)
        require(sign > 0, "independent GP covariance must remain positive definite")
        transformed = np.linalg.solve(within, cross)
        sigma = np.sqrt(np.maximum(1 - np.einsum("ij,ij->j", cross, transformed), 1e-12))
        prepared.append((within, cross, sigma, logdet))
    return prepared


def predict(models, y, paid_q, query_q, coefficients, prior, y_scale):
    scale = np.asarray(coefficients) * (1000.0 / y_scale)
    center = np.mean(paid_q)
    adjusted_y = y[:, None] + (paid_q[:, None] - center) * scale
    penalty = (query_q[:, None] - center) * scale
    expectation, fits, logp = [], [], []
    for covariance, cross, sigma, logdet in models:
        solved = np.linalg.solve(covariance, adjusted_y)
        means = cross.T @ solved - penalty
        surplus = means - y.max()
        normalized = surplus / sigma[:, None]
        expected = surplus * ndtr(normalized) + sigma[:, None] * np.exp(-0.5 * normalized**2) / np.sqrt(2 * np.pi)
        logp.append(-0.5 * (logdet + np.sum(adjusted_y * solved, axis=0)) + np.log(prior))
        fits.append(means)
        expectation.append(expected)
    evidence = np.concatenate(logp)
    raw = np.exp(evidence - evidence.max())
    posterior = raw / raw.sum()
    masses = posterior.reshape(2, len(prior)).sum(axis=0)
    return {"ei": np.column_stack(expectation) @ posterior, "mean": np.column_stack(fits) @ posterior,
            "lambda": float(masses @ coefficients), "positive": float(masses[np.asarray(coefficients) > 0].sum())}


def proposal(geometry, policy, paid, rewards, lattice, settings, needs_details):
    order = np.argsort(paid)
    query = np.setdiff1d(np.arange(len(geometry.q0)), paid)
    scale = max(rewards.std(), 1e-9)
    y = (rewards[order] - rewards.mean()) / scale
    gp = solve_gp(geometry, paid[order], query)
    q0, query_q0 = geometry.q0[paid], geometry.q0[query]
    values = settings["strain"]
    coeff, weights = values["lambda_ev_atom_angstrom2"], values["lambda_prior"]
    if policy == ARMS[0]:
        scored = predict(gp, y, q0[order], query_q0, [0], [1], scale)
        return query, scored["ei"], None
    if policy == ARMS[1]:
        scored = predict(gp, y, q0[order], query_q0, coeff, weights, scale)
        return query, scored["ei"], None
    excess = geometry.curvature * (lattice - geometry.optimal_parameter[paid])**2
    individual = (lattice[:, None] * geometry.slope - geometry.reference_bonds[paid])**2
    require(np.allclose(np.sum(individual * geometry.multiplicity, axis=1), q0 + excess, rtol=1e-12, atol=1e-13),
            "paid four-contact mismatch decomposition violated")
    rotated, swaps = geometry.exchange(paid, excess)
    physical = rotated if policy == ARMS[3] else excess
    fitted = predict(gp, y, (q0 + physical)[order], query_q0, coeff, weights, scale)
    if policy != ARMS[2] or not needs_details:
        return query, fitted["ei"], None
    permuted = predict(gp, y, (q0 + rotated)[order], query_q0, coeff, weights, scale)
    nominal = predict(gp, y, q0[order], query_q0, coeff, weights, scale)
    recipe = predict(gp, y, q0[order], query_q0, [0], [1], scale)
    top = np.lexsort((query, -recipe["ei"]))[:8]
    details = {"count": len(paid), "paid": paid.tolist(), "intact_site": int(query[np.argmax(fitted["ei"])]),
               "rotated_site": int(query[np.argmax(permuted["ei"])]), "recipe_site": int(query[np.argmax(recipe["ei"])]),
               "nominal_site": int(query[np.argmax(nominal["ei"])]), "swaps": swaps,
               "mean_absolute_mean_shift": float(np.mean(np.abs(fitted["mean"][top] - permuted["mean"][top]))),
               "mean_absolute_ei_shift": float(np.mean(np.abs(fitted["ei"][top] - permuted["ei"][top]))),
               "intact_lambda_mean": fitted["lambda"], "rotated_lambda_mean": permuted["lambda"],
               "intact_lambda_nonzero_probability": fitted["positive"], "rotated_lambda_nonzero_probability": permuted["positive"]}
    return query, fitted["ei"], details


def trajectories(model, raw, starts, y, lattice, config, binding, mode):
    require(all(raw[key] == value for key, value in binding.items()), f"{mode} frozen execution binding changed")
    require(raw["mode"] == mode and raw["development_rows"] == len(y) and raw["optimum"] == y.max(),
            f"{mode} wrong evaluator or archive")
    compare(starts, [start["paid"] for start in raw["trials"]], f"{mode} fixed initial panel")
    first, last = config["counts"]["start"], config["counts"]["total"]
    arms = ARMS[:2] if mode == "headroom" else ARMS
    curves, records, ties = {arm: [] for arm in arms}, [], []
    for num, trial in enumerate(raw["trials"], start=1):
        require(set(trial["arms"]) == set(arms), f"{mode} policy set")
        if mode == "headroom":
            require(lattice is None and "pairing" not in trial, "acquired lattice in headroom")
        for arm, report in trial["arms"].items():
            name = f"{mode}, start {num}, {arm}"
            sites = report["sites"]
            require(sites[:first] == trial["paid"] and len(sites) == len(set(sites)) == last
                    and all(type(s) is int and 0 <= s < len(y) for s in sites), f"invalid paid tape {name}")
            outcome = y[sites]
            regret = y.max() - np.maximum.accumulate(outcome)
            require(np.array_equal(outcome, report["assays"]) and np.array_equal(regret, report["regret"]),
                    f"failed verified receipt or regret in {name}")
            curves[arm].append(regret)
            rows = iter(trial["pairing"]) if arm == ARMS[2] else iter(())
            for i in range(first, last):
                paid = np.asarray(sites[:i], dtype=int)
                geometries = lattice[paid] if arm in ARMS[2:] else None
                query, score, details = proposal(model, arm, paid, y[paid], geometries, config, True)
                selected, actual = int(query[np.argmax(score)]), sites[i]
                if selected != actual:
                    where = np.searchsorted(query, [selected, actual])
                    gap = float(score[where[0]] - score[where[1]])
                    require(abs(gap) <= 5e-13, f"different choice for {name} at assay {i+1}: {selected}, {actual}, {gap}")
                    ties.append({"arm": arm, "start": num, "assay": i+1, "gap": gap})
                if details is not None:
                    compare(details, next(rows), f"{name} same-history assay {i+1}")
                    records.append({"start": num, **details})
            require(next(rows, None) is None, f"unexpected extra swap diagnostics for {name}")
    return {arm: np.asarray(history) for arm, history in curves.items()}, records, ties


def endpoint_values(curves, settings):
    low, high = settings["counts"]["early"]
    return {arm: np.column_stack((q[:, low-1:high].mean(axis=1), q[:, -1])) for arm, q in curves.items()}


def means(values):
    return {arm: dict(zip(ENDPOINTS, tray.mean(axis=0).tolist())) for arm, tray in values.items()}


def paired_gains(values, settings):
    rule = settings["inference"]
    n = len(values[ARMS[2]])
    draws = np.random.default_rng(rule["bootstrap_seed"]).integers(n, size=(rule["bootstrap_draws"], n))
    quantile = rule["familywise_alpha"] / 12
    summary = {}
    for arm in (ARMS[0], ARMS[1], ARMS[3]):
        gain = values[arm] - values[ARMS[2]]
        floor, ceiling = np.quantile(gain[draws].mean(axis=1), [quantile, 1-quantile], axis=0)
        summary[arm] = {end: {"mean_gain": float(gain[:, i].mean()), "lower": float(floor[i]), "upper": float(ceiling[i]),
                              "wins": int((gain[:, i] > 0).sum()), "ties": int((gain[:, i] == 0).sum()),
                              "losses": int((gain[:, i] < 0).sum())} for i, end in enumerate(ENDPOINTS)}
    return summary


def pairing_summary(records, settings):
    spec = settings["pairing_adequacy"]
    active = { (r["start"], r["count"]) for r in records
              if sum(q["excess_change"] >= spec["min_excess_change"] for q in r["swaps"]) >= spec["min_swaps"]
              and (r["mean_absolute_mean_shift"] >= spec["min_mean_shift"] or r["intact_site"] != r["rotated_site"]) }
    per_start = [sum(owner == i for owner, _ in active) for i in range(1, settings["starts"] + 1)]
    good = sum(q >= spec["min_active_steps_per_start"] for q in per_start)

    def count(rows):
        return {"opportunities": len(rows), "qualifying_opportunities": sum((r["start"], r["count"]) in active for r in rows),
                "mean_swaps": float(np.mean([len(r["swaps"]) for r in rows])),
                "mean_reference_distance_change": float(np.mean([p["reference_distance_change"] for r in rows for p in r["swaps"]])),
                "mean_absolute_mean_shift": float(np.mean([r["mean_absolute_mean_shift"] for r in rows])),
                "mean_absolute_ei_shift": float(np.mean([r["mean_absolute_ei_shift"] for r in rows])),
                "mean_lambda": float(np.mean([r["intact_lambda_mean"] for r in rows])),
                "mean_nonzero_lambda_probability": float(np.mean([r["intact_lambda_nonzero_probability"] for r in rows])),
                "changes_vs_recipe": sum(r["intact_site"] != r["recipe_site"] for r in rows),
                "changes_vs_nominal": sum(r["intact_site"] != r["nominal_site"] for r in rows),
                "changes_vs_rotation": sum(r["intact_site"] != r["rotated_site"] for r in rows)}

    lo, hi = settings["counts"]["early"]
    return {"all": count(records), "early": count([r for r in records if lo <= r["count"] + 1 <= hi]),
            "qualifying_steps_per_start": per_start, "qualifying_starts": good, "adequate": good >= spec["min_active_starts"]}


def decision(gains, adequate, settings):
    rules = settings["inference"]
    require(tuple(settings["headroom_endpoints"]) == ENDPOINTS, "E139 expects both registered practical endpoints")
    flags = {}
    for endpoint, companion in zip(ENDPOINTS, ENDPOINTS[::-1]):
        criteria = {"practical_gain_against_both_recipe_arms": min(gains[a][endpoint]["mean_gain"] for a in ARMS[:2])
                    >= rules["practical_gain_mev_atom"],
                    "positive_adjusted_bounds_against_all_comparators": min(gains[a][endpoint]["lower"] for a in gains) > 0,
                    "companion_noninferiority_against_both_recipe_arms": min(gains[a][companion]["lower"] for a in ARMS[:2])
                    > -rules["companion_harm_margin_mev_atom"],
                    "rotation_adequate": adequate}
        flags[endpoint] = {**criteria, "supports_practical_gain": all(criteria.values())}
    return flags


def archive_vetted_cells(source, roles, ids, read_lattice):
    from archive_index import archive_rows, items

    blob, columns, spans = archive_rows(source)
    y, a = [], []
    for row_id, species in zip(ids, roles):
        offsets = list(items(blob, spans[row_id][0]))
        row_formula = json.loads(blob[slice(*offsets[columns["formula"]])])
        require(row_formula == "".join(species) + "O2N", "selected formula no longer joins the exact source ID")
        value = json.loads(blob[slice(*offsets[columns["e_form"]])])
        require(type(value) in (int, float) and np.isfinite(value), "invalid signed whole-cell formation energy")
        y.append(-1000.0 * value / 5.0)
        if read_lattice:
            native = json.loads(blob[slice(*offsets[columns["structure"]])])
            sites = native["sites"]
            require(len(sites) == 5 and all(len(s["species"]) == 1 and s["species"][0]["occu"] == 1 for s in sites),
                    "invalid conventional five-site occupancy")
            elements = [s["species"][0]["element"] for s in sites]
            require(sorted(elements) == sorted([*species, "O", "O", "N"]), "cubic site composition differs from nominal row")
            matrix = np.asarray(native["lattice"]["matrix"], dtype=float)
            norms = np.linalg.norm(matrix, axis=1)
            require(matrix.shape == (3, 3) and np.isfinite(matrix).all() and min(norms) > 0
                    and np.allclose(matrix @ matrix.T, np.eye(3) * np.mean(norms**2), atol=1e-7, rtol=1e-7),
                    "published cell is not the preregistered conventional cubic form")
            a.append(float(np.sqrt(np.mean(norms**2))))
    return np.asarray(y), np.asarray(a)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("base", type=Path)
    cli.add_argument("stage", choices=("headroom", "campaign"))
    cli.add_argument("--source", type=Path, required=True)
    args = cli.parse_args()
    base = args.base
    reg_path, prepared = base / "registration.json", base / "development.npz"
    config = read(reg_path)
    run_binding = {"experiment": 139, "registration_sha256": sha(reg_path),
                   "dataset_sha256": sha(prepared), "worker_sha256": sha(base / "worker.py")}
    require(config["experiment"] == 139 and config["frozen_worker_sha256"] == run_binding["worker_sha256"],
            "worker or experiment differs from reviewed E139")
    pins = {"radii_receipt_sha256": "radii_receipt.json", "nominal_roster_file_sha256": "nominal_roster.json",
            "nominal_inputs_sha256": "nominal.npz", "nominal_input_receipt_sha256": "nominal_input_receipt.json",
            "geometry_preflight_sha256": "geometry_preflight.json", "preflight_sha256": "preflight.json"}
    for key, name in pins.items():
        require(sha(base / name) == config[key], f"reviewed nominal hash differs for {name}")
    require(sha(args.source) == config["source_sha256"], "immutable Castelli source does not match")
    receipt = read(base / "input_receipt.json")
    require(receipt["registration_sha256"] == run_binding["registration_sha256"]
            and receipt["development_sha256"] == run_binding["dataset_sha256"]
            and receipt["source_sha256"] == config["source_sha256"]
            and receipt["plan_review_sha256"] == sha(base / "PLAN_REVIEW.md"), "prepared archive approval pin differs")
    roster = read(base / "nominal_roster.json")
    keys = [row["roles"] for row in roster]
    ids = [row["source_id"] for row in roster]
    radii = read(base / "radii_receipt.json")["values_angstrom"]
    role_radii = np.array([[radii[a], radii[b]] for a, b in keys])
    bonds = np.repeat(role_radii, 2, axis=1) + np.array([radii["O"], radii["N"], radii["O"], radii["N"]])
    with np.load(base / "nominal.npz", allow_pickle=False) as public:
        require(np.array_equal(public["nominal_bonds"], bonds) and public["source_ids"].tolist() == ids
                and public["nominal_keys"].tolist() == keys, "independent radius and source roster reconstruction differs")
        model = Nominal(public["x"], public["a_element"], bonds)
        require(np.allclose(model.q0, public["nominal_q0"], atol=1e-12, rtol=0)
                and np.allclose(model.optimal_parameter, public["nominal_a0"], atol=1e-12, rtol=0), "nominal quadratic mismatch differs")
        with np.load(prepared, allow_pickle=False) as bank:
            require(all(np.array_equal(bank[key], public[key]) for key in public.files), "prepared nominal recipe fields changed")
            y = bank["y"]
    actual_y, _ = archive_vetted_cells(args.source, keys, ids, False)
    require(np.array_equal(y, actual_y), "publisher e_form join or transformation to meV/atom differs")
    starts = model.schedule(config)
    schedule_hash = hashlib.sha256(json.dumps(starts, separators=(",", ":")).encode()).hexdigest()
    require(schedule_hash == config["panels_sha256"], "independently reconstructed starting schedule differs")
    n = config["starts"]
    head_path, gate_path = base / "headroom.json", base / "headroom_gate.json"
    head = read(head_path)
    curves, _, head_ties = trajectories(model, head, starts[:n], y, None, config, run_binding, "headroom")
    means_head = means(endpoint_values(curves, config))
    compare(means_head, head["baseline_regret"], "raw headroom means")
    passes = [end for end in config["headroom_endpoints"] if min(row[end] for row in means_head.values()) >= config["headroom_margin"]]
    gate = {**run_binding, "headroom_sha256": sha(head_path), "baseline_regret": means_head,
            "continues": bool(passes), "qualifying_endpoints": passes}
    compare(gate, read(gate_path), "independently reproduced baseline receipt")
    audit = {**gate, "headroom_gate_sha256": sha(gate_path), "headroom_paths": n*2, "numerical_headroom_ties": head_ties}
    if args.stage == "campaign":
        require(bool(passes), "no qualifying endpoint; structural archive member stays unopened")
        raw_path = base / "campaign.json"
        raw = read(raw_path)
        require(raw["headroom_gate_sha256"] == audit["headroom_gate_sha256"]
                and raw["headroom_sha256"] == gate["headroom_sha256"], "reserved stage bound to wrong gate")
        with np.load(prepared, allow_pickle=False) as bank:
            lattice = bank["lattice_a"]
        _, source_a = archive_vetted_cells(args.source, keys, ids, True)
        require(np.allclose(lattice, source_a, atol=1e-12, rtol=0), "exact public conventional cubic lattice differs")
        curves, history, ties = trajectories(model, raw, starts[n:], y, lattice, config, run_binding, "campaign")
        values = endpoint_values(curves, config)
        regret, gain, control = means(values), paired_gains(values, config), pairing_summary(history, config)
        conclusion = decision(gain, control["adequate"], config)
        official = read(base / "summary.json")
        compare(regret, official["campaign_endpoint_regret"], "independent end point means")
        compare(gain, official["adjusted_paired_gains"], "independent paired intervals")
        compare(control, official["rotation"], "independent realized structure reassignment")
        compare(conclusion, official["decision"], "independent outcome decision")
        audit.update(campaign_sha256=sha(raw_path), campaign_paths=n*4, same_history_checks=len(history),
                     numerical_campaign_ties=ties, endpoint_regret=regret, adjusted_paired_gains=gain,
                     rotation=control, decision=conclusion)
    result = base / f"independent_{args.stage}_audit.json"
    result.write_text(json.dumps(audit, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(result.name)


if __name__ == "__main__":
    main()
