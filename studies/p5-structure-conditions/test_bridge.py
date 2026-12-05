"""Fabricated fields and independent Gaussian-conditioning correctness checks."""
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


def toy_problem(n=25):
    x = np.random.Generator(np.random.PCG64(90261)).dirichlet([1.5, 1.5, 1.5], size=n)
    priors = gp.build_priors(x); factors = gen.sampling_factors(priors)
    fields = gen.generate_library(priors, factors, gen.FIXTURE_LIBRARY_BASE,
        purpose='fabricated_fixture', master_seed=gen.FIXTURE_MASTER_SEED)
    _, initial = worker.initial_sets(x, 1)
    return x, priors, factors, fields, initial[0]


def generic_block_posterior(prior, ids, y, s, rho):
    ids = np.asarray(ids, int)
    yy = prior.ky[np.ix_(ids, ids)]; ss = prior.kz[np.ix_(ids, ids)]
    ys = rho*prior.kz[np.ix_(ids, ids)]
    full = np.block([[yy, ys], [ys.T, ss]])
    cross = np.column_stack([prior.ky[:, ids], rho*prior.kz[:, ids]])
    factor = cho_factor(full, lower=True)
    mean = cross@cho_solve(factor, np.r_[y, s])
    variance = np.diag(prior.ky)-np.sum(cross*cho_solve(factor, cross.T).T, axis=1)
    mean[ids] = y; variance[ids] = 0.
    return mean, np.maximum(variance, 0.)


class BridgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.x, cls.priors, cls.factors, cls.fields, cls.initial = toy_problem()

    def test_scientific_and_fabricated_seed_namespaces_cannot_be_confused(self):
        with patch.dict(os.environ, {'SLURM_JOB_ID': ''}):
            with self.assertRaisesRegex(ValueError, 'Locust'):
                gen.generate_library(self.priors, self.factors, gen.SCIENCE_LIBRARY_BASE,
                    purpose='scientific', master_seed=gen.SCIENCE_MASTER_SEED)
        with self.assertRaisesRegex(ValueError, 'separate'):
            gen.generate_library(self.priors, self.factors, gen.SCIENCE_LIBRARY_BASE,
                purpose='fabricated_fixture', master_seed=gen.SCIENCE_MASTER_SEED)

    def test_generation_law_innovations_shared_target_and_source_marginal_covariance(self):
        fields = self.fields
        np.testing.assert_array_equal(fields['z'], self.factors['z']@fields['xi_z'])
        np.testing.assert_array_equal(fields['v'], self.factors['z']@fields['xi_v'])
        np.testing.assert_array_equal(fields['u_proportional'], self.factors['u_proportional']@fields['xi_u'])
        np.testing.assert_array_equal(fields['u_distinct'], self.factors['u_distinct']@fields['xi_u'])
        np.testing.assert_array_equal(fields['y_proportional'], fields['z']+fields['u_proportional'])
        np.testing.assert_array_equal(fields['y_distinct_scales'], fields['z']+fields['u_distinct'])
        np.testing.assert_array_equal(gen.source_field(fields, 0.), fields['v'])
        np.testing.assert_array_equal(gen.source_field(fields, 1.), fields['z'])
        kz = self.priors['proportional'].kz
        for rho in gp.RHOS:
            np.testing.assert_allclose(rho**2*kz+(1-rho**2)*kz, kz, rtol=0, atol=1e-15)
        for matrix, factor in [(kz, self.factors['z']), (self.priors['distinct_scales'].ku, self.factors['u_distinct'])]:
            np.testing.assert_allclose(factor@factor.T, matrix, rtol=1e-12, atol=1e-12)

    def test_schur_and_analytic_reductions_match_independent_full_block_solve(self):
        ids = self.initial
        for regime, prior in self.priors.items():
            y = self.fields['y_'+regime][ids]
            for rho in gp.RHOS:
                s = gen.source_field(self.fields, rho)[ids]
                expected_mean, expected_variance = generic_block_posterior(prior, ids, y, s, rho)
                for exploit in [False, True]:
                    actual = gp.posterior(prior, ids, y, s, rho, True, exploit_known_identity=exploit)
                    np.testing.assert_allclose(actual['mean'], expected_mean, rtol=1e-10, atol=1e-10)
                    np.testing.assert_allclose(actual['variance'], expected_variance, rtol=1e-10, atol=1e-10)

    def test_equal_kernel_correlation_is_redundant_but_distinct_kernels_have_conditional_information(self):
        ids = self.initial
        for regime, prior in self.priors.items():
            for rho in gp.RHOS:
                cross, residual = gp.source_innovation_covariance(prior, ids, rho)
                self.assertGreater(float(np.linalg.eigvalsh(residual).min()), 0.)
                if regime == 'proportional' or rho == 0.:
                    self.assertLess(np.linalg.norm(cross), 1e-12)
                else:
                    self.assertGreater(np.linalg.norm(cross), 1e-4)

    def test_full_twenty_control_trajectories_and_disabled_path_are_exact(self):
        for regime, prior in self.priors.items():
            y = self.fields['y_'+regime]
            baseline = ctl.run_episode(prior, self.initial, worker.ObservationService(y, self.fields['v'], 'toy'), 'composition_ei', 0.)
            for rho in gp.RHOS:
                source = gen.source_field(self.fields, rho)
                joint = ctl.run_episode(prior, self.initial, worker.ObservationService(y, source, 'toy'), 'joint_ei', rho)
                disabled = ctl.run_episode(prior, self.initial, worker.ObservationService(y, source, 'toy'), 'joint_ei', rho, structure_disabled=True)
                self.assertEqual([row['candidate'] for row in baseline['events']], [row['candidate'] for row in disabled['events']])
                for key in ctl.VECTOR_KEYS:
                    np.testing.assert_array_equal(baseline['vectors'][key], disabled['vectors'][key])
                self.assertEqual(joint['experiments_used'], 20)
                self.assertEqual(len(set(joint['property_measured'])), 20)
                if regime == 'proportional' or rho == 0.:
                    self.assertEqual([row['candidate'] for row in baseline['events']], [row['candidate'] for row in joint['events']])
                    for key in ctl.VECTOR_KEYS:
                        np.testing.assert_array_equal(baseline['vectors'][key], joint['vectors'][key])

    def test_unsynthesized_Y_and_structure_cannot_affect_first_committed_choice(self):
        prior = self.priors['distinct_scales']; y = self.fields['y_distinct_scales']; s = gen.source_field(self.fields, 1.)
        unknown = sorted(set(range(len(y)))-set(self.initial))
        changed_y = y.copy(); changed_s = s.copy(); changed_y[unknown] += 100.; changed_s[unknown] -= 500.
        class StopObserver(worker.ObservationService):
            def query(self, index, receive_structure):
                if len(self.property_observed) == 6:
                    raise RuntimeError('fixture stops before adaptive synthesis')
                return super().query(index, receive_structure)
        for arm in ctl.ARMS:
            packets = []
            for values, source in [(y, s), (changed_y, changed_s)]:
                sink = io.StringIO()
                with self.assertRaisesRegex(RuntimeError, 'fixture stops'):
                    ctl.run_episode(prior, self.initial, StopObserver(values, source, 'toy'), arm, 1., sink)
                packets.append(sink.getvalue())
            self.assertEqual(packets[0], packets[1])

    def test_prequery_vector_hashes_shared_binary_objects_and_global_source_seal(self):
        original = ctl.run_episode
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)/'output'
            def verify_global(prior, initial, observer, arm, rho, decision_file):
                index = json.loads((output/'source_fields_index_before_episodes.json').read_text())
                self.assertEqual(len(index['source_pins']), 2)
                for item in index['source_pins'].values():
                    self.assertEqual(worker.digest(output/item['file']), item['sha256'])
                return original(prior, initial, observer, arm, rho, decision_file)
            with patch.object(ctl, 'run_episode', side_effect=verify_global):
                result = worker.run_study(2, 1, output, purpose='fabricated_fixture',
                    library_seed_base=gen.FIXTURE_LIBRARY_BASE, master_seed=gen.FIXTURE_MASTER_SEED, composition=self.x)
            self.assertTrue(result['all_structural_checks_pass'])
            self.assertEqual(result['completed_episodes'], 24)
            self.assertLessEqual(result['unique_forecast_objects'], 8)
            records = json.loads((output/'records.json').read_text())
            for record in records:
                history = json.loads((output/record['history_file']).read_text())
                self.assertEqual(worker.digest(output/record['history_file']), record['history_sha256'])
                with np.load(output/record['snapshot_file'], allow_pickle=False) as arrays:
                    snapshots = {key: arrays[key] for key in ctl.VECTOR_KEYS}
                self.assertEqual(worker.stack_digest(snapshots), record['snapshot_content_sha256'])
                decision_file = output/record['history_file'].replace('history_before_scoring.json', 'decisions_before_observations.jsonl')
                decisions = [json.loads(line) for line in decision_file.read_text().splitlines()]
                for step, decision in enumerate(decisions):
                    self.assertEqual(ctl.vector_digest({key: snapshots[key][step] for key in ctl.VECTOR_KEYS}), decision['vectors_sha256'])
                self.assertEqual(history['experiments_used'], 20)

    def test_bootstrap_averages_starts_then_resamples_shared_whole_libraries(self):
        library_seeds = [11, 12, 13, 14]
        seed_deltas = [-.3, .1, -.2, .4]
        records = []
        for regime in gp.REGIMES:
            for rho in gp.RHOS:
                for seed_index, library_seed in enumerate(library_seeds):
                    for case in [0, 1]:
                        delta = seed_deltas[seed_index]+(-.5 if case == 0 else .5)
                        for arm in ctl.ARMS:
                            regret = 2.+(rho*2*delta if arm == 'joint_ei' else 0.)
                            records.append({'regime': regime, 'rho': rho, 'library_seed': library_seed,
                                'case_index': case, 'arm': arm, 'terminal_confirmed_simple_regret': regret, 'terminal_best_observed': 1.})
        _, primary = worker.summarize(records, library_seeds)
        first = primary['contrasts']['distinct_scales/rho0.5/joint-minus-composition']
        second = primary['contrasts']['distinct_scales/rho1.0/joint-minus-composition']
        np.testing.assert_allclose(first['seed_level_deltas'], seed_deltas, rtol=0, atol=1e-14)
        np.testing.assert_allclose(second['approximate_simultaneous_interval'], 2*np.array(first['approximate_simultaneous_interval']), rtol=0, atol=1e-14)
        expected_rng = np.random.Generator(np.random.PCG64(worker.BOOTSTRAP_SEED))
        resamples = expected_rng.integers(0, 4, size=(20000, 4), dtype=np.int64)
        self.assertEqual(primary['resample_indices_sha256'], gp.array_digest(resamples))


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        unittest.main()
