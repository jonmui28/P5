"""Fabricated observation-service, source-boundary and geometry invariants."""
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from threadpoolctl import threadpool_limits

import controller as ctl
import worker
from common import initial_set
from test_controller import FixtureObserver, fabricated_pool


class WorkerTests(unittest.TestCase):
    def test_target_free_pool_and_within_pool_derangement(self):
        x, raw, y = fabricated_pool(count=100)
        first = worker.pool_schedule(x, 49, 2)
        second = worker.pool_schedule(x.copy(), 49, 2)
        self.assertEqual(first, second)
        pool = first['pool_global_ids']; mapping = first['shuffle_source_global_ids_per_candidate']
        self.assertEqual(sorted(pool), sorted(mapping))
        self.assertTrue(all(a != b for a, b in zip(pool, mapping)))
        self.assertEqual(len(set(pool)), 49)
        for initial in first['initial_local_ids_by_case']:
            self.assertEqual(len(set(initial)), 6)

    def test_observer_keeps_original_raw_bytes_and_never_shuffles_properties(self):
        x, raw, y = fabricated_pool(count=25)
        raw = raw.astype(np.float32)
        data = worker.Dataset('fixture', x, raw, y, np.arange(raw.shape[1]), 'fixture', 'clean', 1)
        pool = np.array([2, 6, 9, 11, 18, 23])
        permutation = np.roll(np.arange(len(pool)), 1)
        observer = worker.ObservationService(data, pool, permutation)
        result = observer.query(0, 'paired')
        source = int(pool[permutation[0]])
        self.assertEqual(result['y'], float(y[pool[0]]))
        self.assertEqual(result['receipt']['raw_source_global_id'], source)
        self.assertEqual(result['raw_xrd'].dtype, np.float32)
        np.testing.assert_array_equal(result['raw_xrd'], raw[source])
        self.assertEqual(result['receipt']['raw_xrd_sha256'], worker.sha256(raw[source].tobytes()).hexdigest())
        with self.assertRaises(ValueError):
            observer.query(0, 'paired')
        for index in [-1, len(pool), .5]:
            with self.assertRaises(ValueError):
                observer.query(index, 'property')

    def test_all_numeric_input_checksums_precede_decoding(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); (root/'bad.npz').write_bytes(b'not scientific data')
            with patch.object(worker.np, 'load', side_effect=AssertionError('must not decode')):
                with self.assertRaisesRegex(ValueError, 'before any scientific NPZ'):
                    worker.load_inputs(root, {'inputs_sha256': {'bad.npz': '0'*64}})

    def test_actual_receipt_changes_next_kg_state_and_recomputed_scores(self):
        x, raw, y = fabricated_pool(count=25)
        initial = initial_set(x, 0, 6)
        class AlteredObserver(FixtureObserver):
            changed = False
            def query(self, index, mode):
                result = super().query(index, mode)
                if len(self.queries) > 6 and not self.changed:
                    if mode in {'xrd', 'paired'}:
                        result['raw_xrd'] = np.roll(result['raw_xrd'], 4)
                    else:
                        result['y'] += .5
                    self.changed = True
                return result
        common = ctl.run_episode(x, initial, FixtureObserver(raw, y), 'repeated_kg_intact', .01, 20.5,
                                 ctl.DEFAULT_SETTINGS, 56114, io.StringIO())
        changed = ctl.run_episode(x, initial, AlteredObserver(raw, y), 'repeated_kg_intact', .01, 20.5,
                                  ctl.DEFAULT_SETTINGS, 56114, io.StringIO())
        self.assertEqual(common['decisions'][0], changed['decisions'][0])
        self.assertNotEqual(common['decisions'][1]['state_before_sha256'], changed['decisions'][1]['state_before_sha256'])
        self.assertNotEqual(common['decisions'][1]['action_scores'], changed['decisions'][1]['action_scores'])

    def test_no_hidden_property_values_enter_first_decision(self):
        x, raw, y = fabricated_pool(count=25)
        initial = initial_set(x, 0, 6)
        changed_y = y.copy(); missing = sorted(set(range(25))-set(initial))
        changed_y[missing] += 100*np.arange(1, len(missing)+1)
        # Stop immediately after first decision has committed, before adaptive receipt.
        class StopBeforeAdaptive(FixtureObserver):
            def query(self, index, mode):
                if len(self.queries) == 6:
                    raise RuntimeError('intentional fixture stop before adaptive observation')
                return super().query(index, mode)
        decisions = []
        for values in [y, changed_y]:
            sink = io.StringIO()
            with self.assertRaisesRegex(RuntimeError, 'intentional fixture'):
                ctl.run_episode(x, initial, StopBeforeAdaptive(raw, values), 'repeated_kg_intact', .01, 20.5,
                                ctl.DEFAULT_SETTINGS, 56115, sink)
            decisions.append(sink.getvalue())
        self.assertEqual(decisions[0], decisions[1])


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        unittest.main()
