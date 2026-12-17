"""Independent dense reconstruction of P5 Experiment 140."""

import argparse
import csv
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist, pdist
from scipy.special import ndtr, softmax


ARMS = ("recipe_ei", "nominal_leverage", "measured_leverage", "rotated_leverage")
ENDS = ("early", "final")


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def need(check, description):
    if not check:
        raise ValueError(description)


def compare(actual, expected, context):
    if isinstance(actual, dict):
        need(actual.keys() == expected.keys(), f"{context} fields differ")
        for key in actual:
            compare(actual[key], expected[key], f"{context} {key}")
    elif isinstance(actual, list):
        need(len(actual) == len(expected), f"{context} length differs")
        for i, (left, right) in enumerate(zip(actual, expected)):
            compare(left, right, f"{context}[{i}]")
    elif isinstance(actual, (float, np.floating)):
        need(np.isclose(actual, expected, rtol=3e-13, atol=4e-12), f"{context}: {actual} != {expected}")
    else:
        need(actual == expected, f"{context}: {actual} != {expected}")


class Public:
    def __init__(self, x, composition, radius_cv):
        self.x = x
        self.support = composition > 0
        self.chemistry = list(map(tuple, self.support))
        self.cv = radius_cv
        self.distance = cdist(x, x)
        self.scale = np.median(pdist(x))

    def starts(self, spec):
        rng = np.random.default_rng(spec["seed"])
        panels, keys = [], set()
        for _ in range(10_000):
            paid = []
            groups = {}
            for i, chemistry in enumerate(self.chemistry):
                groups.setdefault(chemistry, set()).add(i)
            for _ in range(6):
                offered = sorted(i for peers in groups.values() if len(peers) > 1 for i in peers)
                if not offered:
                    break
                if not paid:
                    lead = int(rng.choice(offered))
                else:
                    lead = min(offered, key=lambda i: (-round(float(min(self.distance[i, paid])), 12), i))
                peers = groups[self.chemistry[lead]]
                partner = min(peers - {lead}, key=lambda i: (round(float(self.distance[lead, i]), 12), i))
                paid.extend((lead, partner))
                peers.difference_update((lead, partner))
            membership = frozenset(paid)
            if len(paid) == 12 and membership not in keys:
                keys.add(membership)
                panels.append(paid)
            if len(panels) == 2 * spec["starts"]:
                return panels
        raise ValueError("public panels did not reach the registered number")

    def rotation(self, paid, ranks):
        first = [(i, i + 1) for i in range(0, 12, 2)]
        remaining = [(round(float(self.distance[paid[i], paid[j]]), 12), paid[i], paid[j], i, j)
                     for i, j in itertools.combinations(range(12, len(paid)), 2)
                     if self.chemistry[paid[i]] == self.chemistry[paid[j]]]
        used = set()
        for _, _, _, i, j in sorted(remaining):
            if i not in used and j not in used:
                first.append((i, j))
                used.update((i, j))
        moved = ranks.copy()
        records = []
        for left, right in first:
            a, b = int(paid[left]), int(paid[right])
            need(self.chemistry[a] == self.chemistry[b], "rank swap changed element set")
            moved[left], moved[right] = ranks[right], ranks[left]
            components = int(sum(self.chemistry[a]))
            records.append({"sites": [a, b], "component_count": components, "shared_elements": components,
                            "nominal_distance": self.distance[a, b], "rank_change": abs(ranks[left] - ranks[right])})
        need(np.array_equal(np.sort(ranks), np.sort(moved)), "rank swap changed marker inventory")
        return moved, records

    def kernels(self, paid, query):
        matrices = [self.distance[np.ix_(paid, indices)] for indices in (paid, query)]
        for factor in (0.5, 1.5):
            a, b = [d * (np.sqrt(5) / (factor * self.scale)) for d in matrices]
            yield [(1 + z + z**2 / 3) * np.exp(-z) for z in (a, b)]


def centered_rank(value):
    values = np.sort(value)
    lo = np.searchsorted(values, value, side="left")
    hi = np.searchsorted(values, value, side="right")
    return 0.5 * (lo + hi) / len(values) - 0.5


