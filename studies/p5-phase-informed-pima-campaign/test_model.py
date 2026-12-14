"""Fabricated model and boundary tests for E114; no archive records."""

import unittest

import numpy as np

import model


def references(count=2, bins=180):
    theta = np.linspace(14.0, 44.0, bins)
    centers = [(19.2, 32.5), (25.2, 37.3), (22.1, 41.2)]
    patterns = [np.exp(-0.5 * ((theta - a) / 0.15)**2) + 0.6 * np.exp(-0.5 * ((theta - b) / 0.20)**2)
                for a, b in centers[:count]]
    return theta, np.array(patterns)


def fixture(count=2):
    theta, templates = references(count)
    geometry = model.prepare_geometry(np.linspace(0.0, 1.0, 37)[:, None], None, templates, theta)
    ids = np.array([0, 4, 6, 9, 10, 11, 12, 13, 17, 25, 29, 36])
    process = geometry.x[ids, 0]
    f = 0.08 + 0.86 / (1.0 + np.exp(14 * (process - 0.42)))
    fraction = np.column_stack((f, 1 - f)) if count == 2 else np.column_stack((0.7 * f, 0.9 * (1 - f), 0.1 + 0.2 * f))
    scans = fraction @ templates
    rng = np.random.default_rng(519)
    scans += rng.normal(0, 0.12, size=scans.shape) - 0.1
    y = 0.65 * fraction[:, 0] + 0.1 * np.sin(process * 15.0)
    return geometry, ids, y, scans


class ModelChecks(unittest.TestCase):
    def test_boundary_and_exact_recipe_ablation(self):
        geo, ids, y, scans = fixture()
        self.assertLess(scans.min(), 0.0)
        baseline = model.acquisition(geo, ids, y, None, "recipe")
        for mode in ("pima", "simple"):
            for source, capacity in ((scans, 0.0), (None, None), (np.zeros_like(scans), None)):
                result = model.acquisition(geo, ids, y, source, mode, phase_capacity=capacity)
                np.testing.assert_array_equal(result[0], baseline[0])
                np.testing.assert_array_equal(result[1], baseline[1])
            with self.assertRaisesRegex(ValueError, "Only compact finite paid spectra"):
                model.choose(geo, ids, y, np.tile(scans[:1], (len(geo.x), 1)), mode)
        self.assertEqual(model.choose(geo, ids, y, scans, "recipe"), baseline[0][np.argmax(baseline[1])])
        self.assertNotIn(model.choose(geo, ids, y, scans, "pima"), ids)

    def test_joint_and_simple_differ_on_the_same_paid_scans(self):
        for n_phases in (2, 3):
            geo, ids, y, scans = fixture(n_phases)
            with self.subTest(phases=n_phases):
                evidence, agreement = model._scan_evidence(geo, scans, len(scans))
                audit_ids = np.setdiff1d(np.arange(len(geo.x)), ids)
                d_paid = model._distance(geo, ids, ids)
                d_query = model._distance(geo, audit_ids, ids)
                simple = model._phase_models(geo, evidence, d_paid, d_query, "simple")
                joint = model._phase_models(geo, evidence, d_paid, d_query, "pima")
                self.assertGreater(np.max(np.abs(simple[0] - joint[0])), 0.02)
                self.assertGreater(np.max(np.abs(simple[2] - joint[2])), 0.005)
                np.testing.assert_allclose(joint[2].sum(axis=1), 1.0)
                np.testing.assert_allclose(geo.phase.sum(axis=1), 1.0)
                self.assertTrue(np.all(agreement > 0.05))
                ei_simple = model.acquisition(geo, ids, y, scans, "simple")[1]
                ei_joint = model.acquisition(geo, ids, y, scans, "pima")[1]
                self.assertGreater(np.max(np.abs(ei_simple - ei_joint)), 1e-4)
                perm = np.random.default_rng(197).permutation(len(ids))
                permuted = model.acquisition(geo, ids[perm], y[perm], scans[perm], "pima")[1]
                np.testing.assert_array_equal(permuted, ei_joint)

    def test_signed_fitted_background_does_not_alter_phase_likelihood(self):
        geo, ids, _, scans = fixture()
        original, quality = model._scan_evidence(geo, scans, len(ids))
        nuisance = 4.5 - 1.17 * geo.baseline_axis
        alternate, quality2 = model._scan_evidence(geo, 5.5 * scans + nuisance, len(ids))
        np.testing.assert_allclose(alternate, original, atol=1e-12)
        np.testing.assert_allclose(quality2, quality, atol=1e-12)

    def test_diagnostic_needs_real_repeats_and_registered_chemistry(self):
        theta, templates = references()
        x = [[0.25, 0.1], [0.25, 0.1], [0.25, 0.8], [0.25, 0.8],
             [0.70, 0.2], [0.70, 0.2], [0.70, 0.9], [0.70, 0.9]]
        blocks = np.tile(["a", "b"], 4)
        ids = np.arange(len(x))
        f = np.array([0.20, 0.23, 0.70, 0.72, 0.26, 0.29, 0.83, 0.80])
        spectra = np.column_stack((f, 1.0 - f)) @ templates
        geometry = model.prepare_geometry(x, blocks, templates, theta, chemistry_columns=(0,))
        score, meta = model.diagnostic(geometry, ids, np.zeros(len(x)), spectra)
        self.assertGreater(score, 2.0)
        self.assertEqual(meta["same_recipe_pairs"], 4)
        self.assertEqual(meta["setting_change_pairs"], 4)
        no_blocks = model.prepare_geometry(x, None, templates, theta)
        self.assertEqual(model.diagnostic(no_blocks, ids, np.zeros(len(x)), spectra)[1]["reason"],
                         "independent_physical_blocks_unavailable")
        self.assertEqual(model.diagnostic(geometry, ids[:4], np.zeros(4), None)[1]["reason"],
                         "spectra_unavailable")

    def test_property_moment_kernel_ei_matches_direct_calculation(self):
        y = np.array([-1.0, 0.2, 1.2])
        train = np.array([[1.1, 0.2, 0.1], [0.2, 1.1, 0.3], [0.1, 0.3, 1.1]])
        cross = np.array([[0.8, 0.1, 0.03], [0.05, 0.25, 0.7]])
        mean = np.array([[-0.32, 0.4], [0.23, 0.0], [0.21, -0.3]])
        posterior = np.array([0.05 * np.eye(2), 0.10 * np.eye(2), 0.017 * np.eye(2)])
        grid = np.array([[-0.3, 0.36], [0.0, 0.0], [0.2, -0.24]])
        weights = np.array([[0.15, 0.40, 0.45], [0.55, 0.30, 0.15]])
        capacity = 0.8
        ei, ll = model._property_component(train, cross, y, capacity, (mean, posterior, grid, weights))
        matrix = train + capacity * (mean @ mean.T + np.diag(np.trace(posterior, axis1=1, axis2=2)))
        alpha = np.linalg.solve(matrix, y)
        ref_ei = []
        for row, w in zip(cross, weights):
            links = row[None, :] + capacity * grid @ mean.T
            replies = links @ alpha
            variance = 1 + model.PROPERTY_NUGGET + capacity * np.sum(grid**2, axis=1)
            variance -= np.sum(links * np.linalg.solve(matrix, links.T).T, axis=1)
            ref_ei.append(w @ model._expected_improvement(replies, variance, y.max()))
        np.testing.assert_allclose(ei, ref_ei, atol=1e-13)
        self.assertAlmostEqual(ll, -0.5 * (np.linalg.slogdet(matrix)[1] + y @ alpha))


if __name__ == "__main__":
    unittest.main()
