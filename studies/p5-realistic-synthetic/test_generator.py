"""Fabricated-only invariants for measured-anchored synthetic dataset creation."""
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from threadpoolctl import threadpool_limits

import generator as gen
import worker


def fixture_arrays(n=60, channels=18):
    rng = np.random.default_rng(61081)
    x = rng.dirichlet([2., 2., 2.], size=n)
    # Deliberately >6D fabricated positive matrix, never a measured source.
    profiles = rng.gamma(2., 1., size=(12, channels))
    weights = rng.gamma(2., 1., size=(n, 12))
    spectra = weights@profiles+.01*rng.random((n, channels))
    return {'x2': x, 'x1': spectra, 'q': np.linspace(1., 5., channels),
            'x2_columns': np.array(['Fe', 'Co', 'Ni'])}


class GeneratorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.arrays = fixture_arrays()
        cls.reference = gen.validate_reference(cls.arrays, expected_shape=(60, 18))
        with threadpool_limits(limits=1):
            cls.calibration = gen.fit_calibration(cls.reference)
            cls.base = gen.generate_base(cls.reference, cls.calibration, 61001)

    def test_checksum_rejected_before_npz_decode(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'source.npz'
            path.write_bytes(b'not an archive')
            with patch.object(gen.np, 'load', side_effect=AssertionError('must not decode')):
                with self.assertRaisesRegex(ValueError, 'checksum'):
                    gen._load_checked(path, '0'*64, (60, 18))

    def test_archived_target_arrays_are_never_decoded(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'source.npz'
            # Object arrays would fail allow_pickle=False if fetched.
            np.savez(path, **self.arrays, y=np.array([{'forbidden': 1}], dtype=object),
                     other_target=np.array([{'also_forbidden': 2}], dtype=object))
            result = gen._load_checked(path, sha256(path.read_bytes()).hexdigest(), (60, 18))
            self.assertFalse(result.metadata['measured_targets_decoded'])
            self.assertEqual(result.metadata['decoded_arrays'], list(gen.SOURCE_KEYS))
        bad = dict(self.arrays, y=np.ones(60))
        with self.assertRaises(ValueError):
            gen.validate_reference(bad, expected_shape=(60, 18))

    def test_holdout_spectra_cannot_change_calibration_or_generated_data(self):
        altered = self.reference.spectra.copy()
        held = self.calibration['holdout_row_ids']
        altered[held] = np.roll(altered[held], 4, axis=1)
        other = gen.Reference(self.reference.composition.copy(), altered,
                              self.reference.axis.copy(), self.reference.metadata.copy())
        calibration = gen.fit_calibration(other)
        for key in self.calibration:
            np.testing.assert_array_equal(self.calibration[key], calibration[key])
        other_base = gen.generate_base(other, calibration, 61001)
        for key in self.base:
            np.testing.assert_array_equal(self.base[key], other_base[key])
        first = gen.morphology_diagnostics(self.reference, self.calibration, self.base['clean_spectra'])
        second = gen.morphology_diagnostics(other, calibration, other_base['clean_spectra'])
        self.assertNotEqual(first['reference_holdout']['mean_spectral_centroid'],
                            second['reference_holdout']['mean_spectral_centroid'])

    def test_reproducibility_donors_and_noise_free_high_dimension(self):
        repeated = gen.generate_base(self.reference, self.calibration, 61001)
        for key in self.base:
            np.testing.assert_array_equal(self.base[key], repeated[key])
        cal = self.calibration['calibration_row_ids']
        self.assertTrue(np.isin(self.base['donor_row_ids'], cal).all())
        self.assertTrue(np.isin(self.base['nuisance_donor_row_ids'], cal).all())
        self.assertTrue(np.all(self.base['donor_row_ids'][:, 0] != self.base['donor_row_ids'][:, 1]))
        for key in ['unshifted_spectra', 'clean_spectra']:
            summary = gen.spectral_summary(self.base[key], self.reference.axis)
            self.assertGreater(summary['centered_rank_relative_1e_10'], 2)
            self.assertGreater(1-summary['pc2_energy_fraction'], 1e-8)
        self.assertGreater(np.max(np.abs(self.base['spectral_shifts_bins'])), 0.)

    def test_factorial_siblings_change_only_registered_channels(self):
        values = {name: gen.materialize_condition(self.base, name) for name in gen.CONDITIONS}
        for name in ['nuisance', 'noisy']:
            np.testing.assert_array_equal(values['clean']['y_true'], values[name]['y_true'])
        self.assertFalse(np.array_equal(values['clean']['xrd_observed'], values['nuisance']['xrd_observed']))
        self.assertFalse(np.array_equal(values['nuisance']['xrd_observed'], values['noisy']['xrd_observed']))
        self.assertFalse(np.array_equal(values['noisy']['y_true'], values['noisy']['y_observed']))
        for name in ['weak', 'no_direct_spectral_term']:
            np.testing.assert_array_equal(values['noisy']['xrd_observed'], values[name]['xrd_observed'])
            np.testing.assert_array_equal(values['noisy']['target_noise_realization'], values[name]['target_noise_realization'])
        np.testing.assert_allclose(values['noisy']['y_true']-values['weak']['y_true'], .75*self.base['structural_signal'], atol=1e-14)
        np.testing.assert_allclose(values['no_direct_spectral_term']['y_true'],
            self.base['composition_signal']+.5*self.base['hidden_signal'], atol=1e-14)
        np.testing.assert_array_equal(values['clean']['xrd_observed'], values['leading_signal']['xrd_observed'])
        self.assertFalse(np.array_equal(values['clean']['y_true'], values['leading_signal']['y_true']))

    def test_export_public_schema_assay_accessor_and_pins(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)/'output'
            result = worker.export_build(self.reference, output, [61001], gen.DEFAULT_SETTINGS, 'fixture-config', {})
            with np.load(output/'candidates.npz', allow_pickle=False) as public:
                self.assertEqual(set(public.files), set(worker.PUBLIC_KEYS))
                self.assertFalse({'xrd_observed', 'y_observed', 'y_true'} & set(public.files))
            store_path = output/'seed-61001'/'clean'/'assay_store.npz'
            store = gen.AssayStore(store_path)
            subset = store.observe(np.array([1, 7]), 'paired')
            self.assertEqual(set(subset), {'indices', 'xrd', 'y'})
            self.assertEqual(subset['xrd'].shape, (2, 18))
            self.assertEqual(set(store.observe(np.array([1]), 'property')), {'indices', 'y'})
            for ids in [np.array([-1]), np.array([60]), np.array([1., 2.]), np.array([1, 1])]:
                with self.assertRaises(ValueError):
                    store.observe(ids)
            with self.assertRaises(ValueError):
                store.observe(np.array([1]), 'latent')
            for relative, item in result['artifacts'].items():
                self.assertEqual(gen.digest(output/relative), item['sha256'])
            self.assertFalse(result['archive_measured_targets_used'])
            self.assertEqual(result['bo_trajectories'], 0)
            self.assertTrue(json.loads((output/'diagnostics.json').read_text())['all_structural_checks_pass'])
            with self.assertRaises(FileExistsError):
                worker.export_build(self.reference, output, [61001], gen.DEFAULT_SETTINGS, 'fixture-config', {})

    def test_config_rejects_departures_and_changed_source_before_science(self):
        config = {'schema_version': worker.CONFIG_SCHEMA, 'source_path': 'reference.npz',
            'source_sha256': gen.SOURCE_SHA256, 'settings': gen.DEFAULT_SETTINGS.copy(),
            'seeds': worker.SEEDS.copy(), 'conditions': list(gen.CONDITIONS),
            'implementation_sha256': {name: gen.digest(Path(__file__).parent/name) for name in ['generator.py', 'worker.py']}}
        worker.validate_config(config)
        changed = dict(config, seeds=[61001])
        with self.assertRaises(ValueError):
            worker.validate_config(changed)
        changed = dict(config, implementation_sha256={'generator.py': '0'*64, 'worker.py': '0'*64})
        with self.assertRaises(ValueError):
            worker.validate_config(changed)
        changed = dict(config, settings=dict(gen.DEFAULT_SETTINGS, max_shift_bins=.8))
        with self.assertRaises(ValueError):
            worker.validate_config(changed)

    def test_structural_failure_preserves_diagnostics_and_partial_artifacts(self):
        original = gen.spectral_summary
        def force_rank_failure(*args, **kwargs):
            result = original(*args, **kwargs)
            result['centered_rank_relative_1e_10'] = 1
            return result
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)/'output'
            with patch.object(gen, 'spectral_summary', side_effect=force_rank_failure):
                with self.assertRaisesRegex(ValueError, 'no redraw'):
                    worker.export_build(self.reference, output, [61001], gen.DEFAULT_SETTINGS, 'fixture-config', {})
            diagnostic = json.loads((output/'failure_diagnostics.json').read_text())
            self.assertFalse(diagnostic['all_structural_checks_pass'])
            self.assertFalse(diagnostic['libraries']['61001']['structural_checks']['unshifted_clean_centered_rank_exceeds_two'])
            self.assertTrue((output/'seed-61001'/'clean'/'assay_store.npz').is_file())
            self.assertFalse((output/'artifact_manifest.json').exists())


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        unittest.main()
