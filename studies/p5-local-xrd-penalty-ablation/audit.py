"""Independent source, intervention, paid-history, GP and endpoint verification for P5 E217."""

from __future__ import annotations

import argparse
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
from zipfile import ZipFile

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.spatial.distance import pdist, cdist
from scipy.special import ndtr


HERE = Path(__file__).resolve().parent
ARTIFACT = "p5-experiment-0215-p5-cameo-experimental-boundaries.zip"
ARTIFACT_HASH = "ad2aa7bae82df54942e084d0052ae27f87c0a7a9be379788162de25999664222"
PRIOR_ROOT = "studies/p5-cameo-experimental-boundaries/"
POLICIES = ("composition", "geometry", "structure", "reassigned")
ORIGINAL = "p5-experiment-0216-p5-local-xrd-contrasts.zip"
ORIGINAL_HASH = "54eaaa5a5dcd696c02789aa55fe9ea50db3406fbf606ef637bd3a26065249f7d"
ORIGINAL_ROOT = "studies/p5-local-xrd-contrasts/"
LOCAL = ("geometry", "structure", "reassigned")
CONTROLS = ("composition", "geometry", "reassigned", "penalized_structure")
ALL = (*POLICIES, *("penalized_" + arm for arm in LOCAL))
OBJECTIVES = ("kerr", "coercivity", "photocurrent")
GRID = [0., .025, .075, .15, .3, .5]


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_previous(path, registration):
    """Check point-for-point sources, the sole model edit, and every E216 trace."""
    assert digest(path) == registration["e216_sha256"] == ORIGINAL_HASH
    with ZipFile(path) as archive:
        def raw(name):
            return archive.read(ORIGINAL_ROOT + name)

        reg = json.loads(raw("registration.json"))
        audit = json.loads(raw("independent-audit.json"))
        assert reg["experiment"] == 216 and audit["status"] == "verified"
        assert hashlib.sha256(raw("registration.json")).hexdigest() == registration["e216_registration_sha256"] == audit["registration_sha256"]
        assert hashlib.sha256(raw("campaign-summary.json")).hexdigest() == audit["verified_summary_sha256"]
        for name in ("panels", "source_hashes", "policies", "settings", "e215_sha256"):
            assert reg[name] == registration[name]
        for name, expected in reg["file_sha256"].items():
            assert hashlib.sha256(raw(name)).hexdigest() == expected
        old = raw("local_contrast_gp.py")
        omission = b" +\n                     variance / self.settings.variance_penalty_scale"
        assert old.count(omission) == 1
        assert old.replace(omission, b"") == (HERE / "local_contrast_gp.py").read_bytes()
        assert registration["new_policies"] == list(LOCAL)
        assert registration["disabled_term"] == "variance / variance_penalty_scale"
        summary = json.loads(raw("campaign-summary.json"))
        prior = {}
        for name, expected in summary["trace_hashes"].items():
            record = raw("results/" + name)
            assert hashlib.sha256(record).hexdigest() == expected
            panel = json.loads(record)
            assert panel["registration_sha256"] == audit["registration_sha256"]
            assert all(panel[k] == v for k, v in reg["panels"][panel["id"]].items())
            assert name == f"panel-{panel['id']:02d}.json"
            prior[name] = panel
        assert len(prior) == 72
    return prior


def close(actual, expected, tol=2e-11):
    np.testing.assert_allclose(actual, expected, atol=tol, rtol=tol, equal_nan=False)