def dense_scores(kernels, y, rank, grid, prior):
    evidence, means, improvement, coefficients = [], [], [], []
    for cov, cross in kernels:
        for gamma, mass in zip(grid, prior):
            matrix = cov + np.diag(0.1 * np.exp(gamma * rank))
            sign, logdet = np.linalg.slogdet(matrix)
            need(sign == 1, "nonpositive audited paid covariance")
            inverse = np.linalg.solve(matrix, np.eye(len(rank)))
            alpha = inverse @ y
            prediction = cross.T @ alpha
            latent = np.sqrt(np.maximum(1 - np.sum(cross * (inverse @ cross), axis=0), 1e-12))
            above = prediction - y.max()
            standardized = above / latent
            improvement.append(above * ndtr(standardized) + latent * np.exp(-standardized**2 / 2) / np.sqrt(2 * np.pi))
            evidence.append(-0.5 * (logdet + y @ alpha) + np.log(mass))
            means.append(prediction)
            coefficients.append(gamma)
    weights = softmax(evidence)
    gamma = np.asarray(coefficients)
    return weights @ means, weights @ improvement, float(weights @ gamma), float(weights[gamma > 0].sum())


def leaderboard(candidates, scores):
    return np.lexsort((candidates, -np.round(scores, decimals=12)))


def decide(model, arm, paid, reward, displacement, spec):
    sort_paid = np.argsort(paid)
    query = np.setdiff1d(np.arange(len(model.cv)), paid)
    y = (reward[sort_paid] - reward.mean()) / max(reward.std(), 1e-9)
    kernels = list(model.kernels(paid[sort_paid], query))
    scale, prior = spec["leverage"]["gamma"], spec["leverage"]["gamma_prior"]
    if arm == ARMS[0]:
        fit = dense_scores(kernels, y, np.zeros_like(y), [0], [1])
    elif arm == ARMS[1]:
        fit = dense_scores(kernels, y, centered_rank(model.cv[paid])[sort_paid], scale, prior)
    else:
        rank = centered_rank(displacement)
        moved, pairs = model.rotation(paid, rank)
        rank_for_arm = moved if arm == ARMS[3] else rank
        fit = dense_scores(kernels, y, rank_for_arm[sort_paid], scale, prior)
    choice = int(query[leaderboard(query, fit[1])[0]])
    if arm != ARMS[2]:
        return choice, None
    swapped = dense_scores(kernels, y, moved[sort_paid], scale, prior)
    nominal = dense_scores(kernels, y, centered_rank(model.cv[paid])[sort_paid], scale, prior)
    recipe = dense_scores(kernels, y, np.zeros_like(y), [0], [1])
    top = leaderboard(query, recipe[1])[:8]
    rotation = {
        "count": len(paid), "paid": paid.tolist(), "intact_site": choice,
        "rotated_site": int(query[leaderboard(query, swapped[1])[0]]),
        "recipe_site": int(query[top[0]]),
        "nominal_site": int(query[leaderboard(query, nominal[1])[0]]), "swaps": pairs,
        "mean_absolute_mean_shift": float(np.mean(np.abs(fit[0][top] - swapped[0][top]))),
        "mean_absolute_ei_shift": float(np.mean(np.abs(fit[1][top] - swapped[1][top]))),
        "intact_gamma_mean": fit[2], "rotated_gamma_mean": swapped[2],
        "intact_gamma_nonzero_probability": fit[3], "rotated_gamma_nonzero_probability": swapped[3],
    }
    return choice, rotation


def exact_source(source, roster, read_marker):
    if read_marker:
        from prepare import readout
    csv.field_size_limit(5_000_000)
    by_index = {row["source_index"]: (i, row) for i, row in enumerate(roster)}
    data = np.full(len(roster), np.nan)
    marker = np.full(len(roster), np.nan) if read_marker else None
    with source.open(newline="", encoding="utf-8-sig") as stream:
        for index, row in enumerate(csv.DictReader(stream)):
            if index not in by_index:
                continue
            i, selected = by_index[index]
            need(row["fid"] == selected["fid"] and row["reduced_formula"] == selected["source_formula"],
                 "published row ID or formula differs")
            data[i] = -1000 * float(row["Ef_per_atom"])
            if read_marker:
                marker[i] = readout(row["structure_ini_as_dict"], row["structure_as_dict"], selected["counts"])
    need(np.isfinite(data).all() and (not read_marker or np.isfinite(marker).all()), "publisher rows missing")
    return data, marker


