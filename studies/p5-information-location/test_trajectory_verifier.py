"""Independent fabricated mathematical and saved-packet audit witnesses."""
import unittest
import tempfile
import shutil
import json
from pathlib import Path
from hashlib import sha256

import numpy as np
from scipy.linalg import cho_factor, cho_solve

import trajectory_verifier as audit
import joint_gp
import worker
import generator


class IndependentAlgebraTests(unittest.TestCase):
    def test_nonsymmetric_cross_block_and_known_mean_against_schur(self):
        rng = np.random.Generator(np.random.PCG64(9026120591))
        fy, fs = rng.normal(size=(2, 25, 60))
        ky = fy@fy.T+.1*np.eye(25); ks = fs@fs.T+.1*np.eye(25); kys = fy@fs.T
        self.assertGreater(np.max(np.abs(kys-kys.T)), 1.)
        ids = np.array([0, 3, 8, 13, 17, 24]); mean0 = np.linspace(-1., 2., 25)
        y, s = np.sin(ids*.3), np.cos(ids*.4)
        actual_mean, actual_var = audit.block_posterior(ky, ks, kys, mean0, ids, y, s)
        prior = joint_gp.Prior('near', np.column_stack([np.ones(25), np.zeros((25, 2))]),
                               np.zeros(25, int), mean0, ky, ks, kys, {})
        implemented = joint_gp.posterior(prior, ids, y, s, use_structure=True)
        audit.close(implemented['mean'], actual_mean, 'Implemented nonsymmetric mean')
        audit.close(implemented['variance'], actual_var, 'Implemented nonsymmetric variance')
        yy = ky[np.ix_(ids, ids)]; yz = kys[np.ix_(ids, ids)]
        factor = cho_factor(yy, lower=True); solved = cho_solve(factor, y-mean0[ids])
        cross, residual, reduction = audit.conditional_information(ky, ks, kys, ids)
        schur_mean = mean0+ky[:, ids]@solved+cross@cho_solve(cho_factor(residual, lower=True), s-yz.T@solved)
        schur_var = np.diag(ky)-np.sum(ky[:, ids]*cho_solve(factor, ky[:, ids].T).T, axis=1)-reduction
        schur_mean[ids] = y; schur_var[ids] = 0.
        audit.close(actual_mean, schur_mean, 'Asymmetric Schur mean')
        audit.close(actual_var, np.maximum(schur_var, 0.), 'Asymmetric Schur variance')
        shifted, shifted_var = audit.block_posterior(ky, ks, kys, mean0+10., ids, y+10., s)
        audit.close(shifted, actual_mean+10., 'Known mean restored')
        audit.close(audit.improvement(shifted, shifted_var, max(y)+10.), audit.improvement(actual_mean, actual_var, max(y)), 'EI actual incumbent shift')

    def test_mirrored_information_trace_equal_but_in_different_regions(self):
        x = np.array([[0., 0., 1.], [.5, 0., .5], [1., 0., 0.], [0., .5, .5], [0., 1., 0.]])
        kz = audit.matern52(x, .12); ku = audit.matern52(x, .45); zero = np.zeros_like(kz)
        ky = np.block([[kz+ku, zero], [zero, kz+ku]])
        ks = np.block([[kz, zero], [zero, kz]])
        near = np.block([[kz, zero], [zero, zero]]); far = np.block([[zero, zero], [zero, kz]])
        ids = [0, 2, 4, 5, 7, 9]
        _, _, rn = audit.conditional_information(ky, ks, near, ids)
        _, _, rf = audit.conditional_information(ky, ks, far, ids)
        self.assertGreater(rn.sum(), 0.)
        self.assertAlmostEqual(rn.sum(), rf.sum(), places=12)
        np.testing.assert_allclose(rn[:5], rf[5:], rtol=0, atol=1e-12)
        np.testing.assert_allclose(rn[5:], np.zeros(5), rtol=0, atol=1e-12)

    def test_primary_effects_average_starts_before_library_bootstrap(self):
        rows = []
        for library, effect in ((100, -1.), (101, 1.)):
            for start, noise in ((0, -10.), (1, 10.)):
                for arm, value in [('composition_ei', 20.), ('joint_far', 21.), ('joint_near', 20.+effect+noise), ('joint_null', 20.)]:
                    rows.append({'library_seed': library, 'start': start, 'arm': arm, 'terminal_regret': value})
        result = audit.primary_family(rows)
        first = result['contrasts']['joint_near-minus-composition_ei']
        self.assertEqual(first['seed_level_deltas'], [-1., 1.])
        self.assertEqual(first['interval'], [-1., 1.])
        self.assertFalse(result['both_adjusted_upper_bounds_negative'])
        with self.assertRaises(ValueError):
            audit.primary_family(rows+[rows[0]])


class SavedPacketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = tempfile.TemporaryDirectory(); cls.base = Path(cls.fixture.name)/'base'
        worker.run_study(1, 1, cls.base, purpose='fabricated_fixture',
                         library_seed_base=generator.FIXTURE_LIBRARY_BASE, master_seed=generator.FIXTURE_MASTER_SEED,
                         base_composition=joint_gp.ternary_grid()[::13])

    @classmethod
    def tearDownClass(cls):
        cls.fixture.cleanup()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.root = Path(self.temp.name)/'output'
        shutil.copytree(self.base, self.root)

    def tearDown(self):
        self.temp.cleanup()

    def write(self, path, value):
        Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf-8')

    def rebind_history(self, record, history):
        path = self.root/record['history_file']; self.write(path, history)
        records = audit.load_json(self.root/'records.json')
        for row in records:
            if row['episode_id'] == record['episode_id']:
                row.update(record); row['history_sha256'] = audit.digest(path)
        self.write(self.root/'records.json', records)
        curve_path = self.root/record['trajectory_file']; curve = audit.load_json(curve_path)
        curve['history_sha256'] = audit.digest(path); self.write(curve_path, curve)
        commits = audit.load_json(self.root/'episode_commit_index.json')
        commits[record['episode_id']].update(history_sha256=audit.digest(path), trajectory_sha256=audit.digest(curve_path),
                                            decisions_sha256=history['decision_file_sha256'], snapshot_sha256=history['snapshot_file_sha256'])
        self.write(self.root/'episode_commit_index.json', commits)

    def test_complete_mirrored_toy_all_sources_forecasts_and_count_curves(self):
        result = audit.audit_output(self.root, fabricated_fixture=True)
        self.assertEqual((result['episodes'], result['property_receipts'], result['structural_receipts'], result['adaptive_decisions']), (4, 80, 60, 56))
        self.assertEqual(result['scientific_gp_redraws'], 0)
        self.assertEqual(result['hyperparameter_fits'], 0)
        self.assertTrue(result['known_mean_and_asymmetric_block_conditioning_verified'])

    def test_coherently_rehashed_wrong_source_value_rejected(self):
        record = audit.load_json(self.root/'records.json')[0]; history = audit.load_json(self.root/record['history_file'])
        history['events'][0]['observed_y'] += .01; self.rebind_history(record, history)
        with self.assertRaisesRegex(ValueError, 'Observed Y from sealed source'):
            audit.audit_output(self.root, fabricated_fixture=True)

    def test_coherently_rehashed_wrong_forecast_rejected(self):
        record = next(row for row in audit.load_json(self.root/'records.json') if row['arm'] == 'joint_near')
        history = audit.load_json(self.root/record['history_file'])
        with np.load(self.root/history['snapshot_file'], allow_pickle=False) as archive:
            vectors = {name: archive[name] for name in archive.files}
        vectors['mean'][0, 0] += .01; content = audit.vectors_digest(vectors)
        path = self.root/'vector_store'/(content+'.npz'); np.savez_compressed(path, **vectors)
        record.update(snapshot_file=path.relative_to(self.root).as_posix(), snapshot_sha256=audit.digest(path), snapshot_content_sha256=content)
        history.update(snapshot_file=record['snapshot_file'], snapshot_file_sha256=record['snapshot_sha256'], snapshot_content_sha256=content)
        decision_path = (self.root/record['history_file']).parent/'decisions_before_observations.jsonl'
        lines = decision_path.read_text(encoding='utf-8').splitlines(); first = json.loads(lines[0])
        first['vectors_sha256'] = audit.vectors_digest({key: value[0] for key, value in vectors.items()})
        lines[0] = json.dumps(first, sort_keys=True, allow_nan=False); decision_path.write_text('\n'.join(lines)+'\n', encoding='utf-8')
        history['decision_file_sha256'] = audit.digest(decision_path)
        history['events'][6]['decision_sha256'] = sha256(lines[0].encode()).hexdigest(); self.rebind_history(record, history)
        with self.assertRaisesRegex(ValueError, 'Independent full-block mean'):
            audit.audit_output(self.root, fabricated_fixture=True)

    def test_primary_interval_recomputed_from_actual_library_outcomes(self):
        path = self.root/'primary_contrasts.json'; primary = audit.load_json(path)
        next(iter(primary['contrasts'].values()))['approximate_simultaneous_interval'][0] -= .01
        self.write(path, primary)
        with self.assertRaisesRegex(ValueError, 'Primary whole-library bootstrap interval'):
            audit.audit_output(self.root, fabricated_fixture=True)

    def test_missing_arm_cannot_filter_the_fixed_cohort(self):
        path = self.root/'records.json'; records = audit.load_json(path); self.write(path, records[:-1])
        with self.assertRaisesRegex(ValueError, 'Complete unfiltered registered cohort'):
            audit.audit_output(self.root, fabricated_fixture=True)


if __name__ == '__main__':
    unittest.main()