def inspect_source(archive):
    """Reconstruct the roster from both E215 seeds and bind the numeric files."""
    assert digest(archive) == ARTIFACT_HASH
    rosters, arrays = [], {}
    with ZipFile(archive) as z:
        for family, prefix, n, seed in (
            ("feconi-measured", "", 921, 2026122401),
            ("bicuv-measured", "bicuv-campaign/", 288, 2026122402),
        ):
            base = PRIOR_ROOT + prefix
            public = loadmat(BytesIO(z.read(base + family + "-public.mat")))
            complete = loadmat(BytesIO(z.read(base + family + "-evaluator.mat")))
            registration = json.loads(z.read(base + "registration.json"))
            rng = np.random.default_rng(seed)
            starts = [sorted((rng.choice(n, 6, replace=False) + 1).tolist()) for _ in range(24)]
            x = public["composition"]
            assert x.shape == (n, 3) and np.unique(x, axis=0).shape == (n, 3)
            assert np.isfinite(x).all() and np.all(x >= 0)
            close(x.sum(axis=1), 1)
            assert {k for k in public if not k.startswith("_")} == {"composition", "spectral_axis"}
            if n == 288:
                with np.load(BytesIO(z.read(PRIOR_ROOT + "bicuv/bicuv_campaign.npz")), allow_pickle=False) as data:
                    assert data["sample_no"].tolist() == registration["sample_no"]
                    assert len(set(registration["sample_no"])) == 288
                    close(data["composition"], x)
                    close(data["target"], complete["target"][:, 0])
                    close(data["spectra"], complete["spectra"][:, :, 0])
                    close(data["spectral_axis"], public["spectral_axis"].ravel())
            else:
                np.testing.assert_array_equal(complete["spectra"][:, :, 0], complete["spectra"][:, :, 1])
            for panel in registration["panels"]:
                i = len(rosters)
                objective = OBJECTIVES[i // 24]
                assert panel["condition"] == objective and panel["cluster"] == i % 24
                assert panel["family"] == family and panel["start"] == starts[i % 24]
                assert panel["initial_count"] == 6 and panel["budget"] == 40
                rosters.append({**panel, "id": i})
                if objective not in arrays:
                    world = panel["world"]
                    spectra = complete["spectra"][:, :, world]
                    y = complete["target"][:, world]
                    assert spectra.shape == (n, 89 if n == 921 else 864)
                    assert np.isfinite(spectra).all() and np.isfinite(y).all()
                    assert np.all(np.linalg.norm(spectra, axis=1) > 0)
                    arrays[objective] = (x, y, spectra)
    assert len(rosters) == 72 and all(rosters[i]["start"] == rosters[i + 24]["start"] for i in range(24))
    return rosters, arrays


def sham_match(x, paid):
    """Greedy within-paid matching, breaking equal distances by site ID."""
    unused = set(range(len(paid)))
    order = sorted(unused, key=paid.__getitem__)
    choices = []
    for k, i in enumerate(order):
        for j in order[k + 1:]:
            choices.append((np.linalg.norm(x[j] - x[i]), paid[i], paid[j], i, j))
    permutation = np.arange(len(paid))
    for _, _, _, i, j in sorted(choices):
        if i in unused and j in unused:
            unused.remove(i)
            unused.remove(j)
            permutation[i], permutation[j] = j, i
    assert len(unused) == len(paid) % 2
    return permutation


def contrast(x, z, mode, unmeasured=None):
    """Construct the paid Gram and optional cross block using outer products by pair."""
    i, j = np.triu_indices(len(x), 1)
    span = x[j] - x[i]
    length = np.sqrt(np.sum(span * span, axis=1))
    mask = (length > 1e-12) & (length <= 0.12)
    i, j, span, length = i[mask], j[mask], span[mask], length[mask]
    weights = np.zeros(len(length))
    if mode == "geometry":
        weights.fill(1.)
    elif mode != "composition":
        dist = np.linalg.norm(z[j] - z[i], axis=1)
        nonzero = dist[dist > 1e-12]
        if len(nonzero):
            weights = dist / (dist + np.median(nonzero))
    center = .5 * x[i] + .5 * x[j]

    def features(locations):
        squared = cdist(locations, center, "sqeuclidean") / np.square(length)[None, :]
        projection = ((locations[:, None] - center) * span).sum(axis=-1) / np.square(length)[None, :]
        return np.exp(-.5 * squared) * np.tanh(projection) * np.square(np.maximum(0., 1 - squared / 9))

    paid_basis = features(x)
    mass = np.sum(np.square(paid_basis) @ weights)
    coefficient = weights * (len(x) / mass) if mass > 0 else weights
    gram = (paid_basis * coefficient) @ paid_basis.T
    close(np.trace(gram) / len(x), 1.0 if mass > 0 else 0.0)
    if unmeasured is None:
        return len(length), gram
    unseen_basis = features(unmeasured)
    return gram, (paid_basis * coefficient) @ unseen_basis.T, np.square(unseen_basis) @ coefficient


def kernel(d, length):
    r = d * np.sqrt(5.) / length
    return np.exp(-r) * (1. + r + r**2 / 3.)


def refit(x, y):
    """Fit an independent composition GP using dense linear solves and log determinants."""
    d = cdist(x, x)
    values = pdist(x)
    initial = np.median(values[values > 1e-12])
    prior = np.log([initial, .1])
    identity = np.eye(len(x))

    def loss(theta):
        length, noise = np.exp(theta)
        k = kernel(d, length) + noise * identity
        solved = np.linalg.solve(k, y)
        sign, logdet = np.linalg.slogdet(k)
        assert sign > 0
        total = (y.dot(solved) + logdet + np.sum((theta - prior)**2)) / 2.
        grad = .5 * (np.linalg.inv(k) - np.outer(solved, solved))
        r = np.sqrt(5.) * d / length
        derivative = (1. + r) * np.exp(-r) * r**2 / 3.
        return total, np.array([np.sum(grad * derivative), np.trace(grad) * noise]) + theta - prior

    attempts = [minimize(loss, np.log([ratio * initial, .1]), jac=True, method="L-BFGS-B",
                         bounds=[np.log([.08 * initial, 8 * initial]), np.log([.002, 1.])])
                for ratio in (.5, 1., 1.5)]
    solved = min((trial for trial in attempts if trial.success), key=lambda trial: trial.fun)
    length, noise = np.exp(solved.x)
    return length, kernel(d, length) + noise * identity


def check_ei(x, y, z, candidates, mode, variance, selection):
    """Recompute unpenalized variance and expected improvement from the visible prefix alone."""
    scale = max(np.std(y), 1e-9)
    normalized = (y - y.mean()) / scale
    length, base = refit(x, normalized)
    gram, cross, diag = contrast(x, z, mode, candidates)
    losses = []
    for strength in GRID:
        cov = base + strength * gram
        losses.append(.5 * (np.linalg.slogdet(cov)[1] + normalized.dot(np.linalg.solve(cov, normalized))))
    assert GRID[np.argmin(losses)] == variance
    cov = base + variance * gram
    transfer = kernel(cdist(x, candidates), length) + variance * cross
    mu = y.mean() + scale * (np.linalg.solve(cov, normalized) @ transfer)
    conditional = 1 + variance * diag - np.sum(transfer * np.linalg.solve(cov, transfer), axis=0)
    sd = scale * np.sqrt(np.maximum(conditional, 1e-12))
    gain = mu - max(y)
    scores = gain * ndtr(gain / sd) + sd * np.exp(-.5 * (gain / sd)**2) / np.sqrt(2 * np.pi)
    assert np.isfinite(scores).all()
    deficit = float(scores.max() - scores[selection])
    assert deficit <= 1e-7 * max(1., np.ptp(y)), (mode, len(y), deficit)
    return int(scores.argmax() == selection), deficit


def verify_strength(x, y, gram, step, penalty):
    """Recompute the variance choice on each local history conditional on logged base parameters."""
    scaled = (y - y.mean()) / max(np.std(y), 1e-9)
    matrix = kernel(cdist(x, x), step["length"]) + step["noise_variance"] * np.eye(len(y))
    grid = GRID if np.any(gram) else [0.]
    losses = []
    for value in grid:
        k = matrix + value * gram
        sign, logdet = np.linalg.slogdet(k)
        assert sign > 0
        losses.append((logdet + scaled @ np.linalg.solve(k, scaled)) / 2 + penalty * value / .15)
    assert grid[np.argmin(losses)] == step["variance"], (step, losses)


ENDPOINTS = {"mean_10_to_20": (10, 20), "mean_13_to_20": (13, 20), "mean_40": (40, 40)}
WINDOWS = {"7_to_9": (7, 9), "10_to_20": (10, 20), "13_to_20": (13, 20),
           "21_to_40": (21, 40), "7_to_40": (7, 40)}


def rescore(report, arrays, rows, hashes):
    """Rescore native-unit best-so-far paths directly from the public archive and IDs."""
    assert report["registration_sha256"] == digest(HERE / "registration.json")
    assert report["trace_hashes"] == hashes and report["e216_sha256"] == ORIGINAL_HASH
    assert report["recipe_counts"] == list(range(6, 41)) and report["adaptive_recipe_counts"] == list(range(7, 41))
    assert report["uncertainty"]["seed"] == 21701 and report["uncertainty"]["bootstrap_draws"] == 50000
    assert report["uncertainty"]["simultaneous_contrasts"] == 36
    tail = .05 / 72
    close(report["uncertainty"]["quantiles"], [tail, 1 - tail])
    bootstrap = np.random.default_rng(21701).integers(24, size=(50000, 24))
    endpoint_totals = {}
    for objective in OBJECTIVES:
        _, target, _ = arrays[objective]
        group = sorted((r for r in rows if r["condition"] == objective), key=lambda r: r["cluster"])
        assert [row["cluster"] for row in group] == list(range(24))
        check = report["experimental_objectives"][objective]
        assert check["n"] == 24 and check["maximum"] == target.max() and check["minimum"] == target.min()
        metrics = {}
        for mode in ALL:
            results = check["policies"][mode]
            indices = np.asarray([row[mode]["paid"] for row in group], dtype=int) - 1
            regret = np.asarray([[target.max() - target[path[:paid]].max() for paid in range(6, 41)] for path in indices])
            assert np.all(regret >= 0) and np.all(np.diff(regret, axis=1) <= 0)
            close(results["mean_regret"], regret.mean(axis=0))
            for cut in [20, 40]:
                assert results[f"exact_optimum_by_{cut}"] == int((regret[:, cut - 6] == 0).sum())
            metrics[mode] = {}
            for key, (first, last) in ENDPOINTS.items():
                values = regret[:, first - 6:last - 5].mean(axis=1)
                metrics[mode][key] = values
                close(results[key], values.mean())
            active = np.asarray([[s["variance"] > 0 for s in row[mode]["steps"]] for row in group])
            diagnosis = results["diagnostics"]
            assert diagnosis["adaptive_decisions"] == active.size
            assert diagnosis["positive_variance_decisions"] == int(active.sum())
            assert diagnosis["n_starts_ever_positive"] == int(active.any(axis=1).sum())
            assert diagnosis["n_positive_by_next_recipe_count"] == active.sum(axis=0).tolist()
            for label, (begin, last) in WINDOWS.items():
                subgroup = active[:, begin - 7:last - 6]
                assert diagnosis["decision_windows"][label]["positive_variance"] == int(subgroup.sum())
                assert diagnosis["decision_windows"][label]["decisions"] == subgroup.size
        endpoint_totals[objective] = {}
        for arm in LOCAL:
            details = check["descriptive_removal_effects"][arm]
            older = "penalized_" + arm
            close(details["mean_gain_by_count"], np.subtract(check["policies"][older]["mean_regret"], check["policies"][arm]["mean_regret"]))
            for key in ENDPOINTS:
                differences = metrics[older][key] - metrics[arm][key]
                close(details[key]["mean"], differences.mean())
                assert details[key]["wins_ties_losses"] == [int((differences > 0).sum()), int((differences == 0).sum()), int((differences < 0).sum())]
        for control in CONTROLS:
            effect = f"{control}_minus_structure"
            endpoint_totals[objective][effect] = {}
            for endpoint in ENDPOINTS:
                delta = metrics[control][endpoint] - metrics["structure"][endpoint]
                reference = check["contrasts"][effect][endpoint]
                sims = np.mean(delta[bootstrap], axis=1)
                lo, hi = np.percentile(sims, [100 * tail, 100 * (1 - tail)])
                close(reference["mean"], delta.mean())
                close(reference["simultaneous_95_percent_interval"], [lo, hi])
                expected_split = [int((delta > 0).sum()), int((delta == 0).sum()), int((delta < 0).sum())]
                assert reference["wins_ties_losses"] == expected_split
                endpoint_totals[objective][effect][endpoint] = [float(delta.mean()), float(lo), float(hi)]
            if control == "penalized_structure":
                continue
            counts = check["mechanism"]["paired_trajectory_divergence"][control]
            divergence = np.array([np.array(row[control]["paid"]) != np.array(row["structure"]["paid"]) for row in group])
            assert counts["different_prefixes_by_count"] == np.logical_or.accumulate(divergence, axis=1)[:, 5:].sum(0).tolist()
        for prefix in ("", "penalized_"):
            verify_diagnostics(group, prefix, check[prefix + "mechanism"]["same_history_windows"])
    paths = sorted(rows, key=lambda row: row["id"])
    for prefix in ("", "penalized_"):
        verify_diagnostics(paths, prefix, report["pooled_" + prefix + "same_history_windows"])
    return endpoint_totals


def verify_diagnostics(rows, prefix, windows):
    for label, (first, last) in WINDOWS.items():
        block, before = [], []
        for row in rows:
            path = row[prefix + "structure"]
            for step in path["steps"]:
                pos = step["count"]
                if first <= pos + 1 <= last:
                    block.append(step)
                    if max(path["observed"][:pos]) < row["maximum"]:
                        before.append(step)
        receipt = windows[label]
        for part, steps in ((receipt, block), (receipt["pre_optimum"], before)):
            assert part["decisions"] == len(steps)
            assert part["positive_variance"] == sum(s["variance"] > 0 for s in steps)
            for other in ("composition", "geometry", "reassigned"):
                expected = sum(s["same_choices"][other] != s["choice"] for s in steps)
                assert part["changed_same_history_choices"][other] == expected
            assert part["same_history_choice_differs_from_both_local_controls"] == sum(
                s["choice"] not in (s["same_choices"]["geometry"], s["same_choices"]["reassigned"]) for s in steps)
        assert receipt["at_least_two_edges"] == sum(s["pair_count"] > 1 for s in block)
        for arm in ("sham", "geometry"):
            diff = [s[arm + "_gram_change"] for s in block]
            close(receipt["mean_" + arm + "_gram_change"], np.mean(diff))
            assert receipt["distinct_" + arm + "_gram_above_1e_minus_10"] == sum(g > 1e-10 for g in diff)
        close(receipt["mean_sham_distance"], np.mean([s["sham_mean_distance"] for s in block]))
        close(receipt["mean_number_sham_rows_moved"], np.mean([s["sham_moved"] for s in block]))
        assert receipt["active_and_distinct_both_controls"] == sum(
            s["variance"] > 0 and min(s["sham_gram_change"], s["geometry_gram_change"]) > 1e-10 for s in block)


def verify_history(row, registration, arrays, counters):
    index = registration["id"]
    for key in ("id", "condition", "family", "cluster", "world", "start", "budget"):
        assert row[key] == registration[key], (index, key)
    x, target, spectra = arrays[row["condition"]]
    assert row["minimum"] == target.min() and row["maximum"] == target.max()
    composition = x / x.sum(axis=1, keepdims=True)
    features = spectra / np.linalg.norm(spectra, axis=1, keepdims=True)
    for arm in POLICIES:
        path = row[arm]
        paid = path["paid"]
        assert len(paid) == len(set(paid)) == 40 and paid[:6] == registration["start"]
        assert all(type(i) is int and 1 <= i <= len(target) for i in paid)
        np.testing.assert_array_equal(target[np.asarray(paid) - 1], path["observed"])
        assert len(path["steps"]) == 34
        initial_active = next((s["count"] for s in path["steps"] if s["variance"] > 0), None)
        for n, step in enumerate(path["steps"], 6):
            assert step["count"] == n and step["choice"] == paid[n] and step["choice"] not in paid[:n]
            assert step["variance"] in GRID and (arm != "composition" or step["variance"] == 0)
            assert np.isfinite(step["ei"]) and step["ei"] >= -1e-12
            assert np.isfinite(step["length"]) and step["length"] > 0 and .0019999 <= step["noise_variance"] <= 1.000001
            offsets = np.asarray(paid[:n]) - 1
            xs = composition[offsets]
            values = target[offsets]
            z = features[offsets]
            permutation = sham_match(xs, paid[:n]) if arm in {"structure", "reassigned"} else None
            if arm == "reassigned":
                assert permutation.tolist() == step["permutation"]
                close(step["donor_distances"], np.linalg.norm(xs - xs[permutation], axis=1))
                counters["validated_reassignments"] += 1
                z = z[permutation]
            pair_count, gram = contrast(xs, z, arm)
            assert pair_count == step["pair_count"]
            assert np.any(gram) or step["variance"] == 0
            if arm in LOCAL:
                verify_strength(xs, values, gram, step, False)
                counters["new_strength_refits"] += 1
                counters["new_adaptive_queries"] += 1
                old = row["penalized_" + arm]
                old_ids = np.asarray(old["paid"]) - 1
                assert len(set(old_ids)) == len(old_ids) == 40 and old["paid"][:6] == paid[:6]
                assert old_ids.min() >= 0 and old_ids.max() < len(target)
                assert target[old_ids].tolist() == old["observed"]
                old_x = composition[old_ids[:n]]
                old_z = features[old_ids[:n]]
                old_step = old["steps"][n - 6]
                assert old_step["count"] == n and old_step["choice"] == old["paid"][n]
                if arm == "reassigned":
                    mapping = sham_match(old_x, old["paid"][:n])
                    assert mapping.tolist() == old_step["permutation"]
                    old_z = old_z[mapping]
                _, original_gram = contrast(old_x, old_z, arm)
                verify_strength(old_x, target[old_ids[:n]], original_gram, old_step, True)
                counters["archived_strength_refits"] += 1
            if arm == "structure":
                same = step["same_choices"]
                assert set(same) == set(POLICIES) - {"structure"}
                assert all(1 <= site <= len(x) and site not in paid[:n] for site in same.values())
                if step["variance"] == 0:
                    assert same["composition"] == step["choice"]
                for control in same:
                    if row[control]["paid"][:n] == paid[:n]:
                        assert row[control]["paid"][n] == same[control]
                        close(row[control]["steps"][n - 6]["length"], step["length"])
                        close(row[control]["steps"][n - 6]["noise_variance"], step["noise_variance"])
                        counters["cross_arm_prefix_checks"] += 1
                assert step["sham_moved"] == 2 * (n // 2)
                close(step["sham_mean_distance"], np.linalg.norm(xs - xs[permutation], axis=1).mean())
                for variant, key in (("geometry", "geometry"), ("reassigned", "sham")):
                    _, comparison = contrast(xs, z[permutation] if key == "sham" else z, variant)
                    close(step[key + "_gram_change"], np.linalg.norm(gram - comparison))
                counters["same_history_gram_checks"] += 1
            if n in (6, 19, 39, initial_active):
                candidate_ids = np.setdiff1d(np.arange(len(x)), offsets)
                selection = int(np.where(candidate_ids + 1 == step["choice"])[0][0])
                exact, deficit = check_ei(xs, values, z, composition[candidate_ids], arm, step["variance"], selection)
                counters["sampled_full_policy_refits"] += 1
                counters["sampled_exact_ei_argmax"] += exact
                counters["largest_ei_score_shortfall"] = max(counters["largest_ei_score_shortfall"], deficit)
            counters["committed_adaptive_queries"] += 1
        counters["paths_verified"] += 1


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=HERE.parents[2] / "Agentic-Research-Workspace/P5/artifacts" / ARTIFACT)
    parser.add_argument("--previous", type=Path, default=HERE.parents[2] / "Agentic-Research-Workspace/P5/artifacts" / ORIGINAL)
    parser.add_argument("--allow-pending", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run the audit with Python assertions enabled.")
    expected, arrays = inspect_source(args.archive)
    frozen = read(HERE / "registration.json")
    assert frozen["experiment"] == 217 and frozen["e215_sha256"] == ARTIFACT_HASH
    original = check_previous(args.previous, frozen)
    assert set(frozen["policies"]) == set(POLICIES) and len(frozen["panels"]) == len(expected)
    assert frozen["settings"] == {"max_pair_distance": .12, "taper_radii": 3., "variance_grid": GRID, "variance_penalty_scale": .15}
    assert all(digest(HERE / file) == h for file, h in frozen["file_sha256"].items())
    assert read(HERE / "review.json")["design_sha256"] == digest(HERE / "DESIGN.md")
    assert read(HERE / "review.json")["review"]["verdict"] == "ready"
    assert "approved" in (HERE / "independent-review.md").read_text(encoding="utf-8").lower()
    with ZipFile(args.archive) as z:
        for name, value in frozen["source_hashes"].items():
            prefix = "bicuv-campaign/" if name.startswith("bicuv-") else ""
            assert hashlib.sha256(z.read(PRIOR_ROOT + prefix + name)).hexdigest() == value
    assert len(frozen["source_hashes"]) == 4
    rows, hashes = [], {}
    receipt = {
        "paths_verified": 0, "committed_adaptive_queries": 0, "validated_reassignments": 0,
        "same_history_gram_checks": 0, "cross_arm_prefix_checks": 0,
        "sampled_full_policy_refits": 0, "sampled_exact_ei_argmax": 0, "largest_ei_score_shortfall": 0.0,
        "verified_e215_artifact_sha256": ARTIFACT_HASH, "registration_sha256": digest(HERE / "registration.json"),
        "verified_e216_artifact_sha256": ORIGINAL_HASH,
        "archived_composition_paths": 0, "new_adaptive_queries": 0,
        "new_strength_refits": 0, "archived_strength_refits": 0,
        "scope": "Verified exact single-term score edit and all paid outcomes. Archived composition is reused from E216. Reconstructed variance grids from recorded base fits and sampled dense-GP EI refits on paid prefixes 6, 19 and 39 plus first positive local strength when present.",
    }
    for panel, source in zip(frozen["panels"], expected, strict=True):
        assert all(panel[k] == source[k] for k in ("id", "condition", "family", "cluster", "world", "start", "budget"))
        part = HERE / "results" / f"panel-{panel['id']:02d}.json"
        if not part.exists() and args.allow_pending:
            continue
        row = read(part)
        assert row["registration_sha256"] == receipt["registration_sha256"]
        hashes[part.name] = digest(part)
        previous = original[part.name]
        assert json.dumps(row["composition"], separators=(",", ":")) == json.dumps(previous["composition"], separators=(",", ":"))
        receipt["archived_composition_paths"] += 1
        for arm in LOCAL:
            row["penalized_" + arm] = previous[arm]
        verify_history(row, panel, arrays, receipt)
        rows.append(row)
    print(f"Verified {len(rows)} panels, {receipt['paths_verified']} paths, {receipt['sampled_exact_ei_argmax']} of "
          f"{receipt['sampled_full_policy_refits']} exact EI argmaxes, worst shortfall {receipt['largest_ei_score_shortfall']:.3g}.",
          flush=True)
    path = HERE / "campaign-summary.json"
    if args.allow_pending and (len(rows) != 72 or not path.exists()):
        return
    assert len(rows) == 72 and receipt["paths_verified"] == 288 and receipt["committed_adaptive_queries"] == 9792
    assert receipt["archived_composition_paths"] == 72
    assert receipt["new_strength_refits"] == receipt["archived_strength_refits"] == receipt["new_adaptive_queries"] == 7344
    receipt["independent_effects"] = rescore(read(path), arrays, rows, hashes)
    receipt["verified_summary_sha256"] = digest(path)
    receipt["panels_verified"] = len(rows)
    receipt["status"] = "verified"
    (HERE / "independent-audit.json").write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Verified GP histories, all curves and 36 paired statistics. Summary SHA-256 {receipt['verified_summary_sha256']}.")


if __name__ == "__main__":
    run()
