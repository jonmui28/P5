"""Independently check E179 pins and ordered full-map adaptive choices."""

import argparse
import hashlib
from itertools import combinations, product
import json
import math
from pathlib import Path

import numpy as np
from scipy.special import erfc


BASE_INPUT = "4d1748e3ccdad988ba5f3b2c14de3073d8e6b01b8b68ac6ad81bf93947c43857"
BASE_PATHS = "d62a3de2dae6a892f5c032f476f6c65b2cfd99a8acf1a8fd5a1513e9e145ac1d"
BASE_SUMMARY = "61124bddf7d94d732fdb8b042fd8935453294bc5496b8c596b5ffa4caac8db45"
CONDITIONS = ("identity", "swap")
ARMS = ("recipe", "uncertain", "xrd", "oracle", "full_map")
HORIZONS = ("early", "terminal")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(ok, message):
    if not ok:
        raise ValueError(message)


def records(path):
    with path.open(encoding="utf-8-sig") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def e179_inputs(base):
    names = (("prepared.npz", BASE_INPUT), ("paths.jsonl", BASE_PATHS), ("summary.json", BASE_SUMMARY))
    for name, expected in names:
        check(digest(base / name) == expected, f"wrong pinned E179 {name}")
    with np.load(base / "prepared.npz", allow_pickle=False) as bank:
        x, mapping, y, starts, worlds = (bank[k] for k in ("command_x", "achieved_for_command", "achieved_y", "starts", "world_ids"))
    check(np.array_equal(mapping[0], np.arange(80)) and np.array_equal(np.sort(mapping[1]), np.arange(80)),
          "base data do not retain the exact common achieved roster")
    return x, mapping, y, starts, worlds.tolist()


def model_kernels(x, z):
    def matrix_distance(coords):
        difference = coords[:, None, :] - coords[None, :, :]
        return np.sqrt(np.einsum("ijk,ijk->ij", difference, difference))

    nominal_distance = matrix_distance(x)
    achieved_distance = matrix_distance(z)
    median = np.median([math.dist(x[i], x[j]) for i, j in combinations(range(len(x)), 2)])

    def covariance(distance, scale):
        radius = (math.sqrt(5) / scale) * distance
        return np.exp(-radius) * (1 + radius + radius * radius / 3)

    return [0.5 * (covariance(nominal_distance, scale * median) + covariance(achieved_distance, scale * median))
            for scale in (0.5, 1.5)]


def independent_choice(kernels, paid, paid_target):
    allowed = sorted(set(range(80)) - set(paid))
    y = (paid_target - np.mean(paid_target)) / max(np.std(paid_target), 1e-9)
    best = np.max(y)
    evidence = []
    contributions = []
    for kernel in kernels:
        train = kernel[np.ix_(paid, paid)] + .1 * np.eye(len(paid))
        cross = kernel[np.ix_(paid, allowed)]
        coefficients = np.linalg.solve(train, np.column_stack((y, cross)))
        delta = (cross.T @ coefficients[:, 0]) - best
        posterior_variance = 1 - np.einsum("ij,ij->j", cross, coefficients[:, 1:])
        check(np.all(posterior_variance > 0), "nonpositive posterior variance in independent replay")
        sigma = np.sqrt(posterior_variance)
        standardized = delta / sigma
        contributions.append(.5 * delta * erfc(-standardized / math.sqrt(2)) +
                             sigma * np.exp(-standardized * standardized / 2) / math.sqrt(2 * math.pi))
        sign, logdet = np.linalg.slogdet(train)
        check(sign == 1, "invalid independent covariance factor")
        evidence.append(-.5 * (y @ coefficients[:, 0] + logdet))
    weights = np.exp(np.asarray(evidence) - max(evidence))
    ei = np.round(weights @ np.asarray(contributions) / weights.sum(), 12)
    return allowed[int(np.argmax(ei))]


def verified_curve(path, y):
    maximum, minimum = max(y), min(y)
    check(maximum > minimum and np.isfinite(y).all(), "invalid target range")
    return np.array([(maximum - max(y[path[:i]])) / (maximum - minimum) for i in range(1, 41)])


def verify_paths(base, new_paths, x, mapping, outcomes, starts, worlds):
    kernels = {case: model_kernels(x, x[mapping[i]]) for i, case in enumerate(CONDITIONS)}
    by_command = {case: outcomes[:, mapping[i]] for i, case in enumerate(CONDITIONS)}
    ordered_paths = {}
    all_curves = {}
    replayed = 0
    for paths_file, expected_rows, new in ((base / "paths.jsonl", 384, False), (new_paths, 64, True)):
        rows = records(paths_file)
        check(len(rows) == expected_rows, "unexpected archived or new trajectory count")
        for row in rows:
            world, condition, start, arm = (row[k] for k in ("world", "condition", "start", "arm"))
            check((arm == "full_map") == new, "new and archived arms were mixed")
            if arm not in ARMS:
                continue
            key = world, condition, start, arm
            check(type(world) is int and 0 <= world < 8 and row["world_id"] == worlds[world] and
                  type(start) is int and 0 <= start < 4 and condition in CONDITIONS and key not in ordered_paths,
                  f"invalid, unmatched or duplicate trajectory {key}")
            path = row["chosen"]
            check(len(path) == 40 and len(set(path)) == 40 and all(type(i) is int and 0 <= i < 80 for i in path) and
                  np.array_equal(path[:12], starts[world, start]), f"wrong ordered paid sequence {key}")
            ordered_paths[key] = path
            y = by_command[condition][world]
            all_curves[key] = verified_curve(path, y)
            if new:
                for paid_count in range(12, 40):
                    paid = sorted(path[:paid_count])
                    expected = independent_choice(kernels[condition], paid, y[paid])
                    check(expected == path[paid_count], f"independent EI chooses {expected} at {key} assay {paid_count + 1}")
                    replayed += 1
    identity = sum(ordered_paths[w, "identity", s, "recipe"] == ordered_paths[w, "identity", s, "full_map"]
                   for w, s in product(range(8), range(4)))
    check(identity == 32 and replayed == 1792 and len(ordered_paths) == 320, "broken identity parity or incomplete path audit")
    return all_curves, identity, replayed


