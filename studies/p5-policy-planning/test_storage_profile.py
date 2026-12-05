"""Fabricated quota/payload guard witnesses; no SSH or scientific draws."""
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest

from storage_profile import evaluate_headroom,validate_evidence


class Headroom(unittest.TestCase):
    def test_actual_scale_headroom_admitted_by_registered_profile(self):
        self.assertEqual(evaluate_headroom({'hard_limit_kib':1024*1000,'used_kib':1024*771},128),229)

    def test_insufficient_headroom_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_headroom({'hard_limit_kib':1024*1000,'used_kib':1024*873},128)

    def test_changed_floor_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_headroom({'hard_limit_kib':1024*1000,'used_kib':1024*500},192)


class StorageEvidence(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)/'frozen';self.root.mkdir()
        self.write('STORAGE_PROFILE.json',json.loads((Path(__file__).parent/'STORAGE_PROFILE.json').read_text()))
        (self.root/'fixture.py').write_bytes(b'fabricated source')
        pins={'fixture.py':sha256(b'fabricated source').hexdigest()}
        self.config={'implementation_sha256':pins,'settings':{'dtype':'float64'},'inputs_sha256':{},
                     'pool_size':702,'library_count':64,'starts':1,'expected_episodes':256}
        self.evidence={'implementation_sha256':pins,'implementation_sha256_before':pins.copy(),
            'implementation_sha256_after':pins.copy(),'settings':{'dtype':'float64'},
            'chosen_shape':{'pool_size':702,'library_count':64,'starts':1},
            'measurements':[{'pool_size':702,'library_count':64,'starts':1,'completed_episodes':256,
                'all_structural_checks_pass':True,'output_bytes':1000000,'result_zip_bytes':700000,
                'stage_plus_result_bytes':1700000}]}
        self.write('config.json',self.config);self.write('resource_fixture_result.json',self.evidence)
        self.write('remote_input_verification.json',{'all_pins_match':True,'inputs':{}})

    def tearDown(self):
        self.temp.cleanup()

    def write(self,name,value):
        (self.root/name).write_text(json.dumps(value))

    def update(self):
        self.write('resource_fixture_result.json',self.evidence)

    def test_complete_matched_cohort_and_archive_admitted(self):
        profile,row=validate_evidence(self.root)
        self.assertEqual(profile['minimum_free_mib'],128)
        self.assertEqual(row['completed_episodes'],256)

    def test_changed_source_rejected(self):
        (self.root/'fixture.py').write_bytes(b'changed source')
        with self.assertRaises(ValueError):validate_evidence(self.root)

    def test_different_before_after_rehearsal_pins_rejected(self):
        self.evidence['implementation_sha256_before']={'fixture.py':'different'};self.update()
        with self.assertRaises(ValueError):validate_evidence(self.root)

    def test_changed_numerical_settings_rejected(self):
        self.evidence['settings']['dtype']='float32';self.update()
        with self.assertRaises(ValueError):validate_evidence(self.root)

    def test_changed_library_count_rejected(self):
        self.evidence['chosen_shape']['library_count']=32;self.update()
        with self.assertRaises(ValueError):validate_evidence(self.root)

    def test_incomplete_episodes_rejected(self):
        self.evidence['measurements'][0]['completed_episodes']=1;self.update()
        with self.assertRaises(ValueError):validate_evidence(self.root)

    def test_oversized_output_rejected(self):
        row=self.evidence['measurements'][0];row['output_bytes']=65*1024**2
        row['stage_plus_result_bytes']=row['output_bytes']+row['result_zip_bytes'];self.update()
        with self.assertRaises(ValueError):validate_evidence(self.root)

    def test_oversized_stage_plus_zip_rejected(self):
        row=self.evidence['measurements'][0];row['result_zip_bytes']=128*1024**2
        row['stage_plus_result_bytes']=row['output_bytes']+row['result_zip_bytes'];self.update()
        with self.assertRaises(ValueError):validate_evidence(self.root)

    def test_false_archive_total_rejected(self):
        self.evidence['measurements'][0]['stage_plus_result_bytes']=1;self.update()
        with self.assertRaises(ValueError):validate_evidence(self.root)

    def test_external_numeric_input_rejected(self):
        self.config['inputs_sha256']={'data/unexpected.npz':'unexpected'};self.write('config.json',self.config)
        with self.assertRaises(ValueError):validate_evidence(self.root)

    def test_uncompressed_code_allowance_rejected(self):
        (self.root/'padding.bin').write_bytes(b'x'*(8*1024**2))
        with self.assertRaises(ValueError):validate_evidence(self.root)


if __name__ == '__main__':
    unittest.main()
