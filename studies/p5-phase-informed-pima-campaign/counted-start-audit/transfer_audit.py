"""Paid-start, recipe-neighborhood diagnostic for the fixed E114 model."""

import argparse
import hashlib
import itertools
import json
import math
import sys
import zipfile
from pathlib import Path

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.spatial.distance import cdist
from scipy.special import softmax


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


def checked_release(release):
    registration = read_json(release / "registration.json")
    for key, name in (("input_sha256", "public.npz"), ("template_sha256", "templates.npz"),
                      ("model_sha256", "model.py")):
        if digest(release / name) != registration[key]:
            raise ValueError(f"Registered {name} digest differs.")
    return registration


def geometry_folds(x, formula, sites):
    if len(sites) != 12 or len(set(sites)) != 12:
        raise ValueError("Expected exactly 12 distinct counted observations.")
    sites = tuple(sorted(sites))
    parent = formula[list(sites)]
    distances = cdist(x[list(sites)], x[list(sites)])
    choices = {}
    for group in itertools.combinations(range(12), 4):
        mask = np.isin(np.arange(12), group)
        if np.any(np.isin(parent[mask], parent[~mask])):
            continue
        gset = frozenset(group)
        choices[gset] = float(distances[np.ix_(group, group)].sum())
    all_positions = frozenset(range(12))
    best = None
    for a, cost_a in choices.items():
        if 0 not in a:
            continue
        remaining = all_positions - a
        first_remaining = min(remaining)
        for b, cost_b in choices.items():
            if first_remaining not in b or not b <= remaining:
                continue
            c = remaining - b
            if c not in choices:
                continue
            order = tuple(tuple(sorted(g)) for g in (a, b, c))
            score = (round(cost_a + cost_b + choices[c], 14), order)
            if best is None or score < best:
                best = score
    if best is None:
        return None
    folds = []
    for neighbors in best[1]:
        other = sorted(all_positions.difference(neighbors))
        gap = distances[np.ix_(neighbors, other)].min(axis=1)
        folds.append({
            "held_out": [sites[i] for i in neighbors],
            "training": [sites[i] for i in other],
            "mean_distance_to_nearest_training_recipe": float(gap.mean()),
        })
    return folds


def freeze(release, plan):
    registration = checked_release(release)
    with np.load(release / "public.npz", allow_pickle=False) as public:
        x = public["x"]
        formula = public["formula_group"]
        ids = public["ids"]
    if ids.tolist() != registration["site_ids"]:
        raise ValueError("Public lot IDs differ from the frozen registration.")
    starts = [{"seed": start["seed"], "folds": geometry_folds(x, formula, start["sites"])}
              for start in registration["starts"]]
    counted = sorted({site for start in registration["starts"] for site in start["sites"]})
    with plan.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump({"registration_sha256": digest(release / "registration.json"),
                   "audit_plan_sha256": digest(Path(__file__).with_name("AUDIT_PLAN.md")),
                   "script_sha256": digest(Path(__file__)), "counted_indices": counted,
                   "counted_lot_ids": ids[counted].tolist(), "starts": starts},
                  stream, indent=2, allow_nan=False)
    print(f"Frozen {len(starts)} start plans and {len(counted)} distinct counted lots.")


def read_paid_targets(evaluator, expected_hash, count, counted):
    if digest(evaluator) != expected_hash:
        raise ValueError("Evaluator bytes differ from the registered archive.")
    values = {}
    with zipfile.ZipFile(evaluator) as bundle, bundle.open("y.npy") as target:
        version = np.lib.format.read_magic(target)
        readers = {(1, 0): np.lib.format.read_array_header_1_0,
                   (2, 0): np.lib.format.read_array_header_2_0}
        if version not in readers:
            raise ValueError("Unexpected evaluator target container format.")
        shape, column_major, dtype = readers[version](target)
        if shape != (count,) or column_major or dtype.kind != "f":
            raise ValueError("Unexpected evaluator target field shape or type.")
        base = target.tell()
        for site in counted:
            target.seek(base + site * dtype.itemsize)
            value = float(np.frombuffer(target.read(dtype.itemsize), dtype=dtype)[0])
            if not math.isfinite(value):
                raise ValueError("A counted target is nonfinite.")
            values[site] = value
    return values