def trajectories(model, raw, starts, y, marker, spec, binding, mode):
    need(raw["mode"] == mode and all(raw[key] == value for key, value in binding.items()), "wrong exact run binding")
    need(raw["optimum"] == y.max() and raw["development_rows"] == len(y), "invalid achieved archive optimum")
    need([row["paid"] for row in raw["trials"]] == starts, "worker initial schedules differ")
    arms = ARMS[:2] if mode == "headroom" else ARMS
    first, last = spec["counts"]["start"], spec["counts"]["total"]
    curves, diagnostic = {arm: [] for arm in arms}, []
    for i, trial in enumerate(raw["trials"], 1):
        need(set(trial["arms"]) == set(arms), "wrong experiment arms")
        if mode == "headroom":
            need("pairing" not in trial and marker is None, "headroom includes structure")
        per_start = []
        for arm in arms:
            path = trial["arms"][arm]
            sites = np.asarray(path["sites"])
            need(len(sites) == len(set(sites)) == last and sites[:first].tolist() == trial["paid"]
                 and sites.min() >= 0 and sites.max() < len(y), "invalid counted candidate sequence")
            observed = y[sites]
            regret = y.max() - np.maximum.accumulate(observed)
            need(np.array_equal(observed, path["assays"]) and np.array_equal(regret, path["regret"]),
                 "source assay or confirmed regret differs")
            curves[arm].append(regret)
            for count in range(first, last):
                paid = sites[:count]
                acquired = marker[paid] if arm in ARMS[2:] else None
                picked, extra = decide(model, arm, paid, observed[:count], acquired, spec)
                name = f"{mode} start {i}, {arm}, assay {count+1}"
                need(picked == sites[count], f"{name} choice differs: {picked} != {sites[count]}")
                if extra is not None:
                    compare(extra, trial["pairing"][count-first], name)
                    per_start.append(extra)
        if marker is not None:
            need(len(trial["pairing"]) == last-first, "extra diagnostics")
        diagnostic.append(per_start)
    return {arm: np.array(rows) for arm, rows in curves.items()}, diagnostic


def endpoints(curves, spec):
    lo, hi = spec["counts"]["early"]
    return {arm: np.column_stack((arr[:, lo-1:hi].mean(axis=1), arr[:, -1])) for arm, arr in curves.items()}


def means(scores):
    return {name: dict(zip(ENDS, arr.mean(axis=0).tolist())) for name, arr in scores.items()}


def inference(scores, spec):
    rule = spec["inference"]
    n = len(scores[ARMS[2]])
    draws = np.random.default_rng(rule["bootstrap_seed"]).integers(0, n, (rule["bootstrap_draws"], n))
    tail = rule["familywise_alpha"] / 12
    comparisons = {}
    for arm in (ARMS[0], ARMS[1], ARMS[3]):
        gains = scores[arm] - scores[ARMS[2]]
        bounds = np.quantile(gains[draws].mean(axis=1), [tail, 1-tail], axis=0)
        comparisons[arm] = {}
        for i, endpoint in enumerate(ENDS):
            values = gains[:, i]
            comparisons[arm][endpoint] = {"mean_gain": float(values.mean()), "lower": float(bounds[0, i]),
                                          "upper": float(bounds[1, i]), "wins": int((values > 0).sum()),
                                          "ties": int((values == 0).sum()), "losses": int((values < 0).sum())}
    return comparisons


