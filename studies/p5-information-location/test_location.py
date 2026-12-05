"""Fabricated fields, independent block conditioning and deferred-information tests."""
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from threadpoolctl import threadpool_limits

import controller as ctl
import generator as gen
import joint_gp as gp
import worker


def toy_problem(n=12):
    base = np.random.Generator(np.random.PCG64(90265)).dirichlet([1.5, 1.5, 1.5], size=n)
    priors, factors = gp.build_priors(base)
    fields = gen.generate_library(factors, gen.FIXTURE_LIBRARY_BASE,
        purpose='fabricated_fixture', master_seed=gen.FIXTURE_MASTER_SEED)
    _, initial = worker.initial_sets(base, 1)
    return base, priors, factors, fields, initial[0]


def independent_block(prior, indices, y, s):
    ids = np.asarray(indices, int)
    yy = prior.ky[np.ix_(ids, ids)]; ys = prior.kys[np.ix_(ids, ids)]
    ss = prior.ks[np.ix_(ids, ids)]
    factor = cho_factor(np.block([[yy, ys], [ys.T, ss]]), lower=True)
    cross = np.column_stack([prior.ky[:, ids], prior.kys[:, ids]])
    mean = prior.y_mean+cross@cho_solve(factor, np.r_[y-prior.y_mean[ids], s])
    variance = np.diag(prior.ky)-np.sum(cross*cho_solve(factor, cross.T).T, axis=1)
    mean[ids] = y; variance[ids] = 0.
    return mean, np.maximum(variance, 0.)


class LocationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base, cls.priors, cls.factors, cls.fields, cls.initial = toy_problem()

    def test_seed_namespaces_are_separate_and_scientific_generation_guarded(self):
        with patch.dict(os.environ, {'SLURM_JOB_ID': ''}):
            with self.assertRaisesRegex(ValueError, 'Locust'):
                gen.generate_library(self.factors, gen.SCIENCE_LIBRARY_BASE, purpose='scientific', master_seed=gen.SCIENCE_MASTER_SEED)
        with self.assertRaisesRegex(ValueError, 'separate'):
            gen.generate_library(self.factors, gen.SCIENCE_LIBRARY_BASE, purpose='fabricated_fixture', master_seed=gen.SCIENCE_MASTER_SEED)

    def test_independent_region_streams_and_matched_target_source_laws(self):
        f = self.fields; n = len(self.base)
        for region in ['A', 'B']:
            for component in ['z', 'u', 'v']:
                factor = self.factors['factor_u'] if component == 'u' else self.factors['factor_z']
                np.testing.assert_array_equal(f[component+'_'+region], factor@f['xi_'+component+'_'+region])
        self.assertFalse(np.array_equal(f['xi_z_A'], f['xi_z_B']))
        np.testing.assert_array_equal(f['y'], np.r_[1.+f['z_A']+f['u_A'], f['z_B']+f['u_B']])
        np.testing.assert_array_equal(f['s_near'], np.r_[f['z_A'], f['v_B']])
        np.testing.assert_array_equal(f['s_far'], np.r_[f['v_A'], f['z_B']])
        np.testing.assert_array_equal(f['s_null'], np.r_[f['v_A'], f['v_B']])
        for variant in gp.VARIANTS:
            np.testing.assert_array_equal(self.priors[variant].ky, self.priors['null'].ky)
            np.testing.assert_array_equal(self.priors[variant].ks, self.priors['null'].ks)
            np.testing.assert_array_equal(self.priors[variant].y_mean, np.r_[np.ones(n), np.zeros(n)])

    def test_known_nonzero_mean_schur_matches_independent_full_block(self):
        ids = self.initial
        for variant, prior in self.priors.items():
            y = self.fields['y'][ids]; s = self.fields['s_'+variant][ids]
            expected_mean, expected_variance = independent_block(prior, ids, y, s)
            for exploit in [False, True]:
                actual = gp.posterior(prior, ids, y, s, use_structure=True, exploit_null_identity=exploit)
                np.testing.assert_allclose(actual['mean'], expected_mean, rtol=1e-10, atol=1e-10)
                np.testing.assert_allclose(actual['variance'], expected_variance, rtol=1e-10, atol=1e-10)

    def test_genuinely_asymmetric_cross_block_and_known_mean_are_supported(self):
        rng = np.random.Generator(np.random.PCG64(90266)); n = 9
        matrix = rng.normal(size=(n, n)); ky = matrix@matrix.T+np.eye(n)
        mapping = rng.normal(size=(n, n))*.15
        kys = ky@mapping.T; ks = mapping@ky@mapping.T+.7*np.eye(n)
        prior = gp.Prior('manual', rng.dirichlet([2., 2., 2.], size=n), np.zeros(n, int),
                         np.linspace(-.5, 1., n), ky, ks, kys, {})
        self.assertFalse(np.allclose(kys, kys.T))
        ids = [0, 3, 5, 8]; y = rng.normal(size=4); s = rng.normal(size=4)
        expected_mean, expected_var = independent_block(prior, ids, y, s)
        actual = gp.posterior(prior, ids, y, s, use_structure=True)
        np.testing.assert_allclose(actual['mean'], expected_mean, rtol=1e-11, atol=1e-11)
        np.testing.assert_allclose(actual['variance'], expected_var, rtol=1e-11, atol=1e-11)

    def test_mirrored_initial_information_traces_match_only_at_initial_design(self):
        n = len(self.base)
        self.assertEqual(sum(index < n for index in self.initial), 3)
        self.assertEqual({index for index in self.initial if index < n}, {index-n for index in self.initial if index >= n})
        rows = {row['source_variant']: row for row in worker.known_covariance_diagnostics(self.priors, [self.initial])}
        self.assertAlmostEqual(rows['near']['total_initial_variance_reduction'], rows['far']['total_initial_variance_reduction'], places=12)
        self.assertGreater(rows['near']['total_initial_variance_reduction'], 0.)
        self.assertEqual(rows['null']['total_initial_variance_reduction'], 0.)

    def test_twenty_count_null_and_disabled_paths_exactly_match_composition(self):
        y = self.fields['y']; regions = self.priors['null'].region_ids
        episodes = {}
        for arm in ctl.ARMS:
            variant = 'null' if arm == 'composition_ei' else arm.removeprefix('joint_')
            observer = worker.ObservationService(y, self.fields['s_'+variant], 'toy', regions)
            episodes[arm] = ctl.run_episode(self.priors, self.initial, observer, arm)
            self.assertEqual(episodes[arm]['experiments_used'], 20)
            self.assertEqual(len(set(episodes[arm]['property_measured'])), 20)
        baseline = episodes['composition_ei']; null = episodes['joint_null']
        self.assertEqual([row['candidate'] for row in baseline['events']], [row['candidate'] for row in null['events']])
        for key in ctl.VECTOR_KEYS:
            np.testing.assert_array_equal(baseline['vectors'][key], null['vectors'][key])
        disabled = ctl.run_episode(self.priors, self.initial,
            worker.ObservationService(y, self.fields['s_near'], 'toy', regions), 'joint_near', structure_disabled=True)
        for key in ctl.VECTOR_KEYS:
            np.testing.assert_array_equal(baseline['vectors'][key], disabled['vectors'][key])

    def test_hidden_unsynthesized_Y_and_characterization_do_not_change_first_choice(self):
        y = self.fields['y']; unknown = sorted(set(range(len(y)))-set(self.initial))
        class StopObserver(worker.ObservationService):
            def query(self, index, receive_structure):
                if len(self.property_observed) == 6:
                    raise RuntimeError('fixture stops before next synthesis')
                return super().query(index, receive_structure)
        for arm in ctl.ARMS:
            variant = 'null' if arm == 'composition_ei' else arm.removeprefix('joint_')
            source = self.fields['s_'+variant]
            changed_y = y.copy(); changed_s = source.copy(); changed_y[unknown] += 100.; changed_s[unknown] -= 500.
            packets = []
            for values, structure in [(y, source), (changed_y, changed_s)]:
                sink = io.StringIO()
                observer = StopObserver(values, structure, 'toy', self.priors['null'].region_ids)
                with self.assertRaisesRegex(RuntimeError, 'fixture stops'):
                    ctl.run_episode(self.priors, self.initial, observer, arm, sink)
                packets.append(sink.getvalue())
            self.assertEqual(packets[0], packets[1])

    def test_shared_snapshots_prequery_hashes_global_field_seal_and_curves(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)/'output'
            original = ctl.run_episode
            def inspect_global(priors, initial, observer, arm, decisions_file):
                index = json.loads((output/'source_fields_index_before_episodes.json').read_text())
                self.assertEqual(len(index['source_pins']), 2)
                return original(priors, initial, observer, arm, decisions_file)
            with patch.object(ctl, 'run_episode', side_effect=inspect_global):
                result = worker.run_study(2, 1, output, purpose='fabricated_fixture',
                    library_seed_base=gen.FIXTURE_LIBRARY_BASE, master_seed=gen.FIXTURE_MASTER_SEED, base_composition=self.base)
            self.assertTrue(result['all_structural_checks_pass']); self.assertEqual(result['completed_episodes'], 8)
            self.assertLessEqual(result['unique_forecast_objects'], 6)
            records = json.loads((output/'records.json').read_text())
            for record in records:
                self.assertEqual(worker.digest(output/record['history_file']), record['history_sha256'])
                with np.load(output/record['snapshot_file'], allow_pickle=False) as archive:
                    arrays = {key: archive[key] for key in ctl.VECTOR_KEYS}
                decision_file = output/record['history_file'].replace('history_before_scoring.json', 'decisions_before_observations.jsonl')
                decisions = [json.loads(line) for line in decision_file.read_text().splitlines()]
                for step, row in enumerate(decisions):
                    self.assertEqual(ctl.vector_digest({key: arrays[key][step] for key in ctl.VECTOR_KEYS}), row['vectors_sha256'])
                curve = json.loads((output/record['trajectory_file']).read_text())
                self.assertEqual([row['experiment_count'] for row in curve['points']], list(range(1, 21)))
                self.assertEqual(curve['points'][-1]['simple_regret'], record['terminal_confirmed_simple_regret'])

    def test_whole_library_bootstrap_shares_resamples_and_averages_starts(self):
        seeds = [11, 12, 13, 14]; delta = [-.3, .1, -.2, .4]; records = []
        for library_seed, shift in zip(seeds, delta):
            for case in [0, 1]:
                effect = shift+(-.5 if case == 0 else .5)
                for arm in ctl.ARMS:
                    regret = 2.+(effect if arm == 'joint_near' else -effect if arm == 'joint_far' else 0.)
                    records.append({'library_seed': library_seed, 'case_index': case, 'arm': arm,
                        'terminal_confirmed_simple_regret': regret, 'terminal_best_observed': 1., 'experiments_A': 10})
        _, primary = worker.summarize(records, seeds)
        first = primary['contrasts']['joint_near-minus-composition_ei']
        second = primary['contrasts']['joint_near-minus-joint_far']
        np.testing.assert_allclose(first['seed_level_deltas'], delta, rtol=0, atol=1e-14)
        np.testing.assert_allclose(second['approximate_simultaneous_interval'], 2*np.array(first['approximate_simultaneous_interval']), rtol=0, atol=1e-14)
        rng = np.random.Generator(np.random.PCG64(worker.BOOTSTRAP_SEED))
        self.assertEqual(primary['resample_indices_sha256'], gp.array_digest(rng.integers(0, 4, size=(20000, 4), dtype=np.int64)))


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        unittest.main()
