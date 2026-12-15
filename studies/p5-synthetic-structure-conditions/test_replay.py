"""Fabricated checks for the E117 conditional-phase estimator and paired worker."""

from itertools import product
import hashlib
from types import SimpleNamespace
import unittest

import numpy as np

import model
import replay


def fixture():
    x = np.array([(1 + 3*a, 3*b, 99 - 3*a - 3*b) for a, b in product(range(8), repeat=2)]) / 100
    labels = (np.arange(len(x)) % 2).astype(np.int8)
    objective = np.sin(13*x[:, 1]) + 0.4*np.cos(41*x[:, 0]) + 0.6*labels
    initial = [0, 1, 11, 12, 18, 19, 34, 35, 42, 43, 57, 58]
    return x, labels, objective, initial


class PolicyChecks(unittest.TestCase):
    def test_phase_disabled_is_exact_recipe_and_prediction_needs_compact_labels(self):
        x, labels, y, paid = fixture()
        geo = model.prepare_geometry(x)
        baseline = model.acquisition(geo, paid, y[paid], None, "recipe")
        disabled = model.acquisition(geo, paid, y[paid], labels[paid], "structure", force_zero=True)
        np.testing.assert_array_equal(disabled[0], baseline[0])
        np.testing.assert_array_equal(disabled[1], baseline[1])
        with self.assertRaisesRegex(ValueError, "compact paid"):
            model.acquisition(geo, paid, y[paid], labels, "structure")
        with self.assertRaisesRegex(ValueError, "compact tape"):
            model.acquisition(geo, paid, y[paid], None, "structure")
        _, structural = model.acquisition(geo, paid, y[paid], labels[paid], "structure")
        _, inverted = model.acquisition(geo, paid, y[paid], 1-labels[paid], "structure")
        self.assertGreater(np.max(np.abs(structural - baseline[1])), 1e-4)
        np.testing.assert_allclose(inverted, structural, atol=1e-12, rtol=1e-12)

    def test_local_conditional_gp_matches_one_explicit_joint_calculation(self):
        x, labels, values, initial = fixture()
        geo = model.prepare_geometry(x)
        paid = np.array(initial)
        test = np.array([4, 20, 39])
        y = (values[paid] - values[paid].mean()) / values[paid].std()
        train = geo.kernels[2][np.ix_(paid, paid)] + (model.NUGGET + model.JITTER) * np.eye(len(paid))
        cross = geo.kernels[2][np.ix_(test, paid)]
        classes = model.PHASE_FEATURE[labels[paid]]
        train_phase = geo.kernels[1][np.ix_(paid, paid)] * np.outer(classes, classes)
        cross_phase = geo.kernels[1][np.ix_(test, paid)] * classes[None, :]
        cap = 0.5
        f = train + cap*train_phase
        mean, ei, ll = model._component(train, cross, y, train_phase, cross_phase, cap)
        solved = np.linalg.solve(f, y)
        for c, feature in enumerate(model.PHASE_FEATURE):
            covariance = cross + cap * feature * cross_phase
            expected = covariance @ solved
            variance = 1 + model.NUGGET + cap * feature**2
            variance -= np.sum(covariance * np.linalg.solve(f, covariance.T).T, axis=1)
            np.testing.assert_allclose(mean[:, c], expected, atol=1e-12)
            np.testing.assert_allclose(ei[:, c], model._ei(expected, variance, y.max()), atol=1e-12)
        self.assertAlmostEqual(ll, -0.5*(np.linalg.slogdet(f)[1] + y@solved), places=11)

    def test_diagnostic_one_class_and_withheld_own_scan_invariance(self):
        x, labels, y, initial = fixture()
        geo = model.prepare_geometry(x)
        values, observed = y[initial], labels[initial]
        before = model.diagnostic(geo, initial, values, observed)
        changed = observed.copy()
        changed[:2] = 1-changed[:2]
        after = model.diagnostic(geo, initial, values, changed)
        self.assertEqual(len(before["folds"]), 6)
        self.assertEqual(before["folds"][0]["hidden_structure_contrast_abs_error"],
                         after["folds"][0]["hidden_structure_contrast_abs_error"])
        self.assertNotEqual(before["folds"][0]["own_readout_contrast_abs_error"],
                            after["folds"][0]["own_readout_contrast_abs_error"])
        one = model.diagnostic(geo, initial, values, np.zeros(12, dtype=int))
        self.assertFalse(one["diagnostic_positive"])
        self.assertFalse(one["diagnostic_eligible"])
        self.assertEqual(one["initial_observed_class_count"], 1)
        self.assertTrue(np.isfinite(one["hidden_structure_contrast_mae_gain"]))

    def test_one_fabricated_family_covariates_tapes_and_regret_are_exact(self):
        x, labels, y, initial = fixture()
        geo = model.prepare_geometry(x)
        null = np.roll(labels, 3)
        definition = {"family_index": 0, "seed": 508, "start_sites": initial, "split": "development"}

        def world(seed, factors):
            return {"x": x, "y": y, "signal": labels if factors[1] else 1-labels,
                    "null_signal": null, "world_manifest": {"objective_sd": float(y.std())}}

        result = replay.evaluate_family(SimpleNamespace(world=world), geo, definition)
        self.assertEqual(len(result["cells"]), 4)
        self.assertEqual(len({r["objective_sha256"] for r in result["cells"].values()}), 1)
        for key, factors in replay.CELLS:
            output = result["cells"][key]
            for name, kind in replay.ARMS:
                row = output["arms"][name]
                sites = row["sites"]
                self.assertEqual(len(set(sites)), 40)
                self.assertEqual(sites[:12], initial)
                self.assertEqual(len(row["selected_ei"]), 28)
                np.testing.assert_allclose(row["confirmed_regret"], y.max()-np.maximum.accumulate(y[sites]))
                digest = hashlib.sha256()
                if kind != "none":
                    codes = null if kind == "independent" else (labels if factors[1] else 1-labels)
                    for step in range(12, 40):
                        paid = np.array(sites[:step])
                        donor = replay.paid_local_map(geo, paid) if kind == "mapped" else np.arange(step)
                        digest.update(replay._one_tape_record(step, kind, paid[donor], codes[paid[donor]]))
                        if kind == "mapped":
                            self.assertTrue(np.all(donor != np.arange(step)))
                            quality = row["map_quality"]["prefixes"][step - 12]
                            self.assertEqual(quality["phase_changed"], np.count_nonzero(codes[paid] != codes[paid[donor]]))
                self.assertEqual(digest.hexdigest(), row["tape_sha256"])

        def unequal(seed, factors):
            out = world(seed, factors)
            out["y"] = out["y"] + factors[1]
            return out

        with self.assertRaisesRegex(ValueError, "exact same target landscape"):
            replay.evaluate_family(SimpleNamespace(world=unequal), geo, definition)


if __name__ == "__main__":
    unittest.main()