def pairing_summary(diagnostic, spec):
    limit = spec["pairing_adequacy"]

    def active(row):
        moved = sum(pair["rank_change"] >= limit["min_rank_change"] for pair in row["swaps"])
        shifted = row["mean_absolute_mean_shift"] >= limit["min_mean_shift"]
        return bool(moved >= limit["min_swaps"] and (shifted or row["intact_site"] != row["rotated_site"]))

    def count(rows):
        return {"opportunities": len(rows), "qualifying_opportunities": sum(active(row) for row in rows),
                "mean_swaps": float(np.mean([len(row["swaps"]) for row in rows])),
                "mean_absolute_mean_shift": float(np.mean([row["mean_absolute_mean_shift"] for row in rows])),
                "mean_absolute_ei_shift": float(np.mean([row["mean_absolute_ei_shift"] for row in rows])),
                "mean_gamma": float(np.mean([row["intact_gamma_mean"] for row in rows])),
                "mean_nonzero_gamma_probability": float(np.mean([row["intact_gamma_nonzero_probability"] for row in rows])),
                **{f"changes_vs_{name}": sum(row["intact_site"] != row[other] for row in rows)
                   for name, other in (("recipe", "recipe_site"), ("nominal", "nominal_site"), ("rotation", "rotated_site"))}}

    all_rows = list(itertools.chain.from_iterable(diagnostic))
    lo, hi = spec["counts"]["early"]
    per_start = [sum(active(row) for row in start) for start in diagnostic]
    qualifying = sum(n >= limit["min_active_steps_per_start"] for n in per_start)
    return {"all": count(all_rows), "early": count([row for row in all_rows if lo <= row["count"] + 1 <= hi]),
            "qualifying_steps_per_start": per_start, "qualifying_starts": qualifying,
            "adequate": qualifying >= limit["min_active_starts"]}


