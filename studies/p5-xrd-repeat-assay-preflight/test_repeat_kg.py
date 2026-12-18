"""Numerical checks on mathematical arrays. No experiment or campaign records are used."""

from itertools import combinations
from math import exp, pi, sqrt
import unittest

import numpy as np
from scipy.integrate import quad

from repeat_kg import (
    Posterior, action_variances, choose_action, fit_posterior, knowledge_gradient, matern52, normal_envelope_gain,
    recommend,
)


def successive_updates(kernel, prior, sites, y, variances):
    """Independent sequential scalar conditioning, with each paid repeat processed explicitly."""
    mean, covariance = np.asarray(prior).copy(), kernel.copy()
    for site, response, noise in zip(sites, y, variances, strict=True):
        cross = covariance[:, site].copy()
        predictive_variance = covariance[site, site] + noise
        mean += cross * (response - mean[site]) / predictive_variance
        covariance -= np.outer(cross, cross) / predictive_variance
    return mean, covariance


def normal_integral(function, breakpoints):
    return quad(lambda x: function(x) * exp(-x * x / 2) / sqrt(2 * pi),
                -12., 12., points=sorted(set(x for x in breakpoints if -12 < x < 12)),
                epsabs=2e-12, epsrel=2e-12)[0]


def cross_points(a, b):
    return [(a[i] - a[j]) / (b[j] - b[i]) for i, j in combinations(range(len(a)), 2) if b[i] != b[j]]


