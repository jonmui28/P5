"""Fabricated trajectory audit witnesses; no real archive fits or simulations."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
from threadpoolctl import threadpool_limits

from test_controller import run_fixture
from test_controller import fabricated_pool
import controller
import worker
import trajectory_verifier as audit


class TrajectoryVerifierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.history, _, (_, cls.raw, cls.y) = run_fixture('repeated_kg_shuffled', count=25, price=.01)
        cls.history['xrd_price'] = .01
        cls.pool = np.arange(25); cls.shuffle = np.roll(cls.pool, 1)

    def test_full_repeated_episode_receipts_costs_and_terminal_regret(self):
        result = audit.verify_episode(self.history, self.pool, self.shuffle, self.raw, self.y)
        self.assertEqual(result['event_count'], len(self.history['events']))
        self.assertGreater(result['adaptive_decisions'], 2)
        self.assertAlmostEqual(result['terminal_confirmed_regret'], self.y.max()-self.history['confirmed_best_observed'])

    def test_unpaid_property_wrong_source_and_broken_state_are_rejected(self):
        bad = deepcopy(self.history)
        bad['events'][0]['observed_y'] += 1
        with self.assertRaisesRegex(ValueError, 'property value'):
            audit.verify_episode(bad, self.pool, self.shuffle, self.raw, self.y)
        bad = deepcopy(self.history)
        bad['events'][0]['observation_receipt']['raw_source_global_id'] = 0
        with self.assertRaisesRegex(ValueError, 'source identity'):
            audit.verify_episode(bad, self.pool, self.shuffle, self.raw, self.y)
        bad = deepcopy(self.history)
        bad['events'][6]['state_before_sha256'] = 'changed'
        with self.assertRaisesRegex(ValueError, 'state chain'):
            audit.verify_episode(bad, self.pool, self.shuffle, self.raw, self.y)

    def test_cost_and_full_action_table_corruption_are_rejected(self):
        bad = deepcopy(self.history)
        bad['events'][-1]['cumulative_cost_ticks'] += 1
        with self.assertRaisesRegex(ValueError, 'Cent ledger'):
            audit.verify_episode(bad, self.pool, self.shuffle, self.raw, self.y)
        bad = deepcopy(self.history)
        decision = bad['decisions'][0]
        decision['action_scores'] = decision['action_scores'][:-1]
        decision['decision_sha256'] = audit.canonical_pin({k: v for k, v in decision.items() if k != 'decision_sha256'})
        bad['events'][6]['decision_sha256'] = decision['decision_sha256']
        with self.assertRaisesRegex(ValueError, 'legal action table'):
            audit.verify_episode(bad, self.pool, self.shuffle, self.raw, self.y)


class WholeStudyVerifierTests(unittest.TestCase):
    def test_saved_full_cohort_inventory_curves_and_primary_contrasts(self):
        """Small fabricated pool/fantasy fixture; scientific config is not run."""
        x, raw, y = fabricated_pool(count=25, channels=12)
        axis = np.linspace(1, 3, raw.shape[1])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); frozen = root/'frozen'; frozen.mkdir(); paths = {}
            def source(name, **arrays):
                path = root/name; path.parent.mkdir(parents=True, exist_ok=True)
                np.savez(path, **arrays); paths[name] = path
            source('data/candidates.npz', composition=x)
            manifest_source = root/'data/artifact_manifest.json'; manifest_source.write_text('{}')
            paths['data/artifact_manifest.json'] = manifest_source
            datasets = []
            for seed in (61001, 61002, 61003):
                for condition in ('clean', 'leading_signal'):
                    source(f'data/seed-{seed}/{condition}/assay_store.npz', xrd_observed=raw, y_observed=y)
                    datasets.append(worker.Dataset(f'synthetic-{seed}-{condition}', x, raw, y, axis, 'fixture', condition, seed))
            source('data/FeCoNi_coercivity_921.npz', x2=x, x1=raw, y=y)
            datasets.append(worker.Dataset('measured-feco-coercivity', x, raw, y, axis, 'fixture', 'measured', None))
            settings = dict(controller.DEFAULT_SETTINGS, fantasies=4, audit_fantasies=8)
            output = root/'output'
            with threadpool_limits(limits=1):
                worker.run_study(datasets, 25, 1, settings, output)
            config = {'inputs_sha256': {name: audit.digest(path) for name, path in paths.items()},
                      'implementation_sha256': {}, 'pool_size': 25, 'starts': 1,
                      'start_seed': worker.START_SEED, 'shuffle_seed': worker.SHUFFLE_SEED,
                      'derangement_max_proposals': worker.DERANGEMENT_MAX_PROPOSALS, 'expected_episodes': 70}
            (frozen/'config.json').write_text(json.dumps(config))
            artifacts = {p.relative_to(output).as_posix(): {'sha256': audit.digest(p), 'bytes': p.stat().st_size}
                         for p in output.rglob('*') if p.is_file()}
            (output/'artifact_manifest.json').write_text(json.dumps({'config_sha256': audit.digest(frozen/'config.json'),
                'implementation_sha256': {}, 'input_sha256': config['inputs_sha256'], 'artifacts': artifacts}))
            (output/'execution_environment.json').write_text('{}')
            result = audit.verify_study(output, frozen, paths, root/'audit.json')
            self.assertEqual(result['verified_full_episodes'], 70)
            self.assertEqual(result['model_refits'], 0)
            self.assertEqual(len(result['evaluator_pool_ranges']), 7)


if __name__ == '__main__':
    unittest.main()
