"""Fabricated post-seal audit witnesses; no experimental arrays or source fits."""
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
from threadpoolctl import threadpool_limits

import worker
from test_predictor import fixture_dataset, fixture_schedule
import saved_results_verifier as audit


class SavedVerifierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp.name)
        cls.frozen = cls.root/'frozen'; cls.frozen.mkdir()
        cls.output = cls.root/'output'
        base = fixture_dataset(n=36, channels=12)
        cls.paths = {}
        def source(name, **arrays):
            path = cls.root/name; path.parent.mkdir(parents=True, exist_ok=True)
            np.savez(path, **arrays)
            cls.paths[name] = path
            return path
        source('data/candidates.npz', composition=base.composition)
        datasets = []
        for seed in audit.SEEDS:
            for condition in ('clean', 'leading_signal'):
                name = f'data/seed-{seed}/{condition}/assay_store.npz'
                path = source(name, xrd_observed=base.spectra, y_observed=base.target)
                with np.load(path) as data:
                    spectra = audit.normalized(data['xrd_observed'])
                    target = data['y_observed']
                datasets.append(worker.Dataset(f'synthetic-{seed}-{condition}', base.composition, spectra, target,
                    base.axis, base.units, condition, seed))
        source('data/FeCoNi_coercivity_921.npz', x2=base.composition, x1=base.spectra, y=base.target)
        datasets.append(worker.Dataset('measured-feco-coercivity', base.composition,
            audit.normalized(base.spectra), base.target, base.axis, base.units, 'measured', None))
        schedule = fixture_schedule(base, cases=1)
        schedule_path = cls.root/'data/e52_geometry_and_pairing_plan.json'
        schedule_path.write_text(json.dumps(schedule))
        cls.paths['data/e52_geometry_and_pairing_plan.json'] = schedule_path
        with threadpool_limits(limits=1):
            worker.run_diagnostic(datasets, schedule, cls.output)
        config = {'inputs_sha256': {name: audit.digest(path) for name, path in cls.paths.items()},
                  'implementation_sha256': {}, 'schedule_path': 'data/e52_geometry_and_pairing_plan.json'}
        (cls.frozen/'config.json').write_text(json.dumps(config))
        manifest = {'config_sha256': audit.digest(cls.frozen/'config.json'),
                    'implementation_sha256': {}, 'input_sha256': config['inputs_sha256'],
                    'artifacts': {p.relative_to(cls.output).as_posix(): {'sha256': audit.digest(p)}
                                  for p in cls.output.rglob('*') if p.is_file()}}
        (cls.output/'artifact_manifest.json').write_text(json.dumps(manifest))
        (cls.output/'execution_environment.json').write_text('{}')

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_valid_saved_packets_reproduce_all_decisions_without_refitting(self):
        result = audit.verify(self.output, self.frozen, self.paths, self.root/'certificate.json',
                              expected_candidates=36, expected_cases=1)
        self.assertEqual(result['verified_packet_count'], 14)
        self.assertEqual(result['verified_model_cases'], 42)
        self.assertEqual(result['model_refits'], 0)
        self.assertEqual(result['pca_refits'], 0)

    def test_source_and_output_tampering_rejected_before_certificate(self):
        bad = dict(self.paths)
        alternate = self.root/'changed-source.npz'; alternate.write_bytes(b'changed')
        bad['data/candidates.npz'] = alternate
        with self.assertRaisesRegex(ValueError, 'source hash'):
            audit.verify(self.output, self.frozen, bad, self.root/'bad-source-audit.json',
                         expected_candidates=36, expected_cases=1)
        records = self.output/'records.json'
        original = records.read_bytes()
        try:
            records.write_bytes(original+b' ')
            with self.assertRaisesRegex(ValueError, 'artifact hash'):
                audit.verify(self.output, self.frozen, self.paths, self.root/'bad-output-audit.json',
                             expected_candidates=36, expected_cases=1)
        finally:
            records.write_bytes(original)
        self.assertFalse((self.root/'bad-output-audit.json').exists())


if __name__ == '__main__':
    unittest.main()
