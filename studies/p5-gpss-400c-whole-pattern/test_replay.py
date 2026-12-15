"""Paid-boundary, kernel and one-start replay smoke checks on fabricated data."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

import model
import replay


def fixture():
    rng = np.random.default_rng(7012)
    x = rng.dirichlet([0.68, 1.4, 1.0, 0.77, 0.94], size=64)
    theta = np.linspace(12.0, 75.0, 621)
    y = 0.8 * np.sin(9.4 * x[:, 0]) - 0.9 * x[:, 1]**2 + 0.6 * x[:, 3]
    peaks = (
        np.exp(-0.5 * ((theta - 21.6) / 0.19)**2),
        np.exp(-0.5 * ((theta - 32.3) / 0.24)**2),
        np.exp(-0.5 * ((theta - 43.6) / 0.22)**2),
    )
    mix = x[:, :3] + 0.08
    scans = 125 * mix @ np.asarray(peaks) + 10 + 0.08 * theta
    scans += rng.normal(0, 0.6, scans.shape)
    return x, theta, y, scans


class WorkerChecks(unittest.TestCase):
    def test_paid_shape_and_zero_kernel_identity(self):
        x, theta, y, scans = fixture()
        geo = model.prepare_geometry(x, theta)
        observed = np.array([8, 3, 17, 32, 0, 61, 54, 9, 12, 11, 1, 6])
        baseline = model.acquisition(geo, observed, y[observed], None, "recipe")
        for source in (None, np.zeros_like(scans[observed])):
            comp = model.acquisition(geo, observed, y[observed], source, "whole_pattern")
            np.testing.assert_array_equal(comp[0], baseline[0])
            np.testing.assert_array_equal(comp[1], baseline[1])
        with patch.object(model, "XRD_CAPACITY", 0.0):
            comp = model.acquisition(geo, observed, y[observed], scans[observed], "whole_pattern")
        np.testing.assert_array_equal(comp[1], baseline[1])
        with self.assertRaisesRegex(ValueError, "compact paid scans"):
            model.acquisition(geo, observed, y[observed], scans, "whole_pattern")
        _, actual = model.acquisition(geo, observed, y[observed], scans[observed], "whole_pattern")
        self.assertGreater(np.max(np.abs(actual - baseline[1])), 1e-5)

    def test_profile_invariance_and_consistent_positive_semidefinite_kernel(self):
        x, theta, _, scans = fixture()
        geo = model.prepare_geometry(x, theta)
        paid, test = np.arange(12), np.arange(12, len(x))
        profiles = model.fingerprints(geo, scans[paid], len(paid))
        alternate = model.fingerprints(geo, -4.9 + 2.7 * scans[paid], len(paid))
        np.testing.assert_allclose(alternate, profiles, atol=1e-12, rtol=1e-12)
        paid_cov = model._scan_kernel(profiles)
        self.assertGreater(np.max(np.abs(paid_cov)), 0.05)
        weights = model._transport_weights(geo, paid, test)
        self.assertTrue(np.all(weights >= 0.0))
        self.assertTrue(np.all(weights.sum(axis=1) <= 1.0 + 1e-13))
        transfer = np.vstack((np.eye(len(paid)), weights))
        exact = model.XRD_CAPACITY * transfer @ paid_cov @ transfer.T
        self.assertGreater(np.linalg.eigvalsh(exact).min(), -1e-12)
        add_train, add_cross, add_diag = model._xrd_terms(geo, paid, test, profiles)
        np.testing.assert_allclose(add_train, exact[:len(paid), :len(paid)])
        np.testing.assert_allclose(add_cross, exact[len(paid):, :len(paid)])
        np.testing.assert_allclose(add_diag, exact.diagonal()[len(paid):])

    def test_geometry_transfer_is_unordered_and_reuses_the_paid_start_only(self):
        x, theta, _, scans = fixture()
        geo = model.prepare_geometry(x, theta)
        start = np.array([5, 12, 11, 3, 17, 2, 8, 6, 7, 4, 1, 0])
        a = model.transfer_diagnostic(geo, start, scans[start])
        b = model.transfer_diagnostic(geo, start[::-1], scans[start[::-1]])
        self.assertEqual(a, b)
        test = sum([fold["test"] for fold in a["folds"]], [])
        self.assertEqual(sorted(test), sorted(start))
        self.assertTrue(all(len(fold["test"]) == 4 and len(fold["train"]) == 8 for fold in a["folds"]))
        with self.assertRaisesRegex(ValueError, "compact paid scans"):
            model.transfer_diagnostic(geo, start, scans)

    def test_shard_registration_and_every_paid_replay_tape(self):
        x, theta, y, scans = fixture()
        x = np.pad(x, ((0, 0), (0, 16)))
        scaled_temp = np.where(np.arange(len(x)) < 58, 2 / 3, 0.5)
        ids = np.arange(233, 233 + len(x))
        with TemporaryDirectory() as tmp:
            work = Path(tmp)
            public, sealed, registration, output = [work / name for name in
                                                       ("public.npz", "evaluator.npz", "registration.json", "result.json")]
            np.savez_compressed(public, x=np.c_[x, scaled_temp], ids=ids, theta=theta)
            np.savez_compressed(sealed, ids=ids, angle=theta, y=y, spectra=scans)
            replay.register(argparse.Namespace(input=public, evaluation=sealed, register=registration, fabricated=True))
            launch = argparse.Namespace(input=public, evaluation=sealed, register=registration,
                                        output=output, worker_index=0)
            replay.run(launch)
            reg = json.loads(registration.read_text())
            shard = json.loads(output.read_text())
            self.assertEqual(shard["registration_sha256"], replay.sha256(registration))
            self.assertEqual(reg["cohort_count"], 58)
            start, = shard["starts"]
            distance = model.comp_distance(x[:58])
            self.assertEqual(len(start["arms"]), 4)
            for arm, mode, seed in replay.ARMS:
                row = start["arms"][arm]
                sites = row["sites"]
                self.assertEqual(row["site_ids"], ids[sites].tolist())
                self.assertEqual(sites[:12], reg["starts"][0]["sites"])
                self.assertEqual(len(set(sites)), 40)
                self.assertEqual(len(row["selected_ei"]), 28)
                np.testing.assert_allclose(row["confirmed_regret"], y[:58].max() - np.maximum.accumulate(y[sites]))
                self.assertEqual(len(row["model_spectrum_tapes"]), 0 if mode == "recipe" else 28)
                for count, (tape, lot_tape) in enumerate(zip(row["model_spectrum_tapes"],
                                                          row["model_spectrum_lot_tapes"]), start=12):
                    paid = np.asarray(sites[:count])
                    expected = paid if seed is None else paid[replay.paid_map(distance, paid, seed)]
                    self.assertEqual(tape, expected.tolist())
                    self.assertEqual(lot_tape, ids[expected].tolist())
                    if seed is not None:
                        self.assertTrue(np.all(expected != paid))
            reg["starts"][0]["sites"].reverse()
            registration.write_text(json.dumps(reg))
            with self.assertRaisesRegex(ValueError, "registration differs"):
                replay.run(launch)


if __name__ == "__main__":
    unittest.main()
