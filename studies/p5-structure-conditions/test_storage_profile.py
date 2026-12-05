"""Fabricated guard checks; no network, source archives or model fitting."""
import unittest
from hashlib import sha256
import json
from pathlib import Path
import tempfile
from storage_profile import evaluate_headroom, validate_evidence


class StorageHeadroom(unittest.TestCase):
    def test_365_mib_admitted_under_explicit_256_mib_profile(self):
        self.assertEqual(evaluate_headroom({'hard_limit_kib': 1024*1000, 'used_kib': 1024*635}, 256), 365)

    def test_less_than_registered_floor_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_headroom({'hard_limit_kib': 1024*1000, 'used_kib': 1024*745}, 256)

    def test_changed_floor_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_headroom({'hard_limit_kib': 1024*1000, 'used_kib': 1024*500}, 128)


class StorageEvidence(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)/'frozen'
        self.root.mkdir()
        self.write('STORAGE_PROFILE.json', json.loads((Path(__file__).parent/'STORAGE_PROFILE.json').read_text()))
        (self.root/'fixture.py').write_bytes(b'fabricated source')
        pin = sha256(b'fabricated source').hexdigest()
        self.config = {'implementation_sha256':{'fixture.py':pin}, 'settings':{'dtype':'float64'},
                       'inputs_sha256':{'data/fixture.npz':'synthetic-pin'},
                       'pool_size':177,'starts':2,'library_count':32,'expected_episodes':70}
        self.evidence = {'implementation_sha256':{'fixture.py':pin},'settings':{'dtype':'float64'},
                         'chosen_shape':{'pool_size':177,'starts':2,'library_count':32},
                         'measurements':[{'pool_size':177,'starts':2,'library_count':32,'completed_episodes':70,
                                          'all_structural_checks_pass':True,'output_bytes':1000000}]}
        self.write('config.json',self.config)
        self.write('resource_fixture_result.json',self.evidence)
        self.write('remote_input_verification.json',{'all_pins_match':True,
            'inputs':{'data/fixture.npz':{'sha256':'synthetic-pin','bytes':10000}}})

    def tearDown(self):
        self.temp.cleanup()

    def write(self,name,value):
        (self.root/name).write_text(json.dumps(value))

    def test_matching_full_cohort_admitted(self):
        profile,row = validate_evidence(self.root)
        self.assertEqual(profile['minimum_free_mib'],256)
        self.assertEqual(row['completed_episodes'],70)

    def test_changed_numeric_settings_rehearsal_rejected(self):
        self.evidence['settings']['dtype']='float32'
        self.write('resource_fixture_result.json',self.evidence)
        with self.assertRaises(ValueError): validate_evidence(self.root)

    def test_incomplete_cohort_rejected(self):
        self.evidence['measurements'][0]['completed_episodes']=1
        self.write('resource_fixture_result.json',self.evidence)
        with self.assertRaises(ValueError): validate_evidence(self.root)

    def test_changed_independent_library_count_rejected(self):
        self.evidence['chosen_shape']['library_count']=16
        self.write('resource_fixture_result.json',self.evidence)
        with self.assertRaises(ValueError): validate_evidence(self.root)

    def test_oversized_uncompressed_payload_rejected(self):
        (self.root/'fabricated_padding.bin').write_bytes(b'x'*(8*1024**2))
        with self.assertRaises(ValueError): validate_evidence(self.root)

    def test_changed_scientific_source_rejected(self):
        (self.root/'fixture.py').write_bytes(b'changed fabricated source')
        with self.assertRaises(ValueError): validate_evidence(self.root)


if __name__ == '__main__':
    unittest.main()
