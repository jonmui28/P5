"""Evaluate the GPSS secondary-phase hypothesis and matched synthetic limits."""

from argparse import ArgumentParser
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

import numpy as np


SOURCE_SHA = "07590a714a214e87bc00371d98d6f68e0115111b28c1f31175cfb9fbe1448d97"
TOKEN = re.compile(r"([A-Z][a-z]?)([\d.]*)(?=[A-Z]|$)")
PHASE = "Li3YCl6 (P-3m1)"
TARGET = "ionic_conductivity_room_temperature (S/cm)"
PENALTIES = (0.02, 0.10, 0.50)
CASES = ("matrix", "series", "parallel")
SEED = 1192026
WORLDS = 128


def formula(text):
    parts = TOKEN.findall(text)
    if "".join(element + number for element, number in parts) != text:
        raise ValueError(f"Unrecognized nominal formula {text}.")
    counts = {element: Fraction(number or "1") for element, number in parts}
    if not counts or len(counts) != len(parts) or min(counts.values()) <= 0:
        raise ValueError(f"Invalid nominal formula {text}.")
    return {element: amount / sum(counts.values()) for element, amount in counts.items()}


def load_cohort(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA:
        raise ValueError("Input bytes do not match the public GPSS registration.")
    rows, excluded = [], []
    records = json.loads(raw)
    if len(records) != 352:
        raise ValueError("Unexpected GPSS release size.")
    for row in records.values() if isinstance(records, dict) else records:
        if row["synthesis_temperature"] != 400:
            continue
        composition = formula(row["composition"])
        if "Y" not in composition:
            continue
        site = int(row["sample_index"])
        if row["batch_number"] is None:
            excluded.append({"site": site, "reason": "unrecorded batch"})
            continue
        phases = row["xrd_analysis_result"]["weight_fractions_of_each_phases"]
        weights = np.asarray(list(phases.values()), dtype=float)
        if not len(weights) or np.any(weights < 0) or not np.isfinite(weights).all() or not 0.98 < weights.sum() < 1.02:
            excluded.append({"site": site, "reason": "invalid published phase listing"})
            continue
        try:
            conductivity = float(row[TARGET])
        except (ValueError, TypeError):
            conductivity = np.nan
        if not np.isfinite(conductivity) or conductivity <= 0:
            excluded.append({"site": site, "reason": "invalid published conductivity"})
            continue
        rows.append({"site": site, "formula": row["composition"], "composition": composition,
                     "batch": int(row["batch_number"]), "phase": float(phases.get(PHASE, 0.0)),
                     "log_conductivity": float(np.log10(conductivity))})
    rows.sort(key=lambda row: row["site"])
    keys = {tuple(sorted(row["composition"].items())) for row in rows}
    if len(keys) != len(rows) or len({row["site"] for row in rows}) != len(rows):
        raise ValueError("Repeated nominal compositions or specimen IDs require a grouped split.")
    return rows, excluded


def inputs(rows):
    elements = sorted(set.union(*(set(row["composition"]) for row in rows)))
    fractions = np.array([[float(row["composition"].get(e, 0)) for e in elements] for row in rows])
    sqroot = np.sqrt(fractions)
    distance = np.linalg.norm(sqroot[:, None] - sqroot[None, :], axis=2) / np.sqrt(2)
    return distance, np.array([row["batch"] for row in rows]), np.array([row["phase"] for row in rows])


def nearest_scale(distance):
    return np.median(np.min(np.where(distance > 0, distance, np.inf), axis=1))


def kernels(distance, train, test):
    source = distance[np.ix_(train, train)]
    hold = distance[np.ix_(test, train)]
    widths = nearest_scale(source) * np.array([1, 2, 4])
    return tuple(np.exp(-0.5 * (matrix[:, :, None] / widths) ** 2).mean(axis=2) for matrix in (source, hold))


def estimate(train_kernel, test_kernel, y, penalty, phase=None, test_phase=None):
    matrix = train_kernel + penalty * np.eye(len(y))
    ones = np.ones(len(y))
    rhs = np.column_stack((ones, y)) if phase is None else np.column_stack((ones, y, phase))
    solved = np.linalg.solve(matrix, rhs)
    weight, solved_y = solved[:, 0], solved[:, 1:1 + y.shape[1]]
    intercept = solved_y.sum(axis=0) / weight.sum()
    y_residual = solved_y - weight[:, None] * intercept
    if phase is None:
        return intercept + test_kernel @ y_residual
    phase_intercept = solved[:, -1].sum() / weight.sum()
    solved_phase = solved[:, -1] - weight * phase_intercept
    beta = np.maximum(0, (phase @ y_residual) / (phase @ solved_phase + 0.10))
    return (intercept + test_kernel @ y_residual
            + (test_phase - phase_intercept - test_kernel @ solved_phase)[:, None] * beta)


def choose_penalties(distance, batches, train, y):
    inner = []
    for group in np.unique(batches[train]):
        fit, held = train[batches[train] != group], train[batches[train] == group]
        k_fit, k_test = kernels(distance, fit, held)
        inner.append([np.abs(estimate(k_fit, k_test, y[fit], p) - y[held]).mean(axis=0) for p in PENALTIES])
    return np.asarray(inner).mean(axis=0).argmin(axis=0)


def forecast_phase(train_distance, training_phase):
    neighbors = np.argsort(train_distance, axis=1, kind="stable")[:, :5]
    distances = np.take_along_axis(train_distance, neighbors, axis=1)
    weights = np.exp(-0.5 * (distances / distances[:, -1:]) ** 2)
    local = np.sum(weights * training_phase[neighbors], axis=1) / weights.sum(axis=1)
    return 0.8 * local + 0.2 * training_phase.mean()


def predict(distance, batches, phase, y):
    property_predictions = np.full((3, *y.shape), np.nan)
    phase_predictions = np.full((2, len(phase)), np.nan)
    for group in np.unique(batches):
        train, test = np.flatnonzero(batches != group), np.flatnonzero(batches == group)
        k_fit, k_test = kernels(distance, train, test)
        chosen = choose_penalties(distance, batches, train, y)
        phase_predictions[0, test] = phase[train].mean()
        hidden_phase = forecast_phase(distance[np.ix_(test, train)], phase[train])
        phase_predictions[1, test] = hidden_phase
        for i, penalty in enumerate(PENALTIES):
            targets = np.flatnonzero(chosen == i)
            if not len(targets):
                continue
            training_y = y[np.ix_(train, targets)]
            property_predictions[0][np.ix_(test, targets)] = estimate(k_fit, k_test, training_y, penalty)
            property_predictions[1][np.ix_(test, targets)] = estimate(k_fit, k_test, training_y, penalty, phase[train], phase[test])
            property_predictions[2][np.ix_(test, targets)] = estimate(k_fit, k_test, training_y, penalty, phase[train], hidden_phase)
    if not np.isfinite(property_predictions).all() or not np.isfinite(phase_predictions).all():
        raise ValueError("Incomplete held-batch predictions.")
    return property_predictions, phase_predictions


def synthetic(distance, batches, phase):
    rng = np.random.default_rng(SEED)
    width = 2 * nearest_scale(distance)
    covariance = np.exp(-0.5 * (distance / width) ** 2) + 1e-8 * np.eye(len(phase))
    smooth = rng.normal(size=(WORLDS, len(phase))) @ np.linalg.cholesky(covariance).T
    matrix = np.power(10, -5.0 + 0.35 * smooth)
    _, batch_index = np.unique(batches, return_inverse=True)
    disturbance = rng.normal(0, 0.10, (WORLDS, len(phase)))
    disturbance += rng.normal(0, 0.10, (WORLDS, batch_index.max() + 1))[:, batch_index]
    conductor = 5.1e-4
    series = 1 / ((1 - phase) / matrix + phase / conductor)
    parallel = (1 - phase) * matrix + phase * conductor
    if (series > parallel + 1e-15).any() or not np.allclose(series[:, phase == 0], matrix[:, phase == 0], rtol=1e-12, atol=0):
        raise ValueError("Invalid series/parallel bounds or zero-fraction limit.")
    return np.log10(np.stack((matrix, series, parallel))) + disturbance


def batch_means(data, batches):
    return np.stack([data[:, batches == group].mean(axis=1) for group in np.unique(batches)])


def mechanism_summary(rows, y, predictions, phase_predictions):
    batches = np.array([row["batch"] for row in rows])
    phase = np.array([row["phase"] for row in rows])
    error = np.abs(predictions - y[None, :])
    mean_by_batch = batch_means(error[:, :, None], batches)[:, :, 0]
    overall = mean_by_batch.mean(axis=0)
    phase_error = batch_means(np.abs(phase_predictions - phase[None, :])[:, :, None], batches)[:, :, 0]
    return {
        "lots": len(rows), "batches": len(mean_by_batch), "phase_positive_lots": int((phase > 0).sum()),
        "property_mae_batch_weighted": overall.tolist(), "property_mae_lot_weighted": error.mean(axis=1).tolist(),
        "property_gain_batch_weighted": (overall[0] - overall[1:]).tolist(),
        "batches_with_positive_property_gain": (mean_by_batch[:, :1] > mean_by_batch[:, 1:] + 1e-12).sum(axis=0).tolist(),
        "phase_mae_batch_weighted": phase_error.mean(axis=0).tolist(),
        "batch_rows": [{"batch": int(g), "property_mae": e.tolist(), "phase_mae": q.tolist()} for g, e, q in
                       zip(np.unique(batches), mean_by_batch, phase_error, strict=True)],
        "lot_rows": [{**{k: v for k, v in row.items() if k != "composition"}, "property_predictions": p.tolist(),
                      "phase_predictions": q.tolist()} for row, p, q in zip(rows, predictions.T, phase_predictions.T, strict=True)],
    }


def run(args):
    rows, excluded = load_cohort(args.data)
    prior = json.loads(args.prior_starts.read_text(encoding="utf-8"))["lots"]
    prior_ids = {int(item["lot_id"]) for item in prior}
    distance, batches, phase = inputs(rows)
    measured = np.array([row["log_conductivity"] for row in rows])
    worlds = synthetic(distance, batches, phase)
    values = np.column_stack((measured, worlds.reshape(-1, len(rows)).T))
    predictions, phase_predictions = predict(distance, batches, phase, values)
    actual = mechanism_summary(rows, measured, predictions[:, :, 0], phase_predictions)
    untouched = [row for row in rows if row["site"] not in prior_ids]
    secondary = None
    if len({row["batch"] for row in untouched}) >= 4:
        confirmed = np.array([row["log_conductivity"] for row in untouched])
        d, b, f = inputs(untouched)
        p, q = predict(d, b, f, confirmed[:, None])
        secondary = mechanism_summary(untouched, confirmed, p[:, :, 0], q)

    mean = batch_means(np.abs(predictions[:, :, 1:] - values[None, :, 1:]), batches).mean(axis=0)
    mean = mean.reshape(3, len(CASES), WORLDS)
    controls = {}
    for i, name in enumerate(CASES):
        gains = mean[0, i] - mean[1:, i]
        controls[name] = {"average_mae": mean[:, i].mean(axis=1).tolist(), "average_gain": gains.mean(axis=1).tolist(),
                          "gain_quantiles_05_50_95": np.quantile(gains, [0.05, 0.50, 0.95], axis=1).T.tolist(),
                          "worlds_with_positive_gain": (gains > 1e-12).sum(axis=1).tolist()}
    summary = {"source_sha256": SOURCE_SHA, "preregistration_sha256": sha256(args.preregistration.read_bytes()).hexdigest(),
               "arms": ["chemistry", "own_phase", "hidden_phase"], "fraction_forecasts": ["training_mean", "neighbors"],
               "excluded": excluded, "measured": actual, "without_e114_counted_lots": secondary,
               "removed_by_e114_sensitivity": sorted({row["site"] for row in rows} & prior_ids),
               "synthetic_seed": SEED, "synthetic_worlds_per_case": WORLDS, "synthetic": controls}
    args.summary.write_text(json.dumps(summary, allow_nan=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    np.savez_compressed(args.synthetic, y=worlds, phase=phase, batches=batches, cases=CASES,
                        site_id=[row["site"] for row in rows], property_predictions=predictions[:, :, 1:])


def main():
    parser = ArgumentParser(description=__doc__)
    for field in ("data", "prior_starts", "preregistration", "summary", "synthetic"):
        parser.add_argument(field, type=Path)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
