"""Fabricated checks for pilot-only features, archived routing and the outcome boundary."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from scipy.spatial.distance import cdist

import pilot_transfer as study


def check_residuals(x, y):
    d = cdist(x, x)
    scale = np.median(d[d > 0])
    covariance = np.exp(-0.5 * np.square(d / scale)) + 0.1 * np.eye(len(y))
    residual = []
    for omit in range(len(y)):
        keep = np.arange(len(y)) != omit
        gram = covariance[np.ix_(keep, keep)]
        ones = np.ones(keep.sum())
        weights = np.linalg.solve(gram, ones)
        intercept = y[keep] @ weights / (ones @ weights)
        estimate = intercept + covariance[omit, keep] @ np.linalg.solve(gram, y[keep] - intercept)
        residual.append(y[omit] - estimate)
    np.testing.assert_allclose(study.residuals(d, y), residual, atol=2e-13, rtol=0)


def check_features():
    rng = np.random.default_rng(3998)
    x = rng.normal(size=(26, 5))
    paid = list(range(12))
    marker = np.sin(x[:, 0])
    y = np.cos(x[paid, 1]) - 2 * x[paid, 2]
    proxy = rng.uniform(size=len(x))
    check_residuals(x[paid], y)
    pilots = [(paid, y)]
    features = study.paid_features(pilots, x, proxy, marker)[0]
    unseen = marker.copy()
    unseen[12:] += 10e6
    assert study.paid_features(pilots, x, proxy, unseen)[0] == features
    reversed_marker = marker.copy()
    reversed_marker[:12] = -reversed_marker[:12]
    for name, value in study.paid_features(pilots, x, proxy, reversed_marker)[0].items():
        np.testing.assert_allclose(value, features[name], atol=1e-14, rtol=0)
    no_marker = study.paid_features(pilots, x, proxy, np.full_like(marker, np.nan))[0]
    for mode in study.VERSIONS:
        assert len(no_marker[mode]) == len(study.FEATURES) == 6
        assert no_marker[mode][-2:] == [0.0, 0.0]
    try:
        study.features(paid, y, x, proxy, marker)
    except ValueError as error:
        assert "twelve counted pilot rows" in str(error)
    else:
        raise AssertionError("the selector accepted more than its paid pilot rows")
    training = [{mode: feature.tolist() for mode in study.VERSIONS} for feature in rng.uniform(size=(30, 6))]
    held = [{mode: feature.tolist() for mode in study.VERSIONS} for feature in rng.uniform(size=(10, 6))]
    scores = np.asarray([row[study.VERSIONS[0]][0] for row in training]) - 0.5
    models, choices = study.train_and_commit(training, held, scores)
    for mode in study.VERSIONS:
        assert models[mode] == models[study.VERSIONS[0]]
        assert choices[mode] == choices[study.VERSIONS[0]]
    assert 0 < sum(choices[study.VERSIONS[0]]["use_measured"]) < len(held)


def check_routing():
    prop = np.array([[50, 70], [70, 70], [40, 40]], dtype=float)
    measured = np.array([[90, 20], [40, 30], [50, 70]], dtype=float)
    paths = dict.fromkeys(study.ARMS, prop)
    paths["measured"] = measured
    decisions = {mode: {"use_measured": [False, False, False]} for mode in study.VERSIONS}
    decisions["measured_pilot"]["use_measured"] = [True, True, False]
    result = study.evaluate(paths, decisions, np.array([[0, 1, 2], [0, 1, 1], [1, 2, 2]]), 0.01)
    assert result["measured_pilot_gain_vs"]["property_pilot"]["final"]["mean"] == 30.0
    assert result["routing_diagnostics"]["property_pilot"]["practically_helpful_starts_routed_to_property"]["final"] == 2
    bounds = result["hindsight_gain_vs_matched_property"]
    assert bounds["same_choice_balanced_oracle"]["early"] < bounds["separate_endpoint_upper_bounds"]["early"]
    assert bounds["same_choice_balanced_oracle"]["final"] == bounds["separate_endpoint_upper_bounds"]["final"]
    try:
        study.check_partition([(list(range(12)), np.zeros(12))], [(list(reversed(range(12))), np.zeros(12))])
    except ValueError as problem:
        assert "overlapping" in str(problem)
    else:
        raise AssertionError("a reordered training membership must be rejected")


def check_commitment_boundary():
    class StopBeforeScoring(Exception):
        pass

    rows = [{"experiment": n, "registration": f"{n}.json", "registration_sha256": "stub"}
            for n in (159, 162, 164, 165)]
    commitment = {"models_and_labels": [{"fresh_experiment": 165, "decisions": {}}]}

    with TemporaryDirectory() as directory:
        manifest, seal = (Path(directory) / name for name in ("manifest.json", "sealed.json"))
        manifest.write_text(json.dumps({"schema_version": 1, "runs": rows}))

        def load_after_commit(*_):
            assert seal.is_file() and json.loads(seal.read_bytes())["models_and_labels"] == commitment["models_and_labels"]
            raise StopBeforeScoring()

        fabricated_reg = {"banks": {key: {"evaluation_sha256": "same AFLOW signal"}
                                    for key in ("aflow", "aflow_full_holdout")}}
        with (patch.object(study, "read_bytes", return_value=json.dumps(fabricated_reg).encode()),
              patch.object(study, "validate_registration"),
              patch.object(study, "commit_phase", return_value=(commitment, [0] * 24)),
              patch.object(study, "load_bank", side_effect=load_after_commit)):
            try:
                study.run(manifest, seal)
            except StopBeforeScoring:
                pass
            else:
                raise AssertionError("fresh outcome load was not reached")


def main():
    check_features()
    check_routing()
    check_commitment_boundary()
    print("Pilot fixture passed for the paid inputs, fixed model, overlap checks, hindsight, and commitment boundary.")


if __name__ == "__main__":
    main()