def close(actual, expected, context):
    check(np.allclose(actual, expected, rtol=0, atol=1e-12), f"reported {context} differs from the independent calculation")


def verify_report(curves, summary_path, paths_path, identity, choices):
    report = json.loads(summary_path.read_text(encoding="utf-8-sig"))
    check(report["prepared_sha256"] == BASE_INPUT and report["e179_paths_sha256"] == BASE_PATHS and
          report["new_paths_sha256"] == digest(paths_path), "analysis report was assembled from different inputs")
    check(report["new_trajectories"] == 64 and report["adaptive_selections"] == choices and
          report["identity_matches_recipe"] == identity, "inconsistent summary trajectory counts")
    worlds = {}
    absolute = {}
    for condition, arm in product(CONDITIONS, ARMS):
        panel = np.array([[curves[w, condition, s, arm] for s in range(4)] for w in range(8)])
        endpoint = np.column_stack((panel[:, :, 12:20].mean(axis=(1, 2)), panel[:, :, -1].mean(axis=1)))
        worlds[condition, arm] = endpoint
        means = endpoint.mean(axis=0)
        hits = int(np.count_nonzero(panel[:, :, -1] <= 1e-12))
        actual = report["mean_regret"][condition][arm]
        close([actual[horizon] for horizon in HORIZONS], means, (condition, arm, "means"))
        close(actual["mean_curve"], panel.reshape(32, 40).mean(axis=0), (condition, arm, "curve"))
        check(actual["optimum_hits_at_40"] == hits, f"optimum count mismatch in {condition}/{arm}")
        absolute.setdefault(condition, {})[arm] = dict(zip(HORIZONS, means.tolist(), strict=True))

    paid = worlds["swap", "oracle"] - worlds["swap", "full_map"]
    matched = worlds["swap", "uncertain"] - worlds["swap", "full_map"]
    identity_difference = worlds["identity", "oracle"] - worlds["identity", "full_map"]
    contrasts = {"swap_vs_paid_only": paid, "swap_vs_matched_property": matched,
                 "swap_minus_identity_vs_paid_only": paid - identity_difference}
    draw = np.random.Generator(np.random.PCG64(18020261218)).integers(0, 8, (50_000, 8))
    weights = np.column_stack([(draw == i).sum(axis=1) / 8 for i in range(8)])
    verified = {}
    for name, contrast in contrasts.items():
        bounds = np.percentile(weights @ contrast, [100 * .05 / 12, 100 * (1 - .05 / 12)], axis=0).T
        means = contrast.mean(axis=0)
        verified[name] = {}
        for idx, horizon in enumerate(HORIZONS):
            actual = report["adjusted_contrasts"][name][horizon]
            close(actual["world_gains"], contrast[:, idx], (name, horizon, "world gains"))
            close(actual["mean"], means[idx], (name, horizon, "average gain"))
            close(actual["familywise_95_interval"], bounds[idx], (name, horizon, "adjusted interval"))
            verified[name][horizon] = {"gain": float(means[idx]), "adjusted_interval": bounds[idx].tolist()}

    evidence = all(verified[k]["early"]["gain"] >= .05 and verified[k]["early"]["adjusted_interval"][0] > 0
                   for k in ("swap_vs_paid_only", "swap_vs_matched_property"))
    excluded = verified["swap_vs_paid_only"]["early"]["adjusted_interval"][1] < .05
    check(report["criteria"] == {"practical_early_evidence": evidence, "practical_early_paid_only_gain_excluded": excluded},
          "preregistered classification mismatch")
    return {"new_paths_sha256": digest(paths_path), "summary_sha256": digest(summary_path),
            "independently_recomputed_adaptive_choices": choices, "identity_trajectories_equal_to_recipe": identity,
            "bootstraps": 50000, "mean_regret_headroom": absolute, "contrasts": verified, "criteria": report["criteria"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path, help="local exact E179 stage")
    parser.add_argument("--paths", type=Path)
    parser.add_argument("--summary", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    inputs = e179_inputs(args.base)
    if args.paths is None and args.summary is None:
        print("Exact E179 preparation, recorded paths and analysis pins match.")
        return
    check(args.paths and args.summary, "both new paths and analysis are required")
    curves, identity, choices = verify_paths(args.base, args.paths, *inputs)
    result = verify_report(curves, args.summary, args.paths, identity, choices)
    encoded = json.dumps(result, indent=2, allow_nan=False) + "\n"
    if args.output is None:
        print(encoded, end="")
    else:
        args.output.write_text(encoded, encoding="utf-8")


if __name__ == "__main__":
    main()