def model_means(model, geometry, training, withheld, y_train, train_evidence, test_evidence):
    train_distance = model._distance(geometry, training, training)
    test_distance = model._distance(geometry, withheld, training)
    target = y_train - y_train.mean()
    scale = max(float(target.std()), 1e-8 * float(np.max(np.abs(y_train))))
    if scale > 0:
        target /= scale
    n = len(training)
    noise = (model.PROPERTY_NUGGET + model.JITTER) * np.eye(n)
    paid_mean, paid_cov, transfer_weights = model._phase_models(
        geometry, train_evidence, train_distance, test_distance, "pima"
    )
    with np.errstate(divide="ignore"):
        own_weights = softmax(np.log(transfer_weights) + test_evidence, axis=1)
    baseline_predictions, baseline_likelihood = [], []
    transfer_predictions, own_predictions, structure_likelihood = [], [], []
    structure_informed = np.any(np.ptp(train_evidence, axis=1) > model.JITTER)
    capacities, priors = (
        (model.PHASE_CAPACITIES, model.PHASE_CAPACITY_PRIOR) if structure_informed else ((0.0,), (1.0,))
    )
    for length in model.PROPERTY_LENGTHS:
        recipe_train = model._matern(train_distance, length) + noise
        recipe_cross = model._matern(test_distance, length)
        for capacity, prior in zip(capacities, priors):
            phase_cov = paid_mean @ paid_mean.T + np.diag(np.trace(paid_cov, axis1=1, axis2=2))
            factor = cho_factor(recipe_train + capacity * phase_cov, lower=True, check_finite=False)
            alpha = cho_solve(factor, target, check_finite=False)
            recipe_mean = recipe_cross @ alpha
            logp = float(-np.log(np.diag(factor[0])).sum() - 0.5 * target @ alpha)
            if capacity == 0.0:
                baseline_predictions.append(recipe_mean)
                baseline_likelihood.append(logp)
            phase_delta = capacity * geometry.coordinates @ (paid_mean.T @ alpha)
            transfer_predictions.append(recipe_mean + transfer_weights @ phase_delta)
            own_predictions.append(recipe_mean + own_weights @ phase_delta)
            structure_likelihood.append(logp + math.log(prior))
    apply_scale = lambda mean: y_train.mean() + scale * mean
    weights = softmax(structure_likelihood)
    return (
        apply_scale(softmax(baseline_likelihood) @ np.array(baseline_predictions)),
        apply_scale(weights @ np.array(transfer_predictions)),
        apply_scale(weights @ np.array(own_predictions)),
        transfer_weights @ geometry.phase[:, 0],
        own_weights @ geometry.phase[:, 0],
    )


def model_scan_diagnostic(model, geometry, plan, values, scan_evidence, author_fractions):
    all_rows = []
    for start in plan["starts"]:
        if start["folds"] is None:
            continue
        members = {index for fold in start["folds"] for index in fold["held_out"]}
        if author_fractions is not None and not members <= author_fractions.keys():
            continue
        errors = [[] for _ in range(3)]
        phase_errors = [[], []]
        for fold in start["folds"]:
            train = np.asarray(fold["training"])
            held = np.asarray(fold["held_out"])
            observed_target = np.array([values[i] for i in train])
            train_evidence = np.array([scan_evidence[i] for i in train])
            test_evidence = np.array([scan_evidence[i] for i in held])
            estimates = model_means(model, geometry, train, held, observed_target, train_evidence, test_evidence)
            for arm in range(len(errors)):
                errors[arm].extend(np.abs(estimates[arm] - np.array([values[i] for i in held])).tolist())
            if author_fractions is not None:
                phase_truth = np.array([author_fractions[i] for i in held])
                phase_constant = np.mean([author_fractions[i] for i in train])
            else:
                phase_truth = softmax(test_evidence, axis=1) @ geometry.phase[:, 0]
                phase_constant = float(np.mean(softmax(train_evidence, axis=1) @ geometry.phase[:, 0]))
            phase_errors[0].extend(np.abs(estimates[3] - phase_truth).tolist())
            phase_errors[1].extend(np.abs(phase_constant - phase_truth).tolist())
        all_rows.append({"seed": start["seed"], "targets_scored": len(errors[0]),
                         "recipe_mae": float(np.mean(errors[0])), "transfer_mae": float(np.mean(errors[1])),
                         "own_scan_mae": float(np.mean(errors[2])), "recipe_to_phase_mae": float(np.mean(phase_errors[0])),
                         "constant_phase_mae": float(np.mean(phase_errors[1]))})
    return all_rows


def summarize(rows):
    if not rows:
        return {"start_count": 0, "starts": []}
    keys = ["recipe_mae", "transfer_mae", "own_scan_mae", "recipe_to_phase_mae", "constant_phase_mae"]
    estimates = {key: np.array([row[key] for row in rows]) for key in keys}
    contrasts = {}
    pairs = (("recipe_mae", "transfer_mae"), ("recipe_mae", "own_scan_mae"),
             ("transfer_mae", "own_scan_mae"), ("constant_phase_mae", "recipe_to_phase_mae"))
    for base, policy in pairs:
        dif = estimates[base] - estimates[policy]
        contrasts[f"{policy}_improvement_over_{base}"] = {
            "mean": float(dif.mean()), "start_min": float(dif.min()), "start_max": float(dif.max()),
            "positive_starts": int((dif > 1e-12).sum()), "negative_starts": int((dif < -1e-12).sum()),
        }
    return {"start_count": len(rows), "means": {k: float(value.mean()) for k, value in estimates.items()},
            "contrasts": contrasts, "starts": rows}


