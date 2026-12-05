"""Replay a registered P5 acquisition comparison on fresh Synthetic D maps."""
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import trapezoid
from scipy.linalg import cho_factor, cho_solve
from scipy.spatial.distance import cdist
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]
CHECKPOINTS = (4, 8, 12, 16, 24)
CONTROLS = ("maximin", "random")
BASE = ("alc", *CONTROLS)
PENALTIES = (0.0001, 0.01, 0.1)
MARGIN = 0.05
TARGET = 0.10


@dataclass(frozen=True)
class Case:
    slug: str
    question: str
    levels: tuple[str, ...] = ("native",)
    arms: tuple[str, ...] = BASE


CASES = (
    Case("policy", "Can integrated variance reduction outperform maximin and random selection across the XRD learning curve?"),
    Case("integration", "Does integration over the XRD surface improve on selecting the largest marginal variance?",
         arms=("alc", "marginal", *CONTROLS)),
    Case("start", "How does clustered versus spread-out initial coverage change the ranking of ALC and coverage controls?",
         ("clustered", "spread")),
    Case("sharpness", "How does sharper phase variation change the relative value of variance-based measurements?",
         ("native", "sharp")),
    Case("noise", "Does deterministic observation noise change ALC's advantage over coverage controls?",
         ("native", "noisy")),
    Case("kernel-updates", "Does retuning the kernel on already observed samples change the ranking of acquisition policies?",
         ("native", "retune")),
    Case("gradient", "Does weighting ALC by predicted spectral gradients improve whole-surface forecasting?",
         arms=("alc", "weighted", *CONTROLS)),
    Case("availability", "Does a restricted acquisition pool change ALC's advantage over coverage controls?",
         ("native", "restricted")),
)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def ordered(ids, *key):
    def order(row):
        joined = "|".join(map(str, (*key, row)))
        return sha256(joined.encode("utf-8")).digest(), row
    return np.array(sorted(ids, key=order), dtype=int)


