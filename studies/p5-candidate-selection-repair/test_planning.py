"""Fabricated algebra fixtures, never scientific field seeds or efficacy tests."""
import unittest
import json
import tempfile
from pathlib import Path
from time import perf_counter
from unittest.mock import patch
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
        zero = loss_interval(np.zeros(8192), 10)
        self.assertEqual(zero['independent_pairs'], 8192)
        self.assertEqual(zero['fantasies'], 16384)
        self.assertEqual(zero['student_t_df'], 8191)
        self.assertEqual(zero['upper'], 0.)
        self.assertTrue(zero['passed'])
        self.assertFalse(loss_interval(np.full(131072, .011), 10)['passed'])
        self.assertGreater(zero['student_t_critical'], loss_interval(np.zeros(8192), 8)['student_t_critical'])

    def test_target_only_combined_cohort_admission(self):
        from validation_worker import projection_seconds, admit_cohort
        row = {'projected_science_seconds': {'32': 2100., '64': 3900.},
            'full_four_arm_measurement_complete': True, 'unrun_arms': []}
        target = {'by_fidelity': {'2048': row}}
        self.assertEqual(projection_seconds(target, 64), 3900.)
        self.assertEqual(admit_cohort(target, 400., 2200.)[0], 32)
        self.assertFalse(admit_cohort(target, 400., 2200.)[1][64]['io_admissible'])
        row['projected_science_seconds']['64'] = 4001.
        self.assertEqual(admit_cohort(target, 400., 2200.)[0], 32)
        row['full_four_arm_measurement_complete'] = False; row['unrun_arms'] = ['joint_near_rollout']
        self.assertIsNone(admit_cohort(target, 400., 2200.)[0])

    def test_repaired_membership_uses_paired_leader_SE_and_anchors(self):
        import controller
        candidates = np.arange(100, 120)
        common_world_values = np.arange(32, dtype=float)*1e6
        values = np.broadcast_to(common_world_values, (20, 32)).copy()
        chosen, scores = controller.refine_membership(candidates, values, 118, 119)
        self.assertEqual(scores['coarse_leader'], 100)
        np.testing.assert_array_equal(scores['paired_difference_SE'], np.zeros(20))
        np.testing.assert_array_equal(chosen, np.r_[np.arange(100, 114), 118, 119])
        again, _ = controller.refine_membership(candidates[::-1], values[::-1], 118, 119)
        np.testing.assert_array_equal(chosen, again)

    def test_diagnostic_two_sided_family_and_contrast_closure(self):
        from diagnostic_worker import interval
        a = np.linspace(-.1, .1, 128); b = np.linspace(.2, .4, 128); total = a+b
        self.assertTrue(np.allclose(a+b, total))
        row = interval(a)
        self.assertEqual(row['student_t_df'], 127)
        self.assertLess(row['approximate_simultaneous_interval'][0], row['mean'])
        self.assertGreater(row['approximate_simultaneous_interval'][1], row['mean'])
        from scipy.stats import t
        self.assertAlmostEqual(row['critical'], t.ppf(1-.05/18, 127))

    def test_repaired_plan_hidden_fields_and_witness_scope(self):
        import controller
        prior = toy_prior(30); model = rollout.GaussianModel(prior, True)
        rng = np.random.default_rng(9026120719)
        y = rng.normal(size=30); s = rng.normal(size=30); acquired = [0, 1, 2, 15, 16, 17]
        region = np.r_[np.zeros(15, int), np.ones(15, int)]
        def decision():
            context = model.condition(acquired, y[acquired], s[acquired])
            return controller.plan(context, region, 2048, 902612075031, 'near')
        before = decision(); hidden = np.setdiff1d(np.arange(30), acquired)
        y[hidden] += 100.; s[hidden] -= 100.
        after = decision()
        self.assertEqual(before[0], after[0]); self.assertEqual(before[1], after[1])
        for key in before[3]:
            np.testing.assert_array_equal(before[3][key], after[3][key])
        self.assertEqual(len(before[3]['fine_candidates']), 16)
        witness = before[2]['coarse-0']
        self.assertEqual(witness['witness_paths'].shape[1], 2)
        self.assertEqual(witness['all_antithetic_pair_mean_utilities'].shape, (24, 32))

    def test_profile_exact_byte_alias_roundtrip_and_stability(self):
        import resource_fixture as resource
        with tempfile.TemporaryDirectory() as name:
            root = Path(name); canonical = {}; aliases = []
            for batch in [0, 1]:
                directories = []
                for copy in range(8):
                    folder = root/f'batch{batch}-copy{copy}'; folder.mkdir()
                    (folder/'forecast.npz').write_bytes(b'exact same numerical bytes')
                    (folder/'elapsed.json').write_text(json.dumps({'copy': copy, 'batch': batch}))
                    directories.append(folder)
                resource.deduplicate_profile_files(root, directories, canonical, aliases)
            self.assertTrue((root/'batch0-copy0/forecast.npz').exists())
            self.assertFalse((root/'batch1-copy7/forecast.npz').exists())
            for batch in [0, 1]:
                for copy in range(8):
                    path = resource.resolve_profile_artifact(root, f'batch{batch}-copy{copy}/forecast.npz', aliases)
                    self.assertEqual(path.read_bytes(), b'exact same numerical bytes')
                    self.assertTrue((root/f'batch{batch}-copy{copy}/elapsed.json').is_file())
            (root/'batch0-copy0/forecast.npz').write_bytes(b'changed canonical bytes')
            with self.assertRaises(ValueError):
                resource.resolve_profile_artifact(root, 'batch1-copy7/forecast.npz', aliases)

    def test_nested_manifests_are_in_outer_inventory(self):
        import worker
        with tempfile.TemporaryDirectory() as name:
            root = Path(name); nested = root/'full_rehearsal/output'; nested.mkdir(parents=True)
            (nested/'artifact_manifest.json').write_text('{}')
            (nested/'execution_environment.json').write_text('{}')
            worker.seal_artifacts(root, {'implementation_sha256': {}, 'inputs_sha256': {}}, 'config', perf_counter(), 0)
            manifest = json.loads((root/'artifact_manifest.json').read_text())
            self.assertIn('full_rehearsal/output/artifact_manifest.json', manifest['artifacts'])
            self.assertIn('full_rehearsal/output/execution_environment.json', manifest['artifacts'])
            self.assertNotIn('artifact_manifest.json', manifest['artifacts'])

    def test_canonical_decision_reference_roundtrip_and_tamper(self):
        import worker
        from hashlib import sha256
        with tempfile.TemporaryDirectory() as name:
            root = Path(name); path = root/'prequery_decisions.jsonl'
            payload = {'step': 0, 'next_experiment_index': 7, 'candidate': 4,
                'state_before_sha256': 'state', 'vectors_sha256': 'vectors',
                'planning': {'moments': {'mean': [1.2345678901234567], 'count': 512},
                             'blocks': [{'seed': 2**64-1, 'paths_sha256': 'paths'}]}}
            line = json.dumps(payload, sort_keys=True, allow_nan=False)
            original = payload | {'decision_sha256': sha256(line.encode()).hexdigest()}
            path.write_text(line+'\n')
            history = {'events': [{'candidate': 4, 'observed_y': .25}], 'decisions': [original]}
            stored = worker.reference_history_decisions(history, path)
            self.assertNotIn('planning', stored['decisions'][0])
            self.assertEqual(worker.resolve_history_decisions(stored, root/'history.json'), [original])
            self.assertEqual(stored['events'], history['events'])
            path.write_text(line.replace('1.2345678901234567', '1.2345678901234568')+'\n')
            stored['decision_payload_storage']['sha256'] = worker.digest(path)  # coherentfileSHAalone isinsufficient
            with self.assertRaises(ValueError):
                worker.resolve_history_decisions(stored, root/'history.json')

    def test_target_profile_guard_precedes_any_field_draw(self):
        import resource_fixture
        with patch.dict('os.environ', {'SLURM_JOB_ID': ''}), patch('generator.generate_library') as draw:
            with self.assertRaises(ValueError):
                resource_fixture.profile_production('unused', remaining_numerical_seconds=2000., stage_started=perf_counter())
            draw.assert_not_called()

    def test_two_benefits_do_not_imply_negative_interaction(self):
        import worker
        records = [{'library_seed': seed, 'arm': arm, 'terminal_confirmed_simple_regret': value}
            for seed in [1, 2] for arm, value in {
                'composition_ei': 1., 'joint_near_ei': .4,
                'composition_rollout': .3, 'joint_near_rollout': .1}.items()]
        _, result = worker.summarize(records, [1, 2])
        self.assertEqual(result['approximate_simultaneous_quantiles'], [1/120, 119/120])
        self.assertTrue(result['both_registered_worthwhile_effects_supported'])
        self.assertFalse(result['policy_information_interaction_supported'])
        self.assertFalse(result['ei_specific_interaction_supported'])
        self.assertGreater(result['contrasts']['policy_information_interaction']['mean'], 0.)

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