def scope_check(registration, plan, ids):
    starts = registration["starts"]
    paid = sorted(set(i for start in starts for i in start["sites"]))
    if plan["counted_indices"] != paid or plan["counted_lot_ids"] != ids[paid].tolist():
        raise ValueError("The frozen plan includes a lot outside the counted starts.")
    if [row["seed"] for row in plan["starts"]] != [row["seed"] for row in starts]:
        raise ValueError("Fold start order differs from the registered starts.")
    for audited, original in zip(plan["starts"], starts, strict=True):
        if audited["folds"] is None:
            continue
        expected = sorted(original["sites"])
        held_out = []
        for fold in audited["folds"]:
            if len(fold["held_out"]) != 4 or sorted(fold["held_out"] + fold["training"]) != expected:
                raise ValueError("A fold is outside its exact counted start.")
            held_out.extend(fold["held_out"])
        if sorted(held_out) != expected:
            raise ValueError("The held-out groups must partition the counted start exactly once.")


def input_hashes(args):
    return {"fold_plan_sha256": digest(args.plan), "scan_scores_sha256": digest(args.scores),
            "author_fractions_sha256": digest(args.author_fractions) if args.author_fractions else None}


def call_audit(args):
    registration = checked_release(args.release)
    plan = read_json(args.plan)
    if (plan["registration_sha256"] != digest(args.release / "registration.json")
            or plan["audit_plan_sha256"] != digest(Path(__file__).with_name("AUDIT_PLAN.md"))
            or plan["script_sha256"] != digest(Path(__file__))):
        raise ValueError("The registered input, diagnostic code, or protocol changed after freeze.")
    sys.path.insert(0, str(args.release.resolve()))
    import model

    with np.load(args.release / "public.npz", allow_pickle=False) as data, np.load(
        args.release / "templates.npz", allow_pickle=False
    ) as t:
        ids = data["ids"]
        geometry = model.prepare_geometry(data["x"], None, t["templates"], data["theta"])
    scope_check(registration, plan, ids)
    if read_json(args.seal) != input_hashes(args):
        raise ValueError("The diagnosis inputs differ from the sealed version.")
    counted = plan["counted_indices"]
    scan_sites = read_json(args.scores)["sites_by_lot_id"]
    if set(scan_sites) != {str(ids[i]) for i in counted}:
        raise ValueError("The score file must contain exactly the counted physical lots.")
    raw_evidence = {}
    for index in counted:
        row = scan_sites[str(ids[index])]
        if row["site_index"] != index:
            raise ValueError("Lot index differs between score file and registration.")
        evidence = np.asarray(row["log_evidence"], dtype=float)
        if evidence.shape != (len(geometry.phase),) or not np.isfinite(evidence).all():
            raise ValueError("Invalid registered phase evidence grid.")
        raw_evidence[index] = evidence
    fractions = None
    if args.author_fractions is not None:
        author = read_json(args.author_fractions)["spinel_fraction_by_lot_id"]
        if not set(author) <= set(scan_sites):
            raise ValueError("Author sensitivity includes a lot outside counted starts.")
        fractions = {i: float(author[str(ids[i])]) for i in counted if str(ids[i]) in author}
        if any(not 0 <= f <= 1 for f in fractions.values()):
            raise ValueError("Author phase fractions must be finite and bounded.")
    values = read_paid_targets(args.release / "evaluator.npz", registration["evaluator_sha256"], len(ids), counted)
    result = {"scope": "paid start recipe-neighborhood diagnostics within one archive",
              "distinct_counted_lots": len(counted), "freeze_sha256": digest(args.plan),
              "profiles_sha256": digest(args.scores),
              "e114_profiles": summarize(model_scan_diagnostic(model, geometry, plan, values, raw_evidence, None))}
    if fractions is not None:
        evidence = {i: -0.5 * ((geometry.phase[:, 0] - value) / 0.20)**2 for i, value in fractions.items()}
        result["author_refinement_sensitivity"] = summarize(
            model_scan_diagnostic(model, geometry, plan, values, evidence, fractions)
        )
        result["author_refinement_sensitivity"]["lot_count"] = len(fractions)
        result["author_refinement_sensitivity"]["labels_sha256"] = digest(args.author_fractions)
    write_json(args.output, result)
    print(f"Scored {result['e114_profiles']['start_count']} starts using only the counted-lot diagnostic inputs.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("freeze", "seal", "run"):
        task = sub.add_parser(command)
        task.add_argument("release", type=Path)
        task.add_argument("plan", type=Path)
        if command in {"seal", "run"}:
            task.add_argument("scores", type=Path)
            task.add_argument("seal", type=Path)
            task.add_argument("--author-fractions", type=Path)
        if command == "run":
            task.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "freeze":
        freeze(args.release, args.plan)
    elif args.command == "seal":
        with args.seal.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(input_hashes(args), stream, indent=2, allow_nan=False)
    else:
        call_audit(args)


if __name__ == "__main__":
    main()
