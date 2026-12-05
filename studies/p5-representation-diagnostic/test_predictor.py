"""Fabricated invariance/math tests; never decode measured numeric inputs."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from threadpoolctl import threadpool_limits

import predictor as pred
import worker


def fixture_dataset(identifier='fixture', n=36, channels=12):
    rng = np.random.default_rng(56121)
    x = rng.dirichlet([2., 2., 2.], size=n)
    spectra = rng.gamma(2., 1., size=(n, 10))@rng.gamma(2., 1., size=(10, channels))
    spectra = pred.normalize_spectra(spectra)
    y = np.sin(7*x[:, 0])+2*np.cos(6*x[:, 1])+.15*rng.normal(size=n)
    return worker.Dataset(identifier, x, spectra, y, np.linspace(1, 3, channels), 'fixture units', 'clean', 61001)


def fixture_schedule(dataset, cases=2):
    distance = np.sum((dataset.composition[:, None]-dataset.composition[None, :])**2, axis=2)
    initial = []
    anchors = [2, 11, 20, 29][:cases]
    for anchor in anchors:
        chosen = [anchor]
        while len(chosen) < 6:
            available = np.array(sorted(set(range(len(dataset.composition)))-set(chosen)))
            chosen.append(int(available[np.argmax(distance[np.ix_(available, chosen)].min(axis=1))]))
        initial.append(chosen)
    return {'anchors': anchors, 'initial_by_start': initial}


class PredictorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = fixture_dataset()
        cls.schedule = fixture_schedule(cls.data)
        cls.planned = worker.extend_schedule(cls.data.composition, cls.schedule)

    def test_analytic_gaussian_ei_and_deterministic_ties(self):
        value = pred.normal_ei(np.array([0., 2., -1., 2.]), np.array([1., 0., 0., 0.]), 0.)
        np.testing.assert_allclose(value, [1/np.sqrt(2*np.pi), 2., 0., 2.])
        self.assertEqual(pred.choose_ei(np.array([3, 7, 9]), np.array([2., 2., 1.])), 3)
        self.assertTrue(np.all(pred.normal_ei(np.array([-100., -10.]), np.ones(2), 0.) >= 0.))
        with self.assertRaises(ValueError):
            pred.choose_ei(np.array([7, 3]), np.array([1., 2.]))

    def test_target_units_and_candidate_permutation_invariance(self):
        ids = self.planned[0][:6]
        for model in pred.MODELS:
            train_s = None if model == 'composition' else self.data.spectra[ids]
            first = pred.fit_predictor(self.data.composition[ids], train_s, self.data.target[ids], model)
            second = pred.fit_predictor(self.data.composition[ids], train_s, 1000*self.data.target[ids], model)
            self.assertEqual(first.parameters, second.parameters)
            a = first.predict(self.data.composition, None if model == 'composition' else self.data.spectra)
            b = second.predict(self.data.composition, None if model == 'composition' else self.data.spectra)
            np.testing.assert_allclose(b['mean'], 1000*a['mean'], rtol=1e-11, atol=1e-11)
            np.testing.assert_allclose(b['latent_variance'], 1e6*a['latent_variance'], rtol=1e-10, atol=1e-8)
            ei_a = pred.normal_ei(a['mean'], a['latent_variance'], self.data.target[ids].max())
            ei_b = pred.normal_ei(b['mean'], b['latent_variance'], 1000*self.data.target[ids].max())
            np.testing.assert_allclose(ei_b, 1000*ei_a, rtol=1e-10, atol=1e-10)
            permutation = np.arange(len(self.data.target))[::-1]
            permuted = first.predict(self.data.composition[permutation], None if model == 'composition' else self.data.spectra[permutation])
            np.testing.assert_allclose(permuted['mean'][np.argsort(permutation)], a['mean'], rtol=0, atol=1e-14)
            self.assertEqual(int(np.argmax(ei_a)), int(np.argmax(ei_b)))

    def test_every_loo_transform_is_fit_without_omitted_spectrum(self):
        ids = self.planned[0][:6]
        x = self.data.composition[ids]; spectra = self.data.spectra[ids]; y = self.data.target[ids]
        for model in ['pca2', 'full_spectrum']:
            _, _, folds = pred.cross_validation_records(x, spectra, y, model)
            for omitted, fold in enumerate(folds):
                expected = pred.fit_spectral_transform(spectra[np.arange(6) != omitted], model)
                self.assertEqual(fold['transform'], expected.summary())
            altered = spectra.copy(); altered[0] = np.roll(altered[0], 4)
            _, _, changed = pred.cross_validation_records(x, altered, y, model)
            self.assertEqual(folds[0]['transform'], changed[0]['transform'])

    def test_hidden_labels_do_not_change_fit_predictions_or_choices(self):
        planned = self.planned[0]; training = planned[:6]
        target = self.data.target.copy()
        hidden = sorted(set(range(len(target)))-set(training))
        target[hidden] += 1000+np.arange(len(hidden))
        changed = worker.Dataset(self.data.identifier, self.data.composition, self.data.spectra, target,
                                 self.data.axis, self.data.units, self.data.condition, self.data.seed)
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp)/'first'; second = Path(tmp)/'second'
            first.mkdir(); second.mkdir()
            a = worker.seal_case(self.data, 0, planned, 6, first)
            b = worker.seal_case(changed, 0, planned, 6, second)
            with np.load(a['packet'], allow_pickle=False) as left, np.load(b['packet'], allow_pickle=False) as right:
                self.assertEqual(left.files, right.files)
                for key in left.files:
                    np.testing.assert_array_equal(left[key], right[key])
            self.assertEqual(json.loads(Path(a['metadata']).read_text()), json.loads(Path(b['metadata']).read_text()))

    def test_candidate_spectra_cannot_change_training_transform(self):
        ids = self.planned[0][:6]
        fitted = pred.fit_predictor(self.data.composition[ids], self.data.spectra[ids], self.data.target[ids], 'pca2')
        before = json.dumps(fitted.metadata, sort_keys=True)
        altered = np.roll(self.data.spectra, 3, axis=1)
        fitted.predict(self.data.composition, altered)
        self.assertEqual(before, json.dumps(fitted.metadata, sort_keys=True))

    def test_weight_zero_kernel_is_exact_composition_baseline(self):
        ids = self.planned[0][:6]
        parameters = pred.parameter_grid('composition')[0]
        spectrum = self.data.spectra[ids]
        baseline = pred._conditioned_predict(self.data.composition[ids], None, self.data.composition,
                                             None, self.data.target[ids], parameters)
        spectral = pred._conditioned_predict(self.data.composition[ids], spectrum, self.data.composition,
                                             self.data.spectra, self.data.target[ids], parameters)
        for first, second in zip(baseline[:3], spectral[:3]):
            np.testing.assert_array_equal(first, second)
        self.assertEqual(len(pred.parameter_grid('composition')), 4)
        self.assertEqual(len(pred.parameter_grid('full_spectrum')), 28)

    def test_input_checksum_fails_before_numeric_decode(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); (root/'bad.npz').write_bytes(b'invalid')
            with patch.object(worker.np, 'load', side_effect=AssertionError('must not decode')):
                with self.assertRaisesRegex(ValueError, 'before any NPZ'):
                    worker.load_inputs(root, {'inputs_sha256': {'bad.npz': '0'*64}})

    def test_nested_schedule_common_eligible_and_global_seal_before_scoring(self):
        original = worker.score_case
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)/'output'
            seen = []
            def inspect_seal(dataset, index, root, seal):
                global_index = json.loads((root/'global_predictions_seal_before_truth.json').read_text())
                self.assertEqual(global_index['packet_count'], 4)
                self.assertEqual(global_index['model_predictions'], 12)
                seen.append(index)
                return original(dataset, index, root, seal)
            with patch.object(worker, 'score_case', side_effect=inspect_seal):
                result = worker.run_diagnostic([self.data], self.schedule, output)
            self.assertTrue(result['all_structural_checks_pass'])
            self.assertEqual(len(seen), 4)
            for case in range(2):
                with (np.load(output/self.data.identifier/f'case-{case:03d}-n6/predictions_before_truth.npz') as six,
                      np.load(output/self.data.identifier/f'case-{case:03d}-n10/predictions_before_truth.npz') as ten):
                    np.testing.assert_array_equal(six['eligible_indices'], ten['eligible_indices'])
                    np.testing.assert_array_equal(six['training_indices'], ten['training_indices'][:6])
                    self.assertFalse(np.isin(six['eligible_indices'], ten['training_indices']).any())
            packet = output/self.data.identifier/'case-000-n6/predictions_before_truth.npz'
            packet.write_bytes(packet.read_bytes()+b'changed')
            with self.assertRaisesRegex(ValueError, 'changed before truth'):
                original(self.data, seen[0], output, 'fixture')

    def test_fractional_ties_and_degeneracy_are_reported(self):
        weights = worker.top_weights(np.array([3., 2., 2., 1.]), 2)
        np.testing.assert_array_equal(weights, [1., .5, .5, 0.])
        self.assertEqual(weights.sum(), 2.)
        location, scale, flags = pred.target_transform(np.zeros(6))
        self.assertEqual(location, 0.); self.assertEqual(scale, 1.)
        self.assertTrue(flags['all_zero_target_scale_fallback'])
        transform = pred.fit_spectral_transform(np.ones((6, 8)), 'full_spectrum')
        self.assertTrue(transform.distance_scale_degenerate)

    def test_primary_gate_requires_both_comparators_seed_direction_and_measured_utility(self):
        def row(gap, gain):
            return {'10': {'contrasts': {key: {
                'normalized_selected_candidate_gap': {'mean': gap},
                'realized_improvement': {'mean': gain},
                'normalized_realized_improvement': {'mean': gain/10}}
                for key in ['full_spectrum-minus-composition', 'full_spectrum-minus-pca2']}}}
        summary = {'synthetic-61001-clean': row(-.04, .02),
                   'synthetic-61002-clean': row(-.04, .02),
                   'synthetic-61003-clean': row(.01, -.005),
                   'measured-feco-coercivity': row(-.02, 0.)}
        result = worker.decision_gate(summary)
        self.assertTrue(result['synthetic_mechanism_gate'])
        self.assertFalse(result['measured_single_archive_engineering_gate'])
        self.assertFalse(result['recommendation_to_consider_further_design'])
        summary['measured-feco-coercivity'] = row(-.02, .1)
        self.assertTrue(worker.decision_gate(summary)['recommendation_to_consider_further_design'])
        summary['measured-feco-coercivity']['10']['contrasts']['full_spectrum-minus-pca2']['normalized_selected_candidate_gap']['mean'] = -.005
        self.assertFalse(worker.decision_gate(summary)['measured_single_archive_engineering_gate'])
        summary['measured-feco-coercivity'] = row(-.02, .1)
        summary['synthetic-61002-clean'] = row(-.04, -.02)
        summary['synthetic-61002-leading_signal'] = row(-1., 10.)
        self.assertFalse(worker.decision_gate(summary)['synthetic_mechanism_gate'])


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        unittest.main()