def split(n):
    by_hash = ordered(range(n), "P5-eval")
    held_out = by_hash[:n // 5]
    pool = np.sort(by_hash[n // 5:])
    if not len(held_out) or len(pool) < 2 * CHECKPOINTS[-1]:
        raise ValueError("The grid is too small for the reviewed split and restricted pool.")
    return held_out, pool


def plan_start(pool, distance, seed, history, level):
    random = ordered(pool, seed, history)
    initial = random[:4].tolist()
    if level in {"clustered", "spread"}:
        initial = [int(random[0])]
        while len(initial) < 4:
            candidates = np.array(sorted(set(pool) - set(initial)))
            if level == "clustered":
                index = np.argmin(distance[candidates, initial[0]])
            else:
                index = np.argmax(distance[np.ix_(candidates, initial)].min(axis=1))
            initial.append(int(candidates[index]))
    eligible = pool
    if level == "restricted":
        rest = ordered(set(pool) - set(initial), "P5-pool", seed, history)
        eligible = np.sort(np.r_[initial, rest[:len(rest) // 2]])
    if len(eligible) < CHECKPOINTS[-1]:
        raise ValueError("A start leaves too few eligible compositions.")
    return initial, eligible, random


def pair_scale(basis):
    squared = [np.square(a - b).mean() for a, b in combinations(basis, 2)]
    scale = float(np.sqrt(np.mean(squared)))
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("Expected positive RMS distance across fingerprint pairs.")
    return scale


class Spectra:
    def __init__(self, grid, basis, seed, scale, generator):
        self.grid = grid
        self.basis = basis
        self.seed = seed
        self.scale = scale
        self.generator = generator
        self.cache = {}

    def values(self, rows, level):
        sharp = level == "sharp"
        noiseless = "sharp" if sharp else "native"
        shared = self.cache.setdefault(noiseless, {})
        missing = [int(row) for row in rows if row not in shared]
        if missing:
            weights = self.generator(self.grid[missing], self.seed) ** (0.5 if sharp else 0.25)
            targets = (weights / weights.sum(axis=1, keepdims=True)) @ self.basis
            shared.update(zip(missing, targets, strict=True))
        result = np.stack([shared[row] for row in rows])
        if level == "noisy":
            noisy = self.cache.setdefault(level, {})
            for row, truth in zip(rows, result, strict=True):
                if row not in noisy:
                    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([self.seed, int(row)])))
                    noisy[row] = truth + rng.normal(0.0, 0.02 * self.scale, truth.shape)
            return np.stack([noisy[row] for row in rows])
        return result


def gaussian(distance, bandwidth):
    return np.exp(-np.square(distance / bandwidth) / 2)


def tuned(ids, spectra, distance, bandwidths, counts):
    scores = []
    points = np.arange(len(ids))
    distances = distance[np.ix_(ids, ids)]
    for bandwidth in bandwidths:
        gram = gaussian(distances, bandwidth)
        for ridge in PENALTIES:
            losses = []
            for index in points:
                fold = points[points != index]
                center = spectra[fold].mean(axis=0)
                train = gram[np.ix_(fold, fold)] + ridge * np.eye(len(fold))
                coef = cho_solve(cho_factor(train, lower=True), spectra[fold] - center)
                predicted = center + gram[index, fold] @ coef
                losses.append(float(np.square(predicted - spectra[index]).mean()))
                counts["validation_fits"] += 1
            scores.append((float(np.mean(losses)), float(bandwidth), -ridge))
    _, bandwidth, neg_ridge = min(scores)
    return bandwidth, -neg_ridge


def fit(gram, ids, spectra, ridge):
    center = spectra.mean(axis=0)
    matrix = gram[np.ix_(ids, ids)] + ridge * np.eye(len(ids))
    factor = cho_factor(matrix, lower=True)
    return center, cho_solve(factor, spectra - center), factor


def gradient_weights(prior_xrd, neighbor_ids, neighbor_distance):
    differences = prior_xrd[:, None, :] - prior_xrd[neighbor_ids]
    rms = np.sqrt(np.square(differences).mean(axis=2))
    gradient = np.median(rms / neighbor_distance, axis=1)
    cutoff = float(np.median(gradient))
    weights = np.ones(len(gradient))
    if cutoff > 0:
        weights += np.minimum(3, gradient / cutoff)
    return weights / weights.sum()


def choose(arm, candidates, seen, random_order, pool, gram, factor, center, coefficients,
           ridge, distances, neighbors, weights_history):
    if arm == "random":
        return next(int(i) for i in random_order if i in candidates)
    if arm == "maximin":
        return int(candidates[np.argmax(distances[np.ix_(candidates, seen)].min(axis=1))])
    cross = gram[np.ix_(seen, candidates)]
    solved = cho_solve(factor, cross)
    marginal = (1 - np.sum(cross * solved, axis=0)).clip(min=0)
    if arm == "marginal":
        return int(candidates[np.argmax(marginal)])
    covariance = gram[np.ix_(pool, candidates)] - gram[np.ix_(pool, seen)] @ solved
    variance = np.square(covariance)
    if arm == "weighted":
        predicted = center + gram[np.ix_(pool, seen)] @ coefficients
        weights = gradient_weights(predicted, *neighbors)
        weights_history.append(weights)
        numerator = weights @ variance
    else:
        numerator = variance.mean(axis=0)
    scores = numerator / (marginal + ridge)
    if not np.isfinite(scores).all():
        raise FloatingPointError("Acquisition scores must be finite.")
    return int(candidates[np.argmax(scores)])


def nearest(distances):
    masked = distances.copy()
    np.fill_diagonal(masked, np.inf)
    ids = np.argsort(masked, axis=1, kind="stable")[:, :4]
    sizes = np.take_along_axis(masked, ids, axis=1)
    if not np.isfinite(sizes).all() or np.min(sizes) <= 0:
        raise ValueError("A nearest-neighbor graph requires distinct compositions.")
    return ids, sizes


def trajectory(key, arm, level, start, pool, test, distances, bandwidths, initial_params,
               initial_spectra, oracle, neighbors, forecasts, counts):
    initial, eligible, random = start
    seen = initial.copy()
    spectra = list(initial_spectra)
    bandwidth, ridge = initial_params
    gram = gaussian(distances, bandwidth)
    checkpoints, settings, weights = {}, [], []
    for n in range(4, CHECKPOINTS[-1] + 1):
        rows = np.stack(spectra)
        if level == "retune" and n in (8, 12, 16):
            bandwidth, ridge = tuned(seen, rows, distances, bandwidths, counts)
            gram = gaussian(distances, bandwidth)
        center, coefficients, factor = fit(gram, seen, rows, ridge)
        counts["regression_fits"] += 1
        if n in CHECKPOINTS:
            settings.append({"pairs": n, "bandwidth": bandwidth, "lambda": ridge})
            artifact = f"{key}_{n}"
            forecasts[artifact] = center + gram[np.ix_(test, seen)] @ coefficients
            checkpoints[str(n)] = artifact
        if n == CHECKPOINTS[-1]:
            break
        candidates = np.setdiff1d(eligible, seen)
        selected = choose(arm, candidates, seen, random, pool, gram, factor, center, coefficients, ridge,
                          distances, neighbors, weights)
        seen.append(selected)
        spectra.append(oracle.values([selected], level)[0])
    record = {"arm": arm, "level": level, "checkpoints": checkpoints, "rows": seen, "kernel": settings,
              "initial_covering_radius": float(distances[np.ix_(pool, initial)].min(axis=1).max())}
    if weights:
        forecasts[f"{key}_weights"] = np.stack(weights)
        record["weights"] = f"{key}_weights"
    return record


def contrasts(case):
    if case.slug == "integration":
        return {"alc_vs_marginal": (("native", "alc"), ("native", "marginal"))}
    if case.slug == "gradient":
        return {"weighted_vs_uniform": (("native", "weighted"), ("native", "alc"))}
    if len(case.levels) == 1:
        return {f"alc_vs_{control}": (("native", "alc"), ("native", control)) for control in CONTROLS}
    low, high = case.levels
    result = {
        f"{high}_vs_{low}_relative_to_{control}": (
            (high, "alc"), (high, control), (low, "alc"), (low, control),
        ) for control in CONTROLS
    }
    if case.slug == "start":
        result.update({f"spread_alc_vs_{control}": (("spread", "alc"), ("spread", control))
                       for control in CONTROLS})
    return result


def interval(values, n_contrasts):
    alpha = 0.05 / (2 * n_contrasts)
    return [float(v) for v in np.quantile(values, (alpha, 1 - alpha))]


def score(case, ordinal, records):
    groups, crossing, attainment = {}, {}, {}
    seeds = sorted({row["map"] for row in records})
    for level in case.levels:
        for arm in case.arms:
            combined = [[row for row in records
                         if (row["map"], row["level"], row["arm"]) == (seed, level, arm)] for seed in seeds]
            if any(len(rows) != 3 for rows in combined):
                raise ValueError("Expected all three starts for every map and arm.")
            groups[level, arm] = np.array([np.mean([row["curve_error"] for row in rows]) for rows in combined])
            crossing[level, arm] = np.array([
                np.mean([row["first_checkpoint_at_target"] or 24 for row in rows]) for rows in combined
            ])
            attainment[level, arm] = float(np.mean([
                row["first_checkpoint_at_target"] is not None for rows in combined for row in rows
            ]))

    indexes = np.random.Generator(np.random.PCG64(8100 + ordinal)).integers(
        len(seeds), size=(20000, len(seeds)),
    )
    comparisons = {}
    definitions = contrasts(case)
    for label, keys in definitions.items():
        means = [groups[key].mean() for key in keys]
        draws = [groups[key][indexes].mean(axis=1) for key in keys]
        ratio = means[0] / means[1]
        distribution = draws[0] / draws[1]
        if len(keys) == 4:
            ratio /= means[2] / means[3]
            distribution /= draws[2] / draws[3]
        bounds = interval(distribution, len(definitions))
        outcome = ("numerator_advantage" if bounds[1] < 1 - MARGIN else
                   "denominator_advantage" if bounds[0] > 1 / (1 - MARGIN) else
                   "practical_equivalence" if 1 - MARGIN <= bounds[0] <= bounds[1] <= 1 / (1 - MARGIN)
                   else "inconclusive")
        comparisons[label] = {"ratio": float(ratio), "simultaneous_interval": bounds, "result": outcome}
    threshold = {}
    pairs = [(level, arm, control) for level in case.levels for arm in case.arms
             if arm not in CONTROLS for control in CONTROLS]
    if case.slug == "integration":
        pairs.append(("native", "alc", "marginal"))
    if case.slug == "gradient":
        pairs.append(("native", "weighted", "alc"))
    for level, arm, control in pairs:
        a, b = (level, arm), (level, control)
        difference = crossing[a] - crossing[b]
        ci = interval(difference[indexes].mean(axis=1), 1)
        reach = [attainment[a], attainment[b]]
        threshold[f"{level}/{arm}_vs_{control}"] = {
            "mean_capped_count_difference": float(difference.mean()), "interval": ci,
            "attainment_by_24": reach, "proposed_saving": ci[1] < 0 and reach[0] >= reach[1],
            "comparator_saving": ci[0] > 0 and reach[1] >= reach[0],
        }

    result = {"maps": len(seeds), "curves": comparisons, "threshold": threshold,
              "mean_error": {f"{level}/{arm}": float(errors.mean()) for (level, arm), errors in groups.items()},
              "attainment_by_24": {f"{level}/{arm}": value for (level, arm), value in attainment.items()}}
    if case.slug == "policy":
        verdicts = [comparisons[f"alc_vs_{control}"]["result"] for control in CONTROLS]
        leaders = [c for c, v in zip(CONTROLS, verdicts, strict=True) if v == "denominator_advantage"]
        if all(v == "numerator_advantage" for v in verdicts):
            result["lead"] = "alc"
        elif leaders:
            result.update(lead="control", leading_controls=leaders)
        else:
            result["lead"] = "equivalent" if all(v == "practical_equivalence" for v in verdicts) else "inconclusive"
    return result


def replay(case, ordinal, seeds, grid, basis, output_path, generator):
    test, pool = split(len(grid))
    distances = cdist(grid, grid)
    bandwidths = np.median(distances[np.ix_(pool, pool)][np.triu_indices(len(pool), 1)]) * np.array([0.5, 1, 2])
    scale = pair_scale(basis)
    observations, forecasts, oracles = [], {}, {}
    counts = {"validation_fits": 0, "regression_fits": 0}
    neighbors = nearest(distances[np.ix_(pool, pool)])
    for seed in seeds:
        oracle = oracles[seed] = Spectra(grid, basis, seed, scale, generator)
        for history in (1, 2, 3):
            for level in case.levels:
                start = plan_start(pool, distances, seed, history, level)
                xrd = oracle.values(start[0], level)
                params = tuned(start[0], xrd, distances, bandwidths, counts)
                for arm in case.arms:
                    key = f"m{seed}_s{history}_{level}_{arm}"
                    row = trajectory(key, arm, level, start, pool, test, distances, bandwidths, params,
                                     xrd, oracle, neighbors, forecasts, counts)
                    observations.append(dict(row, map=seed, start=history))
    archive = output_path.with_name("forecast_commit.npz")
    np.savez_compressed(archive, **forecasts)
    frozen = {"file": archive.name, "sha256": digest(archive)}
    committed_trajectories = output_path.with_name("trajectory_commit.json")
    write_json(committed_trajectories, observations)
    frozen["trajectories_file"] = committed_trajectories.name
    frozen["trajectories_sha256"] = digest(committed_trajectories)
    del forecasts

    training_spectra = len({
        (r["map"], r["level"] if r["level"] in {"sharp", "noisy"} else "native", point)
        for r in observations for point in r["rows"]
    })
    training_events = len(seeds) * 3 * len(case.levels) * 4 + len(observations) * 20
    truth = {seed: {level: oracle.values(test, "sharp" if level == "sharp" else "native")
                    for level in case.levels} for seed, oracle in oracles.items()}
    with np.load(archive, allow_pickle=False) as saved:
        for row in observations:
            target = truth[row["map"]][row["level"]]
            errors = [float(np.sqrt(np.square(saved[row["checkpoints"][str(n)]] - target).mean()) / scale)
                      for n in CHECKPOINTS]
            if not np.isfinite(errors).all():
                raise FloatingPointError("A held-out forecast was nonfinite.")
            row["normalized_rmse"] = dict(zip(map(str, CHECKPOINTS), errors, strict=True))
            row["curve_error"] = float(trapezoid(errors, CHECKPOINTS) / (CHECKPOINTS[-1] - CHECKPOINTS[0]))
            row["first_checkpoint_at_target"] = next(
                (n for n, e in zip(CHECKPOINTS, errors, strict=True) if e <= TARGET), None,
            )
    decision = score(case, ordinal, observations)
    if case.slug == "integration":
        first = {(r["map"], r["start"], r["arm"]): r["rows"][4] for r in observations}
        decision["fraction_first_choices_differ"] = float(np.mean([
            first[seed, start, "alc"] != first[seed, start, "marginal"]
            for seed in seeds for start in (1, 2, 3)
        ]))
    if case.slug == "sharpness":
        graph, _ = nearest(distances)
        edges = np.array(sorted({
            tuple(sorted((i, int(j)))) for i, row in enumerate(graph) for j in row
        }))
        a, b = edges.T
        ratios = []
        for oracle in oracles.values():
            slopes = []
            for level in case.levels:
                full = oracle.values(range(len(grid)), level)
                rms = np.sqrt(np.square(full[a] - full[b]).mean(axis=1))
                slopes.append(np.quantile(rms / distances[a, b], 0.9))
            ratios.append(float(slopes[1] / slopes[0]) if slopes[0] > 0 else None)
        median = float(np.median(ratios)) if all(r is not None for r in ratios) else None
        decision["sharpness"] = {
            "slope_ratios": ratios, "median_ratio": median,
            "manipulation_passed": median is not None and median >= 1.2,
        }
    decision["normalization_scale"] = scale
    return {"forecast_commit": frozen, "trajectories": observations, "primary_decision": decision,
            "observations": {"completed_trajectories": len(observations),
                             "validation_fits": counts["validation_fits"],
                             "regression_fits": counts["regression_fits"],
                             "virtual_training_events": training_events,
                             "unique_training_spectra_by_condition": training_spectra,
                             "heldout_rows_per_condition": len(seeds) * len(test),
                             "physical_measurements": 0}}


def measure(request_path, response_path):
    from p5_p4_transfer_models import phase_map

    manifest = read_json(ROOT / "manifest.json")
    expected = {"schema_version": 1, "measurement_id": f"{manifest['charter_id']}:1", "inputs": {"block": 0}}
    if read_json(request_path) != expected:
        raise ValueError("Expected the single approved program replay request.")
    grid_file = ROOT / "grid_and_basis.npz"
    if digest(grid_file) != manifest["grid_and_basis_sha256"]:
        raise ValueError("The staged archive changed.")
    case = CASES[manifest["ordinal"] - 1]
    if case.slug != manifest["case"] or len(manifest["phase_seeds"]) != 24:
        raise ValueError("The manifest and registered case do not match.")
    with np.load(grid_file, allow_pickle=False) as arrays:
        grid, basis = arrays["composition"], arrays["fingerprints"]
    if grid.shape != (177, 3) or basis.shape != (3, 281):
        raise ValueError("Unexpected Synthetic D fixture.")
    holdout, eligible = split(len(grid))
    if (holdout.tolist() != manifest["holdout_ids"] or eligible.tolist() != manifest["eligible_ids"]
            or pair_scale(basis) != manifest["normalization_scale"]):
        raise ValueError("The partition or normalization differs from the staged manifest.")
    with threadpool_limits(limits=1):
        result = replay(case, manifest["ordinal"], manifest["phase_seeds"], grid, basis, response_path, phase_map)
    write_json(response_path, {"measurement_id": expected["measurement_id"], **result})


if __name__ == "__main__":
    measure(Path(sys.argv[1]), Path(sys.argv[2]))
