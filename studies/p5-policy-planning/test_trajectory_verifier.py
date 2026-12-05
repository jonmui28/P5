"""Independent fabricated Gaussian-world and full EI-tail witnesses."""
import unittest
import numpy as np
from scipy.linalg import cho_factor, cho_solve

import joint_gp
import rollout
import trajectory_verifier as audit


class PlanningAlgebraTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.priors, _ = joint_gp.build_priors(joint_gp.ternary_grid()[::30])
        cls.prior = cls.priors['near']; n = len(cls.prior.y_mean)//2
        cls.ids = [0, n, 5, n+5, n-1, 2*n-1]
        cls.y = np.sin(np.asarray(cls.ids)*.4)+cls.prior.y_mean[cls.ids]
        cls.s = np.cos(np.asarray(cls.ids)*.7)

    def test_matheron_worlds_known_mean_antithetic_pairs_and_no_parent_mutation(self):
        for paired in (False, True):
            model = rollout.GaussianModel(self.prior, paired)
            context = model.condition(self.ids, self.y, self.s if paired else None)
            before = [value.copy() for value in (context.mean, context.covariance, model.mean, model.covariance)]
            worlds = rollout.sample_worlds(context, 4, 902612051201)
            rng = np.random.Generator(np.random.PCG64(902612051201))
            normals = rng.normal(size=(2, len(model.mean))); normals = np.vstack([normals, -normals])
            unconditioned = model.mean+normals@model.factor.T
            outputs = np.r_[self.ids, len(self.prior.y_mean)+np.asarray(self.ids)] if paired else np.asarray(self.ids)
            values = np.r_[self.y, self.s] if paired else self.y
            covariance = model.covariance[np.ix_(outputs, outputs)]
            expected = unconditioned+(cho_solve(cho_factor(covariance, lower=True), (values-unconditioned[:, outputs]).T).T@model.covariance[:, outputs].T)
            expected[:, outputs] = values
            audit.close(worlds, expected, 'Independent conditional integration worlds')
            audit.close((worlds[:2]+worlds[2:])/2, np.broadcast_to(context.mean, (2, len(context.mean))), 'Antithetic ordering')
            for old, current in zip(before, (context.mean, context.covariance, model.mean, model.covariance)):
                np.testing.assert_array_equal(old, current)

    def test_every_full_horizon_tail_matches_independent_block_ei_and_terminal_value(self):
        for paired in (False, True):
            model = rollout.GaussianModel(self.prior, paired)
            context = model.condition(self.ids, self.y, self.s if paired else None)
            worlds = rollout.sample_worlds(context, 4, 902612051202); before = worlds.copy()
            candidate = next(i for i in range(len(self.prior.y_mean)) if i not in self.ids)
            for horizon in (1, 5, 14):
                result = rollout.complete_ei(context, worlds, candidate, horizon)
                self.assertEqual(result['paths'].shape, (4, horizon))
                for i, world in enumerate(worlds):
                    path, terminal = audit.replay_completion(self.prior, self.ids, self.y, self.s,
                                                            world, candidate, horizon, paired)
                    np.testing.assert_array_equal(result['paths'][i], path)
                    self.assertEqual(result['terminal_best_observed'][i], terminal)
            np.testing.assert_array_equal(worlds, before)

    def test_saved_table_all_branches_batched_independent_block_audit(self):
        for paired in (False, True):
            model = rollout.GaussianModel(self.prior, paired)
            context = model.condition(self.ids, self.y, self.s if paired else None)
            matrices = {'y_mean': self.prior.y_mean, 'ky': self.prior.ky, 'ks': self.prior.ks, 'kys': self.prior.kys}
            independent = audit.independent_context(matrices, self.ids, self.y, self.s if paired else None, paired)
            worlds = rollout.sample_worlds(context, 4, 902612051203)
            replayed = audit.algorithmic_worlds(independent, 4, 902612051203)
            np.testing.assert_array_equal(worlds, replayed)
            candidates = [i for i in range(len(self.prior.y_mean)) if i not in self.ids][:2]
            result = rollout.evaluate_actions(context, worlds, candidates, 5)
            certificate = audit.verify_saved_table(independent, worlds, result, 5, batch_size=3)
            self.assertEqual(certificate['hypothetical_EI_choices_checked'], 2*4*4)
            self.assertEqual(certificate['hypothetical_experiments_checked'], 2*4*5)
            bad = {key: values.copy() for key, values in result.items()}
            bad['terminal_best_observed'][0, 0] += .01
            with self.assertRaisesRegex(ValueError, 'Terminal fantasy return'):
                audit.verify_saved_table(independent, worlds, bad, 5)

    def test_validation_uncertainty_uses_independent_antithetic_pair_averages(self):
        values = np.array([[0.]*8, [1., -1., 2., -2., -1., 1., -2., 2.]])
        result = audit.paired_loss_upper(values)
        self.assertEqual(result['pairs'], 4)
        self.assertEqual(result['mean'], 0.)
        self.assertEqual(result['standard_error'], 0.)
        self.assertEqual(result['upper'], 0.)
        values[1] = [0., 1., 2., 3., 0., 1., 2., 3.]
        result = audit.paired_loss_upper(values)
        self.assertEqual(result['mean'], 1.5)
        self.assertAlmostEqual(result['standard_error'], np.sqrt(5./12.))


if __name__ == '__main__':
    unittest.main()
