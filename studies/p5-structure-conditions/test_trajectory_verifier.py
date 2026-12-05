"""Fabricated mathematical/packet witnesses for the independent verifier."""
import unittest
import tempfile
import shutil
import json
from pathlib import Path
from hashlib import sha256

import numpy as np

import joint_gp
import trajectory_verifier as audit
import worker
import generator


class IndependentAlgebraTests(unittest.TestCase):
    def setUp(self):
        self.x = joint_gp.ternary_grid()[::7]
        self.ids = [0, 5, 13, 20, 31, 45]
        self.y = np.sin(np.arange(6)*1.7)
        self.s = np.cos(np.arange(6)*.9)

    def test_independent_kernel_and_generic_block_match_worker(self):
        for regime, prior in joint_gp.build_priors(self.x).items():
            kz, ku, ky = audit.known_kernels(self.x, regime)
            audit.close(kz, prior.kz, 'Kz')
            audit.close(ku, prior.ku, 'Ku')
            for rho in (0., .5, 1.):
                for structured in (False, True):
                    actual = joint_gp.posterior(prior, self.ids, self.y, self.s if structured else None,
                                                rho=rho, use_structure=structured)
                    mean, variance = audit.block_posterior(kz, ky, self.ids, self.y,
                                                           self.s if structured else None, rho)
                    audit.close(actual['mean'], mean, 'full-block mean')
                    audit.close(actual['variance'], variance, 'full-block variance')
                    audit.close(joint_gp.expected_improvement(actual['mean'], actual['variance'], max(self.y)),
                                audit.improvement(mean, variance, max(self.y)), 'EI')

    def test_nulls_are_generic_conditional_identities_not_raw_correlation(self):
        for regime in ('proportional', 'distinct_scales'):
            kz, _, ky = audit.known_kernels(self.x, regime)
            base = audit.block_posterior(kz, ky, self.ids, self.y)
            for rho in ((0., .5, 1.) if regime == 'proportional' else (0.,)):
                actual = audit.block_posterior(kz, ky, self.ids, self.y, self.s, rho)
                audit.close(actual[0], base[0], 'conditional redundancy mean')
                audit.close(actual[1], base[1], 'conditional redundancy variance')
                cross, reduction = audit.conditional_information(kz, ky, self.ids, rho)
                self.assertLess(np.max(np.abs(cross)), 1e-12)
                self.assertLess(np.max(np.abs(reduction)), 1e-20)
        kz, _, ky = audit.known_kernels(self.x, 'distinct_scales')
        cross, reduction = audit.conditional_information(kz, ky, self.ids, 1.)
        self.assertGreater(np.max(np.abs(cross)), .001)
        self.assertGreater(np.max(reduction), .001)

    def test_exact_hash_binds_precision_shape_dtype(self):
        values = np.arange(9, dtype=float)
        self.assertNotEqual(audit.array_digest(values), audit.array_digest(values.astype(np.float32)))
        self.assertNotEqual(audit.array_digest(values), audit.array_digest(values.reshape(3, 3)))
        changed = values.copy(); changed[1] = np.nextafter(changed[1], 2.)
        self.assertNotEqual(audit.array_digest(values), audit.array_digest(changed))
        with self.assertRaises(ValueError):
            audit.close(np.array([np.nan]), np.array([0.]), 'nonfinite')

    def test_bootstrap_averages_starts_before_library_resampling(self):
        rows = []
        # Each library has equal/opposite start noise, so cluster effects are -1 and +1.
        for library, effect in ((100, -1.), (101, 1.)):
            for start, shift in ((0, -10.), (1, 10.)):
                for rho in (.5, 1.):
                    rows.extend([{'library_seed': library, 'start': start, 'rho': rho,
                                  'regime': 'distinct_scales', 'arm': arm, 'terminal_regret': value}
                                 for arm, value in [('composition_ei', 20.), ('joint_ei', 20.+effect+shift)]])
        result = audit.primary_family(rows, replicates=1000)
        for row in result['primary_family']:
            self.assertEqual(row['per_library_deltas'], [-1., 1.])
            self.assertEqual(row['mean_joint_minus_composition'], 0.)
            self.assertEqual(row['adjusted_interval'], [-1., 1.])
        duplicate = rows+[rows[0]]
        with self.assertRaises(ValueError):
            audit.primary_family(duplicate, replicates=10)


class SavedPacketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = tempfile.TemporaryDirectory()
        cls.base = Path(cls.fixture.name)/'base'
        worker.run_study(1, 1, cls.base, purpose='fabricated_fixture',
                         library_seed_base=generator.FIXTURE_LIBRARY_BASE, master_seed=generator.FIXTURE_MASTER_SEED,
                         composition=joint_gp.ternary_grid()[::13])

    @classmethod
    def tearDownClass(cls):
        cls.fixture.cleanup()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)/'output'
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
                row.update(record)
                row['history_sha256'] = audit.digest(path)
        self.write(self.root/'records.json', records)
        curve_path = self.root/record['trajectory_file']
        curve = audit.load_json(curve_path); curve['history_sha256'] = audit.digest(path)
        self.write(curve_path, curve)
        commits = audit.load_json(self.root/'episode_commit_index.json')
        commits[record['episode_id']].update(history_sha256=audit.digest(path),
                                            trajectory_sha256=audit.digest(curve_path),
                                            decisions_sha256=history['decision_file_sha256'],
                                            snapshot_sha256=history['snapshot_file_sha256'])
        self.write(self.root/'episode_commit_index.json', commits)

    def test_complete_toy_cohort_all_receipts_and_direct_posteriors(self):
        result = audit.audit_output(self.root, fabricated_fixture=True)
        self.assertEqual((result['episodes'], result['property_receipts'], result['adaptive_decisions']), (12, 240, 168))
        self.assertEqual(result['scientific_gp_redraws'], 0)
        self.assertEqual(result['hyperparameter_fits'], 0)

    def test_rehashed_history_still_rejects_wrong_source_value(self):
        record = audit.load_json(self.root/'records.json')[0]
        history = audit.load_json(self.root/record['history_file'])
        history['events'][0]['observed_y'] += .01
        self.rebind_history(record, history)
        with self.assertRaisesRegex(ValueError, 'Observed Y from sealed source'):
            audit.audit_output(self.root, fabricated_fixture=True)

    def test_rehashed_forecast_still_rejects_incorrect_posterior(self):
        record = next(row for row in audit.load_json(self.root/'records.json') if row['regime'] == 'distinct_scales'
                      and row['rho'] == 1. and row['arm'] == 'joint_ei')
        history = audit.load_json(self.root/record['history_file'])
        with np.load(self.root/history['snapshot_file'], allow_pickle=False) as archive:
            vectors = {name: archive[name] for name in archive.files}
        vectors['mean'][0, 0] += .01
        content = audit.vectors_digest(vectors)
        path = self.root/'vector_store'/(content+'.npz')
        np.savez_compressed(path, **vectors)
        record.update(snapshot_file=path.relative_to(self.root).as_posix(), snapshot_sha256=audit.digest(path), snapshot_content_sha256=content)
        history.update(snapshot_file=record['snapshot_file'], snapshot_file_sha256=record['snapshot_sha256'], snapshot_content_sha256=content)
        decision_path = (self.root/record['history_file']).parent/'decisions_before_observations.jsonl'
        lines = decision_path.read_text(encoding='utf-8').splitlines()
        first = json.loads(lines[0]); first['vectors_sha256'] = audit.vectors_digest({key: values[0] for key, values in vectors.items()})
        lines[0] = json.dumps(first, sort_keys=True, allow_nan=False)
        decision_path.write_text('\n'.join(lines)+'\n', encoding='utf-8')
        history['decision_file_sha256'] = audit.digest(decision_path)
        history['events'][6]['decision_sha256'] = sha256(lines[0].encode()).hexdigest()
        self.rebind_history(record, history)
        with self.assertRaisesRegex(ValueError, 'Independent full-block mean'):
            audit.audit_output(self.root, fabricated_fixture=True)

    def test_primary_interval_recomputed_from_library_outcomes(self):
        path = self.root/'primary_contrasts.json'; primary = audit.load_json(path)
        first = next(iter(primary['contrasts'].values()))
        first['approximate_simultaneous_interval'][0] -= .01
        self.write(path, primary)
        with self.assertRaisesRegex(ValueError, 'Primary library bootstrap interval'):
            audit.audit_output(self.root, fabricated_fixture=True)


if __name__ == '__main__':
    unittest.main()
