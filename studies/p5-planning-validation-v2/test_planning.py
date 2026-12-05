"""Fabricated algebra fixtures, never scientific field seeds or efficacy tests."""
import unittest
from types import SimpleNamespace

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from threadpoolctl import threadpool_limits

import joint_gp as gp
import rollout


def toy_prior(n=30):
    rng = np.random.default_rng(9026120517)
    features = rng.normal(size=(2*n, 2*n))
    covariance = features@features.T/(2*n)+.2*np.eye(2*n)
    return SimpleNamespace(y_mean=np.r_[np.ones(n//2), np.zeros(n-n//2)],
        ky=covariance[:n, :n], ks=covariance[n:, n:], kys=covariance[:n, n:])


def independent_tail(model, context, world, first, horizon):
    observed = context.observed_outputs.tolist(); values = context.observed_values.tolist()
    visited = context.observed_candidates.tolist(); best = context.incumbent; path = []
    n = model.n
    for step in range(horizon):
        factor = cho_factor(model.covariance[np.ix_(observed, observed)], lower=True)
        cross = model.covariance[:, observed]
        mean = model.mean+cross@cho_solve(factor, np.array(values)-model.mean[observed])
        covariance = model.covariance-cross@cho_solve(factor, cross.T)
        assert np.diag(covariance).min() > -1e-10
        score = gp.expected_improvement(mean[:n], np.maximum(np.diag(covariance)[:n], 0.), best)
        score[visited] = -np.inf
        candidate = first if step == 0 else int(np.argmax(score))
        path.append(candidate); visited.append(candidate)
        if step == horizon-1:
            return path, best+score[candidate]
        outputs = [candidate, n+candidate] if model.paired else [candidate]
        observed.extend(outputs); values.extend(world[outputs].tolist()); best = max(best, world[candidate])
    return path, best


class PlanningTests(unittest.TestCase):
    def test_loss_certification_uses_pairs_and_fixed_tolerance(self):
        from validation_worker import loss_interval
        zero = loss_interval(np.zeros(8192), 8)
        self.assertEqual(zero['independent_pairs'], 8192)
        self.assertEqual(zero['fantasies'], 16384)
        self.assertEqual(zero['student_t_df'], 8191)
        self.assertEqual(zero['upper'], 0.)
        self.assertTrue(zero['passed'])
        self.assertFalse(loss_interval(np.full(131072, .011), 8)['passed'])
        self.assertGreater(zero['student_t_critical'], loss_interval(np.zeros(8192), 6)['student_t_critical'])

    def test_local_target_projection_key_normalization(self):
        from validation_worker import projection_seconds
        local = {'by_fidelity': {'256': {'projected_science_seconds': {'32': 1500., '64': 2880.}}}}
        target = {'by_fidelity': {256: {'projected_science_seconds': {32: 1000., 64: 1880.}}}}
        self.assertEqual(projection_seconds(local, 256, 32), 1500.)
        self.assertEqual(projection_seconds(target, 256, 64), 1880.)
        self.assertTrue(projection_seconds(local, 256, 32) <= 2000 and projection_seconds(target, 256, 32) <= 2000)
        self.assertFalse(projection_seconds(local, 256, 64) <= 2000 and projection_seconds(target, 256, 64) <= 2000)

    def test_streamed_pairs_worker_count_and_prefix_semantics(self):
        model = rollout.GaussianModel(toy_prior(), True)
        context = model.condition([0, 15], [1., 2.], [.3, -.4])
        with rollout.StreamEvaluator(context, 1) as one:
            serial = one.evaluate(256, 9026120521, [2, 10], 5, comparisons=[(1, 0)])
            prefix = one.evaluate(64, 9026120521, [2, 10], 5, comparisons=[(1, 0)])
        with rollout.StreamEvaluator(context, 8) as eight:
            parallel = eight.evaluate(256, 9026120521, [2, 10], 5, comparisons=[(1, 0)])
        for key in ['mean', 'm2']:
            np.testing.assert_array_equal(serial['moments'][key], parallel['moments'][key])
        np.testing.assert_array_equal(serial['pair_losses'], parallel['pair_losses'])
        np.testing.assert_array_equal(prefix['pair_losses'], serial['pair_losses'][:, :32])
        self.assertEqual(prefix['moments']['count'], 32)
        self.assertEqual(serial['moments']['count'], 128)
        losses = serial['pair_losses'][0]
        self.assertAlmostEqual(float(np.mean(losses)),
            float(serial['moments']['mean'][1]-serial['moments']['mean'][0]), places=14)
        direct = []
        for index in range(4):
            world = rollout.sample_worlds(context, 64, rollout.block_seed(9026120521, index))
            result = rollout.evaluate_actions(context, world, [2, 10], 5)['terminal_utility']
            direct.append((result[:, :32]+result[:, 32:])/2)
        expected = rollout.summary(np.concatenate(direct, axis=1))
        np.testing.assert_allclose(expected['mean'], serial['moments']['mean'], atol=1e-14)
        np.testing.assert_allclose(expected['m2'], serial['moments']['m2'], atol=1e-13)
        with rollout.StreamEvaluator(context, 1) as one:
            continuation = one.evaluate(256, 9026120521, [2, 10], 5, comparisons=[(1, 0)], start_pair=32)
        np.testing.assert_array_equal(serial['pair_losses'],
            np.concatenate([prefix['pair_losses'], continuation['pair_losses']], axis=1))

    def test_forced_one_remaining_candidate_has_own_exact_ei(self):
        model = rollout.GaussianModel(toy_prior(), True)
        context = model.condition([0, 15], [1., 2.], [.3, -.4])
        worlds = rollout.sample_worlds(context, 8, 9026120524)
        actions = [2, 10]
        result = rollout.evaluate_actions(context, worlds, actions, 1)
        ei = gp.expected_improvement(context.mean[:30], np.diag(context.covariance)[:30], context.incumbent)
        for index, action in enumerate(actions):
            np.testing.assert_allclose(result['terminal_utility'][index], context.incumbent+ei[action], atol=1e-14)
            np.testing.assert_array_equal(result['paths'][index, :, 0], np.full(8, action))
        self.assertNotEqual(ei[2], ei[10])

    def test_full_tail_independent_gaussian_replay_and_immutability(self):
        for paired in [False, True]:
            model = rollout.GaussianModel(toy_prior(), paired)
            context = model.condition([0, 15], [1., 2.], [.3, -.4] if paired else None)
            worlds = rollout.sample_worlds(context, 8, 9026120518)
            copies = {key: value.copy() for key, value in vars(context).items() if isinstance(value, np.ndarray)}
            world_copy = worlds.copy()
            result = rollout.complete_ei(context, worlds, 3, 7)
            for index, world in enumerate(worlds):
                path, best = independent_tail(model, context, world, 3, 7)
                np.testing.assert_array_equal(path, result['paths'][index])
                self.assertAlmostEqual(best, result['terminal_utility'][index], places=12)
            np.testing.assert_array_equal(worlds, world_copy)
            for key, value in copies.items():
                np.testing.assert_array_equal(value, getattr(context, key))

    def test_chunking_preserves_antithetic_order_and_paths(self):
        model = rollout.GaussianModel(toy_prior(), True)
        context = model.condition([0, 15], [1., 2.], [.3, -.4])
        worlds = rollout.sample_worlds(context, 10, 9026120519)
        np.testing.assert_allclose((worlds[:5]+worlds[5:])/2, np.broadcast_to(context.mean, (5, 60)), atol=1e-13)
        whole = rollout.evaluate_actions(context, worlds, [2, 10], 5)
        chunked = rollout.evaluate_actions_chunked(context, worlds, [2, 10], 5, 3)
        for key in ['paths', 'terminal_utility', 'mean_terminal_utility']:
            np.testing.assert_array_equal(whole[key], chunked[key])

    def test_shortlist_b_competitive_includes_ei_and_b_variance(self):
        n = 40; model = rollout.GaussianModel(toy_prior(n), True)
        context = model.condition([0, 20], [0., 4.], [0., 0.])
        region = np.r_[np.zeros(n//2, int), np.ones(n//2, int)]
        selected = rollout.shortlist(context, region)
        self.assertEqual(len(selected), 24)
        self.assertEqual(len(set(selected)), 24)
        self.assertGreaterEqual(np.sum(region[selected] == 1), 4)
        ei = gp.expected_improvement(context.mean[:n], np.diag(context.covariance)[:n], context.incumbent)
        ei[context.observed_candidates] = -np.inf
        self.assertIn(int(np.argmax(ei)), selected)

    def test_scientific_generation_guard(self):
        import generator
        with self.assertRaises(ValueError):
            generator.generate_library({}, generator.SCIENCE_LIBRARY_BASE, purpose='fabricated_fixture', master_seed=generator.SCIENCE_MASTER_SEED)

    def test_unselected_fields_cannot_change_production_planning(self):
        prior = toy_prior(40); model = rollout.GaussianModel(prior, True)
        rng = np.random.default_rng(9026120520)
        y = rng.normal(size=40); s = rng.normal(size=40); acquired = [0, 20]
        region = np.r_[np.zeros(20, int), np.ones(20, int)]
        def decision():
            context = model.condition(acquired, y[acquired], s[acquired])
            candidates = rollout.shortlist(context, region)
            seed = rollout.fantasy_seed(902612050300, 'near', 2, 'production')
            worlds = rollout.sample_worlds(context, 8, seed)
            result = rollout.evaluate_actions(context, worlds, candidates, 4)
            return candidates, worlds, result['paths'], result['terminal_utility']
        before = decision(); hidden = np.setdiff1d(np.arange(40), acquired)
        y[hidden] += 1000.; s[hidden] -= 1000.
        after = decision()
        for a, b in zip(before, after):
            np.testing.assert_array_equal(a, b)


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        unittest.main()
