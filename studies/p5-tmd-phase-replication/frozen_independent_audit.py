"""Independent E141 mathematical and exact source checks on frozen Locust replays."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.linalg import cholesky, solve_triangular
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist, pdist
from scipy.special import log_ndtr, ndtr, softmax


ARMS = ("recipe_ei", "nominal_phase", "measured_phase", "swapped_phase")
ENDS = ("early", "final")
LOG_NORM = .5 * np.log(2 * np.pi)
NOISE = .1
POINTS, MASSES = np.polynomial.hermite.hermgauss(32)
POINTS *= np.sqrt(2)
MASSES /= np.sqrt(np.pi)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def need(valid, message):
    if not valid:
        raise ValueError(message)


def check(actual, expected, context):
    if isinstance(actual, dict):
        need(actual.keys() == expected.keys(), f"{context}: keys differ")
        for name in actual:
            check(actual[name], expected[name], f"{context} {name}")
    elif isinstance(actual, list):
        need(len(actual) == len(expected), f"{context}: lengths differ")
        for i, (left, right) in enumerate(zip(actual, expected)):
            check(left, right, f"{context}[{i}]")
    elif isinstance(actual, (float, np.floating)):
        need(np.isclose(actual, expected, atol=2e-8, rtol=1e-8), f"{context}: {actual} != {expected}")
    else:
        need(actual == expected, f"{context}: {actual} != {expected}")


class Public:
    def __init__(self, x, composition, vec):
        self.x = x
        self.present = composition > 0
        self.support = list(map(tuple, self.present))
        self.vector = vec
        self.distance = cdist(x, x)
        self.distance_scale = np.median(pdist(x))
        self.shared = self.present.astype(int) @ self.present.astype(int).T
        self.cap = float(np.median(self.distance[np.triu(self.shared == 2, 1)]))

    def starts(self, config):
        first, n = config["counts"]["start"], config["starts"]
        rng = np.random.default_rng(config["seed"])
        panels, visited = [], set()
        for _ in range(10_000):
            paid = []
            chemistry = {}
            for i, key in enumerate(self.support):
                chemistry.setdefault(key, set()).add(i)
            for _ in range(first // 2):
                offered = sorted(i for peers in chemistry.values() if len(peers) >= 2 for i in peers)
                if not offered:
                    break
                lead = int(rng.choice(offered)) if not paid else min(
                    offered, key=lambda i: (-round(float(self.distance[i, paid].min()), 12), i))
                peers = chemistry[self.support[lead]]
                partner = min(peers - {lead}, key=lambda i: (round(float(self.distance[lead, i]), 12), i))
                paid.extend((lead, partner))
                peers.difference_update((lead, partner))
            group = frozenset(paid)
            if len(group) == first and group not in visited:
                panels.append(paid)
                visited.add(group)
            if len(panels) == 2 * n:
                return panels
        raise ValueError("unable to reproduce nominal starts")

    def swap(self, paid, labels):
        bcc = sorted(np.flatnonzero(labels == 0), key=lambda i: paid[i])
        fcc = sorted(np.flatnonzero(labels == 1), key=lambda i: paid[i])
        out = labels.copy()
        if not bcc or not fcc:
            return out, []
        m = min(len(bcc), len(fcc))
        ds = self.distance[np.ix_(paid[bcc], paid[fcc])]
        rounded = np.round(ds, 12)
        distances = {value: i for i, value in enumerate(np.unique(rounded))}
        dummy = (m + 1)**2
        costs = np.full((len(bcc), len(fcc) + len(bcc)), dummy, dtype=float)
        options = {}
        for i, a in enumerate(bcc):
            for j, b in enumerate(fcc):
                ia, ib = paid[a], paid[b]
                shared = self.shared[ia, ib]
                exact = self.support[ia] == self.support[ib]
                if exact or (shared >= 2 and ds[i, j] <= self.cap):
                    costs[i, j] = distances[rounded[i, j]] / len(distances) + (0 if exact else m + 1)
                    options[i, j] = {"sites": [int(ia), int(ib)], "shared_elements": int(shared),
                                     "same_chemistry": bool(exact), "nominal_distance": ds[i, j], "label_change": 1}
                else:
                    costs[i, j] = 2 * dummy
        swaps = []
        for i, j in zip(*linear_sum_assignment(costs)):
            if (i, j) in options:
                out[bcc[i]], out[fcc[j]] = 1, 0
                swaps.append(options[i, j])
        need(np.array_equal(np.sort(out), np.sort(labels)) and np.array_equal(out < 0, labels < 0),
             "chemical reassignment broke inventory or availability")
        return out, swaps

    def kernels(self, paid, query):
        for width in (.5, 1.5):
            result = []
            for sites in (paid, query):
                z = self.distance[np.ix_(paid, sites)] * (np.sqrt(5) / (width * self.distance_scale))
                result.append((1 + z + z**2 / 3) * np.exp(-z))
            yield result


def ei(mu, sigma, cutoff):
    d = mu - cutoff
    z = d / sigma
    return np.maximum(d * ndtr(z) + sigma * np.exp(-z*z/2 - LOG_NORM), 0)


def recipe_fit(kernels, y):
    mus, gains, scores = [], [], []
    for cov, cross in kernels:
        c = cov + NOISE * np.eye(len(y))
        inverse = np.linalg.solve(c, np.eye(len(y)))
        logdet = np.linalg.slogdet(c)[1]
        mean = cross.T @ (inverse @ y)
        variance = 1 - np.einsum("ij,ij->j", cross, inverse @ cross)
        mus.append(mean)
        gains.append(ei(mean, np.sqrt(np.maximum(variance, 1e-12)), y.max()))
        scores.append(-.5 * (logdet + y @ inverse @ y))
    weights = softmax(scores)
    return weights @ mus, weights @ gains, weights


def likelihood_parts(f, y, exact):
    z = (y-f) / np.sqrt(NOISE)
    logcdf = log_ndtr(z)
    inverse_mills = np.exp(-.5*z*z - LOG_NORM - logcdf)
    loglike = np.where(exact, -.5*z*z, logcdf).sum()
    grad = np.where(exact, y-f, -np.sqrt(NOISE)*inverse_mills) / NOISE
    curvature = np.where(exact, 1., np.maximum(0., inverse_mills*(z + inverse_mills))) / NOISE
    return loglike, grad, curvature


def laplace(k, x, y, exact):
    identity = np.eye(len(y))
    prior = cholesky(k, lower=True)
    white = np.zeros_like(y)
    for _ in range(32):
        like, g, w = likelihood_parts(prior @ white, y, exact)
        old = like - .5 * np.dot(white, white)
        Hessian = identity + prior.T @ (w[:, None] * prior)
        delta = np.linalg.solve(Hessian, prior.T @ g - white)
        if np.abs(prior @ delta).max() <= 1e-9:
            break
        for step in 2.**(-np.arange(20)):
            candidate = white + step * delta
            likelihood, _, _ = likelihood_parts(prior @ candidate, y, exact)
            if likelihood - .5 * np.dot(candidate, candidate) >= old - 1e-13:
                white = candidate
                break
        else:
            raise ArithmeticError("independent dense Newton backtrack failed")
    else:
        raise ArithmeticError("independent dense Laplace solve exceeded Newton limit")
    _, _, w = likelihood_parts(prior @ white, y, exact)
    Hessian = identity + prior.T @ (w[:, None] * prior)
    transfer = solve_triangular(prior, x, lower=True)
    posterior = np.linalg.solve(Hessian, transfer)
    latent = 1 - np.einsum("ij,ij->j", transfer, transfer - posterior)
    return transfer.T @ white, np.sqrt(np.maximum(latent, 1e-12))


def max_policy(a, b, incumbent):
    mu_a, sd_a = a
    mu_b, sd_b = b
    difference = np.hypot(sd_a, sd_b)
    scaled = (mu_a-mu_b)/difference
    mean = mu_a * ndtr(scaled) + mu_b * ndtr(-scaled) + difference * np.exp(-.5*scaled**2-LOG_NORM)
    terms = []
    for first_mean, first_sd, other_mean, other_sd in ((mu_a, sd_a, mu_b, sd_b), (mu_b, sd_b, mu_a, sd_a)):
        cutoff = np.maximum(first_mean[:, None] + first_sd[:, None] * POINTS, incumbent)
        terms.append(ei(first_mean, first_sd, incumbent) + ei(other_mean[:, None], other_sd[:, None], cutoff) @ MASSES)
    return mean, (terms[0] + terms[1]) / 2


def rank(query, ei_value):
    return np.lexsort((query, -np.round(ei_value, 12)))


def decide(model, paid, acquired, labels, arm, config):
    sorted_paid = np.argsort(paid)
    y = acquired[sorted_paid]
    y = (y - y.mean()) / max(y.std(), 1e-9)
    query = np.setdiff1d(np.arange(len(model.x)), paid)
    kernels = list(model.kernels(paid[sorted_paid], query))
    base_mean, base_ei, weights = recipe_fit(kernels, y)
    top = rank(query, base_ei)[:8]
    nominal = (model.vector[paid] >= np.median(model.vector)).astype(int)

    def fit(marker):
        marker = marker[sorted_paid]
        usable = marker >= 0
        n = int(usable.sum())
        if not n:
            return base_mean, base_ei, 0.
        weight = n / (n + config["phase"]["blend_count"])
        averaged = []
        for covariance, cross in kernels:
            k, t = covariance[np.ix_(usable, usable)], cross[usable]
            a, b = [laplace(k, t, y[usable], marker[usable] == phase) for phase in (0, 1)]
            averaged.append(max_policy(a, b, y.max()))
        means, gains = zip(*averaged)
        return (1-weight)*base_mean + weight*(weights @ means), (1-weight)*base_ei + weight*(weights @ gains), weight

    if arm == ARMS[0]:
        return int(query[top[0]]), None
    if arm == ARMS[1]:
        return int(query[rank(query, fit(nominal)[1])[0]]), None
    swapped, swaps = model.swap(paid, labels)
    if arm == ARMS[3]:
        return int(query[rank(query, fit(swapped)[1])[0]]), None
    mean, gain, weight = fit(labels)
    rotated_mean, rotated_gain, _ = fit(swapped) if swaps else (mean, gain, weight)
    picked = int(query[rank(query, gain)[0]])
    return picked, {"count": len(paid), "paid": paid.tolist(), "intact_site": picked,
                    "rotated_site": int(query[rank(query, rotated_gain)[0]]), "recipe_site": int(query[top[0]]),
                    "nominal_site": int(query[rank(query, fit(nominal)[1])[0]]), "swaps": swaps,
                    "recognized_count": int(sum(labels >= 0)), "bcc_count": int(sum(labels == 0)),
                    "fcc_count": int(sum(labels == 1)), "phase_weight": weight,
                    "paid_labels": labels.tolist(), "swapped_labels": swapped.tolist(),
                    "mean_absolute_mean_shift": float(np.abs(mean[top] - rotated_mean[top]).mean()),
                    "mean_absolute_ei_shift": float(np.abs(gain[top] - rotated_gain[top]).mean())}


def archive_values(source, roster, classify_geometry):
    if classify_geometry:
        from prepare import snapshot
    energy = np.full((len(roster), 2), np.nan)
    labels = np.full((len(roster), 2), -1) if classify_geometry else None
    wanted = {row[key]["source_index"]: (group, member, row, key)
              for group, row in enumerate(roster) for member, key in enumerate(("bcc", "fcc"))}
    csv.field_size_limit(5_000_000)
    with source.open(newline="", encoding="utf-8-sig") as stream:
        for index, row in enumerate(csv.DictReader(stream)):
            if index not in wanted:
                continue
            i, j, nominal, key = wanted[index]
            record = nominal[key]
            need(row["fid"] == record["fid"] and row["reduced_formula"] == record["formula"]
                 and row["lattice"] == key and row["NIONS"] == "64" and row["kpt"].split() == ["3"]*3,
                 "immutable paired source identity differs")
            energy[i,j] = float(row["Ef_per_atom"])
            if classify_geometry:
                labels[i,j] = snapshot(row["structure_as_dict"], nominal["counts"])
    need(np.isfinite(energy).all(), "missing or nonfinite paired source energy")
    maxima = -1000 * np.min(energy, axis=1)
    if not classify_geometry:
        return maxima, None
    distinct = (labels.min(axis=1) == 0) & (labels.max(axis=1) == 1)
    untied = energy[:,0] != energy[:,1]
    winners = labels[np.arange(len(labels)), np.argmin(energy, axis=1)]
    return maxima, np.where(distinct & untied, winners, -1)


def trajectories(model, raw, starts, y, marker, binding, config, mode):
    need(raw["mode"] == mode and all(raw[key] == value for key, value in binding.items()), f"wrong {mode} binding")
    need(raw["optimum"] == y.max() and len(y) == raw["development_rows"], "wrong archive evaluator")
    need(starts == [entry["paid"] for entry in raw["trials"]], "start panel differs")
    first, total = config["counts"]["start"], config["counts"]["total"]
    arms = ARMS if mode == "campaign" else ARMS[:2]
    curves, records = {arm: [] for arm in arms}, []
    for i, entry in enumerate(raw["trials"], 1):
        need(set(entry["arms"]) == set(arms), f"wrong {mode} arms")
        audits = []
        for arm in arms:
            path = entry["arms"][arm]
            tape = np.asarray(path["sites"])
            need(len(tape) == total == len(set(tape)) and tape[:first].tolist() == entry["paid"]
                 and tape.min() >= 0 and tape.max() < len(y), "invalid counted paid tape")
            observed = y[tape]
            regret = y.max() - np.maximum.accumulate(observed)
            need(np.array_equal(observed, path["assays"]) and np.array_equal(regret, path["regret"]),
                 "archived paired energy or confirmed regret differs")
            curves[arm].append(regret)
            for count in range(first, total):
                paid = tape[:count]
                phase = marker[paid] if arm in ARMS[2:] else None
                site, row = decide(model, paid, observed[:count], phase, arm, config)
                name = f"{mode} start {i}, {arm}, assay {count+1}"
                need(site == tape[count], f"{name}: independent pick {site} vs raw {tape[count]}")
                if row is not None:
                    check(row, entry["pairing"][count-first], name)
                    audits.append(row)
        records.append(audits)
    return {arm: np.asarray(paths) for arm, paths in curves.items()}, records


def endpoints(curves, config):
    lo, hi = config["counts"]["early"]
    return {arm: np.column_stack((x[:, lo-1:hi].mean(axis=1), x[:, -1])) for arm, x in curves.items()}


def means(scores):
    return {arm: dict(zip(ENDS, values.mean(axis=0).tolist())) for arm, values in scores.items()}


def comparisons(scores, config):
    spec = config["inference"]
    n = len(scores[ARMS[2]])
    samples = np.random.default_rng(spec["bootstrap_seed"]).integers(n, size=(spec["bootstrap_draws"], n))
    alpha = spec["familywise_alpha"] / 12.
    result = {}
    for arm in (ARMS[0], ARMS[1], ARMS[3]):
        gain = scores[arm] - scores[ARMS[2]]
        interval = np.quantile(gain[samples].mean(axis=1), [alpha, 1-alpha], axis=0)
        result[arm] = {}
        for i, phase in enumerate(ENDS):
            delta = gain[:,i]
            result[arm][phase] = {"mean_gain": float(delta.mean()), "lower": float(interval[0,i]),
                                  "upper": float(interval[1,i]), "wins": int(sum(delta > 0)),
                                  "ties": int(sum(delta == 0)), "losses": int(sum(delta < 0))}
    return result


def control_summary(records, config):
    spec = config["pairing_adequacy"]
    lo, hi = config["counts"]["early"]

    def activated(row):
        return bool(len(row["swaps"]) >= spec["min_swaps"]
                    and (abs(row["mean_absolute_mean_shift"]) >= spec["min_mean_shift"]
                         or row["intact_site"] != row["rotated_site"]))

    def aggregate(rows):
        sums = {"opportunities": len(rows), "qualifying_opportunities": sum(map(activated, rows)),
                "mean_swaps": float(np.mean([len(row["swaps"]) for row in rows]))}
        for key in ("recognized_count", "bcc_count", "fcc_count", "phase_weight"):
            sums[f"mean_{key}"] = float(np.mean([row[key] for row in rows]))
        for key in ("mean_absolute_mean_shift", "mean_absolute_ei_shift"):
            sums[key] = float(np.mean([row[key] for row in rows]))
        for name, site in (("recipe", "recipe_site"), ("nominal", "nominal_site"), ("rotation", "rotated_site")):
            sums[f"changes_vs_{name}"] = sum(row["intact_site"] != row[site] for row in rows)
        return sums

    every = [row for start in records for row in start]
    supported = [sum(map(activated, start)) for start in records]
    qualifying = sum(count >= spec["min_active_steps_per_start"] for count in supported)
    return {"all": aggregate(every), "early": aggregate([row for row in every if lo <= row["count"] + 1 <= hi]),
            "qualifying_steps_per_start": supported, "qualifying_starts": qualifying,
            "adequate": qualifying >= spec["min_active_starts"]}


def conclusion(gains, control, config):
    spec = config["inference"]
    output = {}
    for end, other in zip(ENDS, ENDS[::-1]):
        rules = {"practical_gain_against_both_recipe_arms": min(gains[arm][end]["mean_gain"] for arm in ARMS[:2])
                                                               >= spec["practical_gain_mev_atom"],
                 "positive_adjusted_bounds_against_all_comparators": min(row[end]["lower"] for row in gains.values()) > 0,
                 "companion_noninferiority_against_both_recipe_arms": min(gains[arm][other]["lower"] for arm in ARMS[:2])
                                                                     > -spec["companion_harm_margin_mev_atom"],
                 "rotation_adequate": control["adequate"]}
        output[end] = {**rules, "supports_practical_gain": all(rules.values())}
    return output


def audit_fabricated():
    """Check full paid choices against the worker using only fabricated tapes."""
    import worker

    rng = np.random.default_rng(141)
    support = np.repeat(np.array([[1,1,1,0], [1,1,0,1], [1,0,1,1], [0,1,1,1]]), 17, axis=0)
    raw = rng.uniform(.1, .9, size=support.shape) * support
    x = raw / raw.sum(axis=1, keepdims=True)
    vec = x @ np.arange(4)
    features = np.column_stack((x, .25*vec))
    config = {"experiment": 141, "seed": 14120261217, "starts": 2, "arms": ARMS,
              "counts": {"start": 12, "early": [13, 15], "total": 16}, "phase": {"blend_count": 6}}
    actual = worker.Geometry(features, x, vec, np.arange(2*len(x)).reshape(-1,2))
    y = rng.normal(0, 50, len(x))
    marker = rng.choice([-1,0,1], size=len(x), p=[.15,.45,.4])
    expected = Public(features, x, vec)
    official = worker.run(actual, y, marker, config, "campaign")
    curves, audits = trajectories(expected, official, expected.starts(config)[2:], y, marker, {}, config, "campaign")
    need(len(audits) == 2 and sum(map(len, audits)) == 8, "fabricated path audit incomplete")
    need(len(curves) == 4, "unexpected number of fabricated arms")
    print("Fabricated independent campaign passed")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("base", type=Path)
    cli.add_argument("stage", choices=("fabricated", "headroom", "campaign"))
    cli.add_argument("--source", type=Path)
    args = cli.parse_args()
    if args.stage == "fabricated":
        audit_fabricated()
        return
    base = args.base
    registration = base / "registration.json"
    config = read(registration)
    prepared = base / "development.npz"
    binding = {"experiment": 141, "registration_sha256": sha(registration), "dataset_sha256": sha(prepared),
               "worker_sha256": sha(base / "worker.py")}
    pins = {"nominal_roster_file_sha256": "nominal_roster.json", "nominal_inputs_sha256": "nominal.npz",
            "frozen_worker_sha256": "worker.py", "phase_geometry_sha256": "phase_geometry.py",
            "prepare_sha256": "prepare.py", "nominal_input_receipt_sha256": "nominal_input_receipt.json"}
    for key, filename in pins.items():
        need(sha(base / filename) == config[key], f"unregistered {filename} bytes")
    need(args.source is not None and sha(args.source) == config["source_sha256"], "exact publisher source required")
    receipt = read(base / "input_receipt.json")
    need(receipt["registration_sha256"] == sha(registration) and receipt["development_sha256"] == sha(prepared)
         and receipt["plan_review_sha256"] == sha(base / "PLAN_REVIEW.md")
         and receipt["geometry_classification_receipt_sha256"] == sha(base / "geometry_classification_receipt.json"),
         "wrong geometry, energy or review receipt")
    roster = read(base / "nominal_roster.json")
    with np.load(base / "nominal.npz", allow_pickle=False) as public, np.load(prepared, allow_pickle=False) as tape:
        xr, comp, vec = [public[key] for key in ("x", "composition", "vec")]
        need(all(np.array_equal(public[key], tape[key]) for key in ("x", "composition", "vec"))
             and set(tape.files) == {"x", "composition", "vec", "y", "structure"},
             "prepared model exposes unreviewed evaluator fields")
        need(public["source_ids"].tolist() == [[row[parent]["fid"] for parent in ("bcc", "fcc")] for row in roster],
             "nominal source identities differ")
        model = Public(xr, comp, vec)
        y = tape["y"]
    archived, _ = archive_values(args.source, roster, False)
    need(np.array_equal(y, archived), "signed lower formation energies differ from exact archive")
    panels = model.starts(config)
    schedule_hash = hashlib.sha256(json.dumps(panels, separators=(",", ":")).encode()).hexdigest()
    need(schedule_hash == config["panels_sha256"], "independent public initial schedules differ")
    n = config["starts"]
    head, gate = base / "headroom.json", base / "headroom_gate.json"
    raw_head = read(head)
    raw_curves, _ = trajectories(model, raw_head, panels[:n], y, None, binding, config, "headroom")
    baseline = means(endpoints(raw_curves, config))
    check(baseline, raw_head["baseline_regret"], "independent baseline regret")
    continues = [value for value in config["headroom_endpoints"]
                 if min(row[value] for row in baseline.values()) >= config["headroom_margin"]]
    audit = {**binding, "headroom_sha256": sha(head), "continues": bool(continues), "baseline_regret": baseline,
             "qualifying_endpoints": continues}
    check(audit, read(gate), "headroom gate")
    audit.update({"headroom_gate_sha256": sha(gate), "headroom_paths": 2*n})
    if args.stage == "campaign":
        need(bool(continues), "campaign geometry labels remain sealed because no headroom endpoint qualifies")
        with np.load(prepared, allow_pickle=False) as tape:
            marker = tape["structure"]
        _, original_label = archive_values(args.source, roster, True)
        need(np.array_equal(marker, original_label), "geometry winner or unresolved status differs from exact archive")
        path = base / "campaign.json"
        original = read(path)
        need(original["headroom_sha256"] == sha(head) and original["headroom_gate_sha256"] == sha(gate),
             "wrong reserved replay gate")
        raw_curves, diagnostics = trajectories(model, original, panels[n:], y, marker, binding, config, "campaign")
        scores = endpoints(raw_curves, config)
        gain, rotation = comparisons(scores, config), control_summary(diagnostics, config)
        decisions = conclusion(gain, rotation, config)
        summary = read(base / "summary.json")
        check(means(scores), summary["campaign_endpoint_regret"], "confirmed endpoint regret")
        check(gain, summary["adjusted_paired_gains"], "simultaneous paired gains")
        check(rotation, summary["rotation"], "active negative control")
        check(decisions, summary["decision"], "registered decision")
        audit.update(campaign_sha256=sha(path), campaign_paths=4*n, same_history_checks=sum(map(len, diagnostics)),
                     endpoint_regret=means(scores), adjusted_paired_gains=gain, rotation=rotation, decision=decisions)
    out = base / f"independent_{args.stage}_audit.json"
    out.write_text(json.dumps(audit, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(out.name)


if __name__ == "__main__":
    main()