def decisions(comparisons, control, spec):
    rule = spec["inference"]
    decision = {}
    for endpoint, other in zip(ENDS, ENDS[::-1]):
        checks = {"practical_gain_against_both_recipe_arms": min(comparisons[arm][endpoint]["mean_gain"]
                                                                  for arm in ARMS[:2]) >= rule["practical_gain_mev_atom"],
                  "positive_adjusted_bounds_against_all_comparators": min(row[endpoint]["lower"]
                                                                           for row in comparisons.values()) > 0,
                  "companion_noninferiority_against_both_recipe_arms": min(comparisons[arm][other]["lower"]
                                                                             for arm in ARMS[:2]) > -rule["companion_harm_margin_mev_atom"],
                  "rotation_adequate": control["adequate"]}
        decision[endpoint] = {**checks, "supports_practical_gain": all(checks.values())}
    return decision


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("base", type=Path)
    cli.add_argument("mode", choices=("headroom", "campaign"))
    cli.add_argument("--source", type=Path, required=True)
    args = cli.parse_args()
    base = args.base
    reg = base / "registration.json"
    spec = read(reg)
    prepared = base / "development.npz"
    binding = {"experiment": 140, "registration_sha256": sha(reg), "dataset_sha256": sha(prepared),
               "worker_sha256": sha(base / "worker.py")}
    pins = {"frozen_worker_sha256": "worker.py", "nominal_inputs_sha256": "nominal.npz",
            "nominal_roster_file_sha256": "nominal_roster.json", "displacement_sha256": "displacement.py",
            "nominal_input_receipt_sha256": "nominal_input_receipt.json",
            "source_nominal_qualification_sha256": "source_nominal_qualification.json",
            "radii_receipt_sha256": "radii_receipt.json", "geometry_preflight_sha256": "geometry_preflight.json",
            "preflight_sha256": "preflight.json"}
    for key, name in pins.items():
        need(spec[key] == sha(base / name), f"frozen hash differs for {name}")
    need(spec["source_sha256"] == sha(args.source), "source bytes differ")
    receipt = read(base / "input_receipt.json")
    need(all(receipt[key] == value for key, value in {"experiment": 140, "registration_sha256": sha(reg),
               "development_sha256": sha(prepared), "source_sha256": spec["source_sha256"],
               "plan_review_sha256": sha(base / "PLAN_REVIEW.md")}.items()), "prepared data lacks exact review binding")
    roster = read(base / "nominal_roster.json")
    radii = read(base / "radii_receipt.json")["values_angstrom"]
    elements = read(base / "nominal_input_receipt.json")["element_order"]
    fractions = np.asarray([[dict(row["counts"]).get(name, 0) / 27 for name in elements] for row in roster])
    vector = np.asarray([radii[name] for name in elements])
    middle = fractions @ vector
    disorder = np.sqrt(np.sum(fractions * (vector - middle[:, None])**2, axis=1)) / middle
    scale = (disorder-disorder.min()) / np.ptp(disorder) * 0.5
    with np.load(base / "nominal.npz", allow_pickle=False) as public, np.load(prepared, allow_pickle=False) as tape:
        need(np.array_equal(public["composition"], fractions)
             and np.allclose(public["nominal_disorder"], disorder, rtol=0, atol=1e-14)
             and np.allclose(public["x"], np.column_stack((fractions, scale)), rtol=0, atol=1e-14),
             "public chemistry or Cordero radius baseline differs")
        need(all(np.array_equal(public[key], tape[key]) for key in public.files), "prepared public features differ")
        model = Public(public["x"], public["composition"], public["nominal_disorder"])
        y = tape["y"]
    archive_y, _ = exact_source(args.source, roster, read_marker=False)
    need(np.array_equal(y, archive_y), "archive signed Ef_per_atom conversion differs")
    start = model.starts(spec)
    need(hashlib.sha256(json.dumps(start, separators=(",", ":")).encode()).hexdigest() == spec["panels_sha256"],
         "independent geometry pairing order disagrees")
    n = spec["starts"]
    head, receipt_path = base / "headroom.json", base / "headroom_gate.json"
    original = read(head)
    paths, _ = trajectories(model, original, start[:n], y, None, spec, binding, "headroom")
    actual = means(endpoints(paths, spec))
    compare(actual, original["baseline_regret"], "raw headroom")
    qualifies = [name for name in spec["headroom_endpoints"]
                 if min(row[name] for row in actual.values()) >= spec["headroom_margin"]]
    gate = {**binding, "headroom_sha256": sha(head), "continues": bool(qualifies),
            "qualifying_endpoints": qualifies, "baseline_regret": actual}
    compare(gate, read(receipt_path), "independent exact headroom receipt")
    audit = {**gate, "headroom_gate_sha256": sha(receipt_path), "audited_headroom_paths": 2*n}
    if args.mode == "campaign":
        need(bool(qualifies), "no passing gate for reserved audit")
        raw_path = base / "campaign.json"
        raw = read(raw_path)
        need(raw["headroom_sha256"] == sha(head) and raw["headroom_gate_sha256"] == sha(receipt_path), "wrong reserved gate")
        with np.load(prepared, allow_pickle=False) as tape:
            marker = tape["nonaffine_displacement"]
        _, archive_marker = exact_source(args.source, roster, read_marker=True)
        need(np.array_equal(marker, archive_marker), "source-ordered periodic displacement differs")
        raw_curves, diagnostic = trajectories(model, raw, start[n:], y, marker, spec, binding, "campaign")
        points = endpoints(raw_curves, spec)
        endpoint_regret = means(points)
        gains = inference(points, spec)
        rotation = pairing_summary(diagnostic, spec)
        conclusions = decisions(gains, rotation, spec)
        official = read(base / "summary.json")
        compare(endpoint_regret, official["campaign_endpoint_regret"], "endpoint regret")
        compare(gains, official["adjusted_paired_gains"], "simultaneous adjusted gains")
        compare(rotation, official["rotation"], "active pairing")
        compare(conclusions, official["decision"], "practical decisions")
        audit.update(campaign_sha256=sha(raw_path), audited_campaign_paths=4*n,
                     same_history_checks=sum(map(len, diagnostic)), endpoint_regret=endpoint_regret,
                     adjusted_paired_gains=gains, rotation=rotation, decision=conclusions)
    dest = base / f"independent_{args.mode}_audit.json"
    dest.write_text(json.dumps(audit, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(dest.name)


if __name__ == "__main__":
    main()
