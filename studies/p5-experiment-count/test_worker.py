"""Fabricated source, geometry and post-history count-trajectory checks."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from threadpoolctl import threadpool_limits

import worker
from test_controller import fabricated_pool


class WorkerTests(unittest.TestCase):
    def test_count_observer_forbids_standalone_scans_and_preserves_source_bytes(self):
        x, raw, target = fabricated_pool(count=25)
        raw = raw.astype(np.float32)
        data = worker.Dataset('fixture', x, raw, target, np.arange(raw.shape[1]), 'fixture units', 'clean', 1)
        pool = np.array([2, 6, 9, 11, 18, 23]); permutation = np.roll(np.arange(len(pool)), 1)
        observer = worker.ObservationService(data, pool, permutation)
        with self.assertRaisesRegex(ValueError, 'no standalone scans'):
            observer.query(0, 'xrd')
        self.assertEqual(observer.property_bought, set())
        paired = observer.query(0, 'paired'); source = int(pool[permutation[0]])
        self.assertEqual(paired['y'], float(target[pool[0]]))
        self.assertEqual(paired['receipt']['synthesized_candidate_global_id'], int(pool[0]))
        self.assertEqual(paired['receipt']['raw_source_global_id'], source)
        self.assertEqual(paired['raw_xrd'].dtype, np.float32)
        np.testing.assert_array_equal(paired['raw_xrd'], raw[source])
        self.assertEqual(paired['receipt']['raw_xrd_sha256'], worker.sha256(raw[source].tobytes()).hexdigest())
        with self.assertRaises(ValueError):
            observer.query(0, 'paired')
        self.assertEqual(observer.property_bought, {0})
        self.assertEqual(observer.spectrum_bought, {0})

    def test_pure_geometry_and_within_pool_derangement(self):
        x, _, _ = fabricated_pool(count=200)
        first = worker.pool_schedule(x, 177, 2); second = worker.pool_schedule(x.copy(), 177, 2)
        self.assertEqual(first, second)
        pool = first['pool_global_ids']; mapping = first['shuffle_source_global_ids_per_candidate']
        self.assertEqual(len(pool), 177)
        self.assertEqual(sorted(pool), sorted(mapping))
        self.assertTrue(all(a != b for a, b in zip(pool, mapping)))
        self.assertTrue(all(len(set(ids)) == 6 for ids in first['initial_local_ids_by_case']))

    def test_input_pin_failure_precedes_numeric_decode(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); (root/'bad.npz').write_bytes(b'not numeric source data')
            with patch.object(worker.np, 'load', side_effect=AssertionError('must not decode')):
                with self.assertRaisesRegex(ValueError, 'before any scientific NPZ'):
                    worker.load_inputs(root, {'inputs_sha256': {'bad.npz': '0'*64}})

    def test_count_curves_and_endpoint_follow_sealed_twenty_event_history(self):
        x, raw, target = fabricated_pool(count=25)
        data = worker.Dataset('fixture', x, raw, target, np.arange(raw.shape[1]), 'fixture units', 'clean', 1)
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)/'output'
            result = worker.run_study([data], 25, 1, worker.ctl.DEFAULT_SETTINGS, output)
            self.assertTrue(result['all_structural_checks_pass'])
            records = json.loads((output/'records.json').read_text())
            self.assertEqual(len(records), 5)
            for record in records:
                self.assertEqual(record['property_count'], 20)
                self.assertEqual(record['experiments_used'], 20)
                history_path = output/record['history_file']
                self.assertEqual(worker.digest(history_path), record['history_sha256'])
                curve = json.loads((output/record['trajectory_file']).read_text())
                self.assertEqual(curve['history_sha256'], record['history_sha256'])
                self.assertEqual([point['experiment_count'] for point in curve['points']], list(range(1, 21)))
                self.assertEqual(curve['points'][-1]['simple_regret'], record['terminal_confirmed_simple_regret'])
                self.assertGreater(record['pool_target_range_evaluator_only'], 0.)
                self.assertNotIn('xrd_price', record); self.assertNotIn('spent', record)


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        unittest.main()
