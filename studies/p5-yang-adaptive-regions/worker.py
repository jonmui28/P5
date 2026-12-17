"""Test prospective deformation regions on the Yang pure-Cs PBE archive."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.linalg import cholesky, solve_triangular
from scipy.spatial.distance import cdist
from scipy.special import ndtr, softmax


ARMS = ("recipe", "property_regions", "structure_regions", "rotated_structure_regions")
B_SPECIES = ("Ca", "Sr", "Ba", "Ge", "Sn", "Pb")
X_SPECIES = ("Cl", "Br", "I")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def dc_average(deviations):
    """Yang equation 8 for the five dimensionless deformation fields."""
    dc = np.asarray(deviations, dtype=float)
    if dc.shape[-1:] != (5,) or not np.isfinite(dc).all() or np.any(dc < 0):
        raise ValueError("expected five finite nonnegative fractional cubicity deviations")
    return dc.mean(axis=-1)


def radius_moments(fractions, radii):
    mean = fractions @ radii
    variance = np.sum(fractions * (radii - mean[:, None]) ** 2, axis=1)
    return mean, np.sqrt(variance)


class Geometry:
    """Frozen E131 public descriptor and recipe graph, without outcome arrays."""

    def __init__(self, x, radii, graph):
        x = np.asarray(x, dtype=float)
        if x.ndim != 2 or x.shape[1] != 14 or not np.isfinite(x).all() or np.any(x < 0):
            raise ValueError("expected normalized 14-column nominal recipes")
        a, b, halide = x[:, :5], x[:, 5:11], x[:, 11:]
        if not np.allclose(a, [0, 0, 1, 0, 0], rtol=0, atol=1e-8):
            raise ValueError("expected pure-Cs A-site development recipes")
        if not all(np.allclose(site.sum(1), 1, rtol=0, atol=1e-8) for site in (b, halide)):
            raise ValueError("expected unit-sum B and X fractions")

        rb = np.array([radii[element] for element in B_SPECIES])
        rx = np.array([radii[element] for element in X_SPECIES])
        mean_b, sd_b = radius_moments(b, rb)
        mean_x, sd_x = radius_moments(halide, rx)
        self.prior = 2 * (mean_b + mean_x)
        normalized_prior = (self.prior - 2 * (rb.min() + rx.min())) / (2 * (np.ptp(rb) + np.ptp(rx)))
        features = np.column_stack((x, 0.5 * (mean_b - rb.min()) / np.ptp(rb), sd_b / np.ptp(rb),
                                    0.5 * (mean_x - rx.min()) / np.ptp(rx), sd_x / np.ptp(rx),
                                    0.5 * normalized_prior))
        self.raw_distance = cdist(x, x)
        distance = cdist(features, features)
        median = np.median(distance[distance > 1e-8])
        self.base = []
        for scale in (0.5, 1.5):
            r = np.sqrt(5) * distance / (scale * median)
            self.base.append((1 + r + r * r / 3) * np.exp(-r))

        self.diffusion = graph_diffusion(distance, graph["neighbors"], graph["discount"])
        self.shrinkage = graph["neutral_mass"]
        self.region_variance = graph["region_variance"]


def graph_diffusion(distance, neighbors, discount):
    barrier = np.round(distance, decimals=12)
    np.fill_diagonal(barrier, np.inf)
    chosen = np.argsort(barrier, axis=1, kind="stable")[:, :neighbors]
    rows = np.arange(len(distance))[:, None]
    band = np.median(distance[rows[:, 0], chosen[:, -1]])
    edges = np.zeros_like(distance, dtype=bool)
    edges[rows, chosen] = True
    edges |= edges.T
    weights = np.exp(-0.5 * (distance / band) ** 2) * edges
    step = weights / weights.sum(axis=1, keepdims=True)
    kernel = (1 - discount) * np.linalg.solve(np.eye(len(distance)) - discount * step, step)
    # The discounted walk is theoretically nonnegative; discard roundoff only.
    return np.maximum(kernel, 0)


def maximin(distance, seeds, count):
    chosen = list(map(int, seeds))
    while len(chosen) < count:
        separation = np.min(distance[:, chosen], axis=1)
        separation[chosen] = -np.inf
        chosen.append(int(np.argmax(separation)))
    return chosen


def unique_starts(distance, seed, amount, first, occupied):
    rng = np.random.default_rng(seed)
    starts = []
    for _ in range(10_000):
        paid = maximin(distance, rng.choice(len(distance), size=2, replace=False), first)
        key = tuple(sorted(paid))
        if key not in occupied:
            starts.append(paid)
            occupied.add(key)
        if len(starts) == amount:
            return starts
    raise ValueError("could not generate all distinct registered start sets")


def start_panels(distance, settings):
    first, n = settings["counts"]["start"], len(distance)
    qualification = settings["qualification"]
    old_rng = np.random.default_rng(qualification["seed"])
    old_anchors = old_rng.choice(n, size=qualification["starts"], replace=False)
    occupied = {tuple(sorted(maximin(distance, [anchor], first))) for anchor in old_anchors}
    e129_count = len(occupied)
    if e129_count != qualification["distinct_starts"]:
        raise ValueError("E129 distinct-start count differs from registered count")
    prior = settings["prior_experiment"]
    unique_starts(distance, prior["seed"], prior["starts"], first, occupied)
    prior_count = len(occupied)
    n_starts = settings["starts"]
    starts = unique_starts(distance, settings["seed"], 2 * n_starts, first, occupied)
    exclusion = {"e129": e129_count, "e131": prior_count - e129_count,
                 "screen_total": prior_count, "campaign_total": prior_count + n_starts}
    return starts[:n_starts], starts[n_starts:], exclusion


def binary_labels(values, threshold):
    return np.where(values > threshold, 1.0, np.where(values < threshold, 0.0, 0.5))


def region(geometry, paid, metric):
    """Predict a region smoothly; leave each paid row out of its own feature."""
    weights = geometry.diffusion[:, paid]
    eta = geometry.shrinkage
    labels = binary_labels(metric, np.median(metric))
    probability = (eta / 2 + weights @ labels) / (eta + weights.sum(axis=1))
    for index, site in enumerate(paid):
        use = np.arange(len(paid)) != index
        others = metric[use]
        local_labels = binary_labels(others, np.median(others))
        local = weights[site, use]
        probability[site] = (eta / 2 + local @ local_labels) / (eta + local.sum())
    return probability, labels


def rotate(geometry, paid, marker):
    order = np.lexsort((paid, np.round(geometry.prior[paid], decimals=12)))
    rotated = marker.copy()
    rotated[order] = marker[np.roll(order, len(order) // 2)]
    return rotated


def condition(kernels, paid, y, hidden):
    means, variance, likelihood = [], [], []
    for kernel in kernels:
        lower = cholesky(kernel[np.ix_(paid, paid)] + 0.1 * np.eye(len(paid)),
                         lower=True, check_finite=False)
        weights = solve_triangular(lower, y, lower=True, check_finite=False)
        cross = solve_triangular(lower, kernel[np.ix_(paid, hidden)],
                                 lower=True, check_finite=False)
        means.append(cross.T @ weights)
        diag = kernel.diagonal()[hidden]
        variance.append(np.maximum(diag - np.sum(cross * cross, axis=0), 1e-12))
        likelihood.append(-np.log(lower.diagonal()).sum() - 0.5 * (weights @ weights))
    return np.asarray(means), np.asarray(variance), np.asarray(likelihood)


def model_scores(geometry, paid, observed_y, paid_dc, arms, acquisition):
    """Model entry point accepts only public geometry and exactly aligned paid values."""
    paid = np.asarray(paid, dtype=int)
    y = np.asarray(observed_y, dtype=float)
    if paid.ndim != 1 or y.shape != paid.shape or len(set(paid)) != len(paid):
        raise ValueError("observed target values must align with unique paid sites")
    structure_needed = any(arm in ARMS[2:] for arm in arms)
    if (structure_needed and np.shape(paid_dc) != (len(paid), 5)) or (
        not structure_needed and paid_dc is not None
    ):
        raise ValueError("deformation must be available exactly on paid sites for structural policies")

    order = np.argsort(paid)
    paid, y = paid[order], y[order]
    y = (y - y.mean()) / max(y.std(), 1e-9)
    hidden = np.setdiff1d(np.arange(len(geometry.prior)), paid, assume_unique=True)
    baseline_mu, baseline_var, evidence = condition(geometry.base, paid, y, hidden)
    weights = softmax(evidence)
    marker = dc_average(np.asarray(paid_dc)[order]) if structure_needed else None
    rotated = rotate(geometry, paid, marker) if "rotated_structure_regions" in arms else None
    scores, maps = {}, {}
    labels_by_arm = {"property_regions": y, "structure_regions": marker,
                     "rotated_structure_regions": rotated}
    for arm in arms:
        if arm == "recipe":
            means, variances = baseline_mu, baseline_var
        else:
            probability, labels = region(geometry, paid, labels_by_arm[arm])
            maps[arm] = (probability[hidden], labels)
            coordinate = 2 * probability - 1
            regional_kernel = geometry.region_variance * np.outer(coordinate, coordinate)
            augmented = [kernel + regional_kernel for kernel in geometry.base]
            means, variances, _ = condition(augmented, paid, y, hidden)

        if acquisition:
            gain = means - y.max()
            scale = np.sqrt(variances)
            z = gain / scale
            means = gain * ndtr(z) + scale * np.exp(-0.5 * z * z) / np.sqrt(2 * np.pi)
        scores[arm] = weights @ means
    return hidden, scores, maps


def ranking_metric(ranked, hidden, values, top_count, shortlist):
    best = hidden[np.lexsort((hidden, -values[hidden]))[:top_count]]
    positives = np.isin(ranked, best)
    precision = np.cumsum(positives) / np.arange(1, len(ranked) + 1)
    first = ranked[:shortlist]
    return {"average_precision": float(np.sum(precision[positives]) / top_count),
            "precision_at_8": float(precision[shortlist - 1]),
            "best_at_8_pp": float(values[first].max()),
            "hidden_regret_at_8_pp": float(values[hidden].max() - values[first].max()),
            "ranking": ranked.tolist(),
            "shortlist": first.tolist()}


def screen_start(geometry, start, y, dc, settings):
    paid = np.asarray(start, dtype=int)
    hidden, scores, maps = model_scores(geometry, paid, y[paid], dc[paid], ARMS, acquisition=False)
    top, shortlist = settings["screen"]["positives"], settings["screen"]["shortlist"]
    metrics = {}
    for arm in ARMS:
        ranked = hidden[np.lexsort((hidden, -scores[arm]))]
        metrics[arm] = ranking_metric(ranked, hidden, y, top, shortlist)

    intact_prob, intact_labels = maps["structure_regions"]
    rotated_prob, rotated_labels = maps["rotated_structure_regions"]
    threshold = np.median(dc_average(dc[paid]))
    actual = binary_labels(dc_average(dc[hidden]), threshold)
    first = set(metrics["structure_regions"]["shortlist"])
    rotated = set(metrics["rotated_structure_regions"]["shortlist"])
    return {"paid": paid.tolist(), "unmeasured_count": len(hidden), "arms": metrics,
            "rotation": {"label_moved_fraction": float(np.mean(intact_labels != rotated_labels)),
                         "mean_probability_shift": float(np.mean(np.abs(intact_prob - rotated_prob))),
                         "shortlist_replaced_count": len(first - rotated),
                         "intact_region_fraction": float(np.mean(intact_prob > 0.5)),
                         "rotated_region_fraction": float(np.mean(rotated_prob > 0.5))},
            "region_probabilities": {"sites": hidden.tolist(), "intact": intact_prob.tolist(),
                                     "rotated": rotated_prob.tolist()},
            "deformation_brier": {"intact": float(np.mean((intact_prob - actual) ** 2)),
                                  "rotated": float(np.mean((rotated_prob - actual) ** 2)),
                                  "neutral": float(np.mean((0.5 - actual) ** 2))}}


def replay(geometry, start, y, dc, arm, total):
    path = list(start)
    assays = [float(y[site]) for site in path]
    while len(path) < total:
        paid = np.asarray(path, dtype=int)
        marker = dc[paid] if arm in ARMS[2:] else None
        hidden, scores, _ = model_scores(geometry, paid, assays, marker, (arm,), acquisition=True)
        next_site = int(hidden[np.argmax(scores[arm])])
        path.append(next_site)
        assays.append(float(y[next_site]))
    regret = y.max() - np.maximum.accumulate(assays)
    return {"sites": path, "assays_pp": assays, "regret_pp": regret.tolist()}


def run(x, y, dc, settings, mode):
    y, dc = np.asarray(y, dtype=float), np.asarray(dc, dtype=float)
    if y.shape != (len(x),) or not np.isfinite(y).all() or dc.shape != (len(x), 5):
        raise ValueError("expected a complete matched target and deformation roster")
    geometry = Geometry(x, settings["ionic_radius_angstrom"], settings["graph"])
    screen, campaign, excluded = start_panels(geometry.raw_distance, settings)
    result = {"experiment": settings["experiment"], "development_rows": len(x),
              "mode": mode, "excluded_start_counts": excluded}
    if mode == "screen":
        result["trials"] = [screen_start(geometry, start, y, dc, settings) for start in screen]
    elif mode == "campaign":
        result["optimum_pp"] = float(y.max())
        total = settings["counts"]["total"]
        result["trials"] = [{"paid": start, "arms": {arm: replay(geometry, start, y, dc, arm, total)
                                                    for arm in ARMS}} for start in campaign]
    else:
        raise ValueError("unrecognized worker mode")
    return result


def preflight():
    """Smoke the fixed mechanism and both stages on fabricated, unrelated data."""
    settings = {"experiment": 132, "counts": {"start": 5, "total": 9}, "starts": 3, "seed": 2132,
                "qualification": {"seed": 2130, "starts": 1, "distinct_starts": 1},
                "prior_experiment": {"seed": 2131, "starts": 2},
                "screen": {"positives": 4, "shortlist": 3},
                "graph": {"neighbors": 8, "discount": 0.85, "neutral_mass": 0.05, "region_variance": 0.25},
                "ionic_radius_angstrom": {"Ca": 1.00, "Sr": 1.18, "Ba": 1.35, "Ge": 0.73,
                                         "Sn": 1.15, "Pb": 1.19, "Cl": 1.81, "Br": 1.96, "I": 2.20}}
    rng = np.random.default_rng(449)
    n = 20
    a = np.repeat([[0, 0, 1, 0, 0]], n, axis=0)
    b = rng.dirichlet(np.ones(6), size=n)
    ha = rng.dirichlet(np.ones(3), size=n)
    x = np.column_stack((a, b, ha))
    y = rng.uniform(0, 100, size=n)
    dc = rng.uniform(0, 0.05, size=(n, 5))
    np.testing.assert_allclose(dc_average([[0, 0.1, 0, 0.05, 0]]), [0.03])
    geometry = Geometry(x, settings["ionic_radius_angstrom"], settings["graph"])
    screen, campaign, _ = start_panels(geometry.raw_distance, settings)
    assert len({tuple(sorted(arm)) for arm in screen + campaign}) == 6
    paid = np.array(sorted(screen[0]))
    hidden, first, _ = model_scores(geometry, paid, y[paid], dc[paid], ARMS, acquisition=False)
    mutated_y, mutated_dc = y.copy(), dc.copy()
    mutated_y[hidden] = -100
    mutated_dc[hidden] = 500
    next_hidden, second, _ = model_scores(geometry, paid, mutated_y[paid], mutated_dc[paid], ARMS, False)
    np.testing.assert_array_equal(hidden, next_hidden)
    for arm in ARMS:
        np.testing.assert_array_equal(first[arm], second[arm])

    labels = dc_average(dc[paid])
    original, _ = region(geometry, paid, labels)
    changed = labels.copy()
    changed[0] = 100
    other, _ = region(geometry, paid, changed)
    assert original[paid[0]] == other[paid[0]] and np.all((original >= 0) & (original <= 1))
    _, constant, _ = model_scores(geometry, paid, y[paid], np.zeros((len(paid), 5)), ARMS, False)
    np.testing.assert_array_equal(constant["recipe"], constant["structure_regions"])
    np.testing.assert_array_equal(constant["recipe"], constant["rotated_structure_regions"])
    screen_result = run(x, y, dc, settings, "screen")
    campaign_result = run(x, y, dc, settings, "campaign")
    for start, outcome in zip(screen, screen_result["trials"]):
        for result in outcome["arms"].values():
            assert set(result["ranking"]) == set(range(n)) - set(start)
    for start, outcome in zip(campaign, campaign_result["trials"]):
        for result in outcome["arms"].values():
            assert result["sites"][:len(start)] == start
            assert len(set(result["sites"])) == settings["counts"]["total"]
    return {"fabricated_only": True, "hidden_assay_and_geometry_invariant": True,
            "held_own_label_invariant": True, "constant_marker_exact_recipe_fallback": True,
            "disjoint_start_sets_and_paid_confirmations": True}


def verify_gate(base, registration, dataset_sha256):
    gate = read_json(base / "gate.json")
    screen = base / "screen.json"
    if (gate.get("continues") is not True or gate.get("screen_sha256") != digest(screen)
            or gate.get("registration_sha256") != digest(registration)
            or gate.get("dataset_sha256") != dataset_sha256):
        raise ValueError("campaign requires a verified passing screen gate for this registration")
    return digest(base / "gate.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("mode", choices=("preflight", "screen", "campaign"))
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.mode == "preflight":
        output = preflight()
    else:
        registration = args.base / "registration.json"
        settings = read_json(registration)
        source = args.base / "development.npz"
        receipt = read_json(args.base / "input_receipt.json")
        dataset_sha256 = receipt["development_sha256"]
        if digest(source) != dataset_sha256:
            raise ValueError("development archive digest differs from the receipt")
        if (receipt["workbook_sha256"] != settings["publisher_workbook_sha256"] or
                receipt["parent_development_sha256"] != settings["e129_development_sha256"]):
            raise ValueError("input receipt does not match the published and experiment archives")
        gate_hash = verify_gate(args.base, registration, dataset_sha256) if args.mode == "campaign" else None
        with np.load(source, allow_pickle=False) as bank:
            output = run(bank["x"], bank["y"], bank["observed_dc"], settings, args.mode)
        output["registration_sha256"] = digest(registration)
        output["dataset_sha256"] = dataset_sha256
        if gate_hash is not None:
            output["gate_sha256"] = gate_hash

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, separators=(",", ":"), allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
