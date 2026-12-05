"""Fabricated full-count audit witnesses; no experimental data or real fits."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
from threadpoolctl import threadpool_limits

import controller
import worker
from test_controller import episode_fixture, fabricated_pool
import trajectory_verifier as audit


class EpisodeAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with threadpool_limits(limits=1):
            cls.history, _, (_, cls.raw, cls.y) = episode_fixture('paired_kg_shuffled')
        cls.pool = np.arange(25); cls.shuffle = np.roll(cls.pool, 1)

    def test_complete_count_episode_and_terminal_boundary(self):
        result = audit.verify_episode(self.history, self.pool, self.shuffle, self.raw, self.y)
        self.assertEqual(result['property_count'], 20)
        self.assertEqual(result['xrd_count'], 20)
        self.assertEqual(result['numerical_diagnostics']['kg_decisions'], 13)
        self.assertEqual([p['experiment_count'] for p in result['curve']], list(range(1, 21)))

    def test_standalone_scan_uncounted_synthesis_and_free_property_are_rejected(self):
        for mutate, message in [(lambda h: h['events'][-1].update(mode='xrd'), 'Standalone'),
                                (lambda h: h['events'][-1].update(expensive_experiments=0), 'ledger'),
                                (lambda h: h['events'][-1].update(observed_y=1234.), 'property observation')]:
            bad = deepcopy(self.history); mutate(bad)
            with self.assertRaisesRegex(ValueError, message):
                audit.verify_episode(bad, self.pool, self.shuffle, self.raw, self.y)

    def test_missing_candidate_and_wrong_terminal_criterion_are_rejected(self):
        for last in (False, True):
            bad = deepcopy(self.history); d = bad['decisions'][-1 if last else 0]
            if last:
                d['phase'] = 'paired_kg'
            else:
                d['action_scores'] = d['action_scores'][:-1]
            d['decision_sha256'] = audit.canonical_pin({k: v for k, v in d.items() if k != 'decision_sha256'})
            event = bad['events'][-1 if last else 6]; event['decision_sha256'] = d['decision_sha256']
            with self.assertRaisesRegex(ValueError, 'boundary|Incomplete'):
                audit.verify_episode(bad, self.pool, self.shuffle, self.raw, self.y)


class WholeStudyAuditTests(unittest.TestCase):
    def test_complete_saved_count_cohort_and_contrasts_without_refitting(self):
        x, raw, y = fabricated_pool(count=25, channels=12); axis = np.linspace(1, 3, 12)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); frozen = root/'frozen'; frozen.mkdir(); inputs = {}
            def source(name, **arrays):
                path = root/name; path.parent.mkdir(parents=True, exist_ok=True)
                np.savez(path, **arrays); inputs[name] = path
            source('data/candidates.npz', composition=x)
            path = root/'data/artifact_manifest.json'; path.write_text('{}'); inputs['data/artifact_manifest.json'] = path
            datasets = []
            for seed in (61001, 61002, 61003):
                for condition in ('clean', 'leading_signal'):
                    source(f'data/seed-{seed}/{condition}/assay_store.npz', xrd_observed=raw, y_observed=y)
                    datasets.append(worker.Dataset(f'synthetic-{seed}-{condition}', x, raw, y, axis, 'fixture', condition, seed))
            source('data/FeCoNi_coercivity_921.npz', x2=x, x1=raw, y=y)
            datasets.append(worker.Dataset('measured-feco-coercivity', x, raw, y, axis, 'fixture', 'measured', None))
            output = root/'output'; settings = dict(controller.DEFAULT_SETTINGS, fantasies=4, audit_fantasies=8)
            with threadpool_limits(limits=1):
                worker.run_study(datasets, 25, 1, settings, output)
            config = {'inputs_sha256': {name: audit.digest(path) for name, path in inputs.items()},
                      'implementation_sha256': {}, 'pool_size': 25, 'starts': 1, 'expected_episodes': 35,
                      'start_seed': worker.START_SEED, 'shuffle_seed': worker.SHUFFLE_SEED,
                      'derangement_max_proposals': worker.DERANGEMENT_MAX_PROPOSALS}
            (frozen/'config.json').write_text(json.dumps(config))
            artifacts = {p.relative_to(output).as_posix(): {'sha256': audit.digest(p), 'bytes': p.stat().st_size}
                         for p in output.rglob('*') if p.is_file()}
            (output/'artifact_manifest.json').write_text(json.dumps({'config_sha256': audit.digest(frozen/'config.json'),
                'implementation_sha256': {}, 'input_sha256': config['inputs_sha256'], 'artifacts': artifacts}))
            (output/'execution_environment.json').write_text('{}')
            result = audit.verify_study(output, frozen, inputs, root/'audit.json')
            self.assertEqual(result['verified_full_episodes'], 35)
            self.assertEqual(result['verified_expensive_experiments'], 700)
            self.assertFalse(result['economic_advantage_studied'])
            self.assertEqual(result['model_refits'], 0)
            self.assertEqual(result['pca_refits'], 0)


if __name__ == '__main__':
    unittest.main()
