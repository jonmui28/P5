"""Check the archived outputs and held-batch visibility for Experiment 119."""

from argparse import ArgumentParser
import json
from pathlib import Path

import numpy as np

from analyze_mechanism import CASES, inputs, load_cohort, predict


def main():
    parser = ArgumentParser(description=__doc__)
    for key in ("source", "summary", "tapes"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    report = json.loads(args.summary.read_text(encoding="utf-8"))
    rows, excluded = load_cohort(args.source)
    distance, batch, phase = inputs(rows)
    published = report["measured"]
    actual = np.array([row["log_conductivity"] for row in rows])
    predictions = np.array([row["property_predictions"] for row in published["lot_rows"]]).T
    assert [row["site"] for row in published["lot_rows"]] == [row["site"] for row in rows]
    assert report["excluded"] == excluded
    groups = [np.flatnonzero(batch == b) for b in sorted(set(batch))]
    measured_mae = np.mean([np.abs(predictions[:, group] - actual[group]).mean(axis=1) for group in groups], axis=0)
    np.testing.assert_allclose(measured_mae, published["property_mae_batch_weighted"], rtol=0, atol=1e-12)

    with np.load(args.tapes, allow_pickle=False) as data:
        truth = data["y"]
        pred = data["property_predictions"].reshape(3, len(rows), len(CASES), report["synthetic_worlds_per_case"])
        np.testing.assert_array_equal(data["phase"], phase)
        np.testing.assert_array_equal(data["batches"], batch)
        np.testing.assert_array_equal(data["site_id"], [row["site"] for row in rows])
    error = np.abs(np.transpose(pred, (0, 2, 3, 1)) - truth[None, :, :, :])
    means = np.mean([error[..., group].mean(axis=-1) for group in groups], axis=0)
    for i, case in enumerate(CASES):
        gains = means[0, i] - means[1:, i]
        np.testing.assert_allclose(gains.mean(axis=1), report["synthetic"][case]["average_gain"], rtol=0, atol=1e-12)
        np.testing.assert_array_equal((gains > 1e-12).sum(axis=1), report["synthetic"][case]["worlds_with_positive_gain"])

    target = actual[:, None]
    baseline, phase_baseline = predict(distance, batch, phase, target)
    np.testing.assert_allclose(baseline[:, :, 0], predictions, rtol=0, atol=1e-12)
    for group in groups:
        held_y = target.copy()
        held_y[group] += 7.0
        p, _ = predict(distance, batch, phase, held_y)
        np.testing.assert_allclose(baseline[:, group, :], p[:, group, :], rtol=0, atol=1e-12)

        held_phase = phase.copy()
        held_phase[group] = 1 - held_phase[group]
        p, q = predict(distance, batch, held_phase, target)
        np.testing.assert_allclose(baseline[[0, 2]][:, group, :], p[[0, 2]][:, group, :], rtol=0, atol=1e-12)
        np.testing.assert_allclose(phase_baseline[:, group], q[:, group], rtol=0, atol=1e-12)
    print(f"Verified {len(rows)} measured rows in {len(groups)} batches, {truth.size} synthetic targets, and every held-batch visibility test.")


if __name__ == "__main__":
    main()