class RepeatFixture(unittest.TestCase):
    def test_heteroscedastic_gp_matches_independent_rank_one_updates(self):
        x = np.array([[0., 0.], [.15, .2], [.65, .4], [.85, .05]])
        kernel = matern52(x, .5, 1.2)
        mean = np.array([.3, -.1, .2, .4])
        sites = [2, 0, 2, 1, 0]
        goals = [.8, .1, -.4, -.7, .3]
        noise = [.09, .16, .20, .32, .04]
        expected = successive_updates(kernel, mean, sites, goals, noise)
        actual = fit_posterior(kernel, sites, goals, noise, prior_mean=mean)
        np.testing.assert_allclose(actual.mean, expected[0], atol=1e-14, rtol=0)
        np.testing.assert_allclose(actual.covariance, expected[1], atol=1e-14, rtol=0)
        self.assertGreaterEqual(np.linalg.eigvalsh(actual.covariance).min(), -1e-12)
        order = [4, 0, 3, 1, 2]
        reordered = fit_posterior(kernel, np.array(sites)[order], np.array(goals)[order],
                                  np.array(noise)[order], prior_mean=mean)
        np.testing.assert_array_equal(actual.mean, reordered.mean)
        np.testing.assert_array_equal(actual.covariance, reordered.covariance)

    def test_exact_repeats_and_singular_known_specimens(self):
        kernel = np.array([[1., 1., .3], [1., 1., .3], [.3, .3, .8]])
        fixed = fit_posterior(kernel, [0, 1, 0, 0], [.6, .6, 20., .6], [0., 0., 1., 0.])
        np.testing.assert_array_equal(fixed.mean[:2], [.6, .6])
        np.testing.assert_array_equal(fixed.covariance[:2], np.zeros((2, 3)))
        np.testing.assert_allclose(fixed.mean[2], .18, atol=1e-14, rtol=0)
        self.assertEqual(knowledge_gradient(fixed, 0., actions=[0])[0], 0.)
        with self.assertRaises(ValueError):
            fit_posterior(kernel, [0, 0], [.6, .61], [0., 0.])
        with self.assertRaises(ValueError):
            fit_posterior(kernel, [0, 1], [.6, .61], [0., 0.])

    def test_upper_envelope_matches_independent_integration(self):
        intercept = np.array([.42, .49, .2, -.8, -.03, .55, -.9, -.1])
        slope = np.array([.27, .27, -.92, .8, .66, -.1, 1.28, -.0001])
        actual = normal_envelope_gain(intercept, slope)
        expected = normal_integral(lambda z: np.max(intercept + slope * z) - intercept.max(),
                                   cross_points(intercept, slope))
        self.assertAlmostEqual(actual, expected, places=13)
        permutation = np.array([6, 0, 3, 1, 5, 4, 2, 7])
        self.assertAlmostEqual(actual, normal_envelope_gain(intercept[permutation], slope[permutation]), places=14)
        self.assertAlmostEqual(actual, normal_envelope_gain(intercept + 1000, slope - 70.0), places=12)
        self.assertEqual(normal_envelope_gain([.1, .2], [.4, .4]), 0.)

    def test_repeat_and_explore_match_future_conditioning_with_paid_only_recommendations(self):
        kernel = matern52([[0.], [.3], [.65], [1.]], .47, .75)
        prior = np.array([0., .3, -.4, .28])
        paid, old_y, observed_variance = [0, 2], [.2, -.1], [.12, .29]
        posterior = fit_posterior(kernel, paid, old_y, observed_variance, prior_mean=prior)
        noise = np.array([.07, .32, .09, .20])
        actions = [0, 1]
        direct = knowledge_gradient(posterior, noise, actions=actions, recommendations=paid,
                                    expand_recommendations=True)
        expected = []
        base = posterior.mean[paid].max()
        for action in actions:
            eligible = sorted(set(paid) | {action})
            aim = posterior.mean[action]
            sd = sqrt(posterior.covariance[action, action] + noise[action])

            def after(z):
                updated, _ = successive_updates(kernel, prior, [*paid, action], [*old_y, aim + sd * z],
                                                 [*observed_variance, noise[action]])
                return updated[eligible]

            intercept = after(0.)
            slope = after(1.) - intercept
            expected.append(normal_integral(lambda z: after(z).max() - base, cross_points(intercept, slope)))
        np.testing.assert_allclose(direct, expected, atol=3e-13, rtol=0)

    def test_new_assay_adds_its_candidate_to_terminal_recommendations(self):
        posterior = Posterior(np.array([.25, 1.]), np.zeros((2, 2)))
        fixed = knowledge_gradient(posterior, 1.0, recommendations=[0])
        growing = knowledge_gradient(posterior, 1.0, recommendations=[0], expand_recommendations=True)
        np.testing.assert_array_equal(fixed, [0., 0.])
        np.testing.assert_array_equal(growing, [0., .75])

    def test_paid_structure_can_switch_repeat_vs_novel_choice_without_changing_action_support(self):
        kernel = np.diag([1., .4, .25])
        prior = np.array([0., -.25, -.45])
        paid = [0, 1]
        posterior = fit_posterior(kernel, paid, [0., -.25], [1., .2], prior_mean=prior)
        public = [100., .2, .10]
        property_only = action_variances(public, paid)
        structure = action_variances(public, paid, {0: .005})
        self.assertEqual(structure[2], property_only[2])
        actions = [0, 1, 2]
        comparison = [knowledge_gradient(posterior, n, actions=actions, recommendations=paid,
                                         expand_recommendations=True) for n in (property_only, structure)]
        self.assertEqual(choose_action(actions, comparison[0]), 2)
        self.assertEqual(choose_action(actions, comparison[1]), 0)
        self.assertEqual(comparison[0][2], comparison[1][2])
        with self.assertRaisesRegex(ValueError, "already paid"):
            action_variances(public, paid, {2: .02})

    def test_recommendation_is_latent_posterior_mean_not_largest_noisy_assay(self):
        posterior = fit_posterior(np.eye(3), [0, 1], [.35, 5.], [.05, 100.], prior_mean=[.30, .10, .50])
        self.assertEqual(recommend(posterior, candidates=[1, 0]), 0)
        self.assertEqual(recommend(posterior), 2)
        self.assertLess(posterior.mean[1], .16)

    def test_static_kg_batches_and_order_preserve_scores_and_ties(self):
        posterior = fit_posterior(np.eye(5), [], [], [])
        canonical = knowledge_gradient(posterior, .11, batch_size=1)
        np.testing.assert_array_equal(canonical, np.full(5, canonical[0]))
        np.testing.assert_array_equal(canonical, knowledge_gradient(posterior, .11, batch_size=3))
        actions = [4, 1, 2, 3, 0]
        permuted = knowledge_gradient(posterior, .11, actions=actions, batch_size=2)
        np.testing.assert_array_equal(canonical[actions], permuted)
        self.assertEqual(choose_action(actions, permuted), 0)
        self.assertEqual(recommend(posterior, candidates=actions), 0)


if __name__ == "__main__":
    unittest.main()
